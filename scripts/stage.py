r"""Run one stage of a zone from the previous stage's hand-off (world-sockets task 10, Req 5.4;
design "Testing in isolation"; site-sockets task 10, Req 6.5: version 2 files).

A build writes its hand-offs into its build directory (``<name>.world.json``,
``<name>.attach.json``, ``<name>.rooms.json``). Each command here runs one stage from the
previous one's file, writes its own (the same text a full build writes for the same seeds) and
a GLB of that stage alone, and prints its time:

``world``   zone type, World inputs and a seed -> ``<name>.world.json`` and
            ``<name>.world.glb`` (the terrain, its Sockets marked as columns and each point
            ``site`` Socket as a small post, ``points``).
``attach``  a World file, plan fields and a rooms seed -> ``<name>.attach.json`` and
            ``<name>.attach.glb`` (the attached rooms alone, as the box mesh of the layout,
            and the Sites as their ground and Structures).
``rooms``   a World and Attachments -> ``ter_<name>.ter``, ``<name>.rooms.glb`` (that TER),
            ``<name>.rooms.json`` (the RoomContexts; none with Decor ``none`` or no
            install, as a build) and ``<name>.spec.json`` (the spec, as a build writes it).
``decor``   a rooms file -> ``<name>.decor.glb`` (every room and its Props) and
            ``<name>.decor.json``, as ``scripts/decor_room.py`` does for one room. A build's
            rooms file with its sidecar beside it dresses each District with its own layers;
            the spec and TER beside a rooms file give each room its own decor seed and the
            build's cut check, so every room gets the build's Props (S-57-Req-1).

Plan fields are ``--plan key=value`` (any ``ZonePlan`` field: ``room_count=8``,
``dungeon_theme=crypt``, ``layout=classic``, ``sites=dense``, ...). ``attach`` and ``rooms``
read the same plan, so give both the same fields. The name defaults to the input file's.

``--spec FILE`` (S-69-Req-1) starts the chain from a saved spec (a build's
``<name>.spec.json``, or a pinned one) instead of a seed and a plan: ``world`` makes the World
the spec was made on, ``attach`` takes the spec's rooms (its layout, and an outdoor dungeon's
Entrance) as a build takes them, and ``rooms`` builds the spec itself. Give all three the same
file; the spec takes the stage's name.

Usage::

    python scripts/stage.py world sw --zone-type outdoor_dungeon --seed 3 --out output/stage
    python scripts/stage.py attach output/stage/sw.world.json --rooms-seed 9 --out output/stage
    python scripts/stage.py rooms output/stage/sw.attach.json --out output/stage
    python scripts/stage.py decor output/stage/sw.rooms.json --out output/stage
    python scripts/stage.py world cut --spec tests/fixtures/decor_cut_floor_spec.json

Every file is written through an ``OutputRoot`` on ``--out``, as builds write theirs. The
World and Attachments files are version 2; a file of another version is refused with the
reader's message, naming the file.
"""

from __future__ import annotations

import time

_LAUNCH = time.perf_counter()

import argparse  # noqa: E402
import copy
import dataclasses
import json
import math
import sys
import typing
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from core.paths import OutputRoot  # noqa: E402
from generators import stages  # noqa: E402
from generators import world as world_mod  # noqa: E402

Part = Tuple[np.ndarray, np.ndarray, np.ndarray]        # vertices (V, 3), faces (F, 3), colours (V, 4)

SOCKET_RGB = {"root": (220, 30, 30), "hillside": (230, 140, 20), "ground": (40, 120, 230),
              "door": (160, 40, 200), "site": (240, 210, 30)}
POST_SIZE, POST_HEIGHT = 4.0, 30.0      # a point Socket's marker post (a marker, not a Site)
WATER_RGB = (60, 110, 200)
RIM_RGB = (120, 115, 110)
SITE_GROUND_RGB = (200, 180, 120)
SITE_STRUCTURE_RGB = (150, 90, 50)
KEEP_CLEAR_RGB = (230, 60, 60)


# ---------------------------------------------------------------------------
# Meshes
# ---------------------------------------------------------------------------

def _empty() -> Part:
    return np.zeros((0, 3)), np.zeros((0, 3), np.int64), np.zeros((0, 4), np.uint8)


def _merge(parts: Sequence[Part]) -> Part:
    parts = [p for p in parts if len(p[0])]
    if not parts:
        return _empty()
    vs, fs, cs, base = [], [], [], 0
    for v, f, c in parts:
        vs.append(v)
        fs.append(f + base)
        cs.append(c)
        base += len(v)
    return np.vstack(vs), np.vstack(fs), np.vstack(cs)


def _box(x, y, z, yaw, w, d, h, rgb) -> Part:
    lx = np.array([-1, 1, 1, -1, -1, 1, 1, -1]) * w / 2
    ly = np.array([-1, -1, 1, 1, -1, -1, 1, 1]) * d / 2
    lz = np.array([0, 0, 0, 0, 1, 1, 1, 1]) * h
    c, s = math.cos(yaw), math.sin(yaw)
    v = np.c_[x + c * lx - s * ly, y + s * lx + c * ly, z + lz]
    f = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5],
                  [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]], np.int64)
    return v, f, np.tile(np.array([*rgb, 255], np.uint8), (8, 1))


