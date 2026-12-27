"""Material roles (rule design change 4): ``rules/materials/materials.toml``.

A zone's theme or element and a District's Purpose give most rooms their floor and
wall (``generators/semantics.py``). This family changes a room only where it asks for
more, in this order:

1. its graph node's own ``look`` (``RoomSpec.look``);
2. else a role an ``[[ask]]`` that tests its tags gives it;
3. else a role an ``[[ask]]`` on its room type, kind, race or the like gives it;
4. else nothing: its District's and zone's materials stand.

A role is what a room needs (polished stone, wet stone); the role's ``looks`` (or the
most specific ``by`` entry's) are what fills it. The choice is made once per zone, or
once per District with ``scope = "district"``, from the zone's seed, so every room that
asks for a role in one place takes the same look. A look's surface is a texture set of
``styles/texture_recipes.json`` (``<set>_<surface>``), or a palette
(``<race>_<look>_<surface>``, named as the room's District names its own).
"""

from __future__ import annotations

import numpy as np
import hashlib
import tomllib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Mapping, Optional, Sequence, Tuple, Union

from generators.topology.ruleset import RuleSetError, _Checker, _is_number, _one_of, _read_toml, _show

MATERIALS_FILE = Path(__file__).resolve().parent.parent / "rules" / "materials" / "materials.toml"
SURFACES: Tuple[str, ...] = ("floor", "wall")
ASK_KEYS: Tuple[str, ...] = ("theme", "race", "zone_type", "element", "kind", "type", "tag", "wing")
BY_KEYS: Tuple[str, ...] = ("theme", "race", "zone_type", "element")
SCOPES: Tuple[str, ...] = ("zone", "district")

#: A surface: a texture set's name, or a palette's (colour, description).
Surface = Union[str, Tuple[Tuple[int, int, int], str]]


@dataclass(frozen=True)
class Look:
    name: str
    surfaces: Mapping[str, Surface]
    # Textures used with its wall on the same flat wall (S-453): ``base`` paints the wall's lower
    # part in that set's wall (an ossuary's bones over a brick footing), ``trim`` caps the base
    # with that set's trim course (a brick shelf), ``cap`` runs that set's trim along the wall's
    # top, following the ceiling's edge. A base of ``BASE_DUNGEON`` is the room's own wall before
    # the look (the dungeon's brick). "" for none.
    base: str = ""
    trim: str = ""
    cap: str = ""


#: A look's ``base`` that names the room's own wall before the look: the dungeon's brick.
BASE_DUNGEON = "dungeon"


@dataclass(frozen=True)
class Role:
    name: str
    about: str
    looks: Tuple[str, ...]
    scope: str = "zone"
    by: Tuple[Tuple[Tuple[Any, ...], Tuple[str, ...]], ...] = ()     # (conditions, looks)

    def choices(self, facts: Mapping[str, Any]) -> Tuple[str, ...]:
        """The looks that fill this role where ``facts`` hold: the most specific ``by``, else
        its own."""
        from generators.conditions import most_specific
        got = most_specific(list(self.by), facts)
        return got[0] if got else self.looks


@dataclass(frozen=True)
class Ask:
    when: Tuple[Any, ...]
    roles: Mapping[str, str]            # surface -> role

    @property
    def by_tag(self) -> bool:
        return any(c.key == "tag" for c in self.when)


@dataclass(frozen=True)
class MaterialRules:
    looks: Mapping[str, Look]
    roles: Mapping[str, Role]
    asks: Tuple[Ask, ...]

    def ask_for(self, facts: Mapping[str, Any]) -> Optional[Ask]:
        """The ask a room takes: of those that hold, one that tests a tag before one that
        doesn't, then the most conditions, then the first written."""
        from generators.conditions import holds
        hit = [(a.by_tag, len(a.when), -i, a) for i, a in enumerate(self.asks) if holds(a.when, facts)]
        return max(hit, key=lambda x: x[:3])[3] if hit else None


# ---------------------------------------------------------------------------
# Checking
# ---------------------------------------------------------------------------

def _palettes() -> Mapping[str, Mapping[str, Tuple[Tuple[int, int, int], str]]]:
    """The palettes a look may be ``like``: every theme's, element's and Purpose's."""
    from generators import semantics
    out: Dict[str, Any] = {}
    out.update(semantics.PURPOSE_PALETTES)
    out.update(semantics._TINT_PALETTES)
    return out


