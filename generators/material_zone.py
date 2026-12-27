"""
generators/material_zone.py
---------------------------
The material test zone's plan (step 431, S-431-Req-1 to Req-3): one walkable dungeon that
shows every wall, floor, ceiling and doorway material the rules and the texture library
hold, a room per entry, so a texture can be judged without hunting for a seed that uses it.
``scripts/material_test_zone.py`` builds it through the normal pipeline
(``pipeline.generate_validated``, the box backend, the walk gate, the Format_Checker) from
the hand-made ``ZoneSpec`` this module lays out; nothing here draws geometry.

What it shows (the catalogue)
    Read from the tables, never a hand list, so an entry added to them shows up with no
    code change:

    * **Texture sets** (kind ``surface``): every set ``textures.library.THEMES``,
      ``styles/texture_recipes.json`` (its ``theme`` and ``set`` entries) and
      ``semantics.PURPOSE_PALETTES`` name, but a recipe set that is only a covered floor's
      ground (``recipes.COVER_RECIPES``, ``earth``), which no room is made of. A room per
      set, its floor, walls and ceiling ``<set>_<surface>`` where some table names that
      surface for the set (a library picture or a recipe), else the shared
      ``dungeon_<surface>``, as a generated zone roofs a themed room with the shared rock.
    * **District variants** (kind ``surface``): each Purpose's ``abandoned`` and
      ``ruined`` sets (``semantics.palette_key``), faded and swapped to the pack's
      ``_damaged`` picture where there is one, registered by the District code itself
      (``semantics._apply_district_materials``).
    * **Doorway frames** (kind ``doorway``): every pack picture ``rules/doors/themes.toml``
      [doorways] lists, as ``doorway_<stem>_wall`` on a frame at the room's door, the frame
      a generated zone stands where it keeps a Door_Spot (S-428-Req-2).
    * **Trees** (kind ``foliage``): every Species of every kit ``styles/vegetation.json``
      holds, one tree (a ``PlantSpec``) stood just north of the middle of a room of the shared look,
      ``FOLIAGE_H`` tall and scaled down to fit under it where it is taller. The tree's own
      bark and leaf materials are its model's, not the zone's: ``Entry.materials`` and
      ``expected_materials`` stay the zone's surfaces, and ``Entry.models`` names them.

    Colours are the zone's own: a Purpose's palette, an elemental tint's
    (``semantics._TINT_PALETTES``), a zone type's shared palette
    (``layout.LayoutGenerator._add_default_materials``), else the dungeon's.

Layout
    The rooms stand in rows, a snake: along a row west to east, down to the next row at its
    end, back east to west, so the path is one walk through every room. All floors at 0, every
    corridor straight. A room is 80 x 80 u with its ceiling at 40 (a human's scale, about
    13 x 13 x 7 H), a corridor 18 u wide and 24 high; the first room is the entrance and the
    safe point. Each corridor wears the look of the room it leaves, so it adds no material.

More kinds (S-431-Req-3)
    A kind is an object with a ``name``, ``entries()``, ``dress(spec, room, entry)`` (the
    room's floor, walls and ceiling, before the corridors, which wear them) and
    ``furnish(spec, room, entry, corridors)`` (what stands in the room or its doorway once
    the corridors are laid: a frame); ``KINDS`` holds them in the order their rooms are laid.
    Step 424's liquids plug in as one more kind whose ``furnish`` adds a basin (a
    ``RegionSpec``) and a fall to its room, without touching the layout or the script.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from .zone_spec import CorridorSpec, LightSpec, MaterialSpec, RoomSpec, Transition, ZoneSpec

SURFACES = ("floor", "wall", "ceiling")

#: The shared set a surface no table names for a set falls back to (a generated zone's
#: ``dungeon_<surface>``).
SHARED_SET = "dungeon"

#: A room's size (u): 80 x 80 floor, ceiling at 40; a corridor's width, height and run.
ROOM_W, ROOM_H = 80.0, 40.0
COR_W, COR_H = 18.0, 24.0
GAP = 60.0
PITCH = ROOM_W + GAP
#: The safe point stands this far over the first room's floor (``layout``'s classic lift).
SAFE_LIFT = 5.0
#: A room's light: neutral warm-white, so a texture's own colour reads true.
LIGHT_RGB = (1.0, 0.95, 0.85)
LIGHT_DROP = 8.0           # under the ceiling
#: A tree room's ceiling (u), and the headroom a tree keeps under it.
FOLIAGE_H, FOLIAGE_ROOM = 170.0, 14.0
#: How far north of the room's middle the tree stands (u).
PLANT_OFF = 16.0


@dataclass(frozen=True)
class Entry:
    """One room of the zone: ``key`` (its room id, the label the viewer floats over it),
    ``kind``, the themes a ``--theme`` filter matches, the Material_Names it shows (floor,
    wall, ceiling, then any more), and a few words on what it is."""
    key: str
    kind: str
    themes: Tuple[str, ...]
    materials: Tuple[str, ...]
    note: str = ""
    #: Materials a model in the room brings (a tree's bark and leaves), not the zone's own.
    models: Tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# The catalogue
# ---------------------------------------------------------------------------

def _recipe_sets() -> Dict[str, Tuple[str, ...]]:
    """Each set ``styles/texture_recipes.json`` names, with the surfaces it names for it."""
    from .textures.recipes import load_recipes
    out: Dict[str, List[str]] = {}
    for e in load_recipes().entries:
        out.setdefault(e.value, []).append(e.surface)
    return {k: tuple(v) for k, v in out.items()}


def _cover_only(name: str, surfaces: Sequence[str]) -> bool:
    """A recipe set whose every material is a covered floor's ground (``earth``)."""
    from .textures.recipes import COVER_RECIPES
    return all(f"{name}_{s}" in COVER_RECIPES.values() for s in surfaces)