def _capsule(shape, z: float, h: float, rgb) -> Part:
    """A capsule ``(x0, y0, x1, y1, r)`` drawn as a thin slab: its run's box and two end discs
    (octagons)."""
    x0, y0, x1, y1, r = (float(v) for v in shape)
    parts = []
    length = math.hypot(x1 - x0, y1 - y0)
    if length > 1e-6:
        parts.append(_box((x0 + x1) / 2, (y0 + y1) / 2, z, math.atan2(y1 - y0, x1 - x0),
                          length, 2 * r, h, rgb))
    for cx, cy in ((x0, y0), (x1, y1)):
        parts.append(_box(cx, cy, z, math.pi / 8, 2 * r * 0.924, 2 * r * 0.924, h, rgb))
        parts.append(_box(cx, cy, z, 3 * math.pi / 8, 2 * r * 0.924, 2 * r * 0.924, h, rgb))
    return _merge(parts)


def ter_part(ter, colors: Dict[int, tuple]) -> Part:
    """A TER's mesh, each vertex coloured by its polygons' material's base colour."""
    if not ter.polygons:
        return _empty()
    v = np.array([(p.x, p.y, p.z) for p in ter.vertices], float)
    f = np.array([(q.v1, q.v2, q.v3) for q in ter.polygons], np.int64)
    col = np.full((len(v), 4), 160, np.uint8)
    col[:, 3] = 255
    for q in ter.polygons:
        rgb = colors.get(q.material)
        if rgb is not None:
            col[[q.v1, q.v2, q.v3], :3] = [int(c) for c in rgb[:3]]
    return v, np.vstack([f, f[:, ::-1]]), col


def spec_colors(spec, ter) -> Dict[int, tuple]:
    out = {}
    for m in ter.materials:
        mat = spec.materials.get(m.name)
        if mat is not None:
            out[m.index] = mat.color
    return out


def terrain_part(world) -> Part:
    """The World's height grid (vertex ``(i, j)`` at ``origin + (i + 0.5, j + 0.5) * res``),
    green-brown by height, grey on the Rim seal, blue under the water level."""
    t = world.terrain
    z = np.asarray(t.heights, float)
    nx, ny = z.shape
    ox, oy = t.origin
    gi, gj = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
    v = np.c_[ox + (gi.ravel() + 0.5) * t.res, oy + (gj.ravel() + 0.5) * t.res, z.ravel()]
    k = (gi[:-1, :-1] * ny + gj[:-1, :-1]).ravel()
    f = np.concatenate([np.c_[k, k + ny, k + ny + 1], np.c_[k, k + ny + 1, k + 1]])
    lo, hi = float(z.min()), float(z.max())
    s = (z.ravel() - lo) / max(hi - lo, 1e-6)
    rgb = np.c_[90 + 80 * s, 130 + 20 * s, 60 + 40 * s]
    rim = np.asarray(t.rim_seal, bool).ravel()
    rgb[rim] = RIM_RGB
    if t.water_level is not None:
        rgb[z.ravel() < t.water_level] = WATER_RGB
    col = np.c_[rgb, np.full(len(v), 255)].astype(np.uint8)
    return v, np.vstack([f, f[:, ::-1]]), col


def sockets_part(world) -> Part:
    """A column on each Socket's point, coloured by its kind; a ground Socket's Kept_Clear
    shapes as slabs."""
    parts = []
    for s in world.sockets:
        if s.kind == "site":
            continue
        parts.append(_box(s.x, s.y, s.z, s.yaw, 8.0, 8.0, 120.0, SOCKET_RGB.get(s.kind, (255, 0, 255))))
        for shape in (s.ground or {}).get("keep_clear", []):
            parts.append(_capsule(shape, s.z, 2.0, KEEP_CLEAR_RGB))
    return _merge(parts)


def points_part(world) -> Part:
    """A small post on each point (``site``) Socket, attached or not."""
    return _merge([_box(s.x, s.y, s.z, 0.0, POST_SIZE, POST_SIZE, POST_HEIGHT, SOCKET_RGB["site"])
                   for s in world.sockets if s.kind == "site"])


def sites_part(placement) -> Part:
    """Each Site's ground (its clear capsules) and its Structures as boxes of their radius."""
    sites = placement["sites"] if isinstance(placement, dict) else \
        [dataclasses.asdict(s) for s in placement.sites]
    parts = []
    for site in sites:
        for c in site["clear"]:
            parts.append(_capsule((c["x0"], c["y0"], c["x1"], c["y1"], c["r"]), site["z"], 0.5,
                                  SITE_GROUND_RGB))
        for st in site["structures"]:
            r = float(st["radius"])
            parts.append(_box(st["x"], st["y"], st["z"], st["yaw"], 2 * r, 2 * r, 12.0,
                              SITE_STRUCTURE_RGB))
    return _merge(parts)


def glb_bytes(meshes: Dict[str, Part]) -> bytes:
    import trimesh
    scene = trimesh.Scene()
    for name, (v, f, col) in meshes.items():
        if not len(v):
            continue
        m = trimesh.Trimesh(vertices=v.astype(np.float32), faces=f.astype(np.int64), process=False)
        m.visual.vertex_colors = col
        scene.add_geometry(m, node_name=name, geom_name=name)
    if not scene.geometry:      # an empty GLB still opens
        scene.add_geometry(trimesh.Trimesh(vertices=np.zeros((3, 3), np.float32),
                                           faces=np.array([[0, 1, 2]]), process=False),
                           node_name="empty", geom_name="empty")
    return scene.export(file_type="glb")