def _texture_sets() -> Mapping[str, FrozenSet[str]]:
    """Texture set -> the surfaces ``styles/texture_recipes.json`` has an entry for."""
    from generators.textures.recipes import RECIPES_PATH
    import json
    out: Dict[str, set] = {}
    for m in json.loads(Path(RECIPES_PATH).read_text()).get("materials", []):
        if "set" in m:
            out.setdefault(m["set"], set()).add(m.get("surface"))
    return {k: frozenset(v) for k, v in out.items()}


def _surface(chk: _Checker, raw: Any, where: str, s: str, sets: Mapping[str, FrozenSet[str]]) -> Optional[Surface]:
    if isinstance(raw, str):
        if s not in sets.get(raw, ()):
            have = sorted(k for k, v in sets.items() if s in v)
            chk.fail(where, s, raw, f"a texture set with a {s} recipe: " + _one_of(have))
            return None
        return raw
    st = chk.table(raw, where, s, f'"<texture set>" or {{ color = [r, g, b], about = "..." }}')
    if st is None:
        return None
    w = f"{where}.{s}"
    chk.keys(st, w, ("color", "about"), required=("color", "about"))
    colour, about = st.get("color"), st.get("about")
    ok = True
    if "color" in st and not (isinstance(colour, list) and len(colour) == 3 and all(
            _is_number(v) and not isinstance(v, bool) and 0 <= v <= 255 for v in colour)):
        chk.fail(w, "color", colour, "three numbers 0 to 255, like [150, 165, 180]")
        ok = False
    if "about" in st and (not isinstance(about, str) or not about.strip()):
        chk.fail(w, "about", about, "a few words on what the texture shows")
        ok = False
    if not ok or "color" not in st or "about" not in st:
        return None
    return (tuple(int(v) for v in colour), about)       # type: ignore[return-value]


def _look(chk: _Checker, name: str, raw: Any, palettes, sets) -> Optional[Look]:
    where = f"looks.{name}"
    tbl = chk.table(raw, "looks", name, '{ floor = "craft_pale_grey_marble" }')
    if tbl is None:
        return None
    chk.keys(tbl, where, ("like", "base", "trim", "cap") + SURFACES)
    extra = {}
    for key in ("base", "trim", "cap"):
        val = tbl.get(key, "")
        # A base of "dungeon" is the room's own wall before the look: the dungeon's brick,
        # laid on the same courses as the walls round it.
        ok = isinstance(val, str) and (not val or "wall" in sets.get(val, ()) or (key == "base" and val == BASE_DUNGEON))
        if not ok:
            have = sorted(k for k, v in sets.items() if "wall" in v)
            extra_ok = f'"{BASE_DUNGEON}" or ' if key == "base" else ""
            chk.fail(where, key, val, extra_ok + "a texture set with a wall recipe: " + _one_of(have))
            return None
        extra[key] = val
    if any(extra.values()) and "wall" not in tbl:
        key = next(k for k in ("base", "trim", "cap") if extra[k])
        chk.fail(where, key, extra[key], "a wall for the " + key + " to paint", raw=True)
        return None
    if extra["trim"] and not extra["base"]:
        chk.fail(where, "trim", extra["trim"], "a base for the trim to cap", raw=True)
        return None
    if "like" in tbl:
        if any(s in tbl for s in SURFACES):
            chk.fail(where, "like", tbl["like"], "like alone, or floor and wall alone, not both")
            return None
        if tbl["like"] not in palettes:
            chk.fail(where, "like", tbl["like"], _one_of(sorted(palettes)))
            return None
        return Look(name, {s: v for s, v in palettes[tbl["like"]].items() if s in SURFACES})
    if not any(s in tbl for s in SURFACES):
        chk.fail(where, "floor", "nothing", 'like = "<palette>", or a floor or wall (a texture set or a palette)',
                 raw=True)
        return None
    got = {s: _surface(chk, tbl[s], where, s, sets) for s in SURFACES if s in tbl}
    return Look(name, {s: v for s, v in got.items() if v is not None}, **extra)