def texture_sets() -> List[str]:
    """Every texture set the rules and the library hold (module docstring), sorted."""
    from . import semantics
    from .textures import library
    sets = set(library.THEMES) | set(semantics.PURPOSE_PALETTES)
    for name, surfaces in _recipe_sets().items():
        if name in sets or not _cover_only(name, surfaces):
            sets.add(name)
    return sorted(sets)


def own_surfaces(tex_set: str) -> Tuple[str, ...]:
    """The surfaces some table names for *tex_set*: a library picture (not ``None``), a
    recipe, or a palette colour."""
    from . import semantics
    from .textures import library
    own = {s for s, stem in library.THEMES.get(tex_set, {}).items() if stem is not None}
    own |= set(_recipe_sets().get(tex_set, ()))
    own |= set(semantics.PURPOSE_PALETTES.get(tex_set, {}))
    own |= set(semantics._TINT_PALETTES.get(tex_set, {}))
    return tuple(s for s in SURFACES if s in own)


def _set_materials(tex_set: str) -> Tuple[str, ...]:
    own = own_surfaces(tex_set)
    return tuple(f"{tex_set if s in own else SHARED_SET}_{s}" for s in SURFACES)


def doorway_stems() -> List[str]:
    """Every pack picture ``rules/doors/themes.toml`` [doorways] lists, the default list's
    first, then the rest as they first appear."""
    from .transitions import DOORWAY_CASING, DOORWAY_DEFAULT, load_doorways
    table = load_doorways()
    out: List[str] = []
    for theme in [DOORWAY_DEFAULT] + sorted(t for t in table if t != DOORWAY_DEFAULT):
        out += [s for s in table[theme] if s not in out and s != DOORWAY_CASING]
    return out


def doorway_name(stem: str) -> str:
    """The doorway material of the doorway list's word *stem*; ``cut`` is shown in the shared
    set's wall."""
    from .transitions import DOORWAY_CUT
    from .textures.library import DOORWAY_PREFIX
    if stem == DOORWAY_CUT:
        return f"{DOORWAY_PREFIX}{SHARED_SET}_wall"
    return f"{DOORWAY_PREFIX}{stem}_wall"


class SurfaceKind:
    """Texture sets and their District variants: a room per set."""
    name = "surface"

    def entries(self) -> List[Entry]:
        from . import semantics
        out: List[Entry] = []
        for tex_set in texture_sets():
            out.append(Entry(tex_set, self.name, (tex_set,), _set_materials(tex_set),
                             "texture set"))
            if tex_set not in semantics.PURPOSE_PALETTES:
                continue
            for level in range(1, len(semantics.VARIANTS)):
                key = semantics.palette_key(tex_set, level)
                own = semantics.PURPOSE_PALETTES[tex_set]
                mats = tuple(f"{key if s in own else SHARED_SET}_{s}" for s in SURFACES)
                out.append(Entry(key, self.name, (tex_set,), mats,
                                 f"{semantics.VARIANTS[level]} District of {tex_set}"))
        return out

    def dress(self, spec: ZoneSpec, room: RoomSpec, entry: Entry) -> None:
        from . import semantics
        level = _variant_level(entry.key)
        if level:
            base = entry.key[: -len(semantics.VARIANTS[level]) - 1]
            semantics._apply_district_materials(spec, room, base, level)
        _dress(spec, room, entry)

    def furnish(self, spec: ZoneSpec, room: RoomSpec, entry: Entry,
                corridors: Sequence[CorridorSpec]) -> None:
        pass


