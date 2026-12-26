"""
analyzer/look_faults.py
-----------------------
The counts of the blind look (roadmap step 498): how often a built dungeon has each kind of
fault the first look's judges named and a checker found real
(``docs/acceptance/RESULTS-2026-12-25-blind.md``), so a fix can be seen to work, and to last.

    counts = count_zone("output/blind/<run>/zones/<theme>/<zone>/v1/<zone>.eqg")

The counts are for people to read: they are no gate and refuse no build. Each follows the rule
of the first look, so that two looks' numbers compare; a rule that names materials names those
of that look, and a new material is counted nowhere until it is added here. A count is of the
mesh and its spec only: placed models (ladders, doors, props) are not looked at.
"""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from analyzer import still
from generators.shapes.doors import _corridor_openings
from generators.textures.brief import carving, collect
from generators.zone_spec import RoomSpec, ZoneSpec

#: Floors and roofs laid in slabs or panels, which should lie flat.
LAID_FLOORS = frozenset((
    "dungeon_floor", "lava_floor", "water_floor", "ice_floor", "fortress_floor", "temple_floor",
    "tomb_floor", "wizard_lair_floor", "dungeon_floor_covered_rubble", "tomb_floor_covered_rubble"))
LAID_ROOFS = frozenset((
    "water_ceiling", "fortress_ceiling", "temple_ceiling", "tomb_ceiling", "wizard_lair_ceiling"))
#: Walls laid in brick (the ossuary's shelves and wet stone among them, which are laid in
#: courses too), and in set stones: a doorway in one should have a frame.
BRICK_WALLS = frozenset((
    "dungeon_wall", "fortress_wall", "temple_wall", "tomb_wall", "wizard_lair_wall",
    "craft_ossuary_shelves_wall", "water_wall"))
STONE_WALLS = frozenset(("temple_rock_wall", "tomb_rock_wall"))
#: Walls of natural rock or ice.
NATURAL_WALLS = frozenset((
    "dungeon_rock_wall", "cave_wall", "ice_wall", "lava_wall", "water_rock_wall"))
#: Laid roofs in panels: how many panels lie along one repeat of the picture, which is this long.
ROOF_PANELS = {"fortress_ceiling": 1, "wizard_lair_ceiling": 4, "temple_ceiling": 1,
               "tomb_ceiling": 1}
ROOF_REPEAT = 28.0
#: A material whose name holds one of these is a doorway's frame.
_FRAME_WORDS = ("doorframe", "doorway", "trimsheet")


@dataclass(frozen=True)
class Faces:
    """A built zone, loaded once, with what several counts ask of its faces."""

    zone: still.Zone
    spec: ZoneSpec
    name: np.ndarray                    # (F,) the material's name
    centre: np.ndarray                  # (F, 3)
    normal: np.ndarray                  # (F, 3) the unit normal, out of the front
    area: np.ndarray                    # (F,)
    liquid: np.ndarray                  # (F,) bool
    rooms: Dict[str, np.ndarray]        # a room's id -> the indices of its faces

    @classmethod
    def of(cls, zone: still.Zone, spec: ZoneSpec) -> "Faces":
        """A face is a room's when its middle is inside the room's walls in plan (those on
        the walls' own planes too) and no lower than 1 under its floor or higher than 3 over
        its height."""
        corners = zone.corners
        centre = corners.mean(axis=1)
        area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0],
                                       corners[:, 2] - corners[:, 0]), axis=1) / 2
        rooms = {}
        for room in spec.rooms:
            (x0, y0, z0), (x1, y1, z1) = room.bounds
            low, high = (x0 - 0.5, y0 - 0.5, z0 - 1.0), (x1 + 0.5, y1 + 0.5, z1 + 3.0)
            rooms[room.id] = np.nonzero(((centre > low) & (centre < high)).all(axis=1))[0]
        return cls(zone, spec, np.array(zone.names)[zone.material], centre, zone.facing, area,
                   zone.liquid, rooms)

    def named(self, names: Sequence[str]) -> np.ndarray:
        """(F,) whether each face wears one of the materials ``names``."""
        return np.isin(self.name, list(names))


def load(eqg: str | Path) -> Faces:
    """The zone at ``eqg``, with the spec saved beside it."""
    path = Path(eqg)
    return Faces.of(still.load(path), ZoneSpec.load(path.with_suffix(".spec.json")))


