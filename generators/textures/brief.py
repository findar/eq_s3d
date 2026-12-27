"""An artist's brief for a zone's textures (the user, Dec 19, 2026: to commission art that
fits the generator): every material a rule set and theme can draw, by its texture-sheet slot
(``sheet.py``), with the numbers the build uses and a template picture per material showing
where its parts go. ``scripts/texture_brief.py`` is its command.

The brief is written from the sheet and the recipes, the numbers the generator itself reads,
so it can't drift from the build."""
from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

import numpy as np

from .sheet import frame_rules, load_sheet, matched_rules, slot_of

TEMPLATE_SCALE = 2          # template pictures at twice the tile's pixels
GUIDE = (255, 64, 160)      # guide lines and labels
FAINT = 0.75                # how strongly the current picture shows under the guides


@dataclass
class Entry:
    """One material in the brief."""
    name: str
    slot: Dict[str, Any]
    family: Optional[str]
    params: Dict[str, Any]
    color: Tuple[int, int, int]
    density: Optional[float]                 # world units per repeat
    wall: Optional[str] = None               # the wall it must match, for a matched slot
    words: str = ""                          # what the texture shows, as the build describes it
    notes: List[str] = field(default_factory=list)
    drawn: bool = True                       # a sampled plan drew it (``widen`` names the rest)


NOT_DRAWN = "not drawn in these plans"


def widen(specs: Iterable[Any]) -> Tuple[str, ...]:
    """Name in each of *specs* what its plan could have drawn and did not (S-486): every other
    look each role a room asks for could pick there (``materials.choices_for``, registered as
    a build that picked it does, ``materials.register_look``), and the theme's doorway frame
    (``transitions.doorway_material``, with the walls the spec's rooms and corridors take)
    where a room of the spec keeps a door (``TransitionRules.wants_door``, on the room's type
    and its laid-out kind, as a build tests it). A spec with no such room gets no frame.

    The look a room did pick (``materials.looks_for``) is left alone: the build holds it in
    the form it draws. A mine's flooded room picks wet stone and its hewn wall style moves
    that wall onto ``water_rock_wall``; registering the look again would name ``water_wall``,
    which no mine draws. A look not picked is named as its rules name it, before any wall
    style: if a hewn room could pick one of several walls, the others would lack their hewn
    form (no shipped role is so today).

    Returns the names no spec held before it ran, in the order they went in: ``collect``'s
    ``undrawn``. It writes into the specs' materials and touches no room or corridor; run it
    before the tile sizes are set (``builder.assign_texel_densities``), so a named material
    gets its size as a drawn one does."""
    from .. import materials, transitions
    from ..semantics import room_race
    from .factory import CUT_BLOCKS, cut_frame_wall
    from .recipes import plain_rock
    specs = list(specs)
    held = {name for spec in specs for name in spec.materials}
    if any(cut_frame_wall(name) is not None for name in held):
        held.add(CUT_BLOCKS)                  # a cut frame drawn is its blocks asked for
    doors = transitions.load_transitions()
    for spec in specs:
        for room in spec.rooms:
            race = room_race(spec, room) or ""
            picked = materials.looks_for(spec, room)
            for surface, looks in materials.choices_for(spec, room).items():
                for look in looks:
                    if look is not picked.get(surface):
                        materials.register_look(spec, look, surface, race)
        records = (getattr(spec, "layout", None) or {}).get("rooms", {})
        if any(doors.wants_door([(r.semantic_type, records.get(r.id, {}).get("kind", r.kind))])
               for r in spec.rooms):
            transitions.doorway_material(spec, [r.wall_material for r in spec.rooms]
                                         + [plain_rock(c.wall_material) for c in spec.corridors])
    return tuple(dict.fromkeys(name for spec in specs for name in spec.materials if name not in held))


# The themed liquids whose words and base colour stay the plain material's: dark water, green
# slime and lava. Their packs were accepted with those words and that colour (packs/painted_all's
# ledger fingerprints hold them), so changing them would make every accepted picture stale.
KEPT_LIQUIDS = frozenset({"dark_water", "slime", "lava"})