def _looks_list(chk: _Checker, raw: Any, where: str, looks: Mapping[str, Any]) -> Tuple[str, ...]:
    if not isinstance(raw, list) or not raw or not all(isinstance(x, str) for x in raw):
        chk.fail(where, "looks", raw, 'a list of one or more looks, like ["pale_marble"]')
        return ()
    for i, x in enumerate(raw):
        if x not in looks:
            chk.fail(where, f"looks[{i}]", x, _one_of(sorted(looks)) if looks else "a [looks.<name>] name")
    return tuple(raw)


def _role(chk: _Checker, name: str, raw: Any, looks: Mapping[str, Any]) -> Optional[Role]:
    from generators.conditions import parse_when
    where = f"roles.{name}"
    tbl = chk.table(raw, "roles", name, '{ about = "...", looks = ["pale_marble"] }')
    if tbl is None:
        return None
    chk.keys(tbl, where, ("about", "looks", "scope", "by"), required=("about", "looks"))
    about = tbl.get("about", "")
    if "about" in tbl and (not isinstance(about, str) or not about.strip()):
        chk.fail(where, "about", about, "a few words on what the role is for")
    own = _looks_list(chk, tbl.get("looks"), where, looks) if "looks" in tbl else ()
    scope = tbl.get("scope", "zone")
    if scope not in SCOPES:
        chk.fail(where, "scope", scope, _one_of(SCOPES))
        scope = "zone"
    by = []
    arr = chk.array(tbl.get("by", []), where, "by", '[[roles.<name>.by]] tables: when = { theme = "temple" }, looks = [...]')
    for i, b in enumerate(arr or ()):
        w = f"{where}.by.{i + 1}"
        if not isinstance(b, dict):
            chk.fail(where, f"by[{i}]", _show(b), "a table: when = { ... }, looks = [ ... ]", raw=True)
            continue
        chk.keys(b, w, ("when", "looks"), required=("when", "looks"))
        conds = parse_when(chk, b.get("when", {}), w, BY_KEYS)
        if isinstance(b.get("when"), dict) and not b["when"]:
            chk.fail(w, "when", "an empty table", "at least one condition (the role's own looks hold everywhere else)",
                     raw=True)
        got = _looks_list(chk, b.get("looks"), w, looks) if "looks" in b else ()
        by.append((tuple(conds), got))
    return Role(name, str(about), own, scope, tuple(by))


def _ask(chk: _Checker, i: int, body: Any, roles: Mapping[str, Any]) -> Optional[Ask]:
    from generators.conditions import parse_when
    where = f"ask.{i + 1}"
    if not isinstance(body, dict):
        chk.fail("ask", str(i + 1), _show(body), 'a table: when = { tag = "ice" }, role = "frozen"', raw=True)
        return None
    chk.keys(body, where, ("when", "role") + SURFACES, required=("when",))
    conds = parse_when(chk, body.get("when", {}), where, ASK_KEYS)
    if isinstance(body.get("when"), dict) and not body["when"]:
        chk.fail(where, "when", "an empty table", 'at least one condition, like { type = "throne" }', raw=True)
    picked: Dict[str, str] = {}
    if "role" in body:
        if any(s in body for s in SURFACES):
            chk.fail(where, "role", body["role"], "role alone (both surfaces), or floor and wall alone, not both")
        picked = {s: body["role"] for s in SURFACES}
    else:
        picked = {s: body[s] for s in SURFACES if s in body}
        if not picked:
            chk.fail(where, "role", "nothing", 'role = "<role>" for both surfaces, or floor = / wall = on their own',
                     raw=True)
    ok = True
    named = {"role": body["role"]} if "role" in body else picked
    for fld, r in named.items():
        if r not in roles:
            chk.fail(where, fld, r, _one_of(sorted(roles)) if roles else "a [roles.<name>] name")
            ok = False
    return Ask(tuple(conds), picked) if ok and picked else None