@dataclass(frozen=True)
class Count:
    """How many were found and, where the kind has a whole they are part of, out of how many."""

    found: int
    of: Optional[int] = None

    def __add__(self, other: "Count") -> "Count":
        of = None if self.of is None else self.of + other.of
        return Count(self.found + other.found, of)

    def __str__(self) -> str:
        return str(self.found) if self.of is None else f"{self.found}/{self.of}"


# Bent stone
# ---------------------------------------------------------------------------

def _bent_rooms(faces: Faces, surface: np.ndarray) -> int:
    """Rooms where over a twentieth of the ``surface`` faces (by area, of at least 200 square
    units) tilts more than 4 degrees."""
    tilted = np.abs(faces.normal[:, 2]) < math.cos(math.radians(4))
    bent = 0
    for mine in faces.rooms.values():
        mine = mine[surface[mine]]
        whole = faces.area[mine].sum()
        bent += bool(whole >= 200 and faces.area[mine[tilted[mine]]].sum() > 0.05 * whole)
    return bent


def bent_floors(faces: Faces) -> Count:
    """Rooms whose laid floor is bent. Leaves out floors with under 200 square units of laid
    picture in the room, and passages."""
    return Count(_bent_rooms(faces, faces.named(LAID_FLOORS) & (faces.normal[:, 2] > 0.5)))


def bent_roofs(faces: Faces) -> Count:
    """Rooms whose laid roof is bent. Leaves out what :func:`bent_floors` leaves out."""
    return Count(_bent_rooms(faces, faces.named(LAID_ROOFS) & (faces.normal[:, 2] < -0.35)))


# Doorways
# ---------------------------------------------------------------------------

def wall_sills(faces: Faces) -> Count:
    """Doorway floors in a wall's picture that a player sees underfoot, of all doorways (two
    a passage). A doorway's floor is the flat faces at a passage's end; it counts when there
    are 8 square units of wall picture among them and, looking down on them, the wall picture
    is the face on top over more than 0.6 of their area. A threshold in the frame's own stone
    (``*_doorframe_wall``) is no strip of wall, so those faces are not counted (S-494-Req-2)."""
    wall = np.char.endswith(faces.name, "_wall") & ~np.char.endswith(faces.name, "_doorframe_wall")
    flat_wall = wall & (faces.normal[:, 2] > 0.8) & ~faces.liquid
    walls, others = faces.zone.keep(wall), faces.zone.keep(~wall)
    down = np.array([0.0, 0.0, -1.0])

    def on_top(face: int) -> bool:
        above = faces.centre[face] + (0.0, 0.0, 3.0)
        first = still.cast(walls, above, down)[0]
        return math.isfinite(first) and first <= still.cast(others, above, down)[0]

    seen = 0
    for corridor in faces.spec.corridors:
        for end in ("from", "to"):
            x, y, z = (getattr(corridor, f"{end}_{axis}") for axis in "xyz")
            near = (np.hypot(faces.centre[:, 0] - x, faces.centre[:, 1] - y)
                    < corridor.width / 2 + 3)
            sill = np.nonzero(flat_wall & near & (np.abs(faces.centre[:, 2] - z) < 1.2))[0]
            whole = faces.area[sill].sum()
            if whole < 8:
                continue
            seen += sum(faces.area[k] for k in sill if on_top(k)) > 0.6 * whole
    return Count(int(seen), 2 * len(faces.spec.corridors))


def _unframed(faces: Faces, walls: frozenset) -> int:
    """Doorways of rooms whose wall is one of ``walls`` with no frame: 20 square units or
    less of upright frame faces beside the opening, under its top."""
    frame = np.zeros(len(faces.name), dtype=bool)
    for word in _FRAME_WORDS:
        frame |= np.char.find(faces.name, word) >= 0
    upright = frame & (np.abs(faces.normal[:, 2]) < 0.5)
    bare = 0
    for room in faces.spec.rooms:
        if room.wall_material not in walls:
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        for _cor, _end, side, c0, c1, top, floor in _corridor_openings(room, faces.spec):
            across = 0 if side in "EW" else 1
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            along, height = faces.centre[:, 1 - across], faces.centre[:, 2]
            jambs = (upright & (np.abs(faces.centre[:, across] - plane) < 3)
                     & (along > c0 - 5) & (along < c1 + 5)
                     & (height > floor - 1) & (height < top - 1))
            bare += bool(faces.area[jambs].sum() <= 20)
    return bare


