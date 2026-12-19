"""
generators/builder.py
---------------------
Orchestrates the full generation pipeline:

    ZoneSpec  →  TER (geometry)  +  ZON (placement)  +  DDS (textures)
              →  .eqg archive  +  .glb preview

This is the single entry point the CLI and (later) the AI agent call.
"""

from __future__ import annotations

import re
import zlib
from pathlib import Path
from collections import Counter
from typing import Dict, List, Optional, Tuple

from core.eqg import EqgZone, blend_textures
from core.paths import OutputRoot
from core.zon import ZonFile, ZonLight, ZonObject, ZonRegion
from core.ter import TerFile
from .zone_spec import ZoneSpec
from .textures.factory import texture_with_mode
from .textures.library import covered_parts
from .backends import backend_for, BoxBackend

# Region kind → ZON name prefix
_REGION_PREFIX = {
    "water": "AWT", "lava": "ALV", "pvp": "APK",
    "zoneline": "ATP", "ice": "ASL", "generic": "APV",
}

# The Build_Name alphabet (umbrella glossary; design "Build_Name artifact
# naming", Req 8.1/8.2). Every artifact a build writes — the ``.eqg`` archive,
# its ``ter_<name>.ter`` / ``<name>.zon`` entries, the ZON model reference, the
# ``.glb``, the ``.zone.json`` Sidecar and the ``.map.svg`` — is named by this
# ONE stem, so a bad name can never reach a file (``ZoneBuilder.build`` checks
# it with ``fullmatch`` and raises ``ValueError`` *before* any write).
BUILD_NAME_RE = re.compile(r"[a-z0-9_]+")


def _stable_seed(*parts) -> int:
    """
    Deterministic 31-bit seed from arbitrary parts.

    Uses zlib.crc32 rather than the builtin hash(): hash() of strings is salted
    per-process (PYTHONHASHSEED), so it is NOT stable across runs. crc32 is, so
    the same inputs always yield the same seed — the guarantee the seed-pinning
    feature depends on.
    """
    s = "|".join(str(p) for p in parts)
    return zlib.crc32(s.encode("utf-8")) & 0x7FFFFFFF


_ROOM_SURFACES = ("floor", "wall", "ceiling")


def surface_of(material: str) -> Tuple[str, str, Optional[str]]:
    """``(Texture_Set, Surface, Surface_Class)`` of a material name
    (placeholder textures spec glossary). Room-graph names end in a room
    surface; ``wild_*`` is wilderness ground and ``liquid_*`` a liquid surface;
    anything else (tree bark and leaf) has no Surface_Class."""
    covered = covered_parts(material)
    if covered is not None:
        # A covered floor (S-281) is its floor's set and surface, so it tiles as the floor does.
        return surface_of(covered[0])[0], "floor", "floor"
    base = hidden_base(material)
    if base is not None:
        return surface_of(base)            # a hidden wall is its wall (step 329)
    head, _, tail = material.rpartition("_")
    if material in _ROOM_SURFACES:
        return "", material, material
    if tail in _ROOM_SURFACES and head:
        return head, tail, tail
    if head == "wild":
        return head, tail, "ground"
    if head == "liquid":
        return head, tail, "liquid"
    return head, tail, None


def hidden_base(material: str) -> Optional[str]:
    """The wall material a hidden wall's material (``geometry.HIDDEN_PREFIX``, step 329) is
    drawn as, or None for any other material."""
    from .geometry import HIDDEN_PREFIX
    if material.startswith(HIDDEN_PREFIX) and len(material) > len(HIDDEN_PREFIX):
        return material[len(HIDDEN_PREFIX):]
    return None


def texel_density(theme: str, surface: str) -> float:
    """The theme profile's median world units per texture repeat on a
    surface (interesting textures spec Req 6)."""
    import json
    path = Path(__file__).resolve().parent.parent / "styles" / f"{theme}.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    return float(doc["textures"]["texel_density"][surface]["p50"])


def assign_texel_densities(spec: ZoneSpec) -> None:
    """Set ``texel_density`` on each room-graph surface material that a
    recipe (or the AI provider) will draw: the theme profile's median for its
    surface, times its builder race's ``semantics.texture_scale`` (S-327: a
    giant's bricks are 2.65 times a human's). Placeholder-mode materials keep
    100 u so their labels stay readable; wilderness materials and any density
    already set are left as they are (interesting textures spec Req 6)."""
    from .textures.factory import get_provider

    for name, mat in spec.materials.items():
        _, _, surface_class = surface_of(name)
        if mat.texel_density is not None or surface_class not in _ROOM_SURFACES:
            continue
        provider = get_provider(surface_class=surface_class, name=name)
        if provider.name == "placeholder":
            continue
        from .textures.matched import matched_of
        matched = matched_of(name)
        # A wall's matched tile is laid at its wall's density, so its courses run on.
        mat.texel_density = material_density(spec, matched[0] if matched else name)


def material_density(spec: ZoneSpec, name: str) -> float:
    """World units per texture repeat of room-graph material *name* as
    ``assign_texel_densities`` lays it: the theme profile's median for its
    surface times ``semantics.texture_scale`` of its set's race word, else the
    zone's race (S-315 design "The rule")."""
    from . import semantics
    from .textures.conformance import theme_for

    tex_set, surface, _ = surface_of(name)
    race = semantics.set_race(tex_set) or spec.dungeon_race
    return texel_density(theme_for(tex_set), surface) * semantics.texture_scale(race)


def shape_measures(spec: ZoneSpec) -> dict:
    """The built room graph's shape measures (graph-layout Req 7.5; the
    survey's, from ``generators.topology.graph.TopologyGraph``): rooms are
    the spec's rooms, edges its corridors' ``from_room``-``to_room`` pairs,
    the entrance the room whose pacing role is ``entrance`` (else the first).
    Classic and grown builds are measured the same way, so the two compare."""
    from .topology.graph import Node, TopologyGraph

    ids = [r.id for r in spec.rooms]
    entrance = next((r.id for r in spec.rooms if r.role == "entrance"), ids[0])
    graph = TopologyGraph(Node(i, "entrance" if i == entrance else "chamber", "medium")
                          for i in ids)
    for c in spec.corridors:
        a, b = c.from_room, c.to_room
        if a in graph and b in graph and a != b and not graph.has_edge(a, b):
            graph.add_edge(a, b)
    return {
        "dead_end_share": round(graph.dead_end_share(), 4),
        "cycle_rank": graph.cycle_rank(),
        "deep_end": round(graph.deep_end_distance(), 4),
    }


def room_levels(spec: ZoneSpec) -> Dict[str, int]:
    """Each room's Level (room id -> Level): the layout record's ``levels``
    on a stacked graph build, else every room on Level 0."""
    levels = (spec.layout or {}).get("levels") or {}
    return {r.id: int(levels.get(r.id, 0)) for r in spec.rooms}


#: A stair's shapes (``stair_shape``), as the Sidecar and the map name them.
STAIR_SHAPES = ("straight", "switchback", "tower", "spiral", "water_column", "pit", "ladder")


def stair_shape(c, rooms) -> Optional[Tuple[str, int, int, int]]:
    """How corridor ``c`` climbs, as the mesh builder builds it: ``(shape,
    risers, flights, landings)``, or None when ``c`` is no stair (a bridge, a
    ramp or a flat corridor). ``rooms`` maps room id to RoomSpec.

    A planned stair reads ``geometry.stair_layout``, the builder's own plan:
    a ``water_column`` where the layout chose one (``CorridorSpec.shaft``)
    and its layout holds one (``shafts.shaft_fits``; no risers, flights or
    landings: it is swum), else a ``spiral``, a stair ``tower`` (a
    Switchback turning at every landing, step 118), a ``switchback`` or a
    ``straight`` stair (a cramped one is built straight, one flight), its
    ``plan.flights`` flights with a landing between each. A digging race's
    climb laid as a pit ramp (step 218, ``CorridorSpec.pit``) is a ``pit``, a
    ramp with no risers, flights or landings. A hand-picked count is one
    straight flight of ``steps`` risers."""
    from .geometry import stair_layout
    from .shafts import shaft_fits

    if getattr(c, "ladder", ""):
        return ("ladder", 0, 0, 0)       # a ladder (step 308): no risers, flights or landings
    if c.bridge or abs(c.to_z - c.from_z) <= 0.01 or c.steps == 0:
        return None
    lay = stair_layout(c, rooms) if c.steps < 0 else None
    if lay is None:
        return ("straight", max(c.steps, 0), 1, 0)
    if getattr(c, "shaft", False) and shaft_fits(lay):
        return ("water_column", 0, 0, 0)
    if lay.pit:
        return ("pit", 0, 0, 0)          # a dug ramp (step 218): no risers, flights or landings
    flights = 1 if lay.cramped else lay.plan.flights
    if lay.spiral:
        shape = "spiral"
    elif lay.tower:
        shape = "tower"
    elif lay.plan.switchback and not lay.cramped:
        shape = "switchback"
    else:
        shape = "straight"
    return (shape, lay.plan.risers, flights, flights - 1)


def connector_record(spec: ZoneSpec) -> Dict[str, dict]:
    """Each corridor as a connector (corridor id -> record): ``kind`` is
    ``bridge`` (``CorridorSpec.bridge`` set; the record's ``over`` names the
    lower room it crosses), ``stair`` (``steps`` != 0 with a rise), ``ramp``
    (a rise, ``steps`` 0) or ``flat``; ``rise`` the floor-height difference
    |to_z - from_z|. A stair's ``stair`` is its shape (``stair_shape``:
    ``straight``, ``switchback``, ``tower``, ``spiral`` or ``water_column``),
    ``risers``, ``flights`` and ``landings`` what the builder lays;
    ``switchback`` is True for a Switchback only (not a tower, a spiral or a
    water column, though all take a Switchback's plan). Anything else: ``stair``
    None and 0 risers, flights and landings. A water column's ``feed`` says how its water
    arrives (``water_feed``: a stream at its top or a seep, step 125)."""
    rooms = {r.id: r for r in spec.rooms}
    out: Dict[str, dict] = {}
    for c in spec.corridors:
        rise = abs(c.to_z - c.from_z)
        shape = stair_shape(c, rooms)
        if c.bridge:
            kind = "bridge"
        elif rise <= 0.01:
            kind = "flat"
        elif c.steps == 0:
            kind = "ramp"
        else:
            kind = "stair"
        name, risers, flights, landings = shape or (None, 0, 0, 0)
        out[c.id] = {"kind": kind, "rise": round(rise, 2), "stair": name, "risers": risers,
                     "flights": flights, "landings": landings,
                     "switchback": name == "switchback"}
        if c.bridge:
            out[c.id]["over"] = c.bridge
        if name == "water_column":
            out[c.id]["feed"] = water_feed(c, rooms)
        if name == "ladder":
            out[c.id]["ladder"] = c.ladder        # its end: "ledge" or "hatch" (step 308)
    return out


def water_feed(c, rooms) -> dict:
    """How water column ``c`` is fed (step 125, ``shafts.feed_of``): ``{"kind": "stream",
    "width", "depth", "run"}`` for a stream down the level run at its top (its channel's
    width, water depth and run past the pillar, u), or ``{"kind": "seep"}`` where no level
    run carries one and the water runs down from the shaft's ceiling."""
    from .geometry import stair_layout
    from .shafts import feed_of

    f = feed_of(stair_layout(c, rooms), c.width / 2, c.height)
    if f.kind != "stream":
        return {"kind": f.kind}
    return {"kind": f.kind, "width": round(f.width, 2), "depth": round(f.depth, 2),
            "run": round(f.run, 2)}


def _union_area(rects: List[Tuple[float, float, float, float]]) -> float:
    """Area of the union of axis-aligned rectangles (x0, y0, x1, y1), by
    coordinate compression (exact; the room counts here are small)."""
    rects = [r for r in rects if r[2] > r[0] and r[3] > r[1]]
    if not rects:
        return 0.0
    xs = sorted({v for r in rects for v in (r[0], r[2])})
    area = 0.0
    for xa, xb in zip(xs, xs[1:]):
        spans = sorted((r[1], r[3]) for r in rects if r[0] <= xa and r[2] >= xb)
        cover, top = 0.0, None
        for y0, y1 in spans:
            if top is None or y0 > top:
                cover += y1 - y0
                top = y1
            elif y1 > top:
                cover += y1 - top
                top = y1
        area += cover * (xb - xa)
    return area