def parse_materials(data: Mapping[str, Any], file: str = MATERIALS_FILE.name) -> MaterialRules:
    """Check ``materials.toml``'s tables; raises ``RuleSetError`` with every failure."""
    chk = _Checker(file)
    chk.keys(data, "top level", ("looks", "roles", "ask"))
    palettes, sets = _palettes(), _texture_sets()
    raw_looks = chk.table(data.get("looks", {}), "top level", "looks", "[looks.<name>]") or {}
    looks: Dict[str, Look] = {}
    for name, body in raw_looks.items():
        got = _look(chk, name, body, palettes, sets)
        if got is not None:
            looks[name] = got
    raw_roles = chk.table(data.get("roles", {}), "top level", "roles", "[roles.<name>]") or {}
    roles: Dict[str, Role] = {}
    for name, body in raw_roles.items():
        got = _role(chk, name, body, raw_looks)
        if got is not None:
            roles[name] = got
    asks = []
    arr = chk.array(data.get("ask", []), "top level", "ask", '[[ask]] tables: when = { tag = "ice" }, role = "frozen"')
    for i, body in enumerate(arr or ()):
        got = _ask(chk, i, body, raw_roles)
        if got is not None:
            asks.append(got)
    chk.raise_if_failed()
    return MaterialRules(looks, roles, tuple(asks))


def load_materials(path=MATERIALS_FILE) -> MaterialRules:
    path = Path(path)
    chk = _Checker(path.name)
    data = _read_toml(path, chk)
    chk.raise_if_failed()
    return parse_materials(data, path.name)


@lru_cache(maxsize=1)
def default_materials() -> MaterialRules:
    return load_materials()


def look_names() -> Tuple[str, ...]:
    """The looks the shipped file declares, for a topology node's ``look``. Read without the
    full check, so the topology rules don't depend on every palette loading."""
    try:
        with open(MATERIALS_FILE, "rb") as f:
            return tuple(sorted((tomllib.load(f).get("looks") or {}).keys()))
    except (OSError, tomllib.TOMLDecodeError):
        return ()


# ---------------------------------------------------------------------------
# Applying
# ---------------------------------------------------------------------------

def own_tags(spec, room) -> FrozenSet[str]:
    """The tags *room* carries beyond its zone's and District's: its node's own and what they
    imply, less those its zone's theme, race and element or its District's Purpose and race
    already give it (those pick its materials already)."""
    from generators.semantics import room_race
    from generators.tags import default_tags
    own = tuple(getattr(room, "tags", ()) or ())
    if not own:
        return frozenset()
    rules = default_tags()
    base = dict(theme=getattr(spec, "dungeon_theme", "") or "", race=getattr(spec, "dungeon_race", "") or "",
                element=getattr(spec, "elemental_tint", "") or "",
                district_theme=getattr(room, "room_theme", "") or "", district_race=room_race(spec, room) or "")
    return rules.gather(**base, own=own) - rules.gather(**base)


def _pick(spec, role: Role, choices: Sequence[str], scope_id: str) -> str:
    """One of ``choices`` for ``role`` in this zone (or District), the same every time: from
    the zone's seed (else its name), the role and the place."""
    if len(choices) == 1:
        return choices[0]
    key = f"{spec.seed if spec.seed is not None else spec.name}|{role.name}|{scope_id}|{','.join(choices)}"
    n = int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big")
    return choices[n % len(choices)]


def _material(spec, look: Look, surface: str, race: str) -> Optional[str]:
    """The material a look gives a surface, registered on first use; None where the look
    leaves the surface out."""
    from generators.semantics import SHADER_OPAQUE, material_name, texture_scale, texture_set
    got = look.surfaces.get(surface)
    if got is None:
        return None
    if isinstance(got, str):
        return _set_material(spec, got, surface)
    if texture_scale(race) == texture_scale(spec.dungeon_race):
        race = spec.dungeon_race            # named as the zone's, as a District's are
    name = material_name(texture_set(spec.zone_type, race, look.name), surface)
    if name not in spec.materials:
        colour, about = got
        spec.add_material(name, f"{name}.dds", shader=SHADER_OPAQUE, color=colour, description=about)
    return name


def _set_material(spec, tex_set: str, surface: str) -> str:
    """The material of a texture set's *surface* recipe, registered on first use."""
    from generators.semantics import SHADER_OPAQUE, material_name
    name = material_name(tex_set, surface)
    if name not in spec.materials:
        spec.add_material(name, f"{name}.dds", shader=SHADER_OPAQUE, color=_set_colour(tex_set, surface),
                          description=f"{tex_set.replace('craft_', '').replace('_', ' ')} {surface}")
    return name