def _variant_level(key: str) -> int:
    from . import semantics
    for level in range(1, len(semantics.VARIANTS)):
        base = key[: -len(semantics.VARIANTS[level]) - 1]
        if key.endswith("_" + semantics.VARIANTS[level]) and base in semantics.PURPOSE_PALETTES:
            return level
    return 0


class DoorwayKind:
    """Doorway frames: a room of the shared look with a frame in the doorway's picture at
    its door."""
    name = "doorway"

    def entries(self) -> List[Entry]:
        from .transitions import load_doorways
        table = load_doorways()
        shared = tuple(f"{SHARED_SET}_{s}" for s in SURFACES)
        return [Entry(f"doorway_{stem}", self.name,
                      tuple(sorted(t for t, stems in table.items() if stem in stems)),
                      shared + (doorway_name(stem),), "doorway frame")
                for stem in doorway_stems()]

    def dress(self, spec: ZoneSpec, room: RoomSpec, entry: Entry) -> None:
        _dress(spec, room, entry)

    def furnish(self, spec: ZoneSpec, room: RoomSpec, entry: Entry,
                corridors: Sequence[CorridorSpec]) -> None:
        if not corridors:
            raise ValueError(f"{entry.key}: a doorway needs a corridor; show it with another room")
        stem = entry.key[len("doorway_"):]
        _add_doorway_material(spec, stem)
        _frame(spec, corridors[0], room.id, doorway_name(stem))


class FoliageKind:
    """Trees and bushes: a tall room of the shared look with one tree of a Species in its
    middle (module docstring)."""
    name = "foliage"
    prefix = "tree_"

    def entries(self) -> List[Entry]:
        from .vegetation.kit import kit_ids, load_vegetation_kit
        shared = tuple(f"{SHARED_SET}_{s}" for s in SURFACES)
        out: List[Entry] = []
        for kit_id in kit_ids():
            for sp in load_vegetation_kit(kit_id).species.values():
                out.append(Entry(f"{self.prefix}{sp.name}", self.name, (kit_id,), shared,
                                 f"{kit_id} {sp.form}",
                                 models=(f"veg_{sp.name}_bark", f"veg_{sp.name}_leaf")))
        return out

    def dress(self, spec: ZoneSpec, room: RoomSpec, entry: Entry) -> None:
        room.height = FOLIAGE_H
        _dress(spec, room, entry)

    def furnish(self, spec: ZoneSpec, room: RoomSpec, entry: Entry,
                corridors: Sequence[CorridorSpec]) -> None:
        from .vegetation.kit import load_vegetation_kit
        from .zone_spec import PlantSpec
        kit_id, name = entry.themes[0], entry.key[len(self.prefix):]
        sp = load_vegetation_kit(kit_id).species[name]
        tallest = sp.height[1]
        if sp.form == "palm":
            tallest *= 1.25            # the fronds reach over the trunk's top
        scale = min(1.0, (room.height - FOLIAGE_ROOM) / tallest)
        # Off the room's middle, where the safe point and the walk between doors run.
        spec.plants.append(PlantSpec(kit_id, name, room.center_x, room.center_y + PLANT_OFF,
                                     room.floor_z,
                                     yaw=0.6, scale=round(scale, 3)))


#: The kinds, in the order their rooms are laid.
KINDS: Dict[str, object] = {"surface": SurfaceKind(), "doorway": DoorwayKind(),
                            "foliage": FoliageKind()}


def catalogue() -> List[Entry]:
    """Every entry of every kind, in layout order."""
    return [e for kind in KINDS.values() for e in kind.entries()]