def stacked_share(spec: ZoneSpec, levels: Optional[Dict[str, int]] = None) -> float:
    """The Stacked_Share of the spec's rooms: the room floor area that has
    another room's floor above it in plan, over the total room floor area.

    Method: each room's floor is its footprint rectangle; the part of it
    covered by the union of the footprints of rooms on a HIGHER Level is
    stacked (rooms on one Level never overlap in plan, and a room on a
    higher Level stands at least the Slab over it, so Level order is height
    order). Corridors and stairs are left out: they are thin and the share
    is about rooms over rooms. 0.0 with one Level."""
    levels = room_levels(spec) if levels is None else levels
    total = covered = 0.0
    for r in spec.rooms:
        (x0, y0, _), (x1, y1, _) = r.bounds
        total += (x1 - x0) * (y1 - y0)
        above = []
        for o in spec.rooms:
            if levels[o.id] <= levels[r.id]:
                continue
            (a0, b0, _), (a1, b1, _) = o.bounds
            above.append((max(x0, a0), max(y0, b0), min(x1, a1), min(y1, b1)))
        covered += _union_area(above)
    return round(covered / total, 4) if total > 0 else 0.0


def layout_sidecar(spec: ZoneSpec) -> Optional[dict]:
    """The sidecar's ``layout`` block: the engine's record from
    ``spec.layout`` (``{"engine": "classic"}`` for a classic layout) plus
    the built graph's ``shape``. A graph build (``spec.layout`` set) also
    gets ``levels`` (room id -> Level, all 0 when unstacked), ``connectors``
    (``connector_record``) and ``stacked_share``; a classic build leaves
    them out (one Level, no stairs: its block is step 6's). ``None`` for a
    zone with no rooms (wilderness)."""
    if not spec.rooms:
        return None
    block = dict(spec.layout) if spec.layout is not None else {"engine": "classic"}
    block["shape"] = shape_measures(spec)
    if spec.layout is not None:
        levels = room_levels(spec)
        block["levels"] = levels
        block["connectors"] = connector_record(spec)
        block["stacked_share"] = stacked_share(spec, levels)
    return block


def _diffuse_of(mat) -> Optional[str]:
    from core.ter import PROP_DIFFUSE
    return next((p.value_s for p in mat.properties if p.name == PROP_DIFFUSE), None)


def painted_flips(materials, modes: Dict[str, str]) -> Dict[str, dict]:
    """The frame-flip loop of each painted material (lava, S-419) that was drawn
    ``procedural``: {material: {"frames": its pictures (the first the packed texture),
    "ms": each frame's time, "files": the ``.eqg`` entries to add}}. The entries are the
    frames after the first as ``<stem>_fNN.dds`` and ``<stem>.txt``, the list the client
    reads beside an animated texture (count, ms, then every frame's file, the first the
    material's own), as the community EQGZI tool writes it."""
    import numpy as np

    from .textures.dds import rgba_to_dds
    from .textures.procedural import painted_alpha, painted_frames
    from .textures.recipes import frame_ms

    out: Dict[str, dict] = {}
    for name, mat in materials.items():
        if modes.get(name) != "procedural":
            continue
        drawn = paint_name(name, mat.texture)
        frames = painted_frames(drawn, mat.color)
        if frames is None:
            continue
        ms = frame_ms(drawn)
        stem = mat.texture.lower()
        stem = stem[:-4] if stem.endswith(".dds") else stem
        files = [f"{stem}.dds"] + [f"{stem}_f{k:02d}.dds" for k in range(1, len(frames))]
        alphas = [painted_alpha(drawn, rgb) for rgb in frames]
        entries = {f: rgba_to_dds(rgb, a)
                   for f, rgb, a in zip(files[1:], frames[1:], alphas[1:])}
        if alphas[0] is not None:   # a see-through liquid's preview frames carry it too
            frames = [np.dstack([rgb, a]) for rgb, a in zip(frames, alphas)]
        entries[f"{stem}.txt"] = ("\r\n".join([str(len(frames)), str(ms), *files])
                                  + "\r\n").encode("ascii")
        out[name] = {"frames": frames, "ms": ms, "files": entries}
    return out


def paint_name(name: str, texture: str = "") -> str:
    """The name material *name* is painted by: its texture's stem when that names a painted
    liquid (step 421: a zone's water drawn as ``liquid_swamp_water.dds``), else its own."""
    from .textures.recipes import painted

    stem = texture.lower()
    stem = stem[:-4] if stem.endswith(".dds") else stem
    return stem if stem and stem != name and painted(stem) is not None else name


def pixel_art(name: str, mode: str, texture: str = "") -> bool:
    """Whether material *name*'s texture (*texture*, its file), drawn in Texture_Mode
    *mode*, is pixel art that the preview magnifies nearest (S-224): a ``library``
    picture, or lava or a liquid painted in the pack's style (S-419, step 421,
    ``recipes.painted``)."""
    from .textures.recipes import painted

    return mode == "library" or (mode == "procedural"
                                 and painted(paint_name(name, texture)) is not None)


def texture_manifest(ter: TerFile, modes: Dict[str, str], veg=None,
                     dds_by_name: Optional[Dict[str, bytes]] = None,
                     sites=None, decor=None, ladders=None) -> List[dict]:
    """The sidecar's Texture_Manifest (Req 5): one entry per material of the
    TER and of every packed tree, Structure and Prop model, sorted by name, with its
    polygon count and the Texture_Mode that drew its texture (``vegetation``
    for the trees' own bark/leaf generator, ``sites`` for the Structures'
    materials, ``decor`` for the Props' stock textures). A texture drawn from a recipe also
    records its ``texture_family`` and ``look_stats`` (interesting textures
    spec Req 5.2). A ground blend (step 268) names both its textures in ``blend`` and
    takes the mode of the material its first texture is (step 272). A covered floor (step
    281) names its built and its ground picture in ``covered`` (step 285)."""
    entries: Dict[str, dict] = {}
    blend_first: Dict[str, str] = {}     # a blend's name -> its first texture's material

    def add(mesh: TerFile, mode_for) -> None:
        counts = Counter(p.material for p in mesh.polygons)
        by_texture = {_diffuse_of(m): m.name for m in mesh.materials if not blend_textures(m)}
        for mat in mesh.materials:
            tex_set, surface, surface_class = surface_of(mat.name)
            pair = blend_textures(mat)
            first = by_texture.get(pair[0]) if pair else None
            e = entries.setdefault(mat.name, {
                "material": mat.name, "texture": _diffuse_of(mat),
                "texture_set": tex_set, "surface": surface,
                "surface_class": surface_class, "polygons": 0,
                "texture_mode": mode_for(first or mat.name),
            })
            if pair:
                e["blend"] = list(pair)
                if first is not None:
                    blend_first[mat.name] = first
            e["polygons"] += counts.get(mat.index, 0)

    add(ter, lambda n: modes.get(n, "procedural"))
    if veg is not None:
        for fname in sorted(veg.models):
            add(veg.models[fname], lambda n: "vegetation")
    if sites is not None:
        for fname in sorted(sites.models):
            add(sites.models[fname], lambda n: "sites")
    if decor is not None:
        for fname in sorted(decor.models):
            add(decor.models[fname], lambda n: "decor")
    if ladders:                          # the ladders' models (step 308): their own painting
        for fname in sorted(ladders.models):
            add(ladders.models[fname], lambda n: "ladder")

    if dds_by_name:
        from core.eqg import dds_to_rgb
        from .textures.conformance import look_stats
        from .textures.recipes import covered_recipes, painted as painted_recipe, resolve
        for name, e in entries.items():
            # A covered floor's family is its floor's, the recipe its bare pixels are (S-285);
            # lava's is its painted one (S-419), as is a painted liquid's (step 421).
            painted = covered_recipes(name)
            recipe = (painted_recipe(paint_name(name, e["texture"]))
                      or resolve(painted[0] if painted else (hidden_base(name) or name)))
            if e["texture_mode"] == "procedural" and recipe and name in dds_by_name:
                e["texture_family"] = recipe.family
                stats = look_stats(dds_to_rgb(dds_by_name[name]))
                e["look_stats"] = {k: round(v, 4) for k, v in stats.items()}
    # A library texture names its pack PNG (step 224), so every texture is
    # traced to its source (the pack's credit is beside ``LIBRARY_DIR``).
    from .textures.library import LIBRARY_DIR, pick as library_pick
    root = LIBRARY_DIR.parent.parent.parent
    for e in entries.values():
        if e["texture_mode"] == "library":
            # A blend names its first texture's PNG (its second is its own entry).
            src = entries.get(blend_first.get(e["material"]), e)
            stem = library_pick(hidden_base(src["material"]) or src["material"],
                                src["surface_class"] or "")
            if stem is not None:
                e["library_png"] = (LIBRARY_DIR / f"{stem}.png").relative_to(root).as_posix()
    # A covered floor names both its pictures, built then ground (S-285, as a blend names
    # its two textures): the pack PNGs in library mode, else the materials it is painted as.
    from .textures.library import COVER_GROUNDS
    from .textures.recipes import COVER_RECIPES, covered_recipes
    for e in entries.values():
        parts = covered_parts(e["material"])
        if parts is None:
            continue
        floor, ground = parts
        if e["texture_mode"] == "library" and "library_png" in e:
            png = (LIBRARY_DIR / f"{COVER_GROUNDS[ground]}.png").relative_to(root).as_posix()
            e["covered"] = [e["library_png"], png]
        elif e["texture_mode"] == "procedural" and covered_recipes(e["material"]):
            e["covered"] = [floor, COVER_RECIPES[ground]]
        else:
            e["covered"] = [floor, ground]
    return [entries[k] for k in sorted(entries)]


def _vegetation_meshes(veg) -> Optional[list]:
    """The GLB ``vegetation`` mesh (Req 9.1): every tree's model, scaled,
    turned by its yaw and moved to its spot, merged into one mesh coloured by
    its Species' bark (trunk) and leaf (canopy) base colours. ``None`` when
    there are no trees, so the GLB stays the single terrain mesh."""
    if veg is None or not veg.placement.instances:
        return None
    import numpy as np
    from generators.vegetation.kit import load_vegetation_kit

    lookup = veg.species if veg.species is not None else load_vegetation_kit(veg.report["kit"]).species
    parts = {}
    for species, fname in veg.model_index.items():
        model = veg.models[fname]
        v = np.array([[p.x, p.y, p.z] for p in model.vertices], dtype=np.float64)
        n = np.array([[p.nx, p.ny, p.nz] for p in model.vertices], dtype=np.float64)
        f = np.array([[q.v1, q.v2, q.v3] for q in model.polygons], dtype=np.int64)
        sp = lookup[species]
        rgba = {0: (*sp.bark, 255), 1: (*sp.leaf, 255)}
        col = np.full((len(v), 4), 255, dtype=np.uint8)
        for q in model.polygons:
            col[[q.v1, q.v2, q.v3]] = rgba.get(q.material, rgba[0])
        parts[species] = (v, n, f, col)

    # Each Species' trees turned in one stacked ``matmul`` (each tree's 3 x 3 slice is
    # the same product as ``v @ rot.T`` alone, so the same floats), then laid out in
    # placement order; one tree at a time cost ~0.15 s at huge dense (step 96).
    trees = veg.placement.instances
    by_species = {}
    for k, tree in enumerate(trees):
        by_species.setdefault(tree.species, []).append(k)
    sizes = np.array([len(parts[t.species][0]) for t in trees], dtype=np.int64)
    starts = np.concatenate(([0], np.cumsum(sizes)[:-1]))
    total = int(sizes.sum())
    verts = np.empty((total, 3))
    norms = np.empty((total, 3))
    cols = np.empty((total, 4), dtype=np.uint8)
    fsizes = np.array([len(parts[t.species][2]) for t in trees], dtype=np.int64)
    fstarts = np.concatenate(([0], np.cumsum(fsizes)[:-1]))
    faces = np.empty((int(fsizes.sum()), 3), dtype=np.int64)
    for species, ks in by_species.items():
        v, n, f, col = parts[species]
        rots = np.empty((len(ks), 3, 3))
        moves = np.empty((len(ks), 3))
        scales = np.empty(len(ks))
        for m, k in enumerate(ks):
            tree = trees[k]
            c, s = np.cos(tree.yaw), np.sin(tree.yaw)
            rots[m] = ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))
            moves[m] = (tree.x, tree.y, tree.z)
            scales[m] = tree.scale
        rot_t = rots.transpose(0, 2, 1)
        vv = np.matmul(v[None], rot_t) * scales[:, None, None] + moves[:, None, :]
        nn = np.matmul(n[None], rot_t)
        rows = (starts[ks][:, None] + np.arange(len(v))[None, :]).ravel()
        verts[rows] = vv.reshape(-1, 3)
        norms[rows] = nn.reshape(-1, 3)
        cols[rows] = np.tile(col, (len(ks), 1))
        frows = (fstarts[ks][:, None] + np.arange(len(f))[None, :]).ravel()
        faces[frows] = (f[None] + starts[ks][:, None, None]).reshape(-1, 3)
    return [("vegetation", verts, faces, cols, norms)]