def _set_colour(tex_set: str, surface: str) -> Tuple[int, int, int]:
    from generators.textures.recipes import resolve
    rec = resolve(f"{tex_set}_{surface}")
    c = (rec.params or {}).get("color") if rec else None
    return tuple(int(v) for v in c) if isinstance(c, (list, tuple)) and len(c) == 3 else (128, 128, 128)


#: The texture set a doorway in a finished wall is framed in (S-453), and the wall texture
#: families that count as finished: laid brick, dressed stone and plaster. Rock, timber and
#: bone walls keep their doorways plain.
DOOR_SURROUND = "craft_door_surround"
#: The doorway frame each finished wall takes (S-453), by the wall's recipe family: the one a
#: builder in that material would give an opening. Laid brick and dressed stone are framed in
#: their own masonry (``door_frame``: the wall's own recipe laid as a frame), so these two
#: entries only mark them finished. Rock cut or natural walls (cave rock, ice) and bone walls
#: take none of their own; a bone wall's base still frames its doors.
DOOR_FRAMES = {"dressed_stone": DOOR_SURROUND, "brick": "craft_door_gauged",
               "plaster": "craft_door_stucco", "timber": "craft_door_casing",
               "metal": "craft_door_iron", "gem": "craft_door_gilt",
               "relief": "craft_door_architrave"}
FINISHED_FAMILIES = tuple(DOOR_FRAMES)
#: Frames made of the wall's own material, so painted in the wall's colour.
WALL_COLOURED_FRAMES = ("craft_door_gauged", "craft_door_stucco")


def door_frame(wall: str) -> str:
    """The frame set round a doorway in wall material *wall*, or "": laid brick and dressed
    stone frame their doors in their own masonry (``<wall set>_doorframe``,
    ``recipes.frame_params``); the other finished walls in the ``craft_door_*`` frame their
    material takes."""
    from generators.textures.recipes import DOORFRAME_SUFFIX, MATCHED_FRAME_FAMILIES, resolve
    if not wall:
        return ""
    rec = resolve(wall)
    if rec is None or rec.family not in DOOR_FRAMES:
        return ""
    tex_set, _, surface = wall.rpartition("_")
    if rec.family in MATCHED_FRAME_FAMILIES and surface == "wall" and tex_set:
        return tex_set + DOORFRAME_SUFFIX
    return DOOR_FRAMES[rec.family]


def _matched_colour(frame: str, wall: str, color) -> tuple:
    """The colour to paint *frame* in so it shows, once painted and graded, the mean colour
    *wall*'s texture shows (each is graded to its own theme's look, so the wall's colour
    alone can come out another hue on the frame); the wall's own colour where either has no
    recipe."""
    base = tuple(int(v) for v in color)
    try:
        from generators.textures.procedural import recipe_rgb
        shown, got = recipe_rgb(wall, base), recipe_rgb(frame, base)
    except Exception:                       # no painters to hand: the material's own colour
        return base
    if shown is None or got is None:
        return base
    want = shown.reshape(-1, 3).mean(axis=0)
    have = np.maximum(got.reshape(-1, 3).mean(axis=0), 1.0)
    return tuple(int(np.clip(round(float(b * w / h)), 0, 255)) for b, w, h in zip(base, want, have))


def apply_door_surrounds(spec) -> int:
    """Give each room whose wall, or failing that the base its look stands on, is a finished
    texture the frame that material takes round its doorways (``RoomSpec.door_surround``,
    ``MeshBuilder._surround_doors``). Returns how many rooms have one."""
    n = 0
    for room in spec.rooms:
        for wall in (room.wall_material, getattr(room, "wall_base", "") or ""):
            frame = door_frame(wall)
            if frame:
                if not frame.startswith("craft_") and wall in spec.materials:
                    # The wall's own masonry: painted in the wall's own colour, so it comes
                    # out of the same painter in the same stone.
                    from generators.semantics import SHADER_OPAQUE, material_name
                    name = material_name(frame, "wall")
                    if name not in spec.materials:
                        w = spec.materials[wall]
                        spec.add_material(name, f"{name}.dds", shader=SHADER_OPAQUE, color=w.color,
                                          description=f"doorway frame of {w.description or wall}")
                    room.door_surround = name
                    n += 1
                    break
                if frame in WALL_COLOURED_FRAMES and wall in spec.materials:
                    # Gauged brick and plaster are the wall's own brick and plaster: the
                    # frame takes the wall's colour (the first such wall in the zone), as its
                    # texture shows it once graded to its theme's look, so a city's warm
                    # plaster frames its doors in the same warm plaster.
                    from generators.semantics import material_name
                    name = material_name(frame, "wall")
                    if name not in spec.materials:
                        _set_material(spec, frame, "wall")
                        spec.materials[name].color = _matched_colour(name, wall, spec.materials[wall].color)
                room.door_surround = _set_material(spec, frame, "wall")
                n += 1
                break
    return n