def unframed_brick(faces: Faces) -> Count:
    """Doorways in a brick wall with no frame. Leaves out a doorway with stones up its sides
    and none across the top, which counts as framed."""
    return Count(_unframed(faces, BRICK_WALLS))


def unframed_stones(faces: Faces) -> Count:
    """Doorways in a wall of set stones with no frame. Leaves out what :func:`unframed_brick`
    leaves out."""
    return Count(_unframed(faces, STONE_WALLS))


# Sides of cuts
# ---------------------------------------------------------------------------

def _upright_edges(faces: Faces) -> Dict[Tuple[int, int], list]:
    """The upright sides, over 1 unit tall, of the upright faces in a floor's picture, by
    where they stand in plan (to a tenth): each (face, bottom z, top z, uv at the bottom,
    uv at the top, the way in plan from the side to the face's third corner)."""
    zone = faces.zone
    floor_picture = ((np.char.find(faces.name, "_floor") >= 0)
                     & ~np.char.startswith(faces.name, "doorway"))
    edges: Dict[Tuple[int, int], list] = defaultdict(list)
    for face in np.nonzero(floor_picture & (np.abs(faces.normal[:, 2]) < 0.02) & ~faces.liquid)[0]:
        corners, uv = zone.corners[face], zone.uv[face]
        for a in range(3):
            b = (a + 1) % 3
            if (np.hypot(*(corners[a, :2] - corners[b, :2])) < 0.02
                    and abs(corners[a, 2] - corners[b, 2]) > 1):
                low, high = (a, b) if corners[a, 2] < corners[b, 2] else (b, a)
                spot = (round(corners[a, 0] * 10), round(corners[a, 1] * 10))
                edges[spot].append((face, corners[low, 2], corners[high, 2], uv[low], uv[high],
                                    corners[3 - a - b, :2] - corners[a, :2]))
    return edges


def _picture_jumps(one: tuple, other: tuple) -> float:
    """How far apart, in repeats and at most half of one, two faces' pictures are halfway up
    the stretch of edge they share."""
    height = max(one[1], other[1]) + (min(one[2], other[2]) - max(one[1], other[1])) / 2

    def at(edge: tuple) -> np.ndarray:
        _, low, high, uv_low, uv_high, _ = edge
        return uv_low + (uv_high - uv_low) * (height - low) / (high - low)

    apart = at(one) - at(other)
    return float(np.abs(apart - np.round(apart)).max())


def cut_breaks(faces: Faces) -> Count:
    """Breaks in the picture between upright faces of a cut (the sides of a pit, pool or
    step, in the floor's picture), of all their joints. A joint is an upright edge two faces
    of one material share over 2 units or more, running on or bending up to 100 degrees; it
    breaks when the picture jumps over 0.03 of a repeat, sideways or up. Leaves out liquids'
    edges, doorways' pictures and cuts in a wall's picture."""
    joints = breaks = 0
    for edges in _upright_edges(faces).values():
        for x, one in enumerate(edges):
            for other in edges[:x]:
                if (min(one[2], other[2]) - max(one[1], other[1]) < 2
                        or one[5] @ other[5] >= 0       # both on one side of the edge
                        or faces.name[one[0]] != faces.name[other[0]]
                        or faces.normal[one[0]] @ faces.normal[other[0]]
                        < math.cos(math.radians(100))):
                    continue
                joints += 1
                breaks += _picture_jumps(one, other) > 0.03
    return Count(int(breaks), joints)


# Roof panels
# ---------------------------------------------------------------------------

def _starts_off_the_wall(faces: Faces, room: RoomSpec, face: int, panels: int) -> bool:
    """Whether the panel grid of the flat roof face ``face``, carried to the room's two
    opposite corners, misses a panel's edge there by 0.03 of a panel or more."""
    plan = np.column_stack([faces.zone.corners[face, :, :2], np.ones(3)])
    uv_of_plan = np.linalg.lstsq(plan, faces.zone.uv[face], rcond=None)[0]
    (x0, y0, _), (x1, y1, _) = room.bounds
    for x, y in ((x0, y0), (x1, y1)):
        panel = np.array([x, y, 1.0]) @ uv_of_plan * panels
        if np.abs(panel - np.round(panel)).max() >= 0.03:
            return True
    return False