def select(entries: Iterable[Entry], theme: str = "", material: str = "") -> List[Entry]:
    """The entries a ``--theme`` (one of its themes) and a ``--material`` (one of its
    Material_Names, or the library picture one draws) filter keep; blank keeps all."""
    from .textures.library import pick
    out = []
    for e in entries:
        if theme and theme not in e.themes:
            continue
        if material and material not in e.materials and material != e.key and \
                material not in {pick(m) for m in e.materials}:
            continue
        out.append(e)
    return out


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _zone_palette(zone_type: str) -> Dict[str, MaterialSpec]:
    """A zone type's shared materials as its layout registers them, by surface."""
    from .layout import LayoutGenerator
    scratch = ZoneSpec(name="palette", zone_type=zone_type)
    names = LayoutGenerator(zone_type=zone_type)._add_default_materials(scratch)
    return {s: scratch.materials[n] for s, n in names.items()}


def _palette(tex_set: str, surface: str) -> Tuple[Tuple[int, int, int], str, str]:
    """(colour, description, shader) a set's surface is drawn in (module docstring)."""
    from . import semantics
    for table in (semantics.PURPOSE_PALETTES, semantics._TINT_PALETTES):
        if surface in table.get(tex_set, {}):
            color, desc = table[tex_set][surface]
            return tuple(color), desc, semantics.SHADER_OPAQUE
    zone_type = tex_set if tex_set in ("city", "wilderness") else SHARED_SET
    m = _zone_palette(zone_type).get(surface) or _zone_palette(SHARED_SET)[surface]
    desc = f"rough cave rock {surface}" if tex_set == "rock" else m.description
    return tuple(m.color), desc, m.shader


def _add_material(spec: ZoneSpec, name: str, tex_set: str, surface: str) -> None:
    if name in spec.materials:
        return
    color, desc, shader = _palette(tex_set, surface)
    spec.add_material(name, f"{name}.dds", shader=shader, color=color, description=desc)


def _dress(spec: ZoneSpec, room: RoomSpec, entry: Entry) -> None:
    """Give *room* its entry's floor, wall and ceiling, registering each not yet in the spec
    in its set's palette (a District variant's are registered by the District code first)."""
    for surface, name in zip(SURFACES, entry.materials):
        own = name == f"{entry.key}_{surface}"
        _add_material(spec, name, entry.key if own else SHARED_SET, surface)
        setattr(room, f"{surface}_material", name)


def _add_doorway_material(spec: ZoneSpec, stem: str) -> None:
    """``doorway_<stem>_wall`` as ``transitions.doorway_material`` registers it: tinted its
    own picture's mean colour, so the picture keeps its colour. A cut frame takes the colour
    of the shared set's wall, which it is cut from."""
    from .textures.library import load_png
    from .transitions import DOORWAY_CUT
    name = doorway_name(stem)
    if name in spec.materials:
        return
    if stem == DOORWAY_CUT:
        wall = spec.materials[f"{SHARED_SET}_wall"]
        spec.add_material(name, f"{name}.dds", shader=wall.shader, color=wall.color,
                          description=f"doorway frame cut from {SHARED_SET}_wall")
        return
    rgb = load_png(stem).reshape(-1, 3).mean(axis=0)
    spec.add_material(name, f"{name}.dds", shader=spec.materials[f"{SHARED_SET}_wall"].shader,
                      color=tuple(int(round(c)) for c in rgb),
                      description=f"doorway frame ({stem})")


def _frame(spec: ZoneSpec, cor: CorridorSpec, room_id: str, material: str) -> None:
    """A frame across *cor* just inside *room_id*'s door, as ``transitions.draw_transition``
    stands one (its depth, jambs and lintel at a human's H)."""
    from . import semantics, transitions as tr
    h = semantics.body_height(spec.dungeon_race)
    rooms = {r.id: r for r in spec.rooms}
    depth = tr.FRAME_DEPTH_H * h
    line = tr._door_line(tr._legs(cor, rooms), cor.from_room == room_id, depth)
    lintel = tr._lintel(cor, h)
    if line is None or lintel is None:
        raise ValueError(f"{cor.id}: no room for a frame")
    cor.transition = Transition(tr.FRAME, round(line.x, 3), round(line.y, 3), round(line.z, 3),
                                line.along_x, depth, jamb=tr.FRAME_JAMB_H * h, lintel=lintel,
                                material=material)


# ---------------------------------------------------------------------------
# The zone
# ---------------------------------------------------------------------------