def _surfaces_at(cor, end: str) -> tuple:
    """``(floor, wall)`` of passage *cor* at its *end* ("from" or "to"): past a seam the passage
    wears the transition's."""
    t = cor.transition
    if end == "to" and t is not None and t.floor_material and cor.steps == 0 and not cor.bridge:
        return t.floor_material, t.wall_material
    return cor.floor_material, cor.wall_material


def mouth_stone(spec, cor, end: str, room) -> str:
    """The cut stone round the mouth of passage *cor* at its *end* in *room*, where a laid
    passage opens out of a room of raw rock, earth or ice (step 502): the passage's own
    (``stonework.dressed_of``). "" for any other mouth, and for one a breach broke or a hidden
    wall fills."""
    from generators.geometry import breach_rim_end, hidden_ends
    from generators.stonework import dressed_of
    from generators.textures.recipes import NATURAL, plain_rock, resolve

    def natural(name: str):
        recipe = resolve(plain_rock(name)) if name else None
        return None if recipe is None else recipe.family in NATURAL

    floor, wall = _surfaces_at(cor, end)
    if natural(room.wall_material) is not True or natural(wall) is not False:
        return ""
    t = cor.transition
    if end in hidden_ends(cor) or (t is not None and t.form == "breach"
                                   and breach_rim_end(cor, spec) == end):
        return ""
    # A passage with natural ground underfoot takes the stone its walls are framed in.
    return dressed_of(floor, wall) or dressed_of("", wall)


def apply_mouth_frames(spec) -> None:
    """Name in ``spec.materials`` the stone round each laid passage's mouth in a room of raw
    rock (:func:`mouth_stone`), so that a build draws its picture. Called once every wall has
    its final name."""
    from generators.stonework import _add_frame_stone
    rooms = {r.id: r for r in spec.rooms}
    for cor in spec.corridors:
        for end, room_id in (("from", cor.from_room), ("to", cor.to_room)):
            room = rooms.get(room_id)
            name = mouth_stone(spec, cor, end, room) if room is not None else ""
            if name and name not in spec.materials:
                _add_frame_stone(spec, name, _surfaces_at(cor, end)[1])


def passage_frame(spec, cor, rooms) -> str:
    """What the frames of passage *cor* are made of, or "" for none: a laid wall's own door
    frame; in raw rock, ice or earth the doorway its theme builds; nothing in a natural cave."""
    from generators.textures.recipes import NATURAL, resolve
    wall = cor.wall_material
    recipe = resolve(wall)
    if recipe is None or wall not in spec.materials:
        return ""
    if recipe.family in NATURAL:
        return _rock_frame(spec, cor, rooms)
    frame = door_frame(wall)
    return _passage_door_frame(spec, frame, wall) if frame else ""


def _rock_frame(spec, cor, rooms) -> str:
    """The frame of a passage between walls of rock, ice or earth: the doorway its theme builds
    across a passage, or "" where one of the rooms it joins is a natural cave's."""
    from ai.themes import themes
    from generators.transitions import doorway_material
    ends = [rooms[i] for i in (cor.from_room, cor.to_room) if i in rooms]
    caves = {t.name for t in themes() if t.profile == "cave"}
    if any((r.room_theme or spec.dungeon_theme) in caves for r in ends):
        return ""
    wall = cor.wall_material
    return doorway_material(spec, [r.wall_material for r in ends] + [wall], wall)