# ---------------------------------------------------------------------------
# Plans
# ---------------------------------------------------------------------------

def _coerce(name: str, value: str, default, hint) -> object:
    hint = str(hint)
    if isinstance(default, bool) or "bool" in hint:
        return value.strip().lower() in ("1", "true", "yes", "on")
    if isinstance(default, int) or "int" in hint:
        return None if value.strip().lower() in ("", "none") else int(value)
    if isinstance(default, list) or "List" in hint:
        return [x for x in value.split(",") if x]
    return value


def make_plan(name: str, zone_type: str, pairs: Sequence[str] = ()):
    """The ``ZonePlan`` of ``name`` / ``zone_type`` with ``key=value`` fields, validated."""
    from ai.schema import ZonePlan
    fields = {f.name: f for f in dataclasses.fields(ZonePlan)}
    hints = typing.get_type_hints(ZonePlan)
    kw = {}
    for pair in pairs:
        key, sep, value = pair.partition("=")
        key = key.strip().replace("-", "_")
        if not sep or key not in fields or key in ("name", "zone_type"):
            raise SystemExit(f"--plan {pair!r}: expected key=value with key a ZonePlan field "
                             f"(not name or zone_type)")
        f = fields[key]
        default = f.default if f.default is not dataclasses.MISSING else \
            (f.default_factory() if f.default_factory is not dataclasses.MISSING else None)
        kw[key] = _coerce(key, value, default, hints[key])
    plan = ZonePlan(name=name, zone_type=zone_type, **kw)
    plan.validate()
    return plan


def _read(loader, path: Path):
    """``loader(path)``; a refused file (another version, say) stops the command with the
    reader's message, which names the file."""
    try:
        return loader(path)
    except ValueError as e:
        raise SystemExit(str(e)) from None


def _stem(path: Path, suffix: str) -> str:
    n = path.name
    return n[:-len(suffix)] if n.endswith(suffix) else path.stem


# ---------------------------------------------------------------------------
# The stages
# ---------------------------------------------------------------------------

def world_stage(zone_type: str, seed: int, biome: Optional[str] = None,
                edges: Optional[Dict[str, str]] = None, zone_size=None):
    return world_mod.world_for(zone_type, seed, biome=biome, edges=edges, zone_size=zone_size)


def _tunnel_doors(world, entrance) -> dict:
    """``outdoor_dungeon.tunnel_doors`` from the World's grid instead of the landscape: the
    same door (``outdoor_dungeon.entrance_doors``), so the two can't drift."""
    from generators.outdoor_dungeon import entrance_doors

    return entrance_doors(world.terrain, entrance)


def attach_stage(world, plan, rooms_seed: Optional[int] = None, spec=None):
    """The Attachments of ``plan`` on ``world``, in attach order, as a build makes them, and
    the layout specs drawn in the GLB. ``rooms_seed`` lays the rooms out and places the
    Sites (``None``: the World's seed).

    With ``spec`` (a saved spec made on ``world``; S-69-Req-1) the rooms are the spec's, read
    off it as a build reads them (``stages.build_attachments``), and the Sites are placed with
    the spec's controls and rooms seed; ``plan`` and ``rooms_seed`` are not used."""
    from ai.expand import _dress_rooms, layout_block, layout_engine, plan_to_spec
    from generators.wilderness.build import DEFAULT_BIOME, DEFAULT_SITES

    if spec is not None:
        return _spec_attachments(world, spec)
    seed = stages.rooms_seed(int(world.recipe["seed"]), rooms_seed)
    out, specs = [], []
    for socket in sorted(world.sockets, key=lambda s: stages.ORDER.index(s.kind)):
        if socket.kind == "root":
            spec = plan_to_spec(plan, seed=seed)
            att = stages.build_attachments(spec, world)[0]
            specs.append(spec)
        elif socket.kind == "hillside":
            fields = dict(name=plan.name, room_count=plan.room_count, verticality=plan.verticality,
                          locks=plan.locks, dungeon_theme=plan.dungeon_theme,
                          dungeon_race=plan.dungeon_race, elemental_tint=plan.elemental_tint or None)
            engine = layout_engine(plan.layout, plan.rule_set, plan.verticality, outdoor=True)
            att = stages.attach_rooms(world, socket, fields, seed, engine)
            lay = att.layout
            lay.layout = layout_block(lay.layout, lay)
            if lay.layout is not None:      # a grown dungeon draws its walls, as plan_to_spec
                # The build dresses the rooms on the outdoor dungeon's spec, so they are
                # dressed as an outdoor dungeon's here too (no pillar lift under the hill).
                own, lay.zone_type = lay.zone_type, "outdoor_dungeon"
                try:
                    _dress_rooms(lay, plan, seed, extra_doors=_tunnel_doors(world, att.entrance),
                                 overlay="" if plan.dungeon_theme else "natural_cave")
                finally:
                    lay.zone_type = own
            # The build opens the Tunnel's wall of the entrance room as it meshes the
            # dungeon (outdoor_dungeon._dungeon_mesh), so the file it writes has it open.
            e = att.entrance
            room = next(r for r in lay.rooms if r.id == e.room_id)
            if e.side not in room.open_walls:
                room.open_walls.append(e.side)
            specs.append(lay)
        elif socket.kind == "ground":
            ground = stages.apply_edits(world, out)
            att = stages.attach_sites(ground, ground.socket(socket.id), seed,
                                      biome=world.recipe.get("biome") or DEFAULT_BIOME,
                                      control=plan.sites or DEFAULT_SITES,
                                      inhabitant=plan.inhabitant or "")
        else:
            continue
        out.append(att)
    return out, specs