def shifted_roofs(faces: Faces) -> Count:
    """Laid roofs that would fit whole panels and don't start on a wall: built rooms whose two
    sides are each a whole number of panels, within 0.02, with a flat roof in panels whose
    grid does not start on the walls. Reads one face of each roof. Leaves out rooms that
    can't fit whole panels."""
    records = (faces.spec.layout or {}).get("rooms", {})
    flat_down = faces.normal[:, 2] < -0.99
    shifted = 0
    for room in faces.spec.rooms:
        if (records.get(room.id) or {}).get("style") != "built":
            continue
        mine = faces.rooms[room.id]
        for material, panels in ROOF_PANELS.items():
            roof = mine[flat_down[mine] & (faces.name[mine] == material)]
            sides = np.array([room.width, room.depth]) * panels / ROOF_REPEAT
            if len(roof) and (np.abs(sides - np.round(sides)) < 0.02).all():
                shifted += _starts_off_the_wall(faces, room, int(roof[0]), panels)
    return Count(shifted)


# Carved panels
# ---------------------------------------------------------------------------

def _carved_areas(faces: Faces) -> Dict[str, np.ndarray]:
    """Each carved panel material of the zone -> where the artist's brief puts its carving,
    ((u0, v0), (u1, v1)) in repeats."""
    wanted = {name: material for name, material in faces.spec.materials.items()
              if name.endswith("_panel_wall") and name in faces.zone.names}
    areas = {}
    for entry in collect([replace(faces.spec, materials=wanted)]):
        area = carving(entry)
        if area is not None:
            areas[entry.name] = np.array(area).reshape(2, 2) / 256
    return areas


def _panels(faces: Faces, material: str) -> List[list]:
    """The faces of each panel of ``material``: those on one plane in one repeat of the
    picture."""
    panels: Dict[tuple, list] = defaultdict(list)
    for face in np.nonzero(faces.name == material)[0]:
        normal = faces.normal[face]
        key = (tuple(normal[:2].round(2)), round(float(faces.zone.corners[face, 0] @ normal), 1),
               tuple(np.floor(faces.zone.uv[face].mean(axis=0) + 1e-6).astype(int)))
        panels[key].append(face)
    return list(panels.values())


def missed_carvings(faces: Faces) -> Count:
    """Carved panels whose shown part misses the carving, of all carved panels: a side of the
    part of the picture the panel shows is over 0.02 of a repeat from that side of the
    carving the artist's brief names. Leaves out friezes."""
    missed = total = 0
    for material, carved in _carved_areas(faces).items():
        for panel in _panels(faces, material):
            uv = faces.zone.uv[panel].reshape(-1, 2)
            shown = np.array([uv.min(axis=0), uv.max(axis=0)]) - np.floor(uv.min(axis=0) + 1e-6)
            total += 1
            missed += bool((np.abs(shown - carved) > 0.02).any())
    return Count(missed, total)


# Roofs of another rock
# ---------------------------------------------------------------------------

def _main_picture(faces: Faces, chosen: np.ndarray) -> Optional[str]:
    """The material covering the most area of the faces ``chosen``."""
    areas: Dict[str, float] = defaultdict(float)
    for face in chosen:
        areas[str(faces.name[face])] += faces.area[face]
    return max(areas, key=areas.get) if areas else None


def foreign_roofs(faces: Faces) -> Count:
    """Rooms with a natural wall under a roof of another rock: the picture on most of the
    walls is natural rock or ice, and the one on most of the roof is not that set's ceiling.
    Leaves out rooms with laid walls, and passages."""
    wall = (np.abs(faces.normal[:, 2]) < 0.3) & ~np.char.endswith(faces.name, "floor")
    roof = faces.normal[:, 2] < -0.35
    foreign = 0
    for mine in faces.rooms.values():
        mine = mine[~faces.liquid[mine]]
        walls, roofs = (_main_picture(faces, mine[part[mine]]) for part in (wall, roof))
        if walls in NATURAL_WALLS and roofs is not None:
            foreign += roofs != walls[:-len("_wall")] + "_ceiling"
    return Count(foreign)