def grid(n: int) -> List[Tuple[int, int]]:
    """(column, row) of each of *n* rooms in snake order, in as square a block as fits."""
    cols = max(1, math.ceil(math.sqrt(n)))
    out = []
    for k in range(n):
        row, i = divmod(k, cols)
        out.append((i if row % 2 == 0 else cols - 1 - i, row))
    return out


def _corridor(k: int, a: RoomSpec, b: RoomSpec) -> CorridorSpec:
    """A straight corridor from room *a*'s wall to the adjacent room *b*'s, in *a*'s look."""
    hw = ROOM_W / 2
    dx, dy = b.center_x - a.center_x, b.center_y - a.center_y
    if abs(dx) > abs(dy):
        s = 1.0 if dx > 0 else -1.0
        ends = (a.center_x + s * hw, a.center_y, b.center_x - s * hw, b.center_y)
        sides = ("E", "W") if s > 0 else ("W", "E")
    else:
        s = 1.0 if dy > 0 else -1.0
        ends = (a.center_x, a.center_y + s * hw, b.center_x, b.center_y - s * hw)
        sides = ("N", "S") if s > 0 else ("S", "N")
    a.open_walls.append(sides[0])
    b.open_walls.append(sides[1])
    return CorridorSpec(f"corr_{k}", *ends, width=COR_W, height=COR_H,
                        floor_material=a.floor_material, wall_material=a.wall_material,
                        ceiling_material=a.ceiling_material, from_room=a.id, to_room=b.id)


def build_spec(entries: Sequence[Entry], name: str = "material_test",
               seed: int = 431) -> ZoneSpec:
    """The zone of *entries*, a room each in layout order (module docstring)."""
    if not entries:
        raise ValueError("no materials to show: the filter kept nothing")
    spec = ZoneSpec(name=name, zone_type="dungeon", seed=seed, decor="none")
    rooms: List[RoomSpec] = []
    for e, (col, row) in zip(entries, grid(len(entries))):
        rooms.append(RoomSpec(e.key, col * PITCH, -row * PITCH, 0.0, ROOM_W, ROOM_W, ROOM_H,
                              role="entrance" if not rooms else "standard",
                              graph_depth=len(rooms), semantic_type=e.kind,
                              room_theme=e.themes[0] if e.themes else ""))
    spec.rooms = rooms
    # Each room's look first: a corridor wears the look of the room it leaves.
    for e, room in zip(entries, rooms):
        KINDS[e.kind].dress(spec, room, e)
    spec.corridors = [_corridor(k, a, b) for k, (a, b) in enumerate(zip(rooms, rooms[1:]))]
    for e, room in zip(entries, rooms):
        into = [c for c in spec.corridors if c.to_room == room.id]
        out = [c for c in spec.corridors if c.from_room == room.id]
        KINDS[e.kind].furnish(spec, room, e, into + out)
    for k, room in enumerate(rooms):
        spec.lights.append(LightSpec(f"light_{k}", room.center_x, room.center_y,
                                     room.height - LIGHT_DROP, *LIGHT_RGB,
                                     radius=max(ROOM_W * 1.2, room.height * 1.4)))
    first = rooms[0]
    spec.safe_point = (first.center_x, first.center_y, first.floor_z + SAFE_LIFT)
    return spec


# ---------------------------------------------------------------------------
# Swatches: where each material is cut out for the gallery (step 431 task 4)
# ---------------------------------------------------------------------------

#: A swatch's size (u): a wall panel 4 H wide and 2 H tall, a floor or ceiling patch 4 H
#: square, at a human's H; how far it stands in from a wall's end (clear of any door).
SWATCH_W, SWATCH_H, SWATCH_IN = 24.0, 12.0, 4.0
#: How thick a cut is either side of its surface (u).
SWATCH_T = 0.5