def _spec_attachments(world, spec):
    """``attach_stage`` on a saved spec: its rooms' Attachment as the build reads it off the
    spec, then the ground Socket's Sites placed on the World with the rooms' edits, as the
    build places them (``wilderness.build.sites_for``)."""
    _check_world(world, spec)
    out, specs = [], []
    for att in stages.build_attachments(spec, world):
        if att.kind == "ground":
            ground = stages.apply_edits(world, out)
            att = stages.attach_sites(ground, ground.socket(att.socket), att.seed, **att.controls)
        else:
            specs.append(spec)
        out.append(att)
    return out, specs


def _check_world(world, spec) -> None:
    if world_mod.world_of(spec).to_json() != world.to_json():
        raise SystemExit("the spec wasn't made on this World; give the World made from the "
                         "same spec (world --spec)")


def read_spec(path: Path, name: Optional[str] = None):
    """The ``ZoneSpec`` saved in ``path`` (``<name>.spec.json``, with its decor layers), named
    ``name`` when given; a missing or unreadable file stops the command."""
    from generators.builder import with_decor_layers
    from generators.zone_spec import ZoneSpec

    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
        layers = doc.pop("decor_layers", None) or ()
        spec = with_decor_layers(ZoneSpec.from_dict(doc), layers)
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise SystemExit(f"--spec {path}: {e}") from None
    if name:
        spec.name = name
    return spec


def _plain(d):
    return json.loads(world_mod.dumps(world_mod._plain(d)))


def zone_spec(world, attachments, plan, spec=None):
    """The zone's spec for the Build: ``plan_to_spec`` on the World's seed and edges (or
    ``spec``, a saved one; S-69-Req-1), with the rooms' Attachment from the file (its layout,
    and an outdoor dungeon's Entrance, Envelope and Spawn) wherever the plan's own differs
    (another rooms seed)."""
    from ai.expand import plan_to_spec
    from ai.schema import DEFAULT_DECOR
    from generators.zone_spec import ZoneSpec

    if spec is not None:
        _check_world(world, spec)
    else:
        spec = plan_to_spec(plan, seed=int(world.recipe["seed"]), edges=world.recipe.get("edges"))
        if world_mod.world_of(spec).to_json() != world.to_json():
            raise SystemExit("the plan doesn't make this World (another zone type, biome or "
                             "edges?); give the plan the World was made for")
    if spec.decor is None:              # the pipeline's default (_with_decor)
        spec.decor = DEFAULT_DECOR
    rooms = next((a for a in attachments if a.kind in ("root", "hillside")), None)
    if rooms is None:
        return spec
    mine = stages.Attachment(socket="", kind="", layout=spec).to_dict()["layout"]
    theirs = rooms.to_dict()["layout"]
    if mine == theirs:
        return spec
    d = spec.to_dict()
    d.update(copy.deepcopy(theirs))
    if rooms.kind == "hillside":
        env = rooms.envelope
        d["wilderness"] = dict(d["wilderness"])
        d["wilderness"]["dungeon"] = {
            "entrance": rooms.entrance.to_dict(), "rock_cover": env["rock_cover"],
            "floor_limit": env["floor_limit"], "rooms_requested": rooms.rooms_requested,
            "warnings": list(rooms.warnings)}
        d["safe_point"] = list(stages.apply_edits(world, [rooms]).spawn)
    return ZoneSpec.from_dict(d)


def rooms_stage(world, attachments, plan, eq_path=None, use_env: bool = True, spec=None):
    """The Build's TER and RoomContexts from the World and its Attachments: ``(spec, ter,
    recipe, rooms)``. RoomContexts are made as the build makes them for decor: none with
    Decor ``none`` or without the install. ``spec``: a saved spec to build instead of the
    plan's (S-69-Req-1)."""
    from generators.builder import ZoneBuilder, assign_texel_densities
    from generators.decor.stock import eq_path_from_env
    from generators.room_context import _Mesh, contexts, site_contexts

    spec = zone_spec(world, attachments, plan, spec)
    name = spec.name.lower()
    assign_texel_densities(spec)
    ter, _backend, _warnings = ZoneBuilder(spec)._build_geometry(name, 2)

    control = spec.decor or "none"
    sited = spec.wilderness is not None and (spec.sites or "none") != "none"
    has_rooms = bool(spec.rooms)
    eq = eq_path if eq_path is not None else (eq_path_from_env() if use_env else None)
    rooms, decor_seed = [], None
    if control != "none" and (has_rooms or sited) and eq is not None:
        decor_seed = spec.decor_seed if spec.decor_seed is not None else int(spec.seed or 0)
        if has_rooms:
            rooms += contexts(spec, _Mesh(ter))
        if sited:
            rooms += site_contexts(spec, ter, _site_placement(world, attachments))
    # The rooms seed the Attach stage used (task 7), as the build's recipe records it.
    rooms_seed = next((a.seed for a in attachments if a.kind in ("root", "hillside")
                       and getattr(a, "seed", None) is not None), spec.seed)
    recipe = {"name": spec.name, "zone_type": spec.zone_type, "seed": spec.seed,
              "rooms_seed": rooms_seed, "decor": control, "decor_seed": decor_seed}
    return spec, ter, recipe, rooms