# Boulders
# ---------------------------------------------------------------------------

def _near_plan(points: np.ndarray, plan: np.ndarray, margin: float) -> np.ndarray:
    """(N,) whether each point (N, 2) is inside the polygon ``plan`` or within ``margin``
    of its outline."""
    start, end = plan, np.roll(plan, -1, axis=0)
    side = end - start
    from_start = points[:, None] - start                                # (N, sides, 2)
    share = np.clip((from_start * side).sum(axis=2) / np.maximum((side ** 2).sum(axis=1), 1e-9),
                    0, 1)
    close = np.linalg.norm(from_start - share[..., None] * side, axis=2).min(axis=1) <= margin
    spans = (start[:, 1] > points[:, None, 1]) != (end[:, 1] > points[:, None, 1])
    rise = np.where(side[:, 1] == 0, 1.0, side[:, 1])
    cross = start[:, 0] + from_start[..., 1] * side[:, 0] / rise
    inside = (spans & (points[:, None, 0] < cross)).sum(axis=1) % 2 == 1
    return inside | close


def _is_square(faces: Faces, room: RoomSpec, mine: np.ndarray, height: float) -> bool:
    """Whether the boulder of the faces ``mine`` has upright sides and a flat top."""
    steep = np.abs(faces.normal[mine, 2]) < 0.7
    sides = mine[steep]
    upright = sides[np.abs(faces.normal[sides, 2]) < 0.05]
    top = mine[(faces.normal[mine, 2] >= 0.7)
               & (faces.centre[mine, 2] > room.floor_z + height / 2)]
    if not len(sides) or not len(top):
        return False
    return bool(faces.area[upright].sum() >= 0.9 * faces.area[sides].sum()
                and np.ptp(faces.zone.corners[top, :, 2]) <= 0.05)


def square_boulders(faces: Faces) -> Count:
    """Boulders cut as square blocks, of all boulders: at least 0.9 of the area of the sides
    is upright (the normal's z under 0.05) and the faces on top are all at one height, to
    0.05. A boulder's faces are those in or within 0.6 of its footprint, from the room's
    floor to 1 over its height."""
    total = square = 0
    for room in faces.spec.rooms:
        for feature in room.features or []:
            if feature.kind != "boulder":
                continue
            height = faces.centre[:, 2] - room.floor_z
            reach = feature.height or room.height
            mine = np.nonzero((height > 0) & (height < reach + 1) & ~faces.liquid)[0]
            plan = np.array(feature.plan, dtype=float)[:, :2]
            mine = mine[_near_plan(faces.centre[mine, :2], plan, 0.6)]
            total += 1
            square += _is_square(faces, room, mine, reach)
    return Count(square, total)


# All of them
# ---------------------------------------------------------------------------

#: Each count: its column's heading, what a row's number is of, and the function.
COUNTS: Tuple[Tuple[str, str, Callable[[Faces], Count]], ...] = (
    ("Bent floors", "rooms with a laid floor that is bent", bent_floors),
    ("Bent roofs", "rooms with a laid roof that is bent", bent_roofs),
    ("Sills", "doorway floors in a wall's picture, a frame's threshold aside, seen underfoot, of all doorways",
     wall_sills),
    ("Bare brick", "doorways in a brick wall with no frame", unframed_brick),
    ("Bare stones", "doorways in a wall of set stones with no frame", unframed_stones),
    ("Cut breaks", "breaks in the picture at the joints of a cut's sides, of all joints",
     cut_breaks),
    ("Shifted roofs", "laid roofs that would fit whole panels and don't start on a wall",
     shifted_roofs),
    ("Carvings", "carved panels that miss the carving, of all carved panels", missed_carvings),
    ("Other rock", "rooms with a natural wall under a roof of another rock", foreign_roofs),
    ("Square boulders", "boulders with upright sides and a flat top, of all boulders",
     square_boulders),
)


def count_zone(eqg: str | Path) -> List[Count]:
    """Every count of :data:`COUNTS`, in that order, for the zone at ``eqg``."""
    faces = load(eqg)
    return [count(faces) for _, _, count in COUNTS]