def _passage_door_frame(spec, frame: str, wall: str) -> str:
    """The material of door frame *frame* over *wall*, added to ``spec.materials``."""
    from generators.semantics import SHADER_OPAQUE, material_name
    if frame.startswith("craft_"):
        return _set_material(spec, frame, "wall")
    name = material_name(frame, "wall")
    if name not in spec.materials:
        own = spec.materials[wall]
        spec.add_material(name, f"{name}.dds", shader=SHADER_OPAQUE, color=own.color,
                          description=f"doorway frame of {own.description or wall}")
    return name


def apply_passage_frames(spec) -> None:
    """Name the material of the frames of each passage that has a stretch long enough for one
    (``CorridorSpec.frames``)."""
    from generators.routing import junctions
    from generators.shapes.passage_frames import has_long_stretch
    rooms, crossings = {r.id: r for r in spec.rooms}, junctions(spec)
    for cor in spec.corridors:
        long_enough = has_long_stretch(spec, cor, rooms, crossings)
        cor.frames = passage_frame(spec, cor, rooms) if long_enough else ""


def apply_wall_sets(spec) -> int:
    """Give each room whose wall is laid masonry with a frieze or panel motif in its recipe
    its wall's matched tiles (the user, Dec 19; ``textures/matched.py``): ``wall_frieze`` and
    ``wall_panel``, materials of the wall's own colour and texel density. Left out where the
    room's wall is banded (an ossuary's base, shelf and cornice) or this build's picture of
    the wall shows no courses to lay them on (a placeholder, a pack's rubble). Returns how
    many rooms have one."""
    from generators.textures.factory import matched_layout
    from generators.textures.matched import matched_name
    from generators.textures.recipes import MATCHED_FRAME_FAMILIES, resolve
    from generators.semantics import SHADER_OPAQUE
    n = 0
    for room in spec.rooms:
        room.wall_frieze = room.wall_panel = ""
        wall = room.wall_material
        if not wall.endswith("_wall") or wall not in spec.materials or getattr(room, "wall_cap", ""):
            continue
        rec = resolve(wall)
        if rec is None or rec.family not in MATCHED_FRAME_FAMILIES:
            continue
        kinds = [k for k in ("frieze", "panel") if rec.params.get(k)]
        if not kinds or matched_layout(wall, spec.materials[wall].color) is None:
            continue
        w = spec.materials[wall]
        for kind in kinds:
            name = matched_name(wall, kind)
            if name not in spec.materials:
                spec.add_material(name, f"{name}.dds", shader=SHADER_OPAQUE, color=w.color,
                                  description=f"{kind} carved in {w.description or wall}")
            spec.materials[name].texel_density = w.texel_density
            setattr(room, f"wall_{kind}", name)
        n += 1
    return n


def _asked(spec, room, rules: MaterialRules) -> List[Tuple[str, Role, Tuple[str, ...]]]:
    """Each surface *room* asks a role for, with the role and the looks that fill it there
    (``Role.choices`` on the room's own facts), in the ask's order. The one place the facts
    are built: ``looks_for`` picks one of the choices, ``choices_for`` gives them all."""
    from generators.conditions import room_facts
    from generators.semantics import room_race
    if not rules.asks:
        return []
    facts = room_facts(theme=room.room_theme or spec.dungeon_theme or "", race=room_race(spec, room) or "",
                       zone_type=spec.zone_type or "", element=spec.elemental_tint or "",
                       kind=room.kind or "", room_type=room.semantic_type or "",
                       tags=own_tags(spec, room))
    ask = rules.ask_for(facts)
    if ask is None:
        return []
    out = []
    for surface, role_name in ask.roles.items():
        role = rules.roles[role_name]
        choices = role.choices(facts)
        if choices:
            out.append((surface, role, choices))
    return out


def looks_for(spec, room, rules: Optional[MaterialRules] = None) -> Dict[str, Look]:
    """The look each surface of *room* takes from the materials rules: its own look on every
    surface, else the looks its asked-for roles pick, else none."""
    rules = rules or default_materials()
    own = getattr(room, "look", "") or ""
    if own in rules.looks:
        return {s: rules.looks[own] for s in SURFACES}
    picks: Dict[str, Look] = {}
    for surface, role, choices in _asked(spec, room, rules):
        scope_id = f"district {room.district}" if role.scope == "district" else "zone"
        picks[surface] = rules.looks[_pick(spec, role, choices, scope_id)]
    return picks