def _sites_mesh(sites) -> Optional[tuple]:
    """The GLB ``sites`` mesh: every Structure's model turned by its yaw and
    moved to its spot, merged, coloured by its materials' base colours.
    ``None`` when there are no Structures."""
    if sites is None or not sites.structures:
        return None
    import numpy as np
    from generators.textures.sites import BASE_COLOR

    parts = {}
    for fname, model in sites.models.items():
        v = np.array([[p.x, p.y, p.z] for p in model.vertices], dtype=np.float64)
        n = np.array([[p.nx, p.ny, p.nz] for p in model.vertices], dtype=np.float64)
        f = np.array([[q.v1, q.v2, q.v3] for q in model.polygons], dtype=np.int64)
        rgba = {m.index: (*BASE_COLOR.get(m.name[len("site_"):], (128, 128, 128)), 255)
                for m in model.materials}
        col = np.full((len(v), 4), 255, dtype=np.uint8)
        for q in model.polygons:
            col[[q.v1, q.v2, q.v3]] = rgba[q.material]
        parts[fname] = (v, n, f, col)
    verts, norms, faces, cols = [], [], [], []
    base = 0
    for fname, st in sites.structures:
        v, n, f, col = parts[fname]
        c, s = np.cos(st.yaw), np.sin(st.yaw)
        rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
        verts.append(v @ rot.T + (st.x, st.y, st.z))
        norms.append(n @ rot.T)
        faces.append(f + base)
        cols.append(col)
        base += len(v)
    return ("sites", np.vstack(verts), np.vstack(faces), np.vstack(cols), np.vstack(norms))


def _extra_meshes(veg, sites, decor=None, ladders=None) -> Optional[list]:
    """The GLB's meshes beyond the terrain: trees, then Structures, then Props, then ladders."""
    meshes = list(_vegetation_meshes(veg) or [])
    site_mesh = _sites_mesh(sites)
    if site_mesh is not None:
        meshes.append(site_mesh)
    if decor is not None and decor.placed:
        meshes.append(decor.mesh())
    if ladders:
        meshes.append(ladders.mesh())
    return meshes or None


class LadderBuild:
    """The ladders a build places (step 308, ``generators.ladders``): ``models`` by archive file
    name, ``textures`` (the wood and the slab's clear texture) and ``placed`` (the
    ``analyzer.footprints.Placed`` the ZON holds, ``ladder_0000`` on). Falsy with none."""

    def __init__(self, spec: ZoneSpec, seed: int):
        from . import ladder as ladder_model
        from . import ladders
        self.models = ladders.models(spec)
        self.placed = ladders.placed(spec, self.models)
        self.textures = (ladder_model.ladder_textures(seed, spec.dungeon_theme or "")
                         if self.placed else {})
        self.records = list(spec.ladders or ())

    def __bool__(self) -> bool:
        return bool(self.placed)

    def mesh(self) -> tuple:
        """The GLB ``ladders`` mesh: every ladder's model turned (yaw, then its lean) and moved,
        its wood in the wood texture's mean colour; the invisible slab left out."""
        import numpy as np
        from analyzer.footprints import _rotation
        from core.eqg import dds_to_rgb
        from core.ter import SHADER_ALPHA

        verts, norms, faces, cols = [], [], [], []
        base = 0
        for p in self.placed:
            m = p.model
            v = np.array([[q.x, q.y, q.z] for q in m.vertices], dtype=np.float64)
            n = np.array([[q.nx, q.ny, q.nz] for q in m.vertices], dtype=np.float64)
            hidden = {x.index for x in m.materials if x.shader == SHADER_ALPHA}
            f = np.array([[q.v1, q.v2, q.v3] for q in m.polygons if q.material not in hidden],
                         dtype=np.int64).reshape(-1, 3)
            wood = next((_diffuse_of(x) for x in m.materials if x.index not in hidden), None)
            rgb = (_drawn_colour(self.textures[wood], dds_to_rgb)
                   if wood in self.textures else (120, 90, 60))
            col = np.full((len(v), 4), 255, dtype=np.uint8)
            col[:, :3] = rgb
            rot = _rotation(p.yaw, p.pitch, p.roll)
            verts.append(v @ rot.T * p.scale + (p.x, p.y, p.z))
            norms.append(n @ rot.T)
            faces.append(f + base)
            cols.append(col)
            base += len(v)
        return ("ladders", np.vstack(verts), np.vstack(faces), np.vstack(cols), np.vstack(norms))


# ---------------------------------------------------------------------------
# Decor: Props in rooms (room-decor spec task 9, Reqs 9, 10.3, 10.5, 10.6)
# ---------------------------------------------------------------------------

#: A light-bearing Prop's ZON light: warm, a torch's reach (Req 9.1).
PROP_LIGHT_RGB = (1.0, 0.6, 0.25)
PROP_LIGHT_RADIUS = 30.0
#: The entryway's light (step 363, S-363-Req-1), from stock's zone-ins (35 Classic to PoP
#: dungeons on .s3d with a landing, their ``lights.wld``; 27 land in a light's reach): the
#: nearest light 25 u from the landing (p50 of those), 9.8 u over its floor (p50; Kael's
#: giants 44.7), reaching 70 u (p50). Ours stands on the passage's centreline
#: ``ENTRY_LIGHT_AHEAD`` u on from the landing toward the first room, ``ENTRY_LIGHT_UP`` H over
#: its floor (at least 1 H under its ceiling), reaching ``ENTRY_LIGHT_RADIUS``, in the first
#: room's colour.
ENTRY_LIGHT_AHEAD = 20.0
ENTRY_LIGHT_UP = 1.6
ENTRY_LIGHT_RADIUS = 70.0
#: A room's fill light (step 363, S-363-Req-2): where a room's Props stand out of every
#: light's reach, one more light over them in the room's own colour. The ones within
#: ``FILL_REACH`` u in plan (stock's p50 reach) of the first one left share a light at their
#: middle, reaching the farthest by ``FILL_MARGIN`` u and never less than ``FILL_MIN`` (stock's
#: p10 reach at a landing). Stock lights nearly every chamber (23 of 36 dungeons all of them).
FILL_REACH = 70.0
FILL_MARGIN = 5.0
FILL_MIN = 50.0


def room_light_rgb(spec: ZoneSpec, room) -> Tuple[float, float, float]:
    """The colour of *room*'s own light (the one at its middle, as ``semantics`` tints it),
    else a light-bearing Prop's."""
    for lt in spec.lights:
        if abs(lt.x - room.center_x) < 1.0 and abs(lt.y - room.center_y) < 1.0:
            return (lt.r, lt.g, lt.b)
    return PROP_LIGHT_RGB


def entry_light(spec: ZoneSpec) -> Optional[ZonLight]:
    """The entryway's light (S-363-Req-1): on its centreline ``ENTRY_LIGHT_AHEAD`` u on from
    the landing toward the first room, ``ENTRY_LIGHT_UP`` H over its floor and at least 1 H
    under its ceiling, in the first room's colour; None for a zone with no entryway. Never
    geometry: a ZON light only."""
    import math
    from . import semantics
    from .layout import ENTRY_LAND, ENTRY_LAND_MIN_H, _entry_line, entryway_of

    cor = entryway_of(spec)
    if cor is None:
        return None
    line = _entry_line(spec, cor)                     # wall to dead end
    h = semantics.body_height(semantics.corridor_race(spec, cor))
    total = sum(math.dist(p, q) for p, q in zip(line, line[1:]))
    # The landing is ``entryway_landing``'s, this far back from the dead end; the light is
    # further on toward the wall.
    back = min(total, max(ENTRY_LAND * total, ENTRY_LAND_MIN_H * h) + ENTRY_LIGHT_AHEAD)
    x, y = line[0]
    for p, q in zip(reversed(line[:-1]), reversed(line[1:])):
        d = math.dist(p, q)
        if back <= d:
            t = back / d if d > 0 else 0.0
            x, y = q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t
            break
        back -= d
    up = max(0.0, min(ENTRY_LIGHT_UP * h, cor.height - h))
    room = next((r for r in spec.rooms if r.id == cor.from_room), None)
    r, g, b = room_light_rgb(spec, room) if room is not None else PROP_LIGHT_RGB
    return ZonLight(name="entry_light", x=round(x, 4), y=round(y, 4), z=cor.to_z + up,
                    r=r, g=g, b=b, radius=ENTRY_LIGHT_RADIUS)


def prop_middle(p) -> Tuple[float, float, float]:
    """A Prop's middle: its plan origin, halfway up what it spans (``z - below`` to ``z + h``;
    turned over, ``z - h`` to ``z + below``)."""
    half = (p.below - p.h) / 2 if p.roll else (p.h - p.below) / 2
    return (p.x, p.y, p.z + half)


def fill_lights(spec: ZoneSpec, rooms, lights) -> List[ZonLight]:
    """The rooms' fill lights (S-363-Req-2): for each ``(RoomContext, Decorated, _)`` of
    ``rooms`` that is a room of *spec*, its Props whose middle (:func:`prop_middle`) no light of
    *lights* (or a fill light before it) reaches, a light over the ones within ``FILL_REACH``
    of the first left, at their middle and at least 1 H over the floor, under 3/4 of the room's
    height, reaching each by ``FILL_MARGIN`` (``FILL_MIN`` at the least)."""
    import math
    from . import semantics

    by_id = {r.id: r for r in spec.rooms}
    reach = [((lt.x, lt.y, lt.z), lt.radius) for lt in lights]
    out: List[ZonLight] = []
    for ctx, d, _ in rooms:
        room = by_id.get(ctx.id)
        if ctx.source != "room" or room is None:
            continue
        dark = [m for m in (prop_middle(p) for p in d.props)
                if not any(math.dist(m, c) <= r for c, r in reach)]
        h = semantics.body_height(semantics.room_race(spec, room))
        rgb = room_light_rgb(spec, room)
        while dark:
            first = dark[0]
            near = [m for m in dark if math.dist(m[:2], first[:2]) <= FILL_REACH]
            x = sum(m[0] for m in near) / len(near)
            y = sum(m[1] for m in near) / len(near)
            z = sum(m[2] for m in near) / len(near)
            z = min(max(z, room.floor_z + h), room.floor_z + 0.75 * room.height)
            c = (round(x, 4), round(y, 4), round(z, 4))
            radius = round(max(FILL_MIN, max(math.dist(c, m) for m in near) + FILL_MARGIN), 4)
            out.append(ZonLight(name=f"decor_fill_{len(out):04d}", x=c[0], y=c[1], z=c[2],
                                r=rgb[0], g=rgb[1], b=rgb[2], radius=radius))
            reach.append((c, radius))
            dark = [m for m in dark if math.dist(m, c) > radius]
    return out
#: The warning a build gives when it wanted Props but has no install to copy them from.
NO_INSTALL = "decor_none:no_install (EQ_PATH unset or missing), built with Decor none"


def _decor_data(layers: Tuple[str, ...] = ()):
    """The decor rules with ``layers`` merged on (``load_decor``) and the catalogue, each
    loaded once per process: the rules once per tuple of layer names (and rules folder,
    ``ai.schema.RULES_DECOR_DIR``), the catalogue once."""
    global _CATALOGUE
    from ai import schema
    from generators.decor.rules import load_decor
    key = (str(schema.RULES_DECOR_DIR), tuple(layers))
    if key not in _DECOR_RULES:
        _DECOR_RULES[key] = load_decor(schema.RULES_DECOR_DIR, layers=key[1])
    if _CATALOGUE is None:
        from generators.decor.catalogue import load
        _CATALOGUE = load()
    return _DECOR_RULES[key], _CATALOGUE


_DECOR_RULES: Dict[Tuple[str, Tuple[str, ...]], object] = {}
_CATALOGUE = None


def with_decor_layers(spec: ZoneSpec, layers) -> ZoneSpec:
    """The spec carrying the request's extra decor layers (decor-rules Req 2.2), for Decor
    alone. They ride as a plain attribute, not a ZoneSpec field: never in ``to_dict``, the
    spec JSON or any hash of it, so the World and rooms stages don't see them and a build
    naming none is the build it always was."""
    spec.decor_layers = tuple(layers or ())
    return spec


def with_district_notes(spec: ZoneSpec, notes) -> ZoneSpec:
    """The spec carrying the District notes among ``notes`` (what ``plan_to_spec(...,
    warnings=notes)`` collected for it; districts spec Req 4.3): every note whose key starts
    ``district`` (``districts_ignored``, ``districts_reduced``, ``district_purposes_relaxed``,
    ...). The layout's other notes stay out, so a zone without Districts builds and reports
    as it did. The build adds ``spec.notes`` to its warnings."""
    spec.notes = [n for n in notes or () if str(n).split(":", 1)[0].startswith("district")]
    return spec