def _site_placement(world, attachments):
    """The ground Attachment's SitePlacement, made again from the World and the earlier
    Attachments' edits; it must equal the file's."""
    for k, a in enumerate(attachments):
        if a.kind != "ground":
            continue
        ground = stages.apply_edits(world, attachments[:k])
        again = stages.attach_sites(ground, ground.socket(a.socket), a.seed, **a.controls)
        if _plain(again.sites.to_dict()) != _plain(a.sites):
            raise SystemExit("the ground Attachment's Sites don't rerun from the World file")
        return again.sites
    return None


def district_record(spec) -> List[dict]:
    """The build's sidecar ``decor.districts`` record of ``spec`` (``builder.decor_for``'s):
    each District's id, theme and layers, an intruder's race and the host rooms it spills
    into; empty for a one-District zone. For a staged rooms file, which has no sidecar."""
    from generators.builder import _decor_data, _spill_hosts, decor_layers_of, district_themes
    if not spec.districts:
        return []
    hosts, by_theme, out = _spill_hosts(spec), {}, []
    for did, theme in district_themes(spec):
        layers = by_theme.setdefault(theme, _decor_data(decor_layers_of(spec, theme))[0]).layers
        rec = {"id": did, "theme": theme, "layers": list(layers)}
        if did in hosts:
            rec.update(race=hosts[did][0], spill=hosts[did][1])
        out.append(rec)
    return out


def decor_stage(recipe, rooms, control: Optional[str] = None, decor_seed: Optional[int] = None,
                districts=None, importer=None, mesh=None, spec=None, ter=None,
                ter_bytes: Optional[bytes] = None):
    """Each room placed as the build places it (the bare cap included): ``[(ctx, Decorated,
    problems)]``. ``districts`` is the build's sidecar ``decor.districts`` record
    (district-looks Req 2): with it each room and corridor takes its own District's layers, as
    the build does; without it (a staged rooms file, an old build) the spec's record
    (:func:`district_record`), else every room takes the zone's.

    ``importer`` (the install's, ``builder._importer``) settles each room as the build does
    (``builder.settle_room``, step 49 task 2): each Prop's model imported, its origin where the
    model fills its footprint, and a wall Prop onto ``mesh`` (the TER's ``room_context._Mesh``;
    None leaves wall Props where placement put them). Without one (no install) the Props stay
    where placement put them, checked on their footprints.

    ``spec`` is the build's ``ZoneSpec`` (its ``<name>.spec.json``; S-57-Req-1): it gives the
    build's decor layers (``builder.decor_layers_of``, the request's included) and each room's
    own decor seed (``room_decor_seeds``, placed as ``BareCap.place`` places them; a
    ``decor_seed`` other than the build's clears them, as a rebuild does). With ``ter`` (the
    built TER, ``ter_bytes`` as written) and an importer, the build's cut check runs on the
    placed Props (``builder.drop_cutting_props``): a Prop that cuts floor off drops, recorded in
    its room's drops, as the build drops it."""
    from generators.decor.catalogue import load as load_catalogue
    from generators.builder import BareCap, DecorBuild, decor_layers_of, drop_cutting_props, settle_room
    from generators.decor.placement import check
    from generators.decor.room_view import district_rules, district_spill
    from generators.decor.rules import DEFAULT_CONTROL, layers_for, load_decor

    control = control or recipe.get("decor") or DEFAULT_CONTROL
    if control == "none":
        control = DEFAULT_CONTROL
    built_seed = recipe.get("decor_seed")
    seed = decor_seed if decor_seed is not None else built_seed
    if spec is not None:
        layers = decor_layers_of(spec)
        own = dict(spec.room_decor_seeds or {}) if seed == built_seed else {}
        if districts is None:
            districts = district_record(spec)
    else:
        # The build's decor layers (builder.decor_layers_of): its theme's and race's from the
        # theme map. A room's and a corridor's context carry the zone's theme and race (a Site's
        # carry its biome and inhabitant instead), so the first of them stands for the build.
        zone = next((c for c in rooms if c.source in ("room", "corridor")), None)
        layers = layers_for(zone.theme, zone.race) if zone is not None else ()
        own = {}
    rules, cat = load_decor(layers=layers), load_catalogue()
    rules_of = district_rules(rules, districts, lambda ls: load_decor(layers=ls))
    spill_of = district_spill(districts, lambda ls: load_decor(layers=ls))   # breached host rooms
    cap = BareCap(rooms, rules, control, rules_of)    # the build's own cap, not a copy of it
    out, imported, placed = [], {}, []
    for ctx in rooms:
        d = cap.place(ctx, rules_of(ctx), cat, control, seed,
                      own.get(ctx.id) if ctx.source == "room" else None, spill_of(ctx))
        if importer is None:
            out.append((ctx, d, check(ctx, d)))
        else:
            d, problems, files = settle_room(ctx, d, cat, importer, mesh, imported)
            placed.extend(zip(files, d.props))
            out.append((ctx, d, problems))
    if importer is not None and spec is not None and ter is not None and spec.rooms and placed:
        # The build's own cut check on the Props as placed: it drops from each room's
        # Decorated in place (``out`` holds the same ones).
        build = DecorBuild(control, seed)
        build.rooms, build.placed = out, placed
        drop_cutting_props(spec, ter, build, imported, ter_bytes)
    return control, seed, out