#: The turn that brings a face whose normal is the key to face -Y (the gallery's camera
#: looks along +Y), rows of a 3 x 3 matrix. A wall keeps Z up; a floor and a ceiling are
#: stood up with the room's +Y (floor) or -Y (ceiling) up.
FACE_TURNS: Dict[Tuple[int, int, int], Tuple[Tuple[float, ...], ...]] = {
    (0, -1, 0): ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    (0, 1, 0): ((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
    (-1, 0, 0): ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
    (1, 0, 0): ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
    (0, 0, 1): ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
    (0, 0, -1): ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
}


@dataclass(frozen=True)
class Swatch:
    """One material's swatch: the box (x0, y0, z0, x1, y1, z1) its faces are clipped to,
    the normal a kept face looks along, the room it is cut from and what it is (``wall``,
    ``floor``, ``ceiling`` or ``frame``)."""
    material: str
    surface: str
    room: str
    box: Tuple[float, float, float, float, float, float]
    normal: Tuple[int, int, int]

    @property
    def turn(self):
        return FACE_TURNS[self.normal]


def _wall_swatch(room: RoomSpec, name: str) -> Swatch:
    """A panel of *room*'s wall on a side no corridor opens (else the first side), at one
    end, so no doorway cuts it: the panel faces into the room."""
    (x0, y0, z0), (x1, y1, _) = room.bounds
    side = next((s for s in "NSEW" if s not in room.open_walls), "N")
    h0, h1 = z0, z0 + SWATCH_H
    if side in "NS":
        y = y1 if side == "N" else y0
        a = x0 + SWATCH_IN
        box = (a, y - SWATCH_T, h0, a + SWATCH_W, y + SWATCH_T, h1)
        normal = (0, -1, 0) if side == "N" else (0, 1, 0)
    else:
        x = x1 if side == "E" else x0
        a = y0 + SWATCH_IN
        box = (x - SWATCH_T, a, h0, x + SWATCH_T, a + SWATCH_W, h1)
        normal = (-1, 0, 0) if side == "E" else (1, 0, 0)
    return Swatch(name, "wall", room.id, box, normal)


def _flat_swatch(room: RoomSpec, name: str, surface: str) -> Swatch:
    z = room.floor_z + (room.height if surface == "ceiling" else 0.0)
    h = SWATCH_W / 2
    box = (room.center_x - h, room.center_y - h, z - SWATCH_T,
           room.center_x + h, room.center_y + h, z + SWATCH_T)
    return Swatch(name, surface, room.id, box, (0, 0, 1) if surface == "floor" else (0, 0, -1))


def _frame_swatch(cor: CorridorSpec, room_id: str) -> Swatch:
    """A frame seen down its corridor from the side away from its room's door: its jambs'
    and lintel's front faces."""
    t = cor.transition
    reach = t.depth + 1.0
    hw = cor.width / 2 + 1.0
    at, mid = ((t.x, (cor.from_x + cor.to_x) / 2) if t.along_x
               else (t.y, (cor.from_y + cor.to_y) / 2))
    toward = 1 if at > mid else -1          # the frame's way from the corridor's middle
    if t.along_x:
        box = (t.x - reach, t.y - hw, t.z - 1.0, t.x + reach, t.y + hw, t.z + cor.height + 1.0)
        normal = (-toward, 0, 0)
    else:
        box = (t.x - hw, t.y - reach, t.z - 1.0, t.x + hw, t.y + reach, t.z + cor.height + 1.0)
        normal = (0, -toward, 0)
    return Swatch(t.material, "frame", room_id, box, normal)


def swatches(spec: ZoneSpec) -> List[Swatch]:
    """One swatch per material of *spec*, in room order: each room's wall, floor and ceiling
    the first time a room shows it, and each frame."""
    out: List[Swatch] = []
    seen = set()
    frames = {c.transition.material: c for c in spec.corridors
              if c.transition is not None and c.transition.form == "frame"}
    for room in spec.rooms:
        for surface in SURFACES:
            name = getattr(room, f"{surface}_material")
            if name in seen:
                continue
            seen.add(name)
            out.append(_wall_swatch(room, name) if surface == "wall"
                       else _flat_swatch(room, name, surface))
        for name, cor in frames.items():
            if room.id in (cor.from_room, cor.to_room) and name not in seen and                     room.id == _framed_room(cor):
                seen.add(name)
                out.append(_frame_swatch(cor, room.id))
    return out


def _framed_room(cor: CorridorSpec) -> str:
    """The room whose door a corridor's frame stands at (the nearer end)."""
    t = cor.transition
    a = (cor.from_x, cor.from_y)
    b = (cor.to_x, cor.to_y)
    da = math.hypot(t.x - a[0], t.y - a[1])
    db = math.hypot(t.x - b[0], t.y - b[1])
    return cor.from_room if da < db else cor.to_room


def expected_materials(entries: Sequence[Entry]) -> List[str]:
    """Every Material_Name the zone of *entries* is made of: their own, and nothing else."""
    return sorted({m for e in entries for m in e.materials})