def district_sidecar(spec: ZoneSpec, corridor_rows: Optional[List[dict]]) -> dict:
    """The sidecar's District keys (districts spec Req 4.4, umbrella 27.3), or ``{}`` for a
    one-District zone, whose sidecar is unchanged: ``districts`` (each ``DistrictSpec`` as the
    spec JSON has it) and ``corridors``, every corridor of the spec in spec order with its
    ``threshold`` flag, the decor block's row (``corridor_rows``, by id) where it has one."""
    if not spec.districts:
        return {}
    from .zone_spec import _district_dict
    rows = {r["id"]: r for r in corridor_rows or ()}
    return {
        "districts": [_district_dict(d) for d in spec.districts],
        "corridors": [{**rows.get(c.id, {"id": c.id, "from_room": c.from_room,
                                          "to_room": c.to_room}),
                       "threshold": bool(c.threshold)} for c in spec.corridors],
    }


def decor_layers_of(spec: ZoneSpec, theme: Optional[str] = None) -> Tuple[str, ...]:
    """The layers a spec's Decor takes: its theme's, then its race's (``themes.toml``),
    then the request's (``with_decor_layers``). ``theme`` (district-looks Req 2) stands for
    the zone's when given: a District's Purpose, for that District's rooms and corridors."""
    from ai import schema
    from generators.decor.rules import layers_for
    theme = spec.dungeon_theme if theme is None else theme
    return layers_for(theme or "", spec.dungeon_race or "",
                      tuple(getattr(spec, "decor_layers", ()) or ()), schema.RULES_DECOR_DIR)


def district_themes(spec: ZoneSpec) -> List[Tuple[int, str]]:
    """Each District's (id, theme) in id order, ``[]`` for a one-District zone: the theme its
    rooms were labelled with (``room_theme``, the Purpose's archetype), else its Purpose."""
    out = []
    for d in sorted(spec.districts or (), key=lambda d: d.id):
        theme = next((r.room_theme for r in spec.rooms if r.district == d.id and r.room_theme),
                     d.purpose or "")
        out.append((d.id, theme))
    return out
_IMPORTERS: Dict[str, object] = {}


def _importer(eq_path):
    """One ``Importer`` per install per process: it caches the archives and models it read."""
    from generators.decor.stock import Importer
    key = str(eq_path)
    if key not in _IMPORTERS:
        _IMPORTERS[key] = Importer(eq_path)
    return _IMPORTERS[key]


def _plan_centre(model: TerFile) -> Tuple[float, float]:
    """The middle of a model's plan (its bounding box in X and Y), model space.
    Stock models aren't centred on their origin (a chest's runs from its back)."""
    xs = [p.x for p in model.vertices]
    ys = [p.y for p in model.vertices]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def _at_origin(prop, model: TerFile):
    """The Prop moved from the middle of the plan placement reserved for it to
    where the model's origin goes so its plan fills that footprint. Placement
    reserves a footprint of the measured plan centred on (x, y); a wall Prop's
    (x, y) is already its origin (stock's distance of the origin off the wall)."""
    import math
    from dataclasses import replace

    if prop.mount == "wall":
        return prop
    cx, cy = _plan_centre(model)
    cy *= math.cos(prop.roll)               # turned over (step 348), its plan is mirrored in Y
    c, s = math.cos(prop.yaw), math.sin(prop.yaw)
    return replace(prop, x=prop.x - (c * cx - s * cy) * prop.scale,
                   y=prop.y - (s * cx + c * cy) * prop.scale)


#: How far behind and before a wall Prop's model the wall mesh is looked for (u); its nearest
#: point then stands ``placement.WALL_FLUSH`` off it.
WALL_REACH = 4.0
#: The most the wall mesh may move a wall Prop from placement's spot (u): further, the face it
#: was given is a short jog it overhangs (a corner, a notch), and it drops.
WALL_MOVE = 1.0
OFF_THE_WALL = "no wall: the wall mesh at its height is more than 1 u from its spot"


def _on_wall(prop, model: TerFile, side: Tuple[float, float], mesh):
    """A wall Prop moved along its wall's normal so its model's nearest point to the wall
    stands ``WALL_FLUSH`` off the BUILT wall mesh behind it, at its own height: placement
    puts it flush with the context's wall face, which a rough wall leaves where the wall's
    foot is, not where the wall stands at a torch's height (design Risks). Each model vertex
    casts a level ray to the wall (``side``: the model-frame way to it, catalogue
    ``wall_side``); unchanged when no ray meets a wall within ``WALL_REACH``. None when the
    move would be more than ``WALL_MOVE``: the model overhangs the end of a short wall piece
    (in a corner or a notch, rays from its far side meet the next wall), and no spot along
    that normal is flush with its own face."""
    import math
    import numpy as np
    from dataclasses import replace
    from generators.decor.placement import WALL_FLUSH
    from generators.room_context import WALL_NZ

    c, s = math.cos(prop.yaw), math.sin(prop.yaw)
    to_wall = np.array([c * side[0] - s * side[1], s * side[0] + c * side[1], 0.0])
    v = np.array([[p.x, p.y, p.z] for p in model.vertices], dtype=np.float64)
    rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    w = v @ rot.T * prop.scale + (prop.x, prop.y, prop.z)
    lo, hi = w.min(axis=0) - WALL_REACH, w.max(axis=0) + WALL_REACH
    pick = mesh.within(lo[0], lo[1], lo[2] + WALL_REACH, hi[0], hi[1], hi[2] - WALL_REACH) \
        & (np.abs(mesh.normal[:, 2]) < WALL_NZ) & (mesh.normal[:, :2] @ -to_wall[:2] > 0.5)
    if not pick.any():
        return prop
    tri = mesh.tri[pick]
    # Rays from each vertex, started WALL_REACH on the room's side, towards the wall.
    o = w - to_wall * WALL_REACH
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    pv = np.cross(np.broadcast_to(to_wall, e2.shape), e2)
    det = np.einsum("ij,ij->i", e1, pv)
    ok = np.abs(det) > 1e-9
    tri, e1, e2, pv, det = tri[ok], e1[ok], e2[ok], pv[ok], det[ok]
    if not len(tri):
        return prop
    tv = o[:, None, :] - tri[None, :, 0, :]
    u = np.einsum("vtj,tj->vt", tv, pv) / det
    qv = np.cross(tv, e1[None, :, :])
    vv = (qv @ to_wall) / det
    t = np.einsum("vtj,tj->vt", qv, e2) / det
    hit = (u >= -1e-6) & (vv >= -1e-6) & (u + vv <= 1 + 1e-6) & (t >= 0) & (t <= 2 * WALL_REACH)
    if not hit.any():
        return prop
    gap = float(np.where(hit, t, np.inf).min()) - WALL_REACH     # nearest vertex to the wall
    move = gap - WALL_FLUSH
    if abs(move) > WALL_MOVE:
        return None
    return replace(prop, x=prop.x + to_wall[0] * move, y=prop.y + to_wall[1] * move)


def _flame(model: TerFile) -> Tuple[float, float, float]:
    """Where a light-bearing model's flame is, model space: the middle of its
    blended (``Alpha``-shaded: flame, glow) triangles, else the top of its
    bounding box over its middle."""
    import numpy as np
    from core.ter import SHADER_ALPHA

    v = np.array([[p.x, p.y, p.z] for p in model.vertices], dtype=np.float64)
    glow = {m.index for m in model.materials if m.shader == SHADER_ALPHA}
    idx = sorted({i for q in model.polygons if q.material in glow for i in (q.v1, q.v2, q.v3)})
    if idx:
        return tuple(float(c) for c in v[idx].mean(axis=0))
    lo, hi = v.min(axis=0), v.max(axis=0)
    return (float(lo[0] + hi[0]) / 2, float(lo[1] + hi[1]) / 2, float(hi[2]))


def _drawn_colour(dds: bytes, dds_to_rgb) -> Tuple[int, int, int]:
    """A texture's mean colour over the texels with any alpha (all of them when none has)."""
    import numpy as np

    rgb = dds_to_rgb(dds).reshape(-1, 3)
    alpha = np.frombuffer(dds[128:128 + len(rgb) * 4], dtype=np.uint8)[3::4]
    drawn = rgb[alpha > 0] if (alpha > 0).any() else rgb
    return tuple(int(c) for c in drawn.mean(axis=0))


class DecorBuild:
    """A build's Props: each room's placement, each model in use imported once
    (``models``/``textures``, packed as the ``site_`` path packs Structures)
    and ``placed`` as (model file, Prop) in ZON order."""

    def __init__(self, control: str, seed: int, layers: Tuple[str, ...] = ()):
        self.control = control
        self.seed = seed
        self.layers = tuple(layers)     # the decor layers merged on, in merge order
        self.rooms: list = []           # (RoomContext, Decorated, check problems)
        self.models: Dict[str, TerFile] = {}
        self.textures: Dict[str, bytes] = {}
        self.placed: list = []
        self.cut = 0                    # Props left out for cutting floor (task 7)
        self.moved = 0                  # Props moved off a spot that cut floor (S-109-Req-2)
        self.shell = None               # the cut check's gate shell (step 49 task 1)
        self.judged = None              # its last Prop verdict: (placed_key, findings)
        self.room_seeds: Dict[str, int] = {}   # rooms placed with their own decor seed
        # Each District's decor layers (district-looks Req 2.2): ``{"id", "theme", "layers"}``
        # in id order; empty for a one-District zone, whose record is as it always was.
        self.districts: List[dict] = []

    def lights(self) -> List[ZonLight]:
        """One ZON point light per light-bearing Prop, at its flame (Req 9.1)."""
        import math
        out = []
        for k, (fname, p) in enumerate(f for f in self.placed if f[1].light):
            fx, fy, fz = _flame(self.models[fname])
            fy, fz = fy * math.cos(p.roll), fz * math.cos(p.roll)    # turned over (step 348)
            c, s = math.cos(p.yaw), math.sin(p.yaw)
            out.append(ZonLight(
                name=f"decor_light_{k:04d}",
                x=p.x + (c * fx - s * fy) * p.scale, y=p.y + (s * fx + c * fy) * p.scale,
                z=p.z + fz * p.scale, r=PROP_LIGHT_RGB[0], g=PROP_LIGHT_RGB[1],
                b=PROP_LIGHT_RGB[2], radius=PROP_LIGHT_RADIUS))
        return out

    def room_records(self) -> Dict[str, dict]:
        """The sidecar's per-room ``props``, ``dressing`` (by POI) and
        ``decor_drops`` (Req 10.3), by room (or Site) id."""
        out = {}
        for ctx, d, _ in self.rooms:
            dressing = []
            for k, poi in enumerate(ctx.pois):
                mine = [p.key for p in d.props if p.poi == k]
                dropped = [x.reason for x in d.drops if x.poi == k]
                if mine or dropped:
                    dressing.append({"poi": k, "purpose": poi.get("purpose", ""),
                                     "name": poi.get("name", ""), "props": mine,
                                     "dropped": dropped})
            out[ctx.id] = {"props": [p.to_dict() for p in d.props], "dressing": dressing,
                           "decor_drops": [x.to_dict() for x in d.drops], "bare": d.bare}
            if ctx.id in self.room_seeds:
                out[ctx.id]["decor_seed"] = self.room_seeds[ctx.id]
            if d.spill:                     # a breached host room's lines from its intruder (task 8)
                out[ctx.id]["spill"] = list(d.spill)
        return out

    def corridor_records(self, corridors) -> List[dict]:
        """The sidecar's ``corridors`` block (world-sockets task 14): each corridor
        decor lit, in ZON order (after the rooms, before the Sites), with the rooms
        it joins and its ``props`` and ``decor_drops`` as a room's. ``corridors``
        is the spec's, for the rooms each joins."""
        joins = {c.id: (c.from_room, c.to_room) for c in corridors}
        records = self.room_records()
        return [{"id": ctx.id, "from_room": joins.get(ctx.id, ("", ""))[0],
                 "to_room": joins.get(ctx.id, ("", ""))[1], **records[ctx.id]}
                for ctx, _, _ in self.rooms if ctx.source == "corridor"]

    def with_sites(self, report: dict) -> dict:
        """The sidecar's ``sites`` block (step 10's) with each Site's ``props``,
        ``dressing`` and ``decor_drops`` added, as a room's (a copy: the
        block is shared through the Sites cache)."""
        records = self.room_records()
        return {**report, "sites": [{**s, **records.get(f"site{n}", {})}
                                    for n, s in enumerate(report.get("sites", []))]}

    def summary(self) -> dict:
        """The sidecar's ``decor`` block (``sites`` only when Sites were dressed, ``layers``
        only when decor layers were merged on: the zone's, District 0's; ``districts`` only
        when the zone has Districts, each District's layers)."""
        n_sites = sum(1 for ctx, _, _ in self.rooms if ctx.source == "site")
        n_corridors = sum(1 for ctx, _, _ in self.rooms if ctx.source == "corridor")
        return {"control": self.control, "seed": self.seed,
                **({"layers": list(self.layers)} if self.layers else {}),
                **({"districts": [dict(d) for d in self.districts]} if self.districts else {}),
                "props": len(self.placed),
                "lights": sum(1 for _, p in self.placed if p.light),
                "models": len(self.models), "rooms": len(self.rooms) - n_sites - n_corridors,
                **({"corridors": n_corridors} if n_corridors else {}),
                **({"sites": n_sites} if n_sites else {}),
                "bare": sum(1 for _, d, _ in self.rooms if d.bare),
                "drops": sum(len(d.drops) for _, d, _ in self.rooms),
                **({"cut": self.cut} if self.cut else {}),
                **({"moved": self.moved} if self.moved else {}),
                "check": [f"{ctx.id}: {why}" for ctx, _, probs in self.rooms for why in probs]}

    def mesh(self) -> tuple:
        """The GLB ``decor`` mesh: every Prop's model scaled, turned and moved,
        merged, each texture's mean colour (over the texels the client draws: a
        masked banner's clear ground left out) on its triangles. Triangles the
        client never draws (``Boundary`` materials) are left out."""
        import numpy as np
        from core.eqg import dds_to_rgb
        from core.ter import SHADER_BOUNDARY

        rgb_of: Dict[str, Tuple[int, int, int]] = {}
        parts = {}
        for fname, model in self.models.items():
            v = np.array([[p.x, p.y, p.z] for p in model.vertices], dtype=np.float64)
            n = np.array([[p.nx, p.ny, p.nz] for p in model.vertices], dtype=np.float64)
            f = np.array([[q.v1, q.v2, q.v3] for q in model.polygons], dtype=np.int64).reshape(-1, 3)
            mat_of = np.array([q.material for q in model.polygons], dtype=np.int64)
            col = np.full((len(v), 4), 200, dtype=np.uint8)
            col[:, 3] = 255
            hidden = {m.index for m in model.materials if m.shader == SHADER_BOUNDARY}
            for mat in model.materials:
                tex = _diffuse_of(mat)
                if tex not in self.textures or mat.index in hidden:
                    continue
                if tex not in rgb_of:
                    rgb_of[tex] = _drawn_colour(self.textures[tex], dds_to_rgb)
                col[f[mat_of == mat.index].ravel(), :3] = rgb_of[tex]
            parts[fname] = (v, n, f[~np.isin(mat_of, list(hidden))], col)
        verts, norms, faces, cols = [], [], [], []
        base = 0
        from analyzer.footprints import _rotation
        for fname, p in self.placed:
            v, n, f, col = parts[fname]
            rot = _rotation(p.yaw, 0.0, p.roll)     # a roll turns a hanging model over (step 348)
            verts.append(v @ rot.T * p.scale + (p.x, p.y, p.z))
            norms.append(n @ rot.T)
            faces.append(f + base)
            cols.append(col)
            base += len(v)
        return ("decor", np.vstack(verts), np.vstack(faces), np.vstack(cols), np.vstack(norms))