# ---------------------------------------------------------------------------
# The commands
# ---------------------------------------------------------------------------

def _edges(text: Optional[str]) -> Optional[Dict[str, str]]:
    if not text:
        return None
    out = {}
    for pair in text.split(","):
        side, sep, kind = pair.partition("=")
        if not sep:
            raise SystemExit(f"--edges {text!r}: expected N=zoneline,E=mountain,...")
        out[side.strip().upper()] = kind.strip()
    return out


def _zone_size(args):
    """The World's zone size: ``--zone-size`` as given (a side, or ``W,D``), else on a
    wilderness the extent its plan's ``--size`` draws on the seed, as ``plan_to_spec`` draws
    it (step 35 task 6; unset draws from stock's range). ``None`` elsewhere: the default."""
    if args.zone_size:
        parts = [float(v) for v in args.zone_size.split(",")]
        if len(parts) not in (1, 2):
            raise SystemExit(f"--zone-size {args.zone_size!r}: expected a side or W,D")
        return parts[0] if len(parts) == 1 else parts
    if args.zone_type == "wilderness":
        from generators.wilderness.matrix import draw_zone_extent
        return list(draw_zone_extent(args.size or "", args.seed))
    if args.zone_type == "outdoor_dungeon":
        # The default hill's (the World stage's request; a plan's default 5 rooms of a
        # human ask for no more), so the zone is the one such a plan builds on.
        from generators.wilderness.matrix import (DEFAULT_HOST_HILL, draw_outdoor_zone_extent,
                                                  host_zone_size)
        return list(draw_outdoor_zone_extent(args.size or "", host_zone_size(DEFAULT_HOST_HILL),
                                             args.seed))
    return None


def cmd_world(args) -> List[Path]:
    root = OutputRoot(Path(args.out))
    if args.spec:
        spec = read_spec(Path(args.spec))
        args.zone_type, args.seed = spec.zone_type, spec.seed
        world = world_mod.world_of(spec)
    elif args.zone_type is None or args.seed is None:
        raise SystemExit("world: give --zone-type and --seed, or --spec")
    else:
        world = world_stage(args.zone_type, args.seed, args.biome, _edges(args.edges), _zone_size(args))
    meshes = {"sockets": sockets_part(world), "points": points_part(world)}
    if world.terrain is not None:
        meshes = {"terrain": terrain_part(world), **meshes}
    kinds = ", ".join(f"{s.id} ({s.kind})" for s in world.sockets if s.kind != "site")
    points = sum(s.kind == "site" for s in world.sockets)
    kinds += f"; {points} point Sockets" if points else ""
    print(f"world {args.name}: {args.zone_type}, seed {args.seed}, Sockets {kinds}")
    return [root.write_text(f"{args.name}.world.json", world.to_json()),
            root.write_bytes(f"{args.name}.world.glb", glb_bytes(meshes))]


def cmd_attach(args) -> List[Path]:
    root = OutputRoot(Path(args.out))
    path = Path(args.world)
    world = _read(world_mod.load, path)
    name = args.name or _stem(path, ".world.json")
    spec = read_spec(Path(args.spec), name) if args.spec else None
    plan = None if spec is not None else make_plan(name, world.recipe["zone_type"], args.plan)
    attachments, specs = attach_stage(world, plan, args.rooms_seed, spec)
    text = stages.attachments_json(attachments)
    out = [root.write_text(f"{name}.attach.json", text)]
    from generators.geometry import build_mesh
    meshes = {}
    for k, spec in enumerate(specs):
        spec = copy.deepcopy(spec)
        ter = build_mesh(spec).to_ter(name=f"ter_{name}")
        meshes[f"rooms{k}"] = ter_part(ter, spec_colors(spec, ter))
    for a in attachments:
        if a.kind == "ground":
            meshes[f"sites_{a.socket}"] = sites_part(a.sites)
    for a in attachments:
        what = (f"{len(a.sites.sites)} Sites"
                + (f" on {', '.join(s.socket for s in a.sites.sites)}" if a.sites.sites else "")
                if a.kind == "ground" else
                f"{len(stages._layout_dict(a.layout)['rooms'])} rooms")
        print(f"attach {name}: {a.socket} ({a.kind}) seed {a.seed}: {what}"
              + (f"; warnings {', '.join(a.warnings)}" if a.warnings else ""))
    out.append(root.write_bytes(f"{name}.attach.glb", glb_bytes(meshes)))
    return out


