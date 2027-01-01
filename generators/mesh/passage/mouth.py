"""The mouth: a modifier per end.

Its functions: ``_corridor_mouths``, ``_room_mouths``, ``_room_flares``, ``_flared_door``,
``_close_mouth``, ``_leg_mouthed``, ``close_mouths`` and ``flared_mouths`` (task 5).

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.

**The mouth of a passage dug in bare rock** (S-505-Req-2): the cave going on, not a hole in a
wall.

The passage's sides run up to the room's roof. Its own roof goes level a few units in
(``SOFFIT``), so each jamb keeps a width to its head, and then slopes down to the passage's
height ``depth`` behind the wall; where that slope is upright it wears the wall's picture. One
jamb runs out further along the wall than the other, and the room's own rock and light go a few
units in before the passage's dark rock starts. No mouth stands more than ``MOST_OVER`` over its
passage: a tall room gets a level head there, under its roof, in place of the open roof
(S-506-Req-2, S-507-Req-3). A mouth that can't run a jamb out is never a square hole: where
the room's wall stands over it, both its top corners are cut off, as a doorway's are.

Its parts, in the order a build uses them:

- :func:`plan_mouth` says a mouth's shape from the spec alone, or that the doorway can't take it.
  ``geometry.room_mouths`` asks it, so the room's wall, the passage and the walk gate agree.
- :func:`end_leg` and :func:`end_strip` stop a rough leg, or a winding one, ``depth`` behind the
  wall and note where it stopped.
- :func:`lay_rock_mouth` lays the room's wall round the mouth and the faces from it back to the passage.
  Where the passage couldn't stop, it lays the wall round the doorway as it was before.

A place in the wall's plane is ``(s, z)``: ``s`` along the wall in the world's units, ``z`` over
the room's floor. ``depth`` is how far behind the plane a point is, into the passage.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import TYPE_CHECKING, List, Optional, Tuple

from ..context import NO_PASSAGE

if TYPE_CHECKING:
    from ...zone_spec import CorridorSpec, RoomSpec, ZoneSpec


def _close_mouth(mb, axis: int, plane: float, lo: float, hi: float, _depth: float, head: float,
                 inward: float, c0: float, c1: float, floor: float, top: float, wall_mat: int) -> None:
    """The room's wall back across a mouth that didn't splay (``_corridor_mouths``): beside
    the door and over its head, on the wall plane, facing into the room."""
    normal = (inward, 0.0, 0.0) if axis == 0 else (0.0, inward, 0.0)
    scale = mb._uv_scale[wall_mat]

    def pt(a, z):
        return (plane, a, z) if axis == 0 else (a, plane, z)

    # The texture carries on the room's wall run on this plane (``add_outline_room``): the
    # wall's edge holding the door's middle. Without one, world-aligned as ``add_quad``
    # lays a wall, ``u`` growing to the right of a viewer facing into the room (step 439:
    # it counted along the plane's axis whichever way the wall faced, so half the mouths
    # were mirrored against the wall round them, and a shaped room's run was ignored).
    mid = (c0 + c1) / 2
    edge = next((e for e in mb.ctx.plane_runs.get((axis, round(plane, 3), inward), ())
                 if min(e[0], e[1]) - 1e-6 <= mid <= max(e[0], e[1]) + 1e-6
                 and e[3] < top + head and e[4] > floor), None)
    right = inward if axis == 0 else -inward

    def u_at(a):
        if edge is None:
            return right * a * scale
        ea, eb, along = edge[:3]
        return -(along + (a - ea) * (1.0 if eb >= ea else -1.0)) * scale

    for a0, a1, z0, z1 in ((c0 - lo, c0, floor, top + head), (c1, c1 + hi, floor, top + head),
                           (c0, c1, top, top + head)):
        if a1 - a0 < 1e-6 or z1 - z0 < 1e-6:
            continue
        corners = [pt(a0, z0), pt(a0, z1), pt(a1, z1), pt(a1, z0)]
        # Wound to face into the room.
        e1 = [corners[1][k] - corners[0][k] for k in range(3)]
        e2 = [corners[2][k] - corners[0][k] for k in range(3)]
        n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        if n[0] * normal[0] + n[1] * normal[1] + n[2] * normal[2] < 0:
            corners = corners[::-1]
        mb._add_face(corners, [(u_at(c[1 - axis]), -c[2] * scale) for c in corners], normal, wall_mat)


def _room_mouths(mb, room: RoomSpec, spec: ZoneSpec):
    """``room_mouths`` of ``room``, once per build."""
    from ...geometry import room_mouths
    key = (id(spec), room.id)
    if key not in mb.ctx.mouth_cache:
        mb.ctx.mouth_cache[key] = room_mouths(room, spec)
    return mb.ctx.mouth_cache[key]


def _flared_door(mb, cor: CorridorSpec, spec: ZoneSpec, key) -> bool:
    """Whether ``cor``'s door on the plane ``key`` (``(axis, plane)``) is a raced one cut
    wider than the corridor (``door_flares``)."""
    for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
        room = next((r for r in spec.rooms if r.id == rid), None)
        if room is None or (cor.id, end) not in mb._room_flares(room, spec):
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        if key in ((0, x0), (0, x1), (1, y0), (1, y1)):
            return True
    return False


def _room_flares(mb, room: RoomSpec, spec: ZoneSpec):
    """``door_flares`` of ``room``, once per build."""
    from ...geometry import door_flares
    key = (id(spec), room.id, "flares")
    if key not in mb.ctx.mouth_cache:
        mb.ctx.mouth_cache[key] = door_flares(room, spec)
    return mb.ctx.mouth_cache[key]


def _corridor_mouths(mb, cor: CorridorSpec, spec: ZoneSpec):
    """``cor``'s splayed mouths (``room_mouths``, S-392-Req-1): ``(axis, plane)`` of each
    door -> ``(lo, hi, depth, head, inward, c0, c1, floor, top, the room's wall material)``."""
    from ...geometry import _corridor_openings
    out = {}
    rooms = {r.id: r for r in spec.rooms}
    for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
        room = rooms.get(rid)
        if room is None:
            continue
        m = mb._room_mouths(room, spec).get((cor.id, end))
        if m is None:
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        for _c, e, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
            if e != end:
                continue
            axis = 0 if side in "EW" else 1
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            rest = (-1.0 if side in "EN" else 1.0, c0, c1, floor, top,
                    mb.material_id(spec.materials[room.wall_material]))
            if not isinstance(m, RockMouth):
                out[(axis, plane)] = (*m, *rest)
                continue
            # A cave's mouth: a leg that can't stop for it is built to the door's old mouth.
            old = m.today or (0.0, 0.0, m.plan.depth, 0.0)
            out[(axis, plane)] = Entry((*old, *rest), Site(m.plan, room, m.today, floor, top))
    return out


def _leg_mouthed(mb, x0, y0, x1, y1, along_x, passage=None) -> bool:
    """Whether a door at either end of the leg (x0, y0)..(x1, y1) has a mouth to splay
    (``_corridor_mouths``)."""
    if passage is None:
        passage = NO_PASSAGE
    mouths = passage.mouths
    if not mouths:
        return False
    axis = 0 if along_x else 1
    a, b = (x0, y0)[axis], (x1, y1)[axis]
    cross = y0 if along_x else x0
    return any(p is not None and (axis, p) in mouths
               for p in (mb._door_runout(axis, cross, a, b, passage=passage),
                         mb._door_runout(axis, cross, b, a, passage=passage)))


def close_mouths(mb, passage=None) -> None:
    """Each of the corridor's mouths that didn't splay (``passage.mouths`` not in
    ``passage.mouths_done``), closed on the room's wall plane (``_close_mouth``). A cave's
    mouth is laid here, the room's wall round it (``lay_rock_mouth``)."""
    if passage is None:
        passage = NO_PASSAGE
    for key, mouth in passage.mouths.items():
        if isinstance(mouth, Entry):
            lay_rock_mouth(mb, *passage.steps_of, mouth.site, key in passage.mouths_done)
        elif key not in passage.mouths_done:
            mb._close_mouth(*key, *mouth)


def flared_mouths(mb, cor: CorridorSpec, spec: ZoneSpec, passage=None) -> dict:
    """The corridor's splayed raced doors (``_flared_door``): ``(axis, plane)`` -> the mouth's
    ``(lo, hi)``, for ``_trim_door_ends``."""
    if passage is None:
        passage = NO_PASSAGE
    return {key: mouth[:2] for key, mouth in passage.mouths.items()
            if key in passage.mouths_done and mb._flared_door(cor, spec, key)}


# A cave's mouth
# ---------------------------------------------------------------------------

#: How deep a mouth runs back before it is the passage's own section (u).
DEPTH = (10.0, 15.0)
#: The shallowest mouth worth building (u).
LEAST_DEPTH = 4.0
#: The stretch of passage two mouths on one straight leg leave between them (u).
PLAIN_LEFT = 4.0
#: A winding strip keeps no section nearer than this to where a mouth stops it (u).
SECTION_APART = 1.0
#: How far the long jamb and the short one run out along the wall (u).
LONG_JAMB, SHORT_JAMB = (6.0, 9.0), (1.0, 3.0)
#: A flare is built only where one jamb can run out this far (u).
LEAST_FLARE = 3.0
#: How much of the long jamb's flare it loses by the time it reaches the roof.
LONG_LEAN = (0.0, 0.3)
#: A room up to this many passage heights is opened to its roof; a taller one gets a gap.
OPEN_UP_TO = 2.2
#: A mouth's head stands at most this much over its passage's roof (u). Higher, it leaves a
#: tall niche over a small door.
MOST_OVER = 8.0
#: A head brought down leaves no less wall than this over it, up to the roof (u): a thinner
#: strip is a stray line across the ceiling.
LEAST_STRIP = 1.2
#: A gap's level head, as a share of the way from its least height to its most.
GAP_HEAD = (0.5, 0.9)
#: A gap stands at least this much over the passage's head (u) ...
LEAST_GAP = 4.0
#: ... and this far under the room's roof (u).
UNDER_ROOF = 3.0
#: A mouth is worth building only with this much room over the passage's head (u).
LEAST_OVER_HEAD = 2.0
#: How far the mouth's roof stays level at its head's height before it slopes down (u). It is
#: the width a jamb keeps to its head; without it the jamb runs to a point there.
SOFFIT = 2.5
#: A face of the mouth's roof with a normal less upright than this (its z) stands within 30
#: degrees of plumb: it reads as wall, and wears the wall's picture.
UPRIGHT_NZ = 0.5
#: How far the room's rock and light go into the mouth (u).
LIGHT = (6.0, 8.0)
#: What a mouth leaves of the wall before the wall's end (u).
CORNER_CLEAR = 1.0
#: A mouth stops this short of a seam, and of a frame or breach, across its passage (u).
SEAM_CLEAR, STONE_CLEAR = 2.0, 6.0
#: How much narrower or wider than its size the picture along a mouth's side may be drawn.
SIDE_WIDTH = (0.75, 1.3)
#: A floor that climbs in the mouth is laid in pieces that each rise no more than this (u).
MOST_RISE = 2.5

UP = (0.0, 0.0, 1.0)


@dataclass(frozen=True)
class Plan:
    """A mouth's shape. ``c0`` to ``c1`` is the doorway it replaces; ``door`` the passage's own
    two edges, inside it where a race cuts the room's door wider; ``a`` to ``b`` the new
    mouth's feet; ``a_top`` to ``b_top`` its head; ``gap`` the height of the level head where
    it stops short of the roof, None where it opens to the roof."""
    side: str
    axis: int
    plane: float
    inward: float
    c0: float
    c1: float
    height: float
    a: float
    b: float
    a_top: float
    b_top: float
    gap: Optional[float]
    depth: float
    light: float
    door: Tuple[float, float]

    def corners(self) -> Tuple[float, ...]:
        """Where along the wall the mouth has a corner on the room's floor or roof."""
        return (self.a, self.a_top, self.b_top, self.b)


class RockMouth(tuple):
    """What ``geometry.room_mouths`` gives for a new mouth: ``(lo, hi, depth, head)`` as for any
    mouth, the room's wall standing back for all of it, with the ``plan`` and ``today``, the
    mouth the doorway had before (None where it had none)."""

    def __new__(cls, plan: Plan, head: float, today):
        self = super().__new__(cls, (plan.door[0] - plan.a, plan.b - plan.door[1], plan.depth, head))
        self.plan, self.today = plan, today
        return self


@dataclass
class Site:
    """One doorway of a passage being built that asks for a new mouth. ``back`` is where the
    passage stopped: the floor's two corners, low ``s`` first, or None while it hasn't.
    ``cut`` says its head's top corners were cut off (``_cut_square``)."""
    plan: Plan
    room: object
    today: object
    floor: float
    top: float
    back: Optional[tuple] = None
    cut: bool = False


class Entry(tuple):
    """A new mouth in ``passage.mouths``: the values every mouth has there, and its ``site``."""

    def __new__(cls, values, site: Site):
        self = super().__new__(cls, values)
        self.site = site
        return self


# The shape, from the spec alone
# ---------------------------------------------------------------------------

def plan_mouth(room: "RoomSpec", spec: "ZoneSpec", cor: "CorridorSpec", end: str, side: str,
               c0: float, c1: float, floor: float, openings,
               door: Tuple[float, float]) -> Optional[Plan]:
    """The new mouth of ``cor``'s doorway ``c0`` to ``c1`` in ``room``'s wall ``side``, or None
    where the doorway stays as it was. ``openings`` are all of the room's doorways."""
    if not _takes_a_mouth(room, spec, cor, end, floor):
        return None
    axis, bound, inward = _side(side)
    plane = room.bounds[bound][axis]
    rng = random.Random(f"rockmouth:{cor.id}:{end}:{c0:.2f}")
    depth = min(rng.uniform(*DEPTH), _straight_run(room, spec, cor, end, axis, plane, inward))
    if depth < LEAST_DEPTH:
        return None
    wall = _Wall(room, spec, cor, side, axis, plane, inward, c0, c1, depth)
    if wall.lowest_roof(c0, c1) < cor.height - 0.05:
        return None
    others = [(o[3], o[4]) for o in openings if o[2] == side and not (o[0] is cor and o[1] == end)]
    if any(high > c0 - 1e-6 and low < c1 + 1e-6 for low, high in others):
        return None
    from ...outline import PLACES
    light = min(rng.uniform(*LIGHT), depth)
    for a, b in (_flare(wall, others, rng), (c0, c1)):
        # On the Outline's vertex grid, so the room's floor, roof and wall meet them at one point.
        a, b = round(a, PLACES), round(b, PLACES)
        head = _head(wall, a, b, rng)
        if head is not None:
            return Plan(side, axis, plane, inward, c0, c1, cor.height, a, b, depth=depth,
                        light=light, door=door, **head)
    return None


def _takes_a_mouth(room, spec, cor, end: str, floor: float) -> bool:
    """Whether the doorway is a bare one: a dug passage's, in a wall and under a roof of bare
    rock, on the room's floor, with nothing built at it."""
    from ...geometry import _bridge_slots, breach_rim_end
    from ...textures.recipes import NATURAL, plain_rock, resolve
    for name in (room.wall_material, room.ceiling_material):
        recipe = resolve(name)
        if recipe is None or recipe.family not in NATURAL:
            return False
    if plain_rock(cor.wall_material) == cor.wall_material:
        return False
    if (cor.hidden is not None or cor.steps > 0 or cor.bridge or getattr(cor, "shaft", False)
            or getattr(cor, "pit", False) or getattr(cor, "drop", 0)
            or getattr(cor, "entryway", "")):
        return False
    if room.door_surround or room.wall_cap or room.wall_base or _bridge_slots(room, spec):
        return False
    if _doors_share_a_line(spec, cor):
        return False
    stone = cor.transition
    if stone is not None and stone.form == "breach" and end == breach_rim_end(cor, spec):
        return False
    return abs(floor - room.floor_z) <= 0.01


def _doors_share_a_line(spec, cor) -> bool:
    """Whether the passage's two doors stand on one line of wall. A passage knows its doors'
    mouths by that line (``_corridor_mouths``), so two of them there would be read as one:
    one room's wall would stand open for a mouth that is never laid."""
    from ...geometry import _corridor_openings
    lines = []
    for room in spec.rooms:
        if room.id not in (cor.from_room, cor.to_room):
            continue
        for _cor, _end, side, *_rest in _corridor_openings(room, spec, [cor]):
            axis, bound, _inward = _side(side)
            lines.append((axis, round(room.bounds[bound][axis], 3)))
    return len(lines) != len(set(lines))


def _side(side: str) -> Tuple[int, int, float]:
    """For a side of a room: the axis its wall plane is square to, the index into the room's
    bounds that holds the plane, and the way into the room along that axis."""
    return {"E": (0, 1, -1.0), "W": (0, 0, 1.0), "N": (1, 1, -1.0), "S": (1, 0, 1.0)}[side]


def _straight_run(room, spec, cor, end: str, axis: int, plane: float, inward: float) -> float:
    """How far behind the door a mouth of this passage may run: to the first bend, to a seam or
    a frame across it, and where both its doors are on one straight leg half of the passage
    less ``PLAIN_LEFT``, so a stretch of plain passage is left between the two mouths."""
    from ...geometry import corridor_route
    route = corridor_route(cor, {r.id: r for r in spec.rooms})
    points, along = list(route.waypoints), list(route.axes)
    if end == "to":
        points.reverse()
        along.reverse()
    if along[0] != (axis == 0):
        return 0.0                  # the passage's first leg runs along the wall, not out of it
    then = points[1]
    run = -inward * (then[axis] - plane)
    if len(points) > 2:
        run -= cor.width / 2
    else:
        far = next((r for r in spec.rooms
                    if r.id == (cor.to_room if end == "from" else cor.from_room)), None)
        if far is not None:
            (x0, y0, _), (x1, y1, _) = far.bounds
            facing = ((x0, x1), (y0, y1))[axis][0 if inward < 0 else 1]
            run = (-inward * (facing - plane) - PLAIN_LEFT) / 2
    stone = cor.transition
    if stone is not None and (stone.material or stone.floor_material):
        at = -inward * ((stone.x, stone.y)[axis] - plane)
        if at > -1.0:
            run = min(run, at - (STONE_CLEAR if stone.form == "frame" else SEAM_CLEAR))
    return run


class _Wall:
    """The stretch of a room's wall round one doorway: how far a mouth may run out along it
    and up it."""

    def __init__(self, room, spec, cor, side, axis, plane, inward, c0, c1, depth):
        self.room, self.spec, self.cor = room, spec, cor
        self.side, self.axis, self.plane, self.inward = side, axis, plane, inward
        self.c0, self.c1, self.depth = c0, c1, depth
        self.height = cor.height
        self.on_plane = self._wall_edges()
        self.roof = self._roof_line()

    def _roof_line(self) -> list:
        """The room's roof over its floor along the whole wall, as ``(s, height)`` points."""
        (_, _, z0), (_, _, z1) = self.room.bounds
        outline = self.room.outline
        points = []
        if outline is not None:
            for loop in outline.wall_loops():
                for i, j in zip(loop, loop[1:] + loop[:1]):
                    ends = [outline.verts[i], outline.verts[j]]
                    if all(abs(p[self.axis] - self.plane) <= 0.01 for p in ends):
                        points += [(outline.verts[k][1 - self.axis], z1 - z0 - outline.drop_at(k))
                                   for k in (i, j)]
        if not points:
            low, high = self.ends()
            points = [(low, z1 - z0), (high, z1 - z0)]
        return sorted(set(points))

    def ends(self) -> Tuple[float, float]:
        """Where the room's box starts and ends along this wall."""
        (x0, y0, _), (x1, y1, _) = self.room.bounds
        return (x0, x1) if self.axis == 1 else (y0, y1)

    def roof_at(self, s: float) -> float:
        """The roof's height at ``s``."""
        before = [p for p in self.roof if p[0] <= s]
        after = [p for p in self.roof if p[0] >= s]
        if not before:
            return after[0][1]
        if not after:
            return before[-1][1]
        (a, za), (b, zb) = before[-1], after[0]
        return min(za, zb) if b - a < 1e-6 else za + (zb - za) * (s - a) / (b - a)

    def roof_over(self, low: float, high: float) -> List[float]:
        """The roof's height at ``low``, at ``high`` and wherever it bends between them."""
        inner = [z for s, z in self.roof if low < s < high]
        return [self.roof_at(low), *inner, self.roof_at(high)]

    def lowest_roof(self, low: float, high: float) -> float:
        """The lowest the roof is from ``low`` to ``high``."""
        return min(self.roof_over(low, high))

    def stands(self, low: float, high: float) -> bool:
        """Whether the room's wall stands on the door's plane from ``low`` to ``high``, on a
        level floor."""
        outline = self.room.outline
        if outline is None:
            return True
        reached = low
        for start, end in sorted(self.on_plane):
            if start <= reached + 1e-3:
                reached = max(reached, end)
        if reached < high - 1e-3:
            return False
        along = [low + (high - low) * k / 8 for k in range(9)]
        at = self.plane + self.inward * 1e-3
        return all(abs(outline.rise_at(*((at, s) if self.axis == 0 else (s, at)))) <= 0.01
                   for s in along)

    def _wall_edges(self) -> list:
        """The room's wall edges that lie on the door's plane, as ``(low, high)`` along it."""
        outline = self.room.outline
        out = []
        if outline is None:
            return out
        for loop in outline.wall_loops():
            for i, j in zip(loop, loop[1:] + loop[:1]):
                ends = [outline.verts[i], outline.verts[j]]
                if all(abs(p[self.axis] - self.plane) <= 0.01 for p in ends):
                    out.append(tuple(sorted(p[1 - self.axis] for p in ends)))
        return out

    def behind(self, low: float, high: float, bottom: float, top: float) -> bool:
        """Whether another room or passage, a Bridge's shaft or a stair's well has a place
        behind the wall from ``low`` to ``high``, out to the mouth's depth, between ``bottom``
        and ``top`` over the room's floor."""
        from ...geometry import corridor_route
        floor = self.room.floor_z
        across = (low + 0.3, high - 0.3)
        out = sorted(self.plane - self.inward * deep for deep in (0.5, self.depth + 1.0))
        xs, ys = (out, across) if self.axis == 0 else (across, out)
        z0, z1 = floor + bottom + 0.5, floor + top + 1.0
        rooms = {r.id: r for r in self.spec.rooms}
        for other in self.spec.rooms:
            (x0, y0, r0), (x1, y1, r1) = other.bounds
            if (other.id != self.room.id and x0 < xs[1] and x1 > xs[0] and y0 < ys[1]
                    and y1 > ys[0] and r0 - 1 < z1 and r1 > z0):
                return True
        for other in self.spec.corridors:
            if other.id == self.cor.id:
                continue
            low_z, high_z = sorted((other.from_z, other.to_z))
            if not (low_z - 1 < z1 and high_z + other.height > z0):
                continue
            points = [w[:2] for w in corridor_route(other, rooms).waypoints]
            half = other.width / 2
            for (px, py), (qx, qy) in zip(points, points[1:]):
                if (min(px, qx) - half < xs[1] and max(px, qx) + half > xs[0]
                        and min(py, qy) - half < ys[1] and max(py, qy) + half > ys[0]):
                    return True
        return (self._shaft_behind(xs, ys, z0, z1, rooms)
                or self._well_behind(xs, ys, z0, z1, rooms))

    def _shaft_behind(self, xs, ys, z0: float, z1: float, rooms) -> bool:
        """Whether a Bridge's shaft stands in the box ``xs`` by ``ys``, ``z0`` to ``z1``. It is
        wider than its passage and runs down to the room it crosses, so the passage's own
        route doesn't say where it is: a jamb run into it looks out of the dungeon (sunken
        ruin graph 15, seed 13, ``room_2``)."""
        from ...geometry import bridge_layout
        for other in self.spec.corridors:
            shaft = bridge_layout(other, rooms) if other.bridge else None
            if shaft is None:
                continue
            along = (shaft.s0, shaft.s1)
            half = shaft.hw + shaft.margin
            across = (shaft.cross - half, shaft.cross + half)
            sx, sy = (along, across) if shaft.along_x else (across, along)
            if (sx[0] < xs[1] and sx[1] > xs[0] and sy[0] < ys[1] and sy[1] > ys[0]
                    and shaft.ceiling < z1 and max(shaft.z0, shaft.z1) + other.height > z0):
                return True
        return False

    def _well_behind(self, xs, ys, z0: float, z1: float, rooms) -> bool:
        """Whether a stair's well stands in the box ``xs`` by ``ys``, ``z0`` to ``z1``. It is
        wider than its passage, and this passage's own may start right behind the door (tomb
        graph 12, seed 40, ``room_9``)."""
        from ...geometry import stair_layout
        for other in self.spec.corridors:
            layout = stair_layout(other, rooms)
            if layout is None or layout.stairwell is None:
                continue
            x0, y0, x1, y1 = layout.stairwell
            low, high = sorted((other.from_z, other.to_z))
            if (x0 < xs[1] and x1 > xs[0] and y0 < ys[1] and y1 > ys[0]
                    and low - 1 < z1 and high + other.height > z0):
                return True
        return False

    def reach(self, others, way: int) -> float:
        """How far a jamb can run out along the wall, toward ``way`` (-1 or 1)."""
        edge = self.c0 if way < 0 else self.c1
        low, high = self.ends()
        limit = (edge - low if way < 0 else high - edge) - CORNER_CLEAR
        for c0, c1 in others:
            gap = self.c0 - c1 if way < 0 else c0 - self.c1
            if gap > -1e-6:
                limit = min(limit, gap / 2 - 0.5)
        wide = max(0.0, min(LONG_JAMB[1], limit))
        while wide >= 0.5:
            a, b = sorted((edge, edge + way * wide))
            if (self.lowest_roof(a, b) >= self.height - 0.05 and self.stands(a, b)
                    and not self.behind(a, b, 0.0, self.height)):
                return wide
            wide -= 0.5
        return 0.0


def _flare(wall: _Wall, others, rng: random.Random) -> Tuple[float, float]:
    """The new mouth's feet: one jamb run out long and one short, the long one on the side with
    more wall for it. The doorway's own edges where neither can run out."""
    jambs = (rng.uniform(*LONG_JAMB), rng.uniform(*SHORT_JAMB))
    room_low, room_high = wall.reach(others, -1), wall.reach(others, 1)
    long_low = room_low > room_high or (room_low == room_high and rng.random() < 0.5)
    out_low = min(jambs[0] if long_low else jambs[1], room_low)
    out_high = min(jambs[1] if long_low else jambs[0], room_high)
    if max(out_low, out_high) < LEAST_FLARE:
        return wall.c0, wall.c1
    return wall.c0 - out_low, wall.c1 + out_high


def _head(wall: _Wall, a: float, b: float, rng: random.Random):
    """The head of a mouth whose feet are ``a`` and ``b``, as ``Plan``'s fields: open to the
    roof where the room is low enough and nothing lies over the passage, else level under it.
    None where there is no room over the passage's head for either.

    A roof that rises over the mouth's highest head (``MOST_OVER``) gets the level head. Where
    it also dips too low somewhere for one, the mouth opens to the roof as far as the dip lets
    it and is level beyond (:func:`_no_higher`)."""
    from ...outline import PLACES
    # A foot the grid moved by less than a hair is the doorway's own edge.
    low_out, high_out = (v if v > 0.01 else 0.0 for v in (wall.c0 - a, b - wall.c1))
    long_low = low_out >= high_out
    lean = rng.uniform(*LONG_LEAN)
    a_top = round(a + low_out * lean, PLACES) if long_low and low_out > 0 else wall.c0
    b_top = round(b - high_out * lean, PLACES) if not long_low and high_out > 0 else wall.c1
    height = wall.height
    roof = wall.roof_over(a, b)
    # Flared jambs are a mouth under a roof no higher than the passage's; without them it takes
    # room over the passage's head to be more than a square hole.
    flared = max(wall.c0 - a, b - wall.c1) > 0.01
    least_roof = height - 0.05 if flared else height + LEAST_OVER_HEAD
    highest = height + MOST_OVER
    most = min(highest, min(roof) - UNDER_ROOF)
    tall = max(roof) > highest and most >= height + LEAST_OVER_HEAD
    reaches = min(max(roof), highest)
    if (not tall and min(roof) >= least_roof and max(roof) <= OPEN_UP_TO * height
            and (reaches <= height + 0.05 or not wall.behind(a, b, height, reaches))):
        return dict(a_top=a_top, b_top=b_top, gap=None)
    while most >= height + LEAST_OVER_HEAD and wall.behind(a, b, height, most):
        most -= 1.0
    if most < height + LEAST_OVER_HEAD:
        return None
    least = min(height + LEAST_GAP, most)
    return dict(a_top=a_top, b_top=b_top, gap=least + (most - least) * rng.uniform(*GAP_HEAD))


# Stopping the passage behind the door
# ---------------------------------------------------------------------------

def end_leg(site: Site, knots: list, arrays: tuple, heights: list, plane: float, toward: int,
            low: float, high: float, along_x: bool, both: bool, reach: float) -> bool:
    """Stop a rough leg behind the door on ``plane``: the knots from the door to the mouth's
    depth go, one square knot at that depth takes their place, and ``site.back`` says where the
    floor's corners are. ``arrays`` are the leg's per-knot lists, ``heights`` its floor's;
    ``low`` and ``high`` its walls; ``reach`` how far the leg runs on from the plane. False,
    with nothing changed, where the leg is too short."""
    depth = min(site.plan.depth, reach / 2 if both else reach)
    if depth < LEAST_DEPTH - 1e-6:
        return False
    at = plane + toward * depth
    ahead = [i for i, knot in enumerate(knots) if toward * (knot - at) > 1e-6]
    behind = [i for i, knot in enumerate(knots) if toward * (knot - at) <= 1e-6]
    if not behind:
        return False
    near = max(behind, key=lambda i: toward * knots[i])
    if ahead:
        far = min(ahead, key=lambda i: toward * knots[i])
        share = (at - knots[near]) / (knots[far] - knots[near])
        z = heights[near] + (heights[far] - heights[near]) * share
        keep = range(ahead[0], len(knots)) if toward > 0 else range(0, ahead[-1] + 1)
    else:
        z, keep = heights[near], range(0)
    for values, new in [(knots, at), (heights, z)] + [(array, 0.0) for array in arrays]:
        kept = [values[i] for i in keep]
        values[:] = [new, *kept] if toward > 0 else [*kept, new]
    site.back = tuple((at, cross, z) if along_x else (cross, at, z) for cross in (low, high))
    return True


def end_strip(site: Site, sections: list, arrays: tuple, first: bool, both: bool) -> bool:
    """Stop a winding strip behind its door: as :func:`end_leg`, on the strip's sections
    ``(left, right, z)``. ``first`` says which end of the strip the door is at."""
    plan = site.plan

    def deep(point) -> float:
        return -plan.inward * (point[plan.axis] - plan.plane)

    order = list(range(len(sections))) if first else list(range(len(sections) - 1, -1, -1))
    line = [sections[i] for i in order]
    depths = [min(deep(lft), deep(rgt)) for lft, rgt, _z in line]
    wanted = plan.depth
    if both:
        wanted = min(wanted, max(depths) / 2)
    start = next((k for k, d in enumerate(depths) if d > -0.01), None)
    if start is None:
        return False
    # The strip has to run on away from the door as far as the mouth goes.
    stop = start
    while stop + 1 < len(line) and depths[stop] < wanted and depths[stop + 1] > depths[stop]:
        stop += 1
    wanted = min(wanted, depths[stop])
    if wanted < LEAST_DEPTH - 1e-6:
        return False
    far = next(k for k in range(start, stop + 1) if depths[k] >= wanted - 1e-9)
    near = far - 1
    corners, shares = [], []
    for side in (0, 1):
        p, q = line[near][side], line[far][side]
        share = (wanted - deep(p)) / (deep(q) - deep(p)) if abs(deep(q) - deep(p)) > 1e-9 else 1.0
        share = min(max(share, 0.0), 1.0)
        corners.append((p[0] + (q[0] - p[0]) * share, p[1] + (q[1] - p[1]) * share))
        shares.append(share)
    z = line[near][2] + (line[far][2] - line[near][2]) * sum(shares) / 2
    rest = far if depths[far] > wanted + 1e-6 else far + 1
    # A section all but on the cut would leave a sliver of floor, steeper than the passage.
    while rest + 1 < len(line) and any(math.dist(line[rest][k], corners[k]) < SECTION_APART
                                       for k in (0, 1)):
        rest += 1
    kept = order[rest:]
    cut = (corners[0], corners[1], z)
    for values, new in [(sections, cut)] + [(array, 0.0) for array in arrays]:
        remaining = [values[i] for i in kept]
        values[:] = [new, *remaining] if first else [*reversed(remaining), new]
    across = 1 - plan.axis
    low, high = sorted(corners, key=lambda p: p[across])
    site.back = ((*low, z), (*high, z))
    return True


# Laying the mouth
# ---------------------------------------------------------------------------

def lay_rock_mouth(mb, cor: "CorridorSpec", spec: "ZoneSpec", site: Site, splayed: bool) -> None:
    """Lay the room's wall round the mouth and, where the passage stopped behind it, the mouth's
    floor, sides and roof. Where it didn't, the wall comes back round the doorway the passage
    was built to: today's splay when ``splayed``, else the plain doorway."""
    plan = site.plan
    frame = _Frame(plan, site.floor)
    floor = _Line(_floor_points(mb, spec, frame), 0.0)
    roof = _roof_over(mb, spec, site)
    if site.back is None:
        head = _doorway_head(site, floor, splayed)
    else:
        level = _new_head(plan, floor, roof, _highest_head(site))
        head = _cut_square(cor, plan, level, floor, roof)
        site.cut = head != level
    _lay_wall(mb, spec, site, frame, head, floor, roof)
    if site.back is not None:
        _lay_loft(mb, cor, spec, site, frame, head, floor)


@dataclass
class _Frame:
    """The door's own directions: a point behind its wall from ``(depth, s, z)`` and back."""
    plan: Plan
    floor: float

    def world(self, depth: float, s: float, z: float) -> Tuple[float, float, float]:
        """The world point at ``(depth, s, z)``."""
        point = [0.0, 0.0, self.floor + z]
        point[self.plan.axis] = self.plan.plane - self.plan.inward * depth
        point[1 - self.plan.axis] = s
        return tuple(point)

    def place(self, point) -> Tuple[float, float, float]:
        """``(depth, s, z)`` of a world point."""
        plan = self.plan
        return (-plan.inward * (point[plan.axis] - plan.plane), point[1 - plan.axis],
                point[2] - self.floor)


class _Line:
    """A line of ``(s, z)`` points across the wall, read at any ``s``."""

    def __init__(self, points: list, without: float):
        self.points = sorted(points)
        self.without = without

    def at(self, s: float) -> float:
        """The line's height at ``s``; level past its ends."""
        if not self.points:
            return self.without
        if s <= self.points[0][0]:
            return self.points[0][1]
        for (a, za), (b, zb) in zip(self.points, self.points[1:]):
            if a <= s <= b:
                return za if b - a < 1e-9 else za + (zb - za) * (s - a) / (b - a)
        return self.points[-1][1]

    def between(self, low: float, high: float) -> list:
        """The line from ``low`` to ``high``, as ``(s, z)`` points."""
        inner = [p for p in self.points if low + 1e-3 < p[0] < high - 1e-3]
        return [(low, self.at(low)), *inner, (high, self.at(high))]


def _floor_points(mb, spec, frame: _Frame) -> list:
    """The corners the room's floor has on the door's wall plane between the mouth's feet."""
    import numpy as np
    key = (id(spec), "room floor corners")
    if key not in mb.ctx.mouth_cache:
        found = set()
        for polygon in mb.polygons:
            a, b, c = (mb.vertices[i] for i in (polygon.v1, polygon.v2, polygon.v3))
            normal = np.cross((b.x - a.x, b.y - a.y, b.z - a.z), (c.x - a.x, c.y - a.y, c.z - a.z))
            length = np.linalg.norm(normal)
            if length > 1e-9 and normal[2] / length > 0.7:
                found.update((v.x, v.y, v.z) for v in (a, b, c))
        mb.ctx.mouth_cache[key] = np.array(sorted(found)) if found else np.zeros((0, 3))
    points, plan = mb.ctx.mouth_cache[key], frame.plan
    on = points[(np.abs(points[:, plan.axis] - plan.plane) < 0.01)
                & (np.abs(points[:, 2] - frame.floor) < 0.5)
                & (points[:, 1 - plan.axis] > plan.a - 0.01)
                & (points[:, 1 - plan.axis] < plan.b + 0.01)]
    out = {}
    for point in on:
        out[round(float(point[1 - plan.axis]), 3)] = (float(point[1 - plan.axis]),
                                                      float(point[2]) - frame.floor)
    return list(out.values())


def _roof_over(mb, spec, site: Site) -> _Line:
    """The room's roof along the door's wall plane, as laid."""
    from .corners import _roof_line
    plan = site.plan
    points = {}
    for edge in _roof_line(mb, spec, site.room, plan.axis, plan.plane):
        for s, z in edge:
            height = z - site.floor
            key = round(s, 3)
            if key not in points or height < points[key][1]:
                points[key] = (s, height)
    return _Line(list(points.values()), site.room.bounds[1][2] - site.floor)


def _doorway_head(site: Site, floor: _Line, splayed: bool) -> list:
    """The outline of the doorway as the passage was built, from foot to foot."""
    plan = site.plan
    lo, hi, head = 0.0, 0.0, 0.0
    if splayed and site.today is not None:
        lo, hi, head = site.today[0], site.today[1], site.today[3]
    top = site.top - site.floor + head
    from ...outline import PLACES
    low, high = round(plan.door[0] - lo, PLACES), round(plan.door[1] + hi, PLACES)
    return [(low, floor.at(low)), (low, top), (high, top), (high, floor.at(high))]


def _highest_head(site: Site) -> float:
    """The highest a mouth's head may stand over the room's floor: ``MOST_OVER`` over the roof
    of the passage where it stopped, which lies lower where the passage falls away, and never
    under the doorway's own head."""
    lowest = min(point[2] for point in site.back) - site.floor
    return max(site.plan.height, lowest + site.plan.height + MOST_OVER)


def _new_head(plan: Plan, floor: _Line, roof: _Line, highest: float) -> list:
    """The new mouth's outline from foot to foot: up one jamb, over, and down the other. The
    head is the room's roof, or level where it stops short of it, and nowhere over
    ``highest``."""
    if plan.gap is None:
        line = roof.between(plan.a_top, plan.b_top)
        over = _no_higher(line, _clear_of_the_roof(line, highest, plan.height))
    else:
        over = [(plan.a_top, min(plan.gap, highest)), (plan.b_top, min(plan.gap, highest))]
    return [(plan.a, floor.at(plan.a)), *over, (plan.b, floor.at(plan.b))]


def _cut_square(cor, plan: Plan, head: list, floor: _Line, roof: _Line) -> list:
    """The outline ``head`` of a mouth that couldn't flare, with its top corners cut off where
    the room's wall stands over them, each its own size, as a doorway cut in rock has them. A
    flared mouth keeps its shape."""
    if max(plan.c0 - plan.a, plan.b - plan.c1) > 0.01:
        return head
    from .corners import LEAST_OVER_FLOOR, NOMINAL_HEIGHT, _draw_cut
    rng = random.Random(f"mouthcorner:{cor.id}:{plan.side}:{plan.c0:.2f}")
    scale = plan.height / NOMINAL_HEIGHT
    over = head[1:-1]
    line = _Line(over, 0.0)
    cut = list(over)
    for end, way in ((over[0], 1.0), (over[-1], -1.0)):
        width, drop = _draw_cut(rng, scale)
        s, z = end
        if roof.at(s) - z < 0.05:
            continue                        # the jamb runs up into the roof: no corner
        turn = s + way * min(width, (plan.b - plan.a) / 3)
        kept = [p for p in cut if way * (p[0] - turn) > 0.05]
        corner = [(s, max(z - drop, floor.at(s) + LEAST_OVER_FLOOR * scale)),
                  (turn, line.at(turn))]
        cut = corner + kept if way > 0 else kept + corner[::-1]
    return [head[0], *cut, head[-1]]


def _clear_of_the_roof(line: list, highest: float, least: float) -> float:
    """``highest``, brought down until no corner of the roof's ``line`` stands just over it,
    by less than ``LEAST_STRIP``. It stays as it is where that would take it under ``least``,
    the doorway's own head."""
    lower = highest
    # From the roof's highest corner down, so lowering for one corner is asked of those below.
    for _s, z in sorted(line, key=lambda point: point[1], reverse=True):
        if 0.0 < z - lower < LEAST_STRIP:
            lower = z - LEAST_STRIP
    return lower if lower >= least else highest


def _no_higher(line: list, highest: float) -> list:
    """The ``(s, z)`` points of ``line`` brought down to ``highest`` where they stand over it,
    with a point where the line crosses that height, so it turns level there."""
    out = [(line[0][0], min(line[0][1], highest))]
    for (s0, z0), (s1, z1) in zip(line, line[1:]):
        if (z0 - highest) * (z1 - highest) < 0:
            s = s0 + (s1 - s0) * (highest - z0) / (z1 - z0)
            if min(s - s0, s1 - s) > 0.05:      # nearer an end it would leave a sliver of wall
                out.append((s, highest))
        out.append((s1, min(z1, highest)))
    return out


def _lay_wall(mb, spec, site: Site, frame: _Frame, head: list, floor: _Line, roof: _Line) -> None:
    """The room's wall from the mouth's feet to its roof, but for the mouth's outline."""
    from ...geometry import WALL_ROW
    plan, room = frame.plan, site.room
    material = mb.material_id(spec.materials[room.wall_material])
    scale = mb._uv_scale[material]
    along = _wall_picture(mb, site)
    rows = 1
    if room.outline is not None:
        rows = max(1, round((room.bounds[1][2] - room.bounds[0][2]) / WALL_ROW))
    cuts = sorted({plan.a, plan.b, *(s for s in along.joints() if plan.a < s < plan.b),
                   *(s for s, _z in head),
                   *(s for s, _z in roof.between(plan.a, plan.b)),
                   *(s for s, _z in floor.between(plan.a, plan.b))})

    def breaks(s: float) -> set:
        """Every height at ``s`` where something meets the wall."""
        found = {floor.at(s), roof.at(s), *(z for at, z in head if abs(at - s) < 1e-6)}
        if abs(s - plan.a) < 1e-6 or abs(s - plan.b) < 1e-6:
            low, high = floor.at(s), roof.at(s)
            found |= {low + (high - low) * k / rows for k in range(1, rows)}
        return found

    facing = [0.0, 0.0, 0.0]
    facing[plan.axis] = plan.inward
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-5:
            continue
        under = _head_between(head, floor, a, b)
        lines = []
        for s, bottom in zip((a, b), under):
            top = roof.at(s)
            bottom = min(bottom, top)
            lines.append(sorted({bottom, top, *(z for z in breaks(s) if bottom < z < top)}))
        left, right = lines
        if left[-1] - left[0] < 1e-4 and right[-1] - right[0] < 1e-4:
            continue
        for triangle in _zip([(0.0, a, z) for z in left], [(0.0, b, z) for z in right]):
            _lay_triangle(mb, [(frame.world(*p),
                                (-along(p[1], (a + b) / 2) * scale, -(site.floor + p[2]) * scale))
                               for p in triangle], facing, material)


def _head_between(head: list, floor: _Line, a: float, b: float) -> Tuple[float, float]:
    """The mouth's top over the column ``a`` to ``b``, at each side of it; the floor's height
    where the mouth doesn't reach the column."""
    for (p, zp), (q, zq) in zip(head, head[1:]):
        if q - p > 1e-6 and p - 1e-6 <= a and b <= q + 1e-6:
            return tuple(zp + (zq - zp) * (s - p) / (q - p) for s in (a, b))
    return floor.at(a), floor.at(b)


class _WallPicture:
    """Where a room wall's picture has got to at each ``s`` of one line of wall, read from the
    pieces of the wall as laid (``ctx.plane_runs``: the two ends along the wall, the run at the
    first, the heights, and the run's length for each unit of wall)."""

    def __init__(self, pieces: list, way: float):
        self.pieces, self.way = pieces, way

    def __call__(self, s: float, near: Optional[float] = None) -> float:
        """The run at ``s``, as the piece of wall at ``near`` (``s`` when not given) draws it,
        so the wall round a mouth meets the wall beside it."""
        if not self.pieces:
            return self.way * s
        where = s if near is None else near
        a, b, at_a, _low, _high, rate = min(
            self.pieces, key=lambda p: max(min(p[0], p[1]) - where, where - max(p[0], p[1]), 0.0))
        return at_a + (s - a) * (rate if b >= a else -rate)

    def joints(self) -> set:
        """Where along the wall one piece ends and the next begins."""
        return {end for piece in self.pieces for end in piece[:2]}


def _wall_picture(mb, site: Site) -> _WallPicture:
    """The picture of the room's wall on the door's line, at the mouth's height."""
    plan = site.plan
    runs = mb.ctx.plane_runs.get((plan.axis, round(plan.plane, 3), plan.inward), ())
    low, high = site.floor, site.floor + plan.height
    right = plan.inward if plan.axis == 0 else -plan.inward
    return _WallPicture([r for r in runs if r[3] < high and r[4] > low], -right)


def _passage_picture(mb, material: int, corner, across, onward):
    """Where the passage wall's picture has got to where the mouth meets it: the run at
    ``corner``, and 1.0 where it grows going on into the passage (``onward``), else -1.0.
    ``across`` is the way the wall there looks. None where no passage wall stands there."""
    import numpy as np
    for polygon in reversed(mb.polygons):
        if polygon.material != material:
            continue
        vertices = [mb.vertices[i] for i in (polygon.v1, polygon.v2, polygon.v3)]
        points = np.array([(v.x, v.y, v.z) for v in vertices])
        at = next((k for k, p in enumerate(points) if np.abs(p - corner).max() < 1e-3), None)
        if at is None:
            continue
        one, two = points[1] - points[0], points[2] - points[0]
        normal = np.cross(one, two)
        length = np.linalg.norm(normal)
        if length < 1e-6 or float(np.dot(normal / length, across)) < 0.7:
            continue
        rises = (vertices[1].u - vertices[0].u, vertices[2].u - vertices[0].u)
        slope = np.linalg.solve(np.array([one, two, normal / length]), np.array([*rises, 0.0]))
        scale = mb._uv_scale[material]
        return -vertices[at].u / scale, 1.0 if float(np.dot(slope, onward)) < 0 else -1.0
    return None


def _side_picture(mb, plan: Plan, frame: _Frame, along: _WallPicture, material: int,
                  low_side: bool, back, across):
    """The picture along one side of a mouth, as ``run(depth, s)``. It is measured along the line
    the jamb takes over the floor, so it keeps its size on a flared side.

    It runs on round the corner from the room's wall and, drawn a little wider or narrower,
    arrives where the passage wall's picture stands. Where no such width does, it runs back
    from the passage's picture instead, and the one join is at the corner: never part way
    along the side."""
    foot = plan.a if low_side else plan.b
    deep, over = back[0], back[1] - foot
    length = math.hypot(deep, over) or 1.0
    onward = [0.0, 0.0, 0.0]
    onward[plan.axis] = -plan.inward
    turn = 1.0 if low_side else -1.0
    start, way = along(foot), turn * (1.0 if along(plan.c1) > along(plan.c0) else -1.0)
    width = 1.0

    met = _passage_picture(mb, material, frame.world(*back), across, onward)
    if met is not None:
        end, ending_way = met
        repeat = 1.0 / mb._uv_scale[material]
        # The width that lands on the passage's picture, a whole number of pictures apart.
        off = ending_way * (end - start)
        fitted = (off + repeat * round((length - off) / repeat)) / length
        if ending_way == way and SIDE_WIDTH[0] <= fitted <= SIDE_WIDTH[1]:
            width = fitted
        else:
            start, way = end - ending_way * length, ending_way

    def run(depth: float, s: float) -> float:
        return start + way * width * (depth * deep + (s - foot) * over) / length

    return run


def _lay_triangle(mb, corners: list, facing, material: int) -> None:
    """The triangle of ``(point, uv)`` corners, wound to look along ``facing``; nothing where
    it has no area."""
    import numpy as np
    a, b, c = (np.array(point, dtype=float) for point, _uv in corners)
    normal = np.cross(b - a, c - a)
    length = np.linalg.norm(normal)
    if length < 1e-6:
        return
    normal = normal / length
    if float(np.dot(normal, facing)) < 0:
        corners, normal = corners[::-1], -normal
    mb._add_face([tuple(float(v) for v in point) for point, _uv in corners],
                 [(float(u), float(v)) for _point, (u, v) in corners],
                 tuple(float(v) for v in normal), material)


def _lay_loft(mb, cor, spec, site: Site, frame: _Frame, head: list, floor: _Line) -> None:
    """The mouth's floor, sides and roof, from its outline in the wall's plane back to the
    passage's section, by way of the ledge ``SOFFIT`` in where the roof still stands at the
    head's height."""
    plan = site.plan
    low, high = (frame.place(p) for p in site.back)
    depth = max(low[0], high[0])
    front = [(0.0, s, z) for s, z in head]
    ground = [(0.0, s, z) for s, z in floor.between(plan.a, plan.b)]
    back_floor = [low, high]
    back_roof = [(p[0], p[1], p[2] + plan.height) for p in back_floor]
    shelf = min(SOFFIT, min(low[0], high[0]) / 2)
    floor_ledge = _between(ground, back_floor, shelf / depth)
    roof_ledge = _ledge(front[1:-1], back_roof, shelf / depth, shelf)
    # A cut head keeps its points to the back, so each cut runs out along its own edge of the
    # roof; drawn to the two back corners alone, its faces fan across the whole roof.
    roof_back = back_roof
    if site.cut:
        first, last = front[1][1], front[-2][1]
        roof_back = [tuple(p + (q - p) * (s - first) / (last - first) for p, q in zip(*back_roof))
                     for _depth, s, _z in front[1:-1]]
    rise = max(abs(low[2] - floor.at(plan.a)), abs(high[2] - floor.at(plan.b)))
    pieces = max(1, math.ceil(rise / MOST_RISE - 1e-6))
    cuts = {depth * k / pieces for k in range(1, pieces)} | {min(plan.light, depth)}
    cuts = sorted(c for c in cuts if shelf + 1e-3 < c < depth - 1e-3)
    reached = [0.0, shelf, *cuts, depth]
    room = (mb.material_id(spec.materials[site.room.wall_material]),
            mb.material_id(spec.materials[site.room.ceiling_material]))
    passage = (mb.material_id(spec.materials[cor.wall_material]),
               mb.material_id(spec.materials[cor.ceiling_material]))
    ground_material = mb.material_id(spec.materials[cor.floor_material])
    along = _wall_picture(mb, site)
    across = [0.0, 0.0, 0.0]
    across[1 - plan.axis] = 1.0
    other = tuple(-v for v in across)
    sides = {name: _side_picture(mb, plan, frame, along, passage[0], name == "low", back, facing)
             for name, back, facing in (("low", low, tuple(across)), ("high", high, other))}
    #: Each part's lines at the wall, at the ledge and at the passage, and the way it faces.
    parts = (("floor", ground, floor_ledge, back_floor, UP),
             ("low", front[:2], [floor_ledge[0], roof_ledge[0]], [low, back_roof[0]],
              tuple(across)),
             ("roof", front[1:-1], roof_ledge, roof_back, (0.0, 0.0, -1.0)),
             ("high", front[-2:], [roof_ledge[-1], floor_ledge[-1]], [back_roof[1], high], other))
    first = len(mb.polygons)
    for name, near, ledge, far, facing in parts:
        between = _across if len(ledge) == len(far) else _between
        lines = [near, ledge, *(between(ledge, far, (c - shelf) / (depth - shelf)) for c in cuts),
                 far]
        for band, (one, two) in enumerate(zip(lines, lines[1:])):
            lit = (reached[band] + reached[band + 1]) / 2 < plan.light
            wall, ceiling = room if lit else passage
            for piece in _zip(one, two):
                points = [frame.world(*p) for p in piece]
                if name == "floor":
                    material = ground_material
                elif name == "roof" and not _upright(points):
                    material = ceiling
                else:
                    material = wall
                scale = mb._uv_scale[material]
                corners = []
                for (d, s, _z), (x, y, height) in zip(piece, points):
                    if name == "floor":
                        uv = (x * scale, -y * scale)
                    elif material == ceiling:
                        uv = (x * scale, y * scale)
                    else:
                        run = along(s) if name == "roof" else sides[name](d, s)
                        uv = (-run * scale, -height * scale)
                    corners.append(((x, y, height), uv))
                _lay_triangle(mb, corners, facing, material)
    # The sloping roof keeps its picture's size, as a room's roof does.
    mb._relax_pictures(first, [p.material == room[1] for p in mb.polygons[first:]])


def _ledge(over: list, back_roof: list, share: float, shelf: float) -> list:
    """The head ``over`` carried level to ``shelf`` behind the wall, each point the ``share``
    of the way along the wall toward its place over the passage."""
    first, last = over[0][1], over[-1][1]
    low, high = back_roof[0][1], back_roof[1][1]
    out = []
    for _depth, s, z in over:
        behind = low + (high - low) * (s - first) / (last - first)
        out.append((shelf, s + (behind - s) * share, z))
    return out


def _upright(points: list) -> bool:
    """Whether the triangle of world ``points`` stands within 30 degrees of plumb."""
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = points
    one, two = (bx - ax, by - ay, bz - az), (cx - ax, cy - ay, cz - az)
    normal = (one[1] * two[2] - one[2] * two[1], one[2] * two[0] - one[0] * two[2],
              one[0] * two[1] - one[1] * two[0])
    return abs(normal[2]) < UPRIGHT_NZ * math.hypot(*normal)


def _zip(near: list, far: list):
    """The triangles between two lines of ``(depth, s, z)`` points that run the same way: each
    step goes on along the line that is further behind."""
    def shares(line):
        steps = [math.dist(a, b) for a, b in zip(line, line[1:])]
        total = sum(steps) or 1.0
        out = [0.0]
        for step in steps:
            out.append(out[-1] + step / total)
        return out

    f, b = shares(near), shares(far)
    i = j = 0
    while i < len(near) - 1 or j < len(far) - 1:
        if j == len(far) - 1 or (i < len(near) - 1 and f[i + 1] <= b[j + 1]):
            yield [near[i], near[i + 1], far[j]]
            i += 1
        else:
            yield [near[i], far[j + 1], far[j]]
            j += 1


def _across(near: list, far: list, share: float) -> list:
    """The line ``share`` of the way from ``near`` to ``far``, point for point."""
    return [tuple(p + (q - p) * share for p, q in zip(a, b)) for a, b in zip(near, far)]


def _between(near: list, far: list, share: float) -> list:
    """The two ends of the line ``share`` of the way from ``near`` to ``far``. A part of the
    mouth is cut there, at its two edges only, so its neighbours meet the same corners."""
    return [tuple(p + (q - p) * share for p, q in zip(near[k], far[k])) for k in (0, -1)]