class BareCap:
    """The zone-wide cap on bare rooms: at most ceil(the rooms' summed bare chances) of
    ``todo`` go bare (a five-room city at 0.2 a room has one). Independent draws left two or
    three of five bare, and four cities in 40 under stock's lowest Props per room (task 14).
    Rooms are placed in ``todo``'s order through ``place``; a room that draws bare past the cap
    is placed in full. The room view (``generators.decor.room_view``) replays it over the
    rooms before the one it shows, so that room comes out as the build placed it.

    In a multi-District zone (district-looks Req 2) ``rules_of`` gives each room its own
    District's rules: the cap stays one zone-wide cap, each room's bare chance read from the
    rules it is placed with. None: every room takes ``rules``."""

    def __init__(self, todo, rules, control: str, rules_of=None):
        import math
        from generators.decor.rules import BARE
        of = rules_of or (lambda _c: rules)
        self.left = math.ceil(sum(
            of(c).weights_for(c.zone_type, c.race, c.theme, c.kind, c.room_type, control)[BARE]
            for c in todo if c.source == "room") - 1e-9)

    def place(self, ctx, rules, catalogue, control: str, decor_seed, room_seed=None, spill=None):
        """``placement.place`` under the cap. ``room_seed`` (partial-rebuild Req 3) is the
        room's own decor seed: whether it is bare is still drawn with the zone's
        ``decor_seed`` (and counted against the cap as always), so no other room's draw moves;
        a room the zone's draw leaves bare stays exactly as the zone drew it (its own seed
        isn't used), and a room that isn't bare is placed in full with ``room_seed``. ``spill``
        (``placement.Spill``, task 8) is a breached host room's share from its intruder."""
        from generators.decor.placement import place
        d = place(ctx, rules, catalogue, control, decor_seed, spill=spill)
        if d.bare and ctx.source == "room":
            if self.left > 0:
                self.left -= 1
                return d
            if room_seed is None:
                return place(ctx, rules, catalogue, control, decor_seed, may_be_bare=False, spill=spill)
        if room_seed is not None and ctx.source == "room":
            d = place(ctx, rules, catalogue, control, room_seed, may_be_bare=False, spill=spill)
        return d


def settle_room(ctx, d, catalogue, importer, mesh, imported: dict):
    """A placed room's Props as the build keeps them: each one's model imported (one that
    can't be drops, ``not importable``), decor's room check on the footprints placement
    reserved, then each moved so its model fills its footprint and a wall Prop onto the built
    wall ``mesh`` (``room_context._Mesh``; None leaves wall Props where placement put them;
    one with no wall there drops, ``OFF_THE_WALL``). ``imported`` (model file -> its import)
    gathers the imports. Returns the Decorated, the check's problems and each kept Prop's model
    file."""
    from dataclasses import replace
    from generators.decor.placement import Drop, check, size_of
    from generators.decor.stock import NotImportable

    kept, files = [], []
    for p in d.props:
        try:
            stock = importer.get(p.key)
        except NotImportable as e:
            d.drops.append(Drop(p.step, p.line, p.key, f"not importable: {e}"[:200], p.poi))
            continue
        imported.setdefault(stock.model_file, stock)
        kept.append(p)
        files.append(stock.model_file)
    d = replace(d, props=kept)
    problems = check(ctx, d)            # on the footprints placement reserved
    props, used = [], []
    for p, f in zip(kept, files):
        # Its origin where its model fills its footprint, a wall Prop on the wall mesh.
        q = _at_origin(p, imported[f].ter)
        if q.mount == "wall" and mesh is not None:
            q = _on_wall(q, imported[f].ter, size_of(catalogue.models[q.key]).side, mesh)
        if q is None:
            d.drops.append(Drop(p.step, p.line, p.key, OFF_THE_WALL, p.poi))
            continue
        props.append(q)
        used.append(f)
    return replace(d, props=props), problems, used


def _spill_hosts(spec: ZoneSpec) -> Dict[int, Tuple[str, List[str]]]:
    """Mixed boundary rooms (district races Req 9, task 8): each intruder District's id ->
    (its race, the host rooms its breaches enter, sorted), from ``transitions.breach_hosts``. A
    room two intruders breach spills from the lower id's. Empty for a zone without intrusion."""
    from generators.semantics import room_race
    from generators.transitions import breach_hosts
    breaches = breach_hosts(spec)
    if not breaches:
        return {}
    rooms = {r.id: r for r in spec.rooms}
    cors = {c.id: c for c in spec.corridors}
    out: Dict[int, Tuple[str, List[str]]] = {}
    for cid, host in breaches.items():
        c = cors[cid]
        them = rooms[c.to_room if c.from_room == host else c.from_room]
        race, hosts = out.setdefault(them.district, (room_race(spec, them) or "", []))
        if host not in hosts:
            hosts.append(host)
    return {d: (race, sorted(hosts)) for d, (race, hosts) in out.items()}


def decor_for(spec: ZoneSpec, ter: TerFile, warnings: list,
              eq_path=None, rooms: bool = True,
              ter_bytes: Optional[bytes] = None) -> Optional[DecorBuild]:
    """Props for a built zone's rooms (dungeon, city, outdoor dungeon) and
    Sites (wilderness, outdoor dungeon; room-decor task 20), or ``None`` with
    Decor ``none``, a zone with neither, or no install (then with a warning,
    Req 10.6). Contexts come from ``room_context.contexts`` then
    ``site_contexts``; each is placed on its own stream, so the geometry is
    the same whatever the Props (Req 6.4). ``rooms=False`` places the Sites
    alone (the wilderness gate's view). A Prop whose model can't be imported
    drops, recorded as ``not importable``. ``ter_bytes``: ``ter`` as the build writes it,
    when the caller has it (the cut check judges that, :func:`drop_cutting_props`)."""
    from generators.decor.stock import eq_path_from_env
    from generators.room_context import _Mesh, contexts, site_contexts

    control = spec.decor or "none"
    sited = spec.wilderness is not None and (spec.sites or "none") != "none"
    rooms = rooms and bool(spec.rooms)
    if control == "none" or not (rooms or sited):
        return None
    eq = eq_path if eq_path is not None else eq_path_from_env()
    if eq is None:
        warnings.append(NO_INSTALL)
        return None
    rules, catalogue = _decor_data(decor_layers_of(spec))
    importer = _importer(eq)
    seed = spec.decor_seed if spec.decor_seed is not None else int(spec.seed or 0)
    out = DecorBuild(control, seed, rules.layers)
    mesh = _Mesh(ter) if rooms else None
    todo = (contexts(spec, mesh) if rooms else []) + (site_contexts(spec, ter) if sited else [])
    # Wall Props settle onto the wall mesh as written (float32 in the TER), the mesh the room
    # view reads back from the ``.eqg`` (``room_view.wall_mesh``): settled on the float64 one,
    # a torch landed 0.001 u off the room view's (S-455: fortress seed 4, room_3). The contexts
    # stay the in-memory mesh's; the room view reads them from the rooms file, not a mesh.
    if rooms:
        mesh = _Mesh(TerFile.from_bytes(ter_bytes if ter_bytes is not None else ter.to_bytes(),
                                        name=ter.name))

    # District looks (district-looks Req 2): in a multi-District zone each room and corridor
    # takes its own District's layers (its context's theme: the room's ``room_theme``, a
    # corridor's ``from_room``'s), loaded once per theme. A Site keeps the zone's; a
    # one-District zone takes the zone's everywhere, as it always has.
    by_theme: Dict[str, object] = {}

    def rules_of(ctx):
        if not spec.districts or ctx.source == "site":
            return rules
        if ctx.theme not in by_theme:
            by_theme[ctx.theme] = _decor_data(decor_layers_of(spec, ctx.theme))[0]
        return by_theme[ctx.theme]

    if spec.districts:
        hosts = _spill_hosts(spec)
        for did, theme in district_themes(spec):
            layers = by_theme.setdefault(theme, _decor_data(decor_layers_of(spec, theme))[0]).layers
            rec = {"id": did, "theme": theme, "layers": list(layers)}
            if did in hosts:                # an intruder: the host rooms its breaches enter
                rec.update(race=hosts[did][0], spill=hosts[did][1])
            out.districts.append(rec)
    from generators.decor.room_view import district_spill
    spill_of = district_spill(out.districts, lambda ls: _decor_data(tuple(ls))[0])

    imported = {}                           # model file -> its import
    cap = BareCap(todo, rules, control, rules_of)
    own = spec.room_decor_seeds or {}
    out.room_seeds = {c.id: own[c.id] for c in todo if c.source == "room" and c.id in own}
    for ctx in todo:
        d = cap.place(ctx, rules_of(ctx), catalogue, control, spec.decor_seed,
                      out.room_seeds.get(ctx.id), spill_of(ctx))
        d, problems, used = settle_room(ctx, d, catalogue, importer, mesh, imported)
        out.placed.extend(zip(used, d.props))
        out.rooms.append((ctx, d, problems))
    if rooms and out.placed:
        out.cut = drop_cutting_props(spec, ter, out, imported, ter_bytes, catalogue, mesh)
        if out.cut:
            warnings.append(f"{CUT_WARNING}: {out.cut}")
    # The models (and their textures) of the Props kept, each once.
    for fname, _p in out.placed:
        if fname not in out.models:
            out.models[fname] = imported[fname].ter
            out.textures.update(imported[fname].textures)
    # Keep the imported models for the next build, and a few archives (a few MB
    # each; a long-lived Server would otherwise gather them all).
    if len(importer._files) > ARCHIVES_KEPT:
        importer._files.clear()
        importer._wlds.clear()
    return out


#: Archives the shared importer keeps between builds before it lets them go.
ARCHIVES_KEPT = 32