def cmd_rooms(args) -> List[Path]:
    root = OutputRoot(Path(args.out))
    path = Path(args.attach)
    name = args.name or _stem(path, ".attach.json")
    wpath = Path(args.world) if args.world else path.with_name(f"{_stem(path, '.attach.json')}.world.json")
    world = _read(world_mod.load, wpath)
    attachments = _read(stages.load_attachments, path)
    spec = read_spec(Path(args.spec), name) if args.spec else None
    plan = None if spec is not None else make_plan(name, world.recipe["zone_type"], args.plan)
    for target in (spec if spec is not None else plan,):
        if args.decor:
            target.decor = args.decor
        if args.decor_seed is not None:
            target.decor_seed = args.decor_seed
    spec, ter, recipe, rooms = rooms_stage(world, attachments, plan, spec=spec)
    print(f"rooms {name}: TER {len(ter.vertices)} verts, {len(ter.polygons)} polys; "
          f"{len(rooms)} RoomContexts (Decor {recipe['decor']})")
    if not rooms and recipe["decor"] != "none":
        print("  note: no RoomContexts: no EverQuest install (EQ_PATH), as a build makes none")
    lower = spec.name.lower()
    return [root.write_bytes(f"ter_{lower}.ter", ter.to_bytes()),
            root.write_bytes(f"{lower}.rooms.glb", glb_bytes({"terrain": ter_part(ter, spec_colors(spec, ter))})),
            root.write_text(f"{lower}.rooms.json", stages.rooms_json(recipe, rooms)),
            # The spec the decor stage reads its layers, room seeds and cut check from.
            root.write_text(f"{lower}.spec.json", spec_json(spec))]


def spec_json(spec) -> str:
    """``<name>.spec.json`` as a build writes it (``pipeline._write_inputs``): ``ZoneSpec.to_dict``
    plus the request's ``decor_layers``."""
    doc = {**spec.to_dict(), "decor_layers": list(getattr(spec, "decor_layers", ()) or ())}
    return json.dumps(doc, indent=2)


def built_spec(rooms_path: Path):
    """The ``ZoneSpec`` beside a rooms file (``<name>.spec.json``, a build's or the rooms
    stage's), with its decor layers; None when there is none."""
    from generators.builder import with_decor_layers
    from generators.decor.room_view import _file
    from generators.zone_spec import ZoneSpec

    path = _file(rooms_path.parent, _stem(rooms_path, ".rooms.json"), ".spec.json")
    if not path.is_file():
        return None
    doc = json.loads(path.read_text(encoding="utf-8"))
    layers = doc.pop("decor_layers", None) or ()
    return with_decor_layers(ZoneSpec.from_dict(doc), layers)


def built_ter(rooms_path: Path):
    """The TER beside a rooms file and its bytes as written, or None (no TER there): the rooms
    stage's ``ter_<name>.ter``, else the ``ter_`` model in the build's ``<name>.eqg``."""
    from core.pfs import PfsArchive
    from core.ter import TerFile
    from generators.decor.room_view import _file

    stem = _stem(rooms_path, ".rooms.json")
    path = _file(rooms_path.parent, f"ter_{stem}", ".ter")
    if path.is_file():
        data, name = path.read_bytes(), stem.lower()
    else:
        eqg = _file(rooms_path.parent, stem, ".eqg")
        if not eqg.is_file():
            return None
        arc = PfsArchive.from_bytes(eqg.read_bytes())
        name = next((f for f in arc.list_files()
                     if f.lower().startswith("ter_") and f.lower().endswith(".ter")), None)
        if name is None:
            return None
        data = arc.get(name)
    return TerFile.from_bytes(data, name), data