def choices_for(spec, room, rules: Optional[MaterialRules] = None) -> Dict[str, Tuple[Look, ...]]:
    """Every look each surface of *room* could take from the materials rules, in the role's
    order: its own look alone on every surface, else each choice of the role it asks for
    there, else nothing. ``looks_for`` gives the one a build picks, which is always one of
    these; a zone of another seed, or another District, picks another (S-486)."""
    rules = rules or default_materials()
    own = getattr(room, "look", "") or ""
    if own in rules.looks:
        return {s: (rules.looks[own],) for s in SURFACES}
    return {surface: tuple(rules.looks[c] for c in choices)
            for surface, _role, choices in _asked(spec, room, rules)}


def register_look(spec, look: Look, surface: str, race: str) -> Tuple[str, ...]:
    """Register in ``spec.materials`` what ``apply_tag_materials`` registers for a room that
    took *look* on *surface*: the look's material and, for a wall, its ``base`` (where that is
    a texture set; ``BASE_DUNGEON`` is the room's own wall, already there), ``trim`` and
    ``cap``, in that order. *race* is the room's (``room_race(spec, room) or ""``). It points
    no room at them. Returns the names it added, those the zone did not hold before, in the
    order they went in; ``()`` where the look leaves the surface out or the zone held them all.

    For a caller outside a build (the brief, S-486): ``spec.materials`` keeps the order
    materials were added in and that order reaches a build's bytes, so no build calls this.
    It makes no doorway frame and no carved tiles for the wall (``apply_door_surrounds``,
    ``apply_wall_sets``): those read a room."""
    before = set(spec.materials)
    name = _material(spec, look, surface, race)
    if name is None:
        return ()
    names = [name]
    if surface == "wall":
        for tex_set in (look.base, look.trim, look.cap):
            if tex_set and tex_set != BASE_DUNGEON:
                names.append(_set_material(spec, tex_set, "wall"))
    return tuple(n for n in dict.fromkeys(names) if n not in before)


def wall_look(spec, room, rules: Optional[MaterialRules] = None) -> str:
    """The name of the look the materials rules put on *room*'s walls, or ""."""
    look = looks_for(spec, room, rules).get("wall")
    return look.name if look is not None and "wall" in look.surfaces else ""


def apply_tag_materials(spec, rules: Optional[MaterialRules] = None) -> int:
    """Give each room its own look, else its asked-for roles' looks (``MaterialRules``),
    registering the materials on first use. Returns how many rooms changed."""
    from generators.semantics import room_race
    rules = rules or default_materials()
    if not rules.asks and not any(getattr(r, "look", "") for r in spec.rooms):
        return 0
    changed = 0
    for room in spec.rooms:
        race = room_race(spec, room) or ""
        did = False
        for surface, look in looks_for(spec, room, rules).items():
            name = _material(spec, look, surface, race)
            if name is not None:
                if surface == "wall":
                    # The textures painted with it: its base band and the trim that caps it.
                    if look.base == BASE_DUNGEON:
                        room.wall_base = room.wall_material
                    else:
                        room.wall_base = _set_material(spec, look.base, "wall") if look.base else ""
                    room.wall_trim = _set_material(spec, look.trim, "wall") if look.trim else ""
                    room.wall_cap = _set_material(spec, look.cap, "wall") if look.cap else ""
                setattr(room, f"{surface}_material", name)
                did = True
        changed += did
    return changed


# The rule editor's entry for this module's rule files (generators/rule_registry.py).
from generators.rule_registry import RuleFamily as _RuleFamily  # noqa: E402


def _material_names():
    try:
        with open(MATERIALS_FILE, "rb") as f:
            data = tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError):
        return {}
    return {"look": tuple(sorted((data.get("looks") or {}).keys())),
            "role": tuple(sorted((data.get("roles") or {}).keys())),
            "texture_set": tuple(sorted(_texture_sets()))}


RULE_FAMILY = _RuleFamily(
    name="materials", title="Material roles", order=90,
    files=lambda: [MATERIALS_FILE],
    check=lambda folder, name: load_materials(folder / name),
    names=_material_names,
    keys={"look": "look", "looks": "look", "role": "role", "roles": "role",
          "floor": "texture_set", "wall": "texture_set", "base": "texture_set",
          "trim": "texture_set", "cap": "texture_set"},
)