def liquid_words(name: str, mat: Any) -> None:
    """Give *mat*, a copy of a painted liquid's material drawn as *name* (``liquid_<key>`` or
    its ``_fall``), its painter's words and base colour. A pool's words are ``<name>: <surface>;
    <thickness>; <light>; <special>``, a falling one's ``<name> falling: <fall>; <thickness>;
    <light>``, and its colour the middle of its ramp. Dark water, slime and lava (``KEPT_LIQUIDS``)
    and any name no painter draws keep what *mat* has."""
    from ..textures.painters.liquids import COLOURWAYS, LIQUIDS, spec
    key = name[len("liquid_"):]
    falling = key.endswith("_fall")
    if falling:
        key = key[: -len("_fall")]
    if key in KEPT_LIQUIDS or (key not in LIQUIDS and key not in COLOURWAYS):
        return
    liquid = spec(key)
    if falling:
        head, fields = f"{liquid.name} falling", ("fall", "thickness", "light")
    else:
        head, fields = liquid.name, ("surface", "thickness", "light", "special")
    words = "; ".join(part for part in (liquid.props.get(field, "") for field in fields) if part)
    mat.description = f"{head}: {words}"
    mat.color = tuple(liquid.ramp[len(liquid.ramp) // 2])


def _as_a_build_draws(spec: Any) -> Dict[str, Any]:
    """*spec*'s materials by the name the brief asks for: each under its own, but a liquid
    under the liquid it is drawn as (step 503: a tomb's water is ``liquid_ectoplasm``), and
    with its falling water where a corridor is a water column. A liquid gets no tile size:
    the pack that paints it says one, and its words and colour are its painter's
    (``liquid_words``). A copy is worked on, so *spec* is not touched."""
    from ..liquid_looks import apply_liquid_looks, fall_material, paint_name
    drawn = copy.copy(spec)
    drawn.materials = {name: copy.copy(mat) for name, mat in spec.materials.items()}
    apply_liquid_looks(drawn)
    if any(corridor.shaft for corridor in drawn.corridors):
        fall_material(drawn)
    asked: Dict[str, Any] = {}
    for name, mat in drawn.materials.items():
        if name.startswith("liquid_"):
            mat.texel_density = None
            name = paint_name(name, mat.texture)
            liquid_words(name, mat)
        asked[name] = mat
    return asked


def collect(specs: Iterable[Any], undrawn: Iterable[str] = ()) -> List[Entry]:
    """Every material the zone specs *specs* name, once, by slot then name; a liquid by what
    it is drawn as (``_as_a_build_draws``). One named in
    *undrawn* (``widen``'s answer) is marked as not drawn (``Entry.drawn``). A rock's dark copy
    (S-502) is left out: the build makes it from the rock's picture, so there is nothing to
    paint."""
    from .. import transitions
    from .factory import cut_frame_wall
    from .recipes import plain_rock, resolve
    undrawn = frozenset(undrawn)
    seen: Dict[str, Entry] = {}
    for spec in specs:
        for name, mat in _as_a_build_draws(spec).items():
            if cut_frame_wall(name) is not None:
                # Nobody paints a cut frame: the brief asks for the blocks it is coloured from.
                asked = copy.copy(spec)
                asked.materials = {}
                density = mat.texel_density
                name = transitions.doorway_material(asked, [])
                mat = asked.materials[name]
                mat.texel_density = density
            if name in seen or plain_rock(name) != name:
                continue
            slot = slot_of(name)
            if slot is None:
                raise ValueError(f"{name}: no texture-sheet slot matches it "
                                 f"(add one to styles/texture_sheet.json)")
            rec = resolve(name)
            wall = None
            if slot.get("matches") == "wall":
                tex_set = name.rpartition("_")[0]
                for suffix in ("_doorframe", "_frieze", "_panel"):
                    if tex_set.endswith(suffix):
                        wall = tex_set[: -len(suffix)] + "_wall"
            if rec is not None and rec.source == "fallback":
                rec = None                     # no recipe of its own: a stand-in, not its look
            seen[name] = Entry(name, slot, rec.family if rec else None,
                               dict(rec.params) if rec else {},
                               tuple(int(c) for c in (mat.color or (128, 128, 128))),
                               getattr(mat, "texel_density", None), wall,
                               getattr(mat, "description", "") or "",
                               drawn=name not in undrawn)
    order = {s["kind"]: i for i, s in enumerate(load_sheet()["slots"])}
    return sorted(seen.values(), key=lambda e: (order[e.slot["kind"]], e.name))


def picture(e: Entry) -> Optional[np.ndarray]:
    """The material's current procedural picture (the recipe painted), carved where it is a
    matched tile, or ``None`` where it has no recipe."""
    from .procedural import recipe_rgb
    if e.slot["layout"] in ("frieze", "panel") and e.wall:
        from .matched import carve, layout_of
        from .recipes import resolve
        wall = recipe_rgb(e.wall, e.color)
        rec = resolve(e.wall)
        kind = e.slot["layout"]
        lay = layout_of(wall) if wall is not None else None
        if wall is None or rec is None or lay is None or not rec.params.get(kind):
            return wall
        return carve(wall, kind, rec.params[kind], lay)
    if e.slot["layout"] == "none":
        return None
    return recipe_rgb(e.name, e.color)


def _wall_picture(e: Entry):
    from .procedural import recipe_rgb
    return recipe_rgb(e.wall or e.name, e.color)


def carving(e: Entry) -> Optional[Tuple[float, float, float, float]]:
    """A matched tile's carved area (x0, y0, x1, y1) in tile pixels, or ``None``."""
    if e.slot["layout"] not in ("frieze", "panel") or not e.wall:
        return None
    from .factory import brief_carving
    return brief_carving(e.name, e.color)


def bed_joints(e: Entry) -> Optional[Tuple[float, float]]:
    """``(pitch, first)``: where a laid wall's bed joints fall on its tile (``matched.courses``)."""
    if e.slot["layout"] not in ("tile", "frieze", "panel") or e.family not in ("dressed_stone", "brick"):
        return None
    from .matched import courses
    rgb = _wall_picture(e)
    found = courses(rgb) if rgb is not None else None
    if not found:
        return None
    pitch, off = found
    return float(pitch), float(off % pitch)


def stones(e: Entry) -> str:
    """The stone or slab size and pattern, as the tile lays them."""
    p = e.params
    if e.slot["layout"] == "frame_strips":
        fr = p.get("frame") or {}
        rows = ", ".join(f"{k} {b - a} px" for k, (a, b) in sorted(fr.get("strips", {}).items(),
                                                                  key=lambda kv: kv[1][0])
                         if not (k == "jamb2" and fr["strips"].get("jamb2") == fr["strips"].get("jamb")))
        return (f"frame stones {fr.get('along', 0):.0f} px along the strip; strip heights: {rows}")
    bits = []
    for k in ("layout", "bond", "look", "profile", "motif"):
        if p.get(k):
            bits.append(str(p[k]))
    joints = bed_joints(e)
    if joints:
        bits.append(f"courses {joints[0]:g} px")
    elif p.get("layout") or p.get("bond"):
        # Slabs laid in a known bond: their size as the tile lays them (whole repeats fit).
        from .painters import BONDS, bond_layout
        name = p.get("layout") or p.get("bond")
        size_ = p.get("block") or p.get("slab")
        if name in BONDS and isinstance(size_, list) and len(size_) == 2 and e.family != "vault":
            _ids, _dx, _dy, _edge, w, h = bond_layout(name, *size_)
            bits.append(f"slabs {float(np.median(w)):.0f} x {float(np.median(h)):.0f} px")
    if not bits and e.family:
        bits.append(e.family)
    # Floors and ceilings: the pattern's name only; the painter fits whole slabs to the tile,
    # so the recipe's slab size isn't what the picture shows (its template is the measure).
    return ", ".join(bits)


def motif(e: Entry) -> str:
    """A matched tile's motif, as its wall's recipe names it."""
    if e.slot["layout"] not in ("frieze", "panel") or not e.wall:
        return ""
    from .recipes import resolve
    rec = resolve(e.wall)
    return str((rec.params if rec else {}).get(e.slot["layout"]) or "")


def guides(e: Entry, size: int) -> List[Tuple[str, Any]]:
    """What the template draws over the picture, in tile pixels: ``("hline", y)``,
    ``("vline", x)``, ``("box", (x0, y0, x1, y1, label))``, ``("note", text)``."""
    out: List[Tuple[str, Any]] = []
    lay_kind = e.slot["layout"]
    if lay_kind == "frame_strips":
        fr = e.params.get("frame") or {}
        strips = fr.get("strips", {})
        same = strips.get("jamb2") == strips.get("jamb")
        labels = {"jamb": "jamb strip (both jambs)" if same else "left jamb strip",
                  "jamb2": "right jamb strip", "head": "head strip",
                  "quoin": "quoin strip (short stones, shallower across the jamb)"}
        used = 0.0
        for label, (y0, y1) in sorted(strips.items(), key=lambda kv: kv[1][0]):
            if label == "jamb2" and same:
                continue
            out.append(("box", (0, y0, size, y1, labels.get(label, label))))
            used = max(used, y1)
        if used < size:
            out.append(("box", (0, used, size, size, "unused rows: never shown")))
        along = fr.get("along")
        if along:
            x = along
            while x < size - 0.5:
                out.append(("vline", x))
                x += along
        out.append(("note", f"each strip: stones {along or 0:.0f} px along, its own height across "
                            f"(whole stones fit the tile, so the {frame_rules()['scale']:g} x rule rounds)"))
        out.append(("note", "head laid as painted; jambs flipped across the diagonal "
                            "(strip's left end at the head)"))
    elif lay_kind in ("frieze", "panel"):
        box = carving(e)
        if box:
            x0, y0, x1, y1 = box
            out.append(("box", (x0, y0, x1, y1, f"carved {('band' if lay_kind == 'frieze' else 'panel')}: "
                                                f"{motif(e)}, {x1 - x0:.0f} x {y1 - y0:.0f} px")))
            out.append(("note", "only the boxed area is drawn in game; the rest is "
                                f"{e.wall} as a guide"))
    elif lay_kind == "trim_band":
        out.append(("note", "the band fills the tile's height; top edge toward the ceiling "
                            "(a surround: the frame's outer edge)"))
    joints = bed_joints(e)
    if joints:
        pitch, first = joints
        box = carving(e)
        y = first
        while y < size - 0.5:
            if not (box and box[1] + 1 < y < box[3] - 1):
                out.append(("hline", y))
            y += pitch
        out.append(("note", f"bed joints every {pitch:g} px, the first {first:g} px down "
                            f"(whole courses fit the tile; a joint may fall between pixels)"))
    return out


def template(e: Entry, size: int) -> Optional["Image.Image"]:
    """The template picture for *e*: its current picture, softened, at ``TEMPLATE_SCALE``,
    with its guides and pixel ticks, and beside it the tile repeated the way the mesh repeats it."""
    from PIL import Image, ImageDraw
    rgb = picture(e)
    if rgb is None:
        return None
    k = TEMPLATE_SCALE
    base = Image.fromarray(np.asarray(rgb, dtype=np.uint8)).convert("RGB").resize((size * k, size * k))
    white = Image.new("RGB", base.size, (255, 255, 255))
    soft = Image.blend(white, base, FAINT)
    d = ImageDraw.Draw(soft)
    notes = []
    gs = guides(e, size)
    for kind, g in gs:
        if kind == "hline":
            for x in range(0, size * k, 12):             # dashed, so the joint shows between
                d.line([(x, g * k), (x + 6, g * k)], fill=GUIDE, width=1)
        elif kind == "vline":
            for y in range(0, size * k, 12):
                d.line([(g * k, y), (g * k, y + 6)], fill=GUIDE, width=1)
        elif kind == "box":
            x0, y0, x1, y1, label = g
            d.rectangle([x0 * k, y0 * k, x1 * k - 1, y1 * k - 1], outline=GUIDE, width=3)
            tw = 7 * len(label)
            d.rectangle([x0 * k + 4, y0 * k + 4, x0 * k + 10 + tw, y0 * k + 18], fill=(255, 255, 255))
            d.text((x0 * k + 6, y0 * k + 5), label, fill=GUIDE)
        elif kind == "note":
            notes.append(g)
    if not any(kind != "note" for kind, _g in gs):
        notes.append("no layout guides: a plain tile")
    rep = e.slot.get("repeats", "both")
    nx, ny = {"both": (2, 2), "across": (3, 1)}.get(rep, (1, 1))
    tile = Image.fromarray(np.asarray(rgb, dtype=np.uint8)).convert("RGB")
    rep_img = Image.new("RGB", (size * nx, size * ny))
    for i in range(nx):
        for j in range(ny):
            rep_img.paste(tile, (i * size, j * size))
    scale = min(1.0, (size * k) / max(rep_img.size))
    rep_img = rep_img.resize((int(rep_img.size[0] * scale), int(rep_img.size[1] * scale)))
    ruler = 16
    head = 22 + 14 * (2 + len(notes))
    W = ruler + size * k + 16 + rep_img.size[0]
    H = max(size * k, rep_img.size[1]) + head + ruler
    out = Image.new("RGB", (W, H), (250, 250, 250))
    top = head + ruler
    out.paste(soft, (ruler, top))
    out.paste(rep_img, (ruler + size * k + 16, top))
    dd = ImageDraw.Draw(out)
    for px in range(0, size + 1, 32):                     # tile pixel ticks along the top and left
        dd.line([(ruler + px * k, top - 6), (ruler + px * k, top - 1)], fill=(0, 0, 0))
        dd.line([(ruler - 6, top + px * k), (ruler - 1, top + px * k)], fill=(0, 0, 0))
        if px % 64 == 0:
            dd.text((ruler + px * k + 2, top - 15), str(px), fill=(0, 0, 0))
    dd.text((4, 4), f"{e.name}.png  ({e.slot['name']}, {size} x {size} px)", fill=(0, 0, 0))
    dd.text((4, 18), f"left: today's picture at {k}x, faded toward white so the pink guides show "
                     f"(take colours from the right); ticks every 32 px; right: true colours, repeated "
                     f"as the game repeats it ({rep}), at {scale:.2g}x", fill=(60, 60, 60))
    for i, n in enumerate(notes):
        dd.text((4, 32 + 14 * i), n, fill=GUIDE)
    return out


def mean_colour(e: Entry) -> Optional[Tuple[int, int, int]]:
    rgb = picture(e)
    if rgb is None:
        return None
    box = carving(e)
    return tuple(int(round(c)) for c in np.asarray(rgb, dtype=np.float64).reshape(-1, 3).mean(axis=0))


_LUMA = np.array([0.2126, 0.7152, 0.0722])


def finish(e: Entry) -> Optional[Dict[str, Any]]:
    """A laid wall's finish, measured on today's picture where the painter laid each stone
    (its own layout, replayed from the same seed): joint width and colour, bevel width, face
    colour, how much tone changes from stone to stone and the grain inside a stone (both as
    standard deviations of brightness, in percent). ``None`` for any other material."""
    if e.slot["layout"] != "tile" or e.family not in ("dressed_stone", "brick"):
        return None
    p = e.params
    if not isinstance(p.get("block"), list) or p.get("frame"):
        return None
    from .painters import ashlar, seed_for
    rgb = picture(e)
    if rgb is None:
        return None
    rng = np.random.default_rng(seed_for(e.name))
    ids, _dx, _dy, edge, _w, _h = ashlar(p["block"][0], p["block"][1], p["jitter"], rng,
                                        bond=p.get("bond") or True)
    joint, bevel = float(p.get("joint", 0)), float(p.get("bevel", 0))
    f = np.asarray(rgb, dtype=np.float64)
    lum = (f / 255.0) @ _LUMA
    jm = edge < joint / 2 + 0.5
    fm = edge >= joint / 2 + bevel + 1
    if not jm.any() or not fm.any():
        return None
    blocks = np.unique(ids[fm])
    means = np.array([lum[fm & (ids == b)].mean() for b in blocks])
    within = np.concatenate([lum[fm & (ids == b)] - m for b, m in zip(blocks, means)])
    return {"joint_px": joint + 1, "bevel_px": bevel,
            "joint_rgb": tuple(int(round(c)) for c in f[jm].mean(axis=0)),
            "face_rgb": tuple(int(round(c)) for c in f[fm].mean(axis=0)),
            "stone_tone_pct": round(float(means.std()) * 100, 1),
            "grain_pct": round(float(within.std()) * 100, 1)}


def profile_of(e: Entry) -> Optional[str]:
    """The measured look profile (``styles/<profile>.json``) a material is judged by, or
    ``None`` where none applies (a hidden face, a pack-only picture)."""
    if e.slot["layout"] == "none":
        return None
    if e.slot["kind"] == "ground":
        return "outdoor"
    from .conformance import theme_for
    return theme_for(e.name)


def look_own(e: Entry) -> Dict[str, float]:
    """The measures a material keeps of its own (``conformance.EXEMPT``), each at today's
    picture's value: its target."""
    from .conformance import EXEMPT, look_stats
    free = EXEMPT.get(e.family or "", ())
    if not free or profile_of(e) is None:
        return {}
    rgb = picture(e)
    if rgb is None:
        return {}
    got = look_stats(np.asarray(rgb, dtype=np.uint8))
    return {k: round(got[k], 4) for k in free}


def look_note(e: Entry) -> str:
    """Which look band a material keeps to, and what it may leave."""
    prof = profile_of(e)
    if prof is None:
        return ""
    from .conformance import EXEMPT
    free = EXEMPT.get(e.family or "", ())
    if not free:
        return prof
    names = load_sheet().get("style", {}).get("measures", {})
    return f"{prof}, own " + " and ".join(names.get(k, {}).get("name", k).lower() for k in free)


def style_lines(entries: List[Entry], title: str = "") -> List[str]:
    """The brief's style guide: the sheet's ``style`` and each profile's measured look band."""
    st = load_sheet().get("style")
    if not st:
        return ["## Style guide", "", "Not written yet.", ""]
    import json as _json
    from .conformance import EXEMPT, STYLES
    out = [f"## Style guide{': ' + title if title else ''}", "",
           "Everything here holds for every material in this brief. Measured parts come from stock "
           "EverQuest textures or today's pictures; parts marked *draft* are proposals still to be "
           "confirmed.", "",
           f"- **Reference:** {st['reference']}",
           f"- **Light:** {st['light']}",
           f"- **Finish** (*draft*): {st['finish']}", ""]
    profs = sorted({p for p in (profile_of(e) for e in entries) if p})
    measures = st["measures"]
    for prof in profs:
        doc = _json.loads((STYLES / f"{prof}.json").read_text(encoding="utf-8"))
        tex = doc["textures"]
        look = tex["look"]
        zones = ", ".join(doc.get("zones", tex.get("zones", []))[:10])
        out += [f"### Look band: {prof} (measured from {tex.get('textures_measured', '?')} stock "
                f"textures{': ' + zones if zones else ''})", "",
                "Each tile's measures must sit inside the band.", "",
                "| Measure | What it is | Band (10th to 90th percentile) | Middle |", "|---|---|---|---|"]
        for key, m in measures.items():
            b = look.get(key)
            if not b:
                continue
            k = m["scale"]
            out.append(f"| {m['name']} | {m['what']} | {b['p10'] * k:.1f} to {b['p90'] * k:.1f}{m['unit']} | "
                       f"{b['p50'] * k:.1f}{m['unit']} |")
        out.append("")
    fams = sorted({e.family for e in entries if e.family in EXEMPT})
    if fams:
        out += ["Some materials keep a measure of their own by nature: " + "; ".join(
            f"{f} keeps its own " + " and ".join(measures.get(k, {}).get("name", k).lower()
                                                   for k in EXEMPT[f]) for f in fams) + ".", ""]
    out += ["### Wear (*draft*)", "", st.get("wear_about", ""), ""]
    out += [f"- **{w['tier']}:** {w['what']}" for w in st.get("wear", [])]
    out += ["", "### How the measures are taken", "",
            "On the PNG's stored 8-bit sRGB values as they are (no linearising), at 256 x 256, with "
            "R, G, B in 0 to 1:", "",
            "- Brightness: the mean of L = 0.2126 R + 0.7152 G + 0.0722 B.",
            "- Contrast: the standard deviation of L.",
            "- Colour strength: the mean HSV saturation, (max - min) / max per pixel. It reads high on "
            "dark, muddy colours: rgb(40, 30, 20) scores 50%.",
            "- Fine detail: the mean change in L from each pixel to its right-hand and lower "
            "neighbour, averaged.", "",
            "`check_textures.py`, beside this brief, checks a folder of PNGs against this brief's "
            "`slots.json` with only Python, NumPy and Pillow: `python check_textures.py <folder>`. A "
            "picture fails on its size, any transparency, a measure outside its band (or its own "
            "target), or an edge that doesn't meet itself where the tile repeats. An average colour "
            "more than 24 levels off the brief's on any channel is a note, not a failure, since the "
            "band wins.", ""]
    own = [(e, look_own(e)) for e in entries]
    own = [(e, o) for e, o in own if o]
    if own:
        out += ["### Materials with their own targets", "",
                "These keep a measure of their own instead of the band, each within a few points "
                "(brightness and colour strength 5, contrast 2, fine detail 0.8); the measures they "
                "don't keep stay in the band.", "", "| File | Targets |", "|---|---|"]
        for e, o in own:
            out.append(f"| `{e.name}.png` | " + ", ".join(
                f"{measures[k]['name'].lower()} {v * 100:.1f}%" for k, v in o.items()) + " |")
        out.append("")
    fin = [(e, finish(e)) for e in entries]
    fin = [(e, f) for e, f in fin if f]
    if fin:
        out += ["### Finish of laid walls (measured on today's pictures)", "",
                "Joint and bevel widths are the painter's; colours and tone changes are measured "
                "where it laid each stone. Stone-to-stone tone is the spread of the stones' own "
                "brightness, and grain the spread inside a stone, both in points of brightness "
                "(0 to 100). Today's walls sit near the bottom of the contrast and fine detail "
                "bands, so match these and stay inside the band.", "",
                "| File | Joint | Joint colour | Bevel | Face colour | Stone to stone | Grain |",
                "|---|---|---|---|---|---|---|"]
        for e, f in fin:
            out.append(f"| `{e.name}.png` | {f['joint_px']:g} px | rgb{f['joint_rgb']} | {f['bevel_px']:g} px | "
                       f"rgb{f['face_rgb']} | {f['stone_tone_pct']:g}% | {f['grain_pct']:g}% |")
        out.append("")
    open_ = st.get("open") or []
    if open_:
        out += ["### Still open", ""] + [f"- {x}" for x in open_] + [""]
    return out


def pack_manifest(entries: List[Entry], title: str) -> str:
    """A ``pack.toml`` for the brief's pictures (``packs/``): ``[pack]`` for the owner to fill,
    and a ``[textures]`` line per file with its slot. A slot that draws no picture has none."""
    import re
    lines = [f"# The {title} brief's pictures as an asset pack. Fill in [pack], put each PNG beside",
             "# this file, and check the folder: python scripts/check_pack.py <this folder>",
             "", "[pack]",
             'name = ""        # lower-case letters, digits and _, from a letter',
             'source = ""      # where the pictures came from',
             'author = ""      # who painted them',
             'licence = ""     # what lets you use them, as in "CC0-1.0"',
             "may_commit = false   # true when the licence lets them be in a public repository",
             "", "[textures]"]
    for e in entries:
        if e.slot["layout"] == "none":
            continue
        key = e.name if re.fullmatch(r"[A-Za-z0-9_-]+", e.name) else json.dumps(e.name)
        lines.append(f'{key} = {{ slot = "{e.slot["kind"]}" }}')
    return "\n".join(lines) + "\n"


def write_brief(entries: List[Entry], out_dir: Path, title: str) -> Path:
    """Write ``brief.md``, ``slots.json``, ``pack.toml``, ``templates/<material>.png`` (the
    picture with its guides, for a person) and ``layouts/<material>.png`` (the picture alone, at
    tile size, for a tool to repaint) to *out_dir*."""
    sheet = load_sheet()
    size = sheet["tile_px"]
    out_dir = Path(out_dir)
    (out_dir / "templates").mkdir(parents=True, exist_ok=True)
    (out_dir / "layouts").mkdir(parents=True, exist_ok=True)
    (out_dir / "structure").mkdir(parents=True, exist_ok=True)
    from . import structure as structure_
    from PIL import Image
    fr, mt = frame_rules(), matched_rules()
    lines = [f"# Texture brief: {title}", "",
             "Generated by `scripts/texture_brief.py` from `styles/texture_sheet.json` and "
             "`styles/texture_recipes.json`, the numbers the generator builds with. Regenerate it "
             "rather than editing it.", "",
             "## Every texture", "",
             f"- One PNG per material, {size} x {size} px, 24-bit colour with no alpha, named exactly "
             "as the table's File (the game's material name, suffix and all).",
             "- Colour only: light and shade are painted into the picture; the game adds no normal "
             "or height maps for these.",
             "- Light falls from the top left of the tile; raised work is lit on its top and left edges.",
             "- A tile that repeats both ways must meet itself at every edge with no seam; one that "
             "repeats across must meet itself left to right.",
             "- Sizes: each template's numbers are the real ones. The generator aims a doorway "
             f"frame's stones at {fr['scale']:g} times its wall's, a carved band at {mt['frieze_px']:g} px "
             f"and a carved panel at {mt['panel_px']:g} px, then rounds each to whole stones or "
             "courses of the tile, so a theme's real sizes differ from these aims.",
             "- Size on mesh: the world units one tile covers on its surface, both ways (along the "
             "strip, for a frame). A player is about 6 units tall, so one course of a laid wall is "
             "its pitch in px times that size over 256.",
             "- Average colour: today's picture's mean. Keep within 24 levels of it on each channel, "
             "so a set matches its wall; the style guide's look band is the limit no tile goes past, "
             "and where the two disagree the band wins.",
             "- `pack.toml`, beside this brief, makes the finished pictures an asset pack: fill in its "
             "`[pack]`, put each PNG beside it and check the folder with "
             "`python scripts/check_pack.py <folder>`.",
             "- A file listed in more than one theme's brief (a liquid, a corridor doorway sheet) is "
             "one file those themes share.",
             "- The templates' pictures are today's procedural placeholders: they show the intended "
             "stone, pattern and scale, not the finish, and their faults (doubled stone outlines, "
             "veins running across slab joints) are not to be copied.",
             "- `layouts/` holds each of those pictures alone, at the tile's size with no guides: "
             "the layout a tool repaints. `slots.json` names it in `layout_file`, and gives the "
             "build's own words for the texture in `words`.",
             "- `structure/` holds, for a texture laid in pieces, which stone, brick, slab or board "
             "each pixel belongs to and how far it is from the piece's edge (`structure_file`): the "
             "numbers to draw its joints from, exactly.",
             f"- A file marked \"{NOT_DRAWN}\" is one none of the sampled plans drew, named "
             "because a build of this theme can draw it: another look a room's role can pick, or "
             "the theme's doorway frame. It is asked for like the rest; `slots.json` marks it "
             "`\"drawn\": false`.",
             ""] + style_lines(entries, title) + ["## Slots", ""]
    manifest = []
    kinds: Dict[str, List[Entry]] = {}
    for e in entries:
        kinds.setdefault(e.slot["kind"], []).append(e)
    for slot in sheet["slots"]:
        group = kinds.get(slot["kind"])
        if not group:
            continue
        lines += [f"### {slot['name']} ({len(group)})", "", slot["what"], "",
                  "| File | Repeats | Size on mesh | Average colour | Look band | Stones and pattern | Must match | Template |",
                  "|---|---|---|---|---|---|---|---|"]
        for e in group:
            dens = f"{e.density:g} u" if e.density else ""
            img = template(e, size)
            tpl = "none (no painted recipe)"
            if img is not None:
                img.save(out_dir / "templates" / f"{e.name}.png")
                tpl = f"[template](templates/{e.name}.png)"
            plain = picture(e)
            layout_file = None
            if plain is not None:
                layout_file = f"layouts/{e.name}.png"
                Image.fromarray(np.asarray(plain, dtype=np.uint8)).convert("RGB").save(out_dir / layout_file)
            pieces = structure_.structure(e)
            structure_file = None
            if pieces is not None:
                structure_file = f"structure/{e.name}.npz"
                structure_.save(out_dir / structure_file, pieces)
            mc = mean_colour(e)
            col = f"rgb{mc}" if mc else f"rgb{tuple(e.color)} (base)"
            pattern = stones(e)
            if e.slot["layout"] in ("frieze", "panel") and motif(e):
                pattern = f"{motif(e)} carving on the wall's courses"
            mark = "" if e.drawn else f" ({NOT_DRAWN})"
            lines.append(f"| `{e.name}.png`{mark} | {slot['repeats']} | {dens} | {col} | {look_note(e)} | {pattern} | "
                         f"{e.wall or ''} | {tpl} |")
            manifest.append({"file": f"{e.name}.png", "kind": slot["kind"], "slot": slot["name"],
                             "repeats": slot["repeats"], "layout": slot["layout"],
                             "size_px": size, "family": e.family, "average_color": list(mc) if mc else None,
                             "base_color": list(e.color), "texel_density": e.density,
                             "matches": e.wall, "pattern": pattern, "motif": motif(e) or None,
                             "look": look_note(e) or None, "look_profile": profile_of(e),
                             "own_targets": look_own(e) or None, "own_tolerance": 0.25,
                             "color_tolerance": 24,
                             "guides": [[k, g] for k, g in guides(e, size)],
                             "layout_file": layout_file, "words": e.words or None,
                             "structure_file": structure_file, "drawn": e.drawn})
        lines.append("")
    (out_dir / "brief.md").write_text("\n".join(lines), encoding="utf-8")
    from .conformance import STYLES
    bands, fidelity = {}, {}
    for prof in sorted({m["look_profile"] for m in manifest if m["look_profile"]}):
        measured = json.loads((STYLES / f"{prof}.json").read_text(encoding="utf-8"))["textures"]
        bands[prof] = measured["look"]
        if "fidelity" in measured:
            # Advice for an art tool (S-475): the check does not judge it.
            fidelity[prof] = {k: v for k, v in measured["fidelity"].items() if k != "textures_measured"}
    (out_dir / "slots.json").write_text(json.dumps({"title": title, "tile_px": size, "look_bands": bands,
                                                    "slots": manifest, "fidelity_bands": fidelity},
                                                   indent=1), encoding="utf-8")
    (out_dir / "pack.toml").write_text(pack_manifest(entries, title), encoding="utf-8")
    import shutil
    shutil.copyfile(Path(__file__).resolve().parents[2] / "scripts" / "check_textures.py",
                    out_dir / "check_textures.py")
    return out_dir / "brief.md"