def cmd_decor(args) -> List[Path]:
    import decor_room as dr
    from generators.builder import CUT_FLOOR
    from generators.decor.room_view import _file
    from generators.room_context import _Mesh, load

    root = OutputRoot(Path(args.out))
    path = Path(args.rooms)
    name = args.name or _stem(path, ".rooms.json")
    recipe, rooms = load(path)
    if not rooms:
        print(f"decor {name}: the rooms file holds no RoomContexts (Decor none, or no install "
              "when it was built)")
    # A build's rooms file has its sidecar beside it; its ``decor.districts`` record (a
    # districted build's) dresses each District with its own layers, as the build did.
    side = _file(path.parent, _stem(path, ".rooms.json"), ".zone.json")
    districts = ((json.loads(side.read_text(encoding="utf-8")).get("decor") or {}).get("districts")
                 if side.is_file() else None)
    eq = None if args.boxes else dr.eq_path_of(args.eq_path)
    meshes = dr.Meshes(eq)
    # The Props settle as the build's do (step 49 task 2), wall Props onto the TER beside the
    # rooms file: the rooms stage's ``ter_<name>.ter``, else a build's ``.eqg``. The spec beside
    # it gives the build's layers, room decor seeds and cut check (S-57-Req-1).
    spec = built_spec(path)
    built = built_ter(path) if meshes.importer is not None else None
    ter, ter_bytes = built if built is not None else (None, None)
    mesh = _Mesh(ter) if ter is not None else None
    control, seed, done = decor_stage(recipe, rooms, args.control, args.decor_seed, districts,
                                      meshes.importer, mesh, spec, ter, ter_bytes)
    room_parts, props, boxes = [], [], 0
    for ctx, d, _p in done:
        room_parts.append(dr.room_parts(ctx))
        part, n = dr.prop_parts(d.props, meshes)
        props.append(part)
        boxes += n
    doc = {"recipe": dict(recipe, decor=control, decor_seed=seed),
           "rooms": [{"id": ctx.id, "check": probs, **d.to_dict()} for ctx, d, probs in done]}
    n_props = sum(len(d.props) for _c, d, _p in done)
    problems = [f"{ctx.id}: {p}" for ctx, _d, probs in done for p in probs]
    cut = sum(x.reason.startswith(CUT_FLOOR) for _c, d, _p in done for x in d.drops)
    print(f"decor {name}: {len(done)} rooms, {n_props} Props (Decor {control}, seed {seed}); "
          f"room check: {'ok' if not problems else '; '.join(problems)}"
          + (f"; {cut} left out for cutting floor" if cut else ""))
    if meshes.importer is not None and mesh is None and n_props:
        print("  note: no TER beside the rooms file: wall Props stand where placement put them")
    if meshes.importer is not None and spec is None and n_props:
        print("  note: no spec beside the rooms file: no room decor seeds, no cut check")
    if eq is None and n_props:
        print("  note: Props drawn as boxes (no install, or --boxes)")
    elif boxes:
        print(f"  note: {boxes} Props drawn as boxes")
    return [root.write_bytes(f"{name}.decor.glb",
                             glb_bytes({"rooms": _merge(room_parts), "props": _merge(props)})),
            root.write_text(f"{name}.decor.json", json.dumps(doc, indent=1) + "\n")]


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="stage", required=True)

    w = sub.add_parser("world", help="zone type, World inputs and a seed -> <name>.world.json")
    w.add_argument("name")
    w.add_argument("--zone-type", help="required without --spec")
    w.add_argument("--seed", type=int, help="required without --spec")
    w.add_argument("--biome")
    w.add_argument("--edges", help="the Rim's declared sides, e.g. N=zoneline,E=zoneline")
    w.add_argument("--zone-size", help="the zone's side, or W,D (default: a wilderness's or "
                   "outdoor dungeon's extent drawn from --size on the seed, as the build draws it)")
    w.add_argument("--size", choices=["small", "medium", "large", "huge"],
                   help="a wilderness's or outdoor dungeon's Size (default unset: drawn from "
                        "stock's range)")
    w.add_argument("--spec", help="a saved spec: its World, instead of --zone-type and --seed "
                   "(S-69-Req-1)")
    w.set_defaults(run=cmd_world)

    def plan_args(p):
        p.add_argument("--name", help="the zone's name (default: the input file's)")
        p.add_argument("--plan", action="append", default=[], metavar="KEY=VALUE",
                       help="a ZonePlan field (repeatable)")
        p.add_argument("--spec", help="a saved spec to stage instead of the plan (S-69-Req-1)")

    a = sub.add_parser("attach", help="a World file -> <name>.attach.json")
    a.add_argument("world")
    plan_args(a)
    a.add_argument("--rooms-seed", type=int, help="lays out the rooms and places the Sites "
                   "(default: the World's seed)")
    a.set_defaults(run=cmd_attach)

    r = sub.add_parser("rooms", help="Attachments (and their World) -> the TER and <name>.rooms.json")
    r.add_argument("attach")
    r.add_argument("--world", help="the World file (default: <name>.world.json beside it)")
    plan_args(r)
    r.add_argument("--decor", help="the Decor control (default: the plan's, else normal)")
    r.add_argument("--decor-seed", type=int)
    r.set_defaults(run=cmd_rooms)

    d = sub.add_parser("decor", help="a rooms file -> the decorated rooms")
    d.add_argument("rooms")
    d.add_argument("--name")
    d.add_argument("--control", help="the Decor control (default: the file's)")
    d.add_argument("--decor-seed", type=int, help="default: the file's")
    d.add_argument("--boxes", action="store_true", help="draw every Prop as a box")
    d.add_argument("--eq-path", help="the EverQuest install (default EQ_PATH, else F:\\everquest_rof2)")
    d.set_defaults(run=cmd_decor)

    for p in (w, a, r, d):
        p.add_argument("--out", default="output/stage", help="folder for the files (default output/stage)")
    return ap


#: What each stage imports, loaded before its clock starts.
IMPORTS = {
    "world": ("trimesh", "generators.wilderness.build", "generators.outdoor_dungeon"),
    "attach": ("trimesh", "ai.expand", "generators.wilderness.build", "generators.outdoor_dungeon",
               "generators.geometry", "generators.sites.placement", "generators.room_layouts",
               "generators.room_scales", "generators.wall_styles"),
    "rooms": ("trimesh", "ai.expand", "generators.builder", "generators.room_context",
              "generators.decor.stock"),
    "decor": ("trimesh", "decor_room", "generators.decor.placement", "generators.decor.stock"),
}


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    # Load the stage's modules first, so its time is the stage's own work.
    import importlib
    for mod in IMPORTS[args.stage]:
        importlib.import_module(mod)
    t0 = time.perf_counter()
    written = args.run(args)
    took = time.perf_counter() - t0
    for p in written:
        print(f"  wrote {p}")
    print(f"  {args.stage} took {took:.2f} s ({time.perf_counter() - _LAUNCH:.1f} s since launch, "
          "imports included)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