#: A Prop the build left out because it cut floor off (step 39 task 7), as its Drop's reason.
CUT_FLOOR = "cuts floor"
#: The build's warning when it left any out, with how many.
CUT_WARNING = "decor_dropped:cuts_floor (Props that cut floor off from the entrance, left out)"


def drop_cutting_props(spec: ZoneSpec, ter: TerFile, out: "DecorBuild", imported: dict,
                       ter_bytes: Optional[bytes] = None, catalogue=None, mesh=None) -> int:
    """Move, else leave out, each placed Prop the gate would fail for cutting floor (step 39
    task 7, the user: "Drop the prop for now"; S-109-Req-2). The gate's own test judges them,
    on the built TER (``analyzer.traverse.shell_report`` then ``footprints.check_room_props``),
    every Prop as the ZON will place it. While a ``footprint_cut`` stands, the last placed of
    the Props it names is tried at the next spots its line's arrangement allows
    (``placement.move_spots``, up to ``placement.MOVE_TRIES``, keyed by the build's decor seed):
    the first where no cut names it keeps it there, counted in ``out.moved``. With none it
    drops, recorded in its room's ``drops`` (``CUT_FLOOR``), and the rest are judged again. A
    Prop is moved once at most. A Group's member or a stacked Prop is moved with its whole Group
    (``placement.group_moves``, S-121-Req-1), kept where no cut names any member, each member
    counted in ``out.moved``. A wall Prop is tried at the next wall faces its line takes, set on the wall mesh
    ``mesh`` (the build's ``room_context._Mesh``) as placing it there sets it (S-112-Req-2). A
    build none of whose Props cuts floor keeps every one, each where it was drawn.
    ``catalogue``: the build's (default the shipped one). Returns how many dropped.

    The TER judged is the one the gate reads: ``ter`` as written (``ter_bytes``, else
    ``ter.to_bytes()``) read back, with the gate's own arguments, so the walk surface is
    worked out once per build (step 49 task 1): ``out.shell`` keeps it, and the gate takes it
    (``pipeline._room_gate``) instead of building its own. Each Prop is judged as the gate
    reads it back: its origin, yaw and scale as float32 (the ZON's) and its model as packed. The
    last verdict, on the Props kept, is ``out.judged`` (:func:`placed_key`, then every finding):
    the gate takes it when its ZON places exactly those."""
    import numpy as np

    from analyzer.footprints import Placed, check_room_props
    from analyzer.traverse import shell_report
    from generators.decor.placement import Drop

    owner = [(k, p) for k, (_ctx, d, _) in enumerate(out.rooms) for p in d.props]
    assert len(owner) == len(out.placed)

    packed: Dict[str, TerFile] = {}         # model file -> its model as the archive packs it

    def model(f):
        if f not in packed:
            packed[f] = TerFile.from_bytes(imported[f].ter.to_bytes(), name=f)
        return packed[f]

    def f32(v):
        return float(np.float32(v))

    def placed_now():
        return [Placed(f"decor_{i:04d}", f, model(f), f32(p.x), f32(p.y), f32(p.z), f32(p.yaw),
                       0.0, f32(p.roll), f32(p.scale))
                for i, (f, p) in enumerate(out.placed)]

    def judge():
        now = placed_now()
        found = check_room_props(shell.surface, shell.reachable, spec, now,
                                 shell.mesh, shell.seed_face, shell.agent)
        return now, found, [f for f in found if f.kind == "footprint_cut" and f.subjects]

    def put(i, k, old, new):
        f = out.placed[i][0]
        out.placed[i] = (f, new)
        owner[i] = (k, new)
        d = out.rooms[k][1]
        d.props[next(j for j, q in enumerate(d.props) if q is old)] = new

    def try_moves(i) -> int:
        """Prop ``i`` (with its Group) at the next spots its line allows; how many Props the
        move that keeps it moved (judged: no cut names any of them), 0 when none does."""
        nonlocal verdict
        k, _p = owner[i]
        ctx, d, _ = out.rooms[k]
        mine = [j for j, (kk, _q) in enumerate(owner) if kk == k]
        room = [(out.placed[j][0], owner[j][1]) for j in mine]
        for move in moved_props(ctx, room, mine.index(i), cat, imported, str(out.seed), mesh):
            was = [(mine[j], owner[mine[j]][1], new) for j, new in move]
            for g, old, new in was:
                put(g, k, old, new)
            now, found, cuts = judge()
            names = {f"decor_{g:04d}" for g, _old, _new in was}
            if not any(names & set(c.subjects) for c in cuts):
                moved.update(id(new) for _g, _old, new in was)
                verdict = (now, found, cuts)
                return len(was)
            for g, old, new in was:
                put(g, k, new, old)
        return 0

    cat = catalogue if catalogue is not None else _decor_data()[1]
    shell = None
    dropped = 0
    moved: set = set()                      # the Props moved (by id): each is moved once
    verdict = None
    while out.placed:
        if shell is None:
            data = ter_bytes if ter_bytes is not None else ter.to_bytes()
            from generators.ladders import placed as ladders_placed
            shell = out.shell = shell_report(TerFile.from_bytes(data, name=ter.name), spec,
                                             None, True, ladders=ladders_placed(spec))
            if shell.seed_face is None:
                return 0
        now, found, cuts = verdict if verdict is not None else judge()
        verdict = None
        if not cuts:
            out.judged = (placed_key(now), found)
            break
        names = {f"decor_{i:04d}": i for i in range(len(out.placed))}
        i = max(names[n] for n in cuts[0].subjects if n in names)
        if id(owner[i][1]) not in moved:
            n_moved = try_moves(i)
            if n_moved:
                out.moved += n_moved
                continue
        k, p = owner.pop(i)
        out.placed.pop(i)
        d = out.rooms[k][1]
        del d.props[next(j for j, q in enumerate(d.props) if q is p)]
        d.drops.append(Drop(p.step, p.line, p.key, f"{CUT_FLOOR}: {cuts[0].detail}"[:200], p.poi))
        dropped += 1
    return dropped


def moved_props(ctx, room: list, i: int, catalogue, imported: dict, salt: str, mesh=None) -> list:
    """The other spots for the ``i``-th of a room's kept Props (``room``: (model file, Prop) as
    settled, in placement order) that its line allows, each a move: a list of (index in
    ``room``, that Prop moved), each settled as the build keeps it (``_at_origin``; a wall Prop
    on the wall mesh ``mesh``, ``_on_wall``, a spot that leaves it off the wall left out). A
    Prop on its own moves alone (``placement.move_spots``, S-109-Req-2, S-112-Req-2); a Group's
    member or a stacked Prop moves with its whole Group (``placement.group_moves``,
    S-121-Req-1). The streams are keyed by ``salt``. The build's floor-cut check tries a Prop
    that cuts floor at them before it drops."""
    import math
    from dataclasses import replace
    from generators.decor.placement import group_moves, move_spots, size_of

    def as_placed(f, p):                    # ``_at_origin`` undone: (x, y) its plan's middle
        if p.mount == "wall":
            return p
        cx, cy = _plan_centre(imported[f].ter)
        cy *= math.cos(p.roll)
        c, s = math.cos(p.yaw), math.sin(p.yaw)
        return replace(p, x=p.x + (c * cx - s * cy) * p.scale, y=p.y + (s * cx + c * cy) * p.scale)

    props = [as_placed(g, p) for g, p in room]
    if room[i][1].group is not None:
        moves = group_moves(ctx, props, i, catalogue, salt=salt)
    else:
        moves = [[(i, q)] for q in move_spots(ctx, props, i, catalogue, salt=salt)]
    out = []
    for move in moves:
        settled = []
        for j, q in move:
            f = room[j][0]
            q = _at_origin(q, imported[f].ter)
            if q.mount == "wall" and mesh is not None:
                q = _on_wall(q, imported[f].ter, size_of(catalogue.models[q.key]).side, mesh)
            if q is None:
                break
            settled.append((j, q))
        if len(settled) == len(move):
            out.append(settled)
    return out


def placed_key(placed) -> tuple:
    """What the gate's Prop check reads of each placed object besides its model: its name,
    model file, origin, turn and scale (step 49 task 1)."""
    return tuple((q.name, q.model_name.lower(), q.x, q.y, q.z, q.yaw, q.pitch, q.roll, q.scale)
                 for q in placed)


class StaleStages(ValueError):
    """A parent build's saved stages don't match what this code builds from its spec (the TER
    differs, or a texture is missing): a partial rebuild from them would not equal a full one."""


class SavedStages:
    """A parent build's TER and surface textures, as its ``.eqg`` packs them, for a partial
    rebuild (partial-rebuild Req 4.1, ``generators.rebuild``): ``ter_bytes`` the
    ``ter_<name>.ter`` entry, ``textures`` the archive's DDS by lower-case file name and
    ``modes`` the Texture_Mode that drew each surface material (the parent sidecar's
    Texture_Manifest)."""

    def __init__(self, ter_bytes: bytes, textures: Dict[str, bytes], modes: Dict[str, str]):
        self.ter_bytes = ter_bytes
        self.textures = {k.lower(): v for k, v in textures.items()}
        self.modes = dict(modes)


class ZoneBuilder:
    """
    Build a complete zone from a ZoneSpec.

    Usage::

        result = ZoneBuilder(spec).build(output_dir="output")
        print(result.eqg_path, result.glb_path)
    """

    def __init__(self, spec: ZoneSpec):
        self.spec = spec

    def _base_seed(self, name: str) -> int:
        """
        The seed the geometry/texture backends derive from. Prefer the spec's
        recorded seed (so pinning a seed reproduces the exact zone); fall back
        to a stable hash of the name for hand-authored specs that carry none.
        """
        if self.spec.seed is not None:
            return self.spec.seed & 0x7FFFFFFF
        return _stable_seed(name)

    def build(self,
              output_dir: str | Path = "output",
              write_glb: bool = True,
              ter_version: int = 2,
              saved: Optional[SavedStages] = None) -> "BuildResult":
        """Build the zone into ``output_dir``.

        ``saved`` (a partial rebuild, ``generators.rebuild``): the parent build's TER and
        surface textures. Texture drawing is skipped: each surface material's DDS and
        Texture_Mode are the parent's. The geometry still runs, because the stages after it
        read the mesh at the precision it was built in (a TER read back from the ``.eqg``
        holds float32, which moves Props), and it must give the parent's TER bytes, else
        ``StaleStages``. Everything after (Sites, trees, Decor, the ZON, the Pack, the
        sidecar, the GLB) runs as in any build."""
        # Build_Name gate (Req 8.2): validate BEFORE any mkdir / write, so an
        # invalid name produces no partial output. The Build_Name is the one
        # stem every artifact is named by.
        name = self.spec.name.lower()
        if not BUILD_NAME_RE.fullmatch(name):
            raise ValueError(
                f"invalid Build_Name {self.spec.name!r}: must match "
                f"{BUILD_NAME_RE.pattern} (lower-case a-z, 0-9, underscore)"
            )

        # Every write this build performs is routed through an ``OutputRoot``
        # (Req 10.1): a path that resolves outside ``output_dir`` raises
        # ``OutsideOutputError`` and nothing is written. ``out_dir`` is the
        # resolved root; the artifact paths below are built from it so they are
        # inside by construction, but ``EqgZone``/the sidecar/map writers are
        # handed the ``OutputRoot`` so the check is enforced at the write.
        root = OutputRoot(output_dir)
        out_dir = root.mkdir()

        ter_filename = f"ter_{name}.ter"

        # The safe point in the entryway (step 346), on its centreline as the walls wound it.
        from .layout import entryway_landing, entryway_of
        if entryway_of(self.spec) is not None:
            self.spec.safe_point = entryway_landing(self.spec)

        # Ladders (step 308): a share of the short climbs, chosen once (a saved spec keeps
        # its own, brought up to date), before the geometry builds their wells and ledges.
        if self.spec.wilderness is None:
            from . import ladders
            ladders.choose(self.spec)

        # 1. Geometry → TER (named ter_<zone> per RoF2 convention).
        #    Route through the backend registry by zone type. First record
        #    each surface material's texel density in the spec (it decides
        #    the UVs), from the texture mode that will draw it.
        from .liquid_looks import apply_liquid_looks
        apply_liquid_looks(self.spec)          # step 421: the zone's water and slime
        assign_texel_densities(self.spec)
        ter, backend_name, warnings = self._build_geometry(name, ter_version)
        ter_bytes = ter.to_bytes()
        if saved is not None and ter_bytes != saved.ter_bytes:
            raise StaleStages(f"{name}: the parent's TER is not the one its spec builds")

        # An outdoor dungeon's layout warnings (rooms_reduced) ride with the
        # build's warnings.
        if self.spec.wilderness is not None and "dungeon" in self.spec.wilderness:
            warnings.extend(self.spec.wilderness["dungeon"]["warnings"])
        # The plan's District notes (``with_district_notes``), kept in the spec JSON so a
        # rebuild or an edit reports them too.
        warnings.extend(self.spec.notes)

        # The stages (world-sockets design "Where the stages run"): the World the
        # spec was made on, its rooms' Attachment (planned in plan_to_spec), then
        # the ground Socket's Sites. Sites, then trees (wilderness only, steps 10
        # and 2) are layers on top of the built TER, which they never change;
        # trees keep off Site ground. Room-graph zones get neither (Req 10).
        from generators import stages
        from generators.world import world_of
        world = world_of(self.spec)
        veg = sites = None
        if self.spec.wilderness is not None:
            from generators.wilderness.build import sites_for, vegetation_for
            sites = sites_for(self.spec, ter)
            veg = vegetation_for(self.spec, ter)
            warnings.extend(veg.warnings)
        elif self.spec.plants:
            # Trees stood in rooms by hand (the material test zone's foliage rooms).
            from generators.vegetation.planted import planted_vegetation
            veg = planted_vegetation(self.spec)
            if veg is not None:
                warnings.extend(veg.warnings)
        attachments = stages.build_attachments(
            self.spec, world, None if sites is None else sites.placement)
        # Props in rooms (room-decor task 9): on top of the built TER too.
        decor = decor_for(self.spec, ter, warnings, ter_bytes=ter_bytes)
        # Our own door models a build with Gates packs (step 423): one per doorway shape,
        # named as the doors rows name them; none without Gates (the build is unchanged).
        from generators.door_model import doors_for
        door = doors_for(self.spec, self._base_seed(name))
        # The ladders' models, placed as ZON objects (step 308).
        lads = LadderBuild(self.spec, self._base_seed(name))

        # 2. Placement → ZON. The terrain is registered as the ZON's first model
        #    (RoF2 convention: ZON model[0] == "TER_<zone>.TER").
        zon = self._build_zon(ter_filename, veg, sites, decor, lads)

        # 3. Assemble archive. Store the terrain under its ter_ filename.
        eqg = EqgZone(name)
        eqg.set_placement(zon)
        # Store TER with the correct ter_ filename
        eqg.add_model(ter_filename, ter_bytes)
        # Keep a handle so GLB export can use the geometry (pack=False avoids
        # writing a duplicate <zone>.ter — the model is already added above)
        eqg.set_terrain(ter, pack=False)

        # 4. Textures → DDS. Surfaces are labelled Placeholders by default
        #    (Texture_Mode, placeholder textures spec Req 4); the mode that
        #    drew each one goes in the Texture_Manifest.
        modes: Dict[str, str] = {}
        dds_by_name: Dict[str, bytes] = {}
        for mat_name, mat_spec in self.spec.materials.items():
            if saved is not None:
                dds = saved.textures.get(mat_spec.texture.lower())
                if dds is None:
                    raise StaleStages(f"{name}: the parent has no texture {mat_spec.texture}")
                modes[mat_name] = saved.modes.get(mat_name, "procedural")
                eqg.add_texture(mat_spec.texture, dds)
                dds_by_name[mat_name] = dds
                continue
            wall = hidden_base(mat_name)
            if wall in dds_by_name:
                # A hidden wall is its wall's own picture (step 329), packed under its name.
                dds, modes[mat_name] = dds_by_name[wall], modes[wall]
                eqg.add_texture(mat_spec.texture, dds)
                dds_by_name[mat_name] = dds
                continue
            dds, modes[mat_name] = texture_with_mode(
                mat_spec.description,
                mat_spec.color,
                size=256,
                name=paint_name(mat_name, mat_spec.texture),
                seed=_stable_seed(self._base_seed(name), mat_name),
                surface_class=surface_of(mat_name)[2] or "",
            )
            eqg.add_texture(mat_spec.texture, dds)
            dds_by_name[mat_name] = dds

        # Painted lava flips frames (S-419): its loop's other frames and list.
        flips = painted_flips(self.spec.materials, modes)
        for flip in flips.values():
            for fname, data in flip["files"].items():
                eqg.add_texture(fname, data)

        # Tree models and their bark/leaf textures (Req 8.1).
        if veg is not None:
            for fname, model in veg.models.items():
                eqg.add_model(fname, model.to_bytes())
            for fname, dds in veg.textures.items():
                eqg.add_texture(fname, dds)
        # Structure models and their textures (POIs spec Req 8.4).
        if sites is not None:
            for fname, model in sites.models.items():
                eqg.add_model(fname, model.to_bytes())
            for fname, dds in sites.textures.items():
                eqg.add_texture(fname, dds)
        # Stock models in use and their textures, copied from the install (Req 10.5).
        if decor is not None:
            for fname in sorted(decor.models):
                eqg.add_model(fname, decor.models[fname].to_bytes())
            for fname in sorted(decor.textures):
                eqg.add_texture(fname, decor.textures[fname])
        # The ladders' models and their wood (step 308).
        for fname in sorted(lads.models):
            eqg.add_model(fname, lads.models[fname].to_bytes())
        for fname in sorted(lads.textures):
            eqg.add_texture(fname, lads.textures[fname])
        # A railed well's panel is drawn clear (step 322, ``geometry.RAIL_CLEAR``).
        from .geometry import RAIL_CLEAR, RAIL_CLEAR_TEXTURE
        if any(m.name == RAIL_CLEAR for m in ter.materials):
            import numpy as np
            from .textures.dds import rgba_to_dds
            eqg.add_texture(RAIL_CLEAR_TEXTURE, rgba_to_dds(np.zeros((8, 8, 3), np.uint8),
                                                            np.zeros((8, 8), np.uint8)))
        # A zone's invisible shell is drawn clear (S-326, ``textures.library.HIDDEN_MATERIAL``).
        from .textures.library import HIDDEN_MATERIAL, HIDDEN_TEXTURE, hidden_texture
        if any(m.name == HIDDEN_MATERIAL for m in ter.materials):
            eqg.add_texture(HIDDEN_TEXTURE, hidden_texture())
        # The door models and their wood (step 423): packed, never in the ZON, as stock
        # packs a door's model (``generators.door_model``, "How a row names it").
        for fname in sorted(door.models):
            eqg.add_model(fname, door.models[fname].to_bytes())
        for fname in sorted(door.textures):
            eqg.add_texture(fname, door.textures[fname])

        # 5. Pack .eqg (confinement-checked through the OutputRoot).
        eqg_path = out_dir / f"{name}.eqg"
        eqg.write(eqg_path, root=root)

        # Advisory pacing/gating + content layer for the sidecar. These ride
        # in the .zone.json sidecar (and the GLB sidecar), never in the binary.
        room_pacing = [
            {
                "id": r.id,
                "role": r.role,
                "graph_depth": r.graph_depth,
                "center": [r.center_x, r.center_y, r.floor_z],
                # Content / semantic layer (advisory; may be empty).
                "semantic_type": r.semantic_type,
                "room_theme": r.room_theme,
                "district": r.district,
                "prop_hints": list(r.prop_hints),
                "encounter_intent": r.encounter_intent,
                "boss": r.boss,
            }
            for r in self.spec.rooms
        ]
        if decor is not None:
            records = decor.room_records()
            for entry in room_pacing:
                entry.update(records.get(entry["id"], {}))
        gates = [
            {
                "id": g.id,
                "tier": g.tier,
                "lock": [g.lock_x, g.lock_y, g.lock_z],
                "key": [g.key_x, g.key_y, g.key_z],
                "key_room": g.key_room_id,
            }
            for g in self.spec.gates
        ]
        # Content / semantic layer (field names unchanged — Req 11.6).
        content_meta = {
            "dungeon_theme": self.spec.dungeon_theme,
            "dungeon_race": self.spec.dungeon_race,
            "elemental_tint": self.spec.elemental_tint,
        }

        # Wilderness advisory data (biome, edges, barriers, region intent, POI
        # anchors). Empty for room-graph zones, so their sidecars gain no keys.
        wild_meta = self._wilderness_sidecar()
        if veg is not None:
            wild_meta["vegetation"] = dict(veg.report)
        if sites is not None:
            wild_meta["sites"] = dict(sites.report) if decor is None else decor.with_sites(sites.report)
        # The Texture_Manifest rides with every build (Req 5).
        side_meta = {**wild_meta,
                     "textures": texture_manifest(ter, modes, veg, dds_by_name, sites, decor,
                                                  lads)}
        for entry in side_meta["textures"]:
            flip = flips.get(entry.get("material"))
            if flip is not None:
                entry["frames"], entry["frame_ms"] = len(flip["frames"]), flip["ms"]
        if decor is not None:
            side_meta["decor"] = decor.summary()
            corridor_rows = decor.corridor_records(self.spec.corridors)
            if corridor_rows:
                side_meta["corridors"] = corridor_rows
        # Districts and each corridor's Threshold flag; nothing for a one-District zone.
        side_meta.update(district_sidecar(self.spec, side_meta.get("corridors")))
        side_meta["sockets"] = stages.sockets_sidecar(stages.apply_edits(world, attachments),
                                                      attachments)
        # Every stage seed the build used, resolved (world-sockets Req 4.4).
        # An unset stage seed is the zone's (``None`` only on a bare spec with no seed).
        zone_seed = self.spec.seed
        side_meta["seeds"] = {
            "seed": zone_seed,
            "rooms_seed": zone_seed if self.spec.rooms_seed is None else self.spec.rooms_seed,
            "decor_seed": zone_seed if self.spec.decor_seed is None else self.spec.decor_seed}
        if self.spec.room_decor_seeds:
            side_meta["seeds"]["room_decor_seeds"] = dict(self.spec.room_decor_seeds)
        # The layout block (graph-layout Req 7.5): engine, rule set, rooms'
        # kinds and sizes, and the built graph's shape, classic or grown.
        layout_meta = layout_sidecar(self.spec)
        if layout_meta is not None:
            side_meta["layout"] = layout_meta
        # The ladders placed (step 308): advisory, as the stairs are; the SQL says nothing.
        if lads:
            from dataclasses import asdict
            side_meta["ladders"] = [asdict(x) for x in lads.records]
        # The hidden walls (step 329): advisory, as gates are; only when the zone has some.
        from .geometry import hidden_records
        hidden = hidden_records(self.spec)
        if hidden:
            side_meta["hidden_walls"] = hidden
        # The drops that leave no way back (step 457): the zone is one way past each, a
        # climax still reached from every room. Only when the zone has some.
        from .layout import oneway_drops
        oneway = oneway_drops(self.spec)
        if oneway:
            side_meta["oneway"] = oneway

        # 6. GLB preview — pass per-material base colours so the preview shows
        #    the real palette rather than arbitrary hues. The GLB path also
        #    writes its own <name>.zone.json next to the .glb.
        glb_path = None
        if write_glb:
            glb_path = out_dir / f"{name}.glb"
            mat_colors = self._material_color_map(ter)
            result = eqg.write_glb(glb_path, material_colors=mat_colors,
                                   room_pacing=room_pacing, gates=gates,
                                   content=content_meta,
                                   zone_type=self.spec.zone_type,
                                   extra=side_meta,
                                   root=root,
                                   extra_meshes=_extra_meshes(veg, sites, decor, lads),
                                   textures={m.index: dds_by_name[m.name]
                                             for m in ter.materials
                                             if m.name in dds_by_name},
                                   nearest=sorted(
                                       n for n, m in modes.items()
                                       if pixel_art(n, m, self.spec.materials[n].texture)),
                                   frames={n: (f["frames"], f["ms"])
                                           for n, f in flips.items()})
            if result is None:
                glb_path = None  # trimesh not available
            warnings.extend(eqg.glb_warnings)

        # 7. Sidecar on EVERY build (not only when a GLB is written). When the
        #    GLB path ran it already wrote an identical <name>.zone.json; this
        #    rewrites the same content, and covers the write_glb=False case
        #    (e.g. the Pipeline's scratch attempts, which merge gate results in
        #    via `extra`). Content shape is shared with the GLB sidecar.
        sidecar_path = out_dir / f"{name}.zone.json"
        eqg.write_sidecar(
            sidecar_path,
            rooms=room_pacing,
            gates=gates,
            content=content_meta,
            extra={"zone_type": self.spec.zone_type, **side_meta},
            root=root,
        )

        # The map SVG and EQ map files are NOT written here: the Pipeline
        # post-pass writes them for the accepted build only (M2 Decision 8).

        return BuildResult(
            spec=self.spec,
            eqg_path=eqg_path,
            glb_path=glb_path,
            sidecar_path=sidecar_path,
            vertex_count=len(ter.vertices),
            polygon_count=len(ter.polygons),
            material_count=len(ter.materials),
            backend=backend_name,
            warnings=warnings,
            world=world,
            attachments=attachments,
            rooms=[ctx for ctx, _d, _p in decor.rooms] if decor is not None else [],
            decor_seed=decor.seed if decor is not None else None,
            shell=decor.shell if decor is not None else None, ter_bytes=ter_bytes,
            judged=decor.judged if decor is not None else None,
        )

    def _wilderness_sidecar(self) -> dict:
        """The wilderness advisory keys for the ``.zone.json`` sidecar
        (Req 1.4, 3.7, 10.2, 14.4), or ``{}`` for a room-graph zone.

        Re-derived from the spec's cached landscape (the same one the mesh was
        built from), so it always describes the shipped terrain. Advisory only:
        none of it reaches the ``.eqg``.
        """
        payload = self.spec.wilderness
        if payload is None:
            return {}
        from generators.wilderness.biome_resolve import (
            BiomeSubstitution, WildernessIntent)
        from generators.wilderness.build import DEFAULT_BIOME, landscape_for
        from generators.wilderness.matrix import POIAnchor

        land = landscape_for(self.spec)
        biome = payload.get("biome", DEFAULT_BIOME)
        sub = payload.get("biome_substitution")
        intent = WildernessIntent(
            biome=biome, requested_biome=(sub or {}).get("requested", biome),
            substitution=BiomeSubstitution(**sub) if sub else None)
        rec = intent.sidecar_record()
        out: dict = {"biome": rec["biome"]}
        if "substitution" in rec:
            out["biome_substitution"] = rec["substitution"]

        # The regions the build actually ships: the bowl's plus any the spec
        # adds on top (e.g. the task-6 water-plane AWT regions).
        regions = {r.id: r for r in self.spec.regions}

        def box(rid: str) -> dict:
            r = regions[rid]
            return {"min_xy": [r.center_x - r.extent_x, r.center_y - r.extent_y],
                    "max_xy": [r.center_x + r.extent_x, r.center_y + r.extent_y]}

        out["edge_connections"] = {e.side: e.edge_type for e in land.bowl.edges}
        # The invisible walls as the mesh has them (S-326): each a polyline on the ground
        # with the ground's height at each point, and the wall's bottom and top (the
        # shell's floor and lid, also given whole).
        out["invisible_walls"] = [w.to_dict() for w in land.bowl.walls]
        if land.bowl.walls:
            out["invisible_shell"] = {"lid": round(land.bowl.lid, 3),
                                      "floor": round(land.bowl.floor, 3)}
        out["lava"] = [
            {"region_id": b.region_id, **box(b.region_id), "damaging": True}
            for b in land.bowl.barriers if b.kind == "lava"
        ]
        out["region_intent"] = [
            {"region_id": r.id, "kind": r.kind, **box(r.id),
             "intent": self._region_intent(land, r)}
            for r in self.spec.regions
        ]
        sx, sy, sz = self.spec.safe_point
        spawn = POIAnchor(name="Spawn", x=sx, y=sy, is_spawn=True,
                          intent=land.matrix.cell(*land.matrix.spawn).intent)
        out["poi_anchors"] = [{**spawn.to_dict(), "z": sz}]
        if "dungeon" in payload:
            from generators.outdoor_dungeon import sidecar_block
            out["outdoor_dungeon"] = sidecar_block(self.spec)
        return out

    @staticmethod
    def _region_intent(land, region) -> str:
        """A region's Intent_Tag: the majority tag of the matrix cells under
        the fine cells its XY box covers. Read through the fine grid (the frame
        the mesh and regions are built in, ``factor`` fine cells per matrix
        cell), not the matrix's own world coordinates."""
        matrix, synth = land.matrix, land.synth
        factor = max(1, int(round(matrix.cell_size / synth.resolution)))
        ox, oy = synth.origin
        res = float(synth.resolution)
        nx, ny = synth.node_type.shape

        def span(c, e, o, n):
            lo = int((c - e - o) // res)
            hi = int((c + e - o) // res) - 1
            return range(max(lo, 0), min(max(hi, lo), n - 1) + 1)

        tags = [
            matrix.cell(min(fi // factor, matrix.nx - 1),
                        min(fj // factor, matrix.ny - 1)).intent
            for fi in span(region.center_x, region.extent_x, ox, nx)
            for fj in span(region.center_y, region.extent_y, oy, ny)
        ]
        return max(sorted(set(tags)), key=tags.count) if tags else "playable"

    def _material_color_map(self, ter: TerFile) -> dict:
        """
        Map each TER material index → its spec base colour (r,g,b 0-255), so
        the GLB preview reflects the zone's intended palette. Matches by
        material name; the terrain backend uses a single 'ground' material, so
        fall back to the dominant floor colour.
        """
        colors: dict = {}
        for mat in ter.materials:
            spec_mat = self.spec.materials.get(mat.name)
            if spec_mat is not None:
                colors[mat.index] = spec_mat.color
            else:
                # Terrain single-material meshes: use floor/wall colour
                fallback = (self.spec.materials.get("wall")
                            or self.spec.materials.get("floor"))
                if fallback is not None:
                    colors[mat.index] = fallback.color
        return colors

    # ------------------------------------------------------------------
    # Geometry backend selection
    # ------------------------------------------------------------------

    def _build_geometry(self, name: str,
                        ter_version: int) -> Tuple[TerFile, str, list]:
        """Route through the backend registry by zone type.

        Returns ``(ter, backend_name, warnings)``. The chosen backend is
        ``backend_for(spec.zone_type)``; when its build returns ``None`` (e.g.
        terrain with numpy unavailable) we fall back to the box backend and
        record a ``backend_fallback`` warning, so a degraded machine still
        produces a zone instead of crashing.
        """
        ter_name = f"ter_{name}"
        warnings: list = []

        backend = backend_for(self.spec.zone_type)
        ter = backend.build(self.spec, ter_name, ter_version)
        if ter is not None:
            return ter, backend.name, warnings

        # Chosen backend couldn't run — fall back to the box backend.
        warnings.append(
            f"backend_fallback: {backend.name} unavailable, built with box"
        )
        box = BoxBackend()
        ter = box.build(self.spec, ter_name, ter_version)
        return ter, box.name, warnings

    def _build_zon(self, ter_filename: str, veg=None, sites=None, decor=None,
                   ladders=None) -> ZonFile:
        zon = ZonFile()

        # The terrain mesh is the ZON's first model (RoF2 convention):
        # ``TER_<NAME>.TER`` — the Build_Name upper-cased, the ONLY uppercase
        # form of the stem (design "Build_Name artifact naming", Req 8.2). The
        # ``ter_filename`` is already ``ter_<name>.ter`` so upper-casing it
        # yields exactly ``TER_<NAME>.TER``.
        zon.models.append(ter_filename.upper())

        # Trees (Req 8.2): each packed model once after the TER, one object per
        # tree, yaw in radians.
        if veg is not None:
            model_id = {}
            for fname in sorted(veg.models):
                model_id[fname] = len(zon.models)
                zon.models.append(fname)
            for i, tree in enumerate(veg.placement.instances):
                zon.objects.append(ZonObject(
                    name=f"veg_{i:04d}",
                    model_id=model_id[veg.model_index[tree.species]],
                    x=tree.x, y=tree.y, z=tree.z,
                    yaw=tree.yaw, scale=tree.scale,
                ))

        # Structures (POIs spec Req 8.4): each packed model once after the
        # trees', one object per Structure; yaw is the way its front faces
        # (archive decision 10), Z the surface under its centre.
        if sites is not None and sites.structures:
            site_id = {}
            for fname in sorted(sites.models):
                site_id[fname] = len(zon.models)
                zon.models.append(fname)
            for i, (fname, st) in enumerate(sites.structures):
                zon.objects.append(ZonObject(
                    name=f"site_{i:04d}", model_id=site_id[fname],
                    x=st.x, y=st.y, z=st.z, yaw=st.yaw, scale=1.0,
                ))

        # Props (room-decor Req 10.5): each stock model in use once after the
        # Structures', one object per Prop at its scale.
        if decor is not None and decor.placed:
            prop_id = {}
            for fname in sorted(decor.models):
                prop_id[fname] = len(zon.models)
                zon.models.append(fname)
            for i, (fname, p) in enumerate(decor.placed):
                zon.objects.append(ZonObject(
                    name=f"decor_{i:04d}", model_id=prop_id[fname],
                    x=p.x, y=p.y, z=p.z, yaw=p.yaw, roll=p.roll, scale=p.scale,
                ))

        # The ladders (step 308): each model once after the Props', one object per ladder,
        # leaning by its pitch and roll (``ladder.lean_angles``).
        if ladders:
            lad_id = {}
            for fname in sorted(ladders.models):
                lad_id[fname] = len(zon.models)
                zon.models.append(fname[:-len(".mod")].upper() + ".MOD")
            for p in ladders.placed:
                zon.objects.append(ZonObject(
                    name=p.name, model_id=lad_id[p.model_name], x=p.x, y=p.y, z=p.z,
                    yaw=p.yaw, pitch=p.pitch, roll=p.roll, scale=p.scale,
                ))

        for light in self.spec.lights:
            zon.lights.append(ZonLight(
                name=light.id,
                x=light.x, y=light.y, z=light.z,
                r=light.r, g=light.g, b=light.b,
                radius=light.radius,
            ))
        # The entryway's light by the landing (step 363, S-363-Req-1).
        entry = entry_light(self.spec)
        if entry is not None:
            zon.lights.append(entry)
        # One more per light-bearing Prop; the room's own light stays (Req 9.1).
        if decor is not None:
            zon.lights.extend(decor.lights())
            # A fill light over a room's Props no light reaches (S-363-Req-2).
            zon.lights.extend(fill_lights(self.spec, decor.rooms, zon.lights))

        for region in self.spec.regions:
            prefix = _REGION_PREFIX.get(region.kind, "APV")
            zon.regions.append(ZonRegion(
                name=f"{prefix}_{region.id}",
                center_x=region.center_x,
                center_y=region.center_y,
                center_z=region.center_z,
                extend_x=region.extent_x,
                extend_y=region.extent_y,
                extend_z=region.extent_z,
            ))

        return zon


class BuildResult:
    """Summary of a completed build."""

    def __init__(self, spec, eqg_path, glb_path,
                 vertex_count, polygon_count, material_count,
                 backend="box", warnings=None,
                 sidecar_path=None, map_path=None,
                 world=None, attachments=None, rooms=None, decor_seed=None,
                 shell=None, ter_bytes=None, judged=None):
        self.spec = spec
        # The decor cut check's gate shell of the TER written (``ter_bytes``), or None: the
        # gate takes it rather than work the walk surface out again (step 49 task 1).
        self.shell = shell
        self.ter_bytes = ter_bytes
        self.judged = judged            # the cut check's last Prop verdict (placed_key, findings)
        # The stages' results (world-sockets Req 5.1): the World, its Attachments in
        # attach order and the RoomContexts decor was handed (none with Decor none).
        # The Pipeline post-pass writes them as the build's hand-off files.
        self.world = world
        self.attachments = list(attachments) if attachments else []
        self.rooms = list(rooms) if rooms else []
        self.decor_seed = decor_seed
        self.eqg_path = eqg_path
        self.glb_path = glb_path
        # The .zone.json sidecar is written on every build (not only when a
        # GLB is exported). ``map_path`` is set by the Pipeline post-pass,
        # which writes the .map.svg for accepted builds only.
        self.sidecar_path = sidecar_path
        self.map_path = map_path
        self.vertex_count = vertex_count
        self.polygon_count = polygon_count
        self.material_count = material_count
        # Name of the geometry backend actually used ("box" | "terrain").
        self.backend = backend
        # Advisory warnings raised during the build (e.g. a backend fallback).
        self.warnings = list(warnings) if warnings else []

    def summary(self) -> str:
        lines = [
            f"Built zone: {self.spec.name}",
            f"  Rooms:     {len(self.spec.rooms)}",
            f"  Corridors: {len(self.spec.corridors)}",
            f"  Lights:    {len(self.spec.lights)}",
            f"  Regions:   {len(self.spec.regions)}",
            f"  Geometry:  {self.vertex_count} verts, {self.polygon_count} polys, {self.material_count} mats",
            f"  EQG:       {self.eqg_path}",
        ]
        if self.glb_path:
            lines.append(f"  GLB:       {self.glb_path}")
        return "\n".join(lines)

    def handoffs(self) -> Dict[str, str]:
        """The hand-off files (world-sockets Req 5.1), file name -> text:
        ``<name>.world.json``, ``<name>.attach.json``, ``<name>.rooms.json``."""
        from generators.stages import handoffs
        spec = self.spec
        recipe = {"name": spec.name, "zone_type": spec.zone_type, "seed": spec.seed,
                  "rooms_seed": spec.seed if spec.rooms_seed is None else spec.rooms_seed,
                  "decor": spec.decor or "none",
                  "decor_seed": self.decor_seed}
        return handoffs(spec.name.lower(), self.world, self.attachments, self.rooms, recipe)
