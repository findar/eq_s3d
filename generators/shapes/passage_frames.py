"""Where the frames of a long passage stand (step 497, S-497-Req-12, the owner's pick "a").

A long, straight, level stretch of a passage carries a doorway's frame again and again: cut stone
across a laid passage, two timber posts under a beam in a tunnel. ``CorridorSpec.frames`` names
what they are made of, and "" is none. Everything else is worked out here from the plan alone, and
never stored, so the mesh, the passage's decor and the checks read the same places and a resized
room takes its frames with it. Their faces are ``mesh.passage.frames``'s.

Sizes are a human's, 6 u tall, and grow with the passage (``corridor_body_h``), so H below is the
body's height.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Mapping, Optional, Sequence, Tuple

from ..routing import (angled, built_line, corridor_route, junctions, path_zs, strip_corners,
                       tunnel_for, winding_legs)
from ..zone_spec import CorridorSpec, ZoneSpec
from .bridges import bridge_layout
from .flights import corridor_body_h
from .routes import _leg_ends, _seam_leg, _waypoint_zs
from .stairs import stair_layout

Point = Tuple[float, float]

#: The timber of the pack's doorway picture: posts under a beam in place of a stone frame. It is
#: ``stonework.TIMBER``, which a shape may not import; a test holds the two the same.
TIMBER = "doorway_wall_wood_trimsheet_wall"
#: The shortest stretch that takes a frame, and how far apart they stand, in H.
SHORTEST_H = 30.0 / 6.0
STONE_SPACING_H, TIMBER_SPACING_H = 48.0 / 6.0, 24.0 / 6.0
#: A stretch starts this far from a room's wall, in H.
DOOR_CLEAR_H = 4.0 / 6.0
#: How far past the depth of the frame or breach where two walls meet a stretch starts again (u).
SEAM_CLEAR = 0.5
#: How far a frame reaches in from the wall, and either side of its middle, in H.
STONE_JAMB_H, STONE_HALF_H = 1.5 / 6.0, 1.6 / 6.0
TIMBER_JAMB_H, TIMBER_HALF_H = 1.45 / 6.0, 0.9 / 6.0
#: The clear height under a frame, in H.
HEADROOM_H = 12.0 / 6.0


@dataclass(frozen=True)
class Stretch:
    """A straight, level run of a passage between two walls: from ``start`` to ``end`` along its
    middle, its floor at ``z``. ``rough`` is how far its walls and roof come in (a share)."""

    start: Point
    end: Point
    z: float
    rough: float

    @property
    def length(self) -> float:
        return math.dist(self.start, self.end)


@dataclass(frozen=True)
class PassageFrame:
    """One frame: across the passage at (x, y), its feet on the floor at ``z``."""

    x: float
    y: float
    z: float
    along_x: bool           # the passage runs along x here
    half: float             # half the passage's width
    height: float           # its floor to its roof
    timber: bool

    @property
    def scale(self) -> float:
        """The passage's body over a human's."""
        return corridor_body_h(self.height) / 6.0

    @property
    def jamb(self) -> float:
        """How far it reaches in from each wall."""
        return (TIMBER_JAMB_H if self.timber else STONE_JAMB_H) * 6.0 * self.scale

    @property
    def reach(self) -> float:
        """How far it reaches either side of its middle, along the passage."""
        return (TIMBER_HALF_H if self.timber else STONE_HALF_H) * 6.0 * self.scale

    @property
    def wall_in(self) -> float:
        """How far an uneven wall may come in where it stands: its jambs still show."""
        return 0.4 * self.jamb

    @property
    def roof_in(self) -> float:
        """How far an uneven roof may come down over it: onto a beam, not over a crown."""
        return (2.1 if self.timber else 0.7) * self.scale

    @property
    def line(self) -> float:
        """Where it stands along the passage."""
        return self.x if self.along_x else self.y

    @property
    def middle(self) -> float:
        """The passage's middle line, across it."""
        return self.y if self.along_x else self.x

    def jamb_plans(self) -> List[List[Point]]:
        """The plan of each of its two jambs, its corners going counter-clockwise."""
        plans = []
        for side in (-1, 1):
            low, high = sorted((self.middle + side * (self.half - self.jamb),
                                self.middle + side * self.half))
            first, last = self.line - self.reach, self.line + self.reach
            plan = [(first, low), (last, low), (last, high), (first, high)]
            if not self.along_x:
                plan = [(across, along) for along, across in reversed(plan)]
            plans.append(plan)
        return plans


# Where they stand
# ---------------------------------------------------------------------------

def passage_frames(spec: ZoneSpec, cor: CorridorSpec, rooms: Optional[Mapping] = None,
                   crossings: Optional[Sequence] = None) -> List[PassageFrame]:
    """The frames of ``cor``, in order along each of its stretches: the number that comes nearest
    to the spacing, at least one, the first and the last half a step from the stretch's ends."""
    if not cor.frames:
        return []
    height_of_body = corridor_body_h(cor.height)
    timber = cor.frames == TIMBER
    spacing = (TIMBER_SPACING_H if timber else STONE_SPACING_H) * height_of_body
    out = []
    for stretch in _long_stretches(spec, cor, rooms, crossings):
        (x0, y0), (x1, y1) = stretch.start, stretch.end
        count = max(1, math.floor(stretch.length / spacing + 0.5))
        for i in range(count):
            share = (i + 0.5) / count
            out.append(PassageFrame(x0 + (x1 - x0) * share, y0 + (y1 - y0) * share, stretch.z,
                                    abs(y1 - y0) < 1e-6, cor.width / 2, cor.height, timber))
    return out


def has_long_stretch(spec: ZoneSpec, cor: CorridorSpec, rooms: Optional[Mapping] = None,
                     crossings: Optional[Sequence] = None) -> bool:
    """Whether ``cor`` has a stretch long enough for a frame."""
    return bool(_long_stretches(spec, cor, rooms, crossings))


def _long_stretches(spec, cor, rooms, crossings) -> List[Stretch]:
    """The stretches of ``cor`` long enough for a frame."""
    least = SHORTEST_H * corridor_body_h(cor.height)
    return [s for s in level_stretches(spec, cor, rooms, crossings) if s.length >= least]


def level_stretches(spec: ZoneSpec, cor: CorridorSpec, rooms: Optional[Mapping] = None,
                    crossings: Optional[Sequence] = None) -> List[Stretch]:
    """Every straight, level, two-walled run of ``cor``, as the mesh builds it: its legs or its
    line's runs, less its rooms' doors, its flights, the squares other passages cross, a
    bridge's slot and the frame or breach where two walls meet."""
    if rooms is None:
        rooms = {r.id: r for r in spec.rooms}
    if crossings is None:
        crossings = junctions(spec)
    half = cor.width / 2
    door_clear = DOOR_CLEAR_H * corridor_body_h(cor.height)
    out: List[Stretch] = []
    for piece in _pieces(spec, cor, rooms):
        axis = 0 if abs(piece.end[1] - piece.start[1]) < 1e-6 else 1
        low, high = sorted((piece.start[axis], piece.end[axis]))
        cross = piece.start[1 - axis]
        cuts = list(_room_cuts(spec, axis, cross, half, piece.z, cor.height, door_clear))
        cuts += _own_cuts(cor, rooms, crossings, axis, cross, half)
        at = low
        for first, last in sorted(cuts) + [(high, high)]:
            end = min(first, high)
            if end - at > 1e-3:
                ends = [(u, cross) if axis == 0 else (cross, u) for u in (at, end)]
                out.append(Stretch(ends[0], ends[1], piece.z, piece.rough))
            at = max(at, last)
    return out


def _room_cuts(spec, axis, cross, half, z, height, clear):
    """The (from, to) along ``axis`` where a strip runs through a room or into one, ``clear``
    past its walls."""
    for room in spec.rooms:
        (x0, y0, z0), (x1, y1, z1) = room.bounds
        (r0, r1), (c0, c1) = ((x0, x1), (y0, y1)) if axis == 0 else ((y0, y1), (x0, x1))
        if (z0 < z + height - 0.01 and z1 > z + 0.01
                and c0 < cross + half - 0.01 and c1 > cross - half + 0.01):
            yield r0 - clear, r1 + clear


def _own_cuts(cor, rooms, crossings, axis, cross, half):
    """The (from, to) that the passage's own parts take out of a strip: the squares where other
    passages cross it, a bridge's slot, and the frame, breach or seam on its line."""
    cuts = []
    for joint in crossings:
        for side in (0, 1):
            if joint.ids[side] == cor.id and joint.axes[side] == (axis == 0):
                x0, y0, x1, y1 = joint.square
                if abs(((y0 + y1) if axis == 0 else (x0 + x1)) / 2 - cross) < 1e-6:
                    cuts.append((x0, x1) if axis == 0 else (y0, y1))
    t = cor.transition
    if t is not None and t.along_x == (axis == 0) and abs((t.y if axis == 0 else t.x) - cross) <= half:
        line = t.x if axis == 0 else t.y
        reach = 0.01 if t.form == "seam" else t.depth + SEAM_CLEAR
        cuts.append((line - reach, line + reach))
    slot = bridge_layout(cor, rooms) if cor.bridge else None
    if slot is not None and slot.along_x == (axis == 0) and abs(slot.cross - cross) < 1e-6:
        cuts.append((slot.s0, slot.s1))
    return cuts


def _pieces(spec, cor, rooms) -> List[Stretch]:
    """The straight level pieces the mesh lays, before anything is taken out of them."""
    route = corridor_route(cor, rooms)
    points = list(route.waypoints)
    zs, carry = _waypoint_zs(points, None if route.carry < 0 else route.carry, cor.from_z, cor.to_z)
    half, t = cor.width / 2, cor.transition
    line = built_line(cor, rooms, tunnel_for(cor, spec))
    if (line and cor.steps == 0 and not cor.bridge and (cor.rough > 0 or angled(cor))
            and strip_corners(line, half) is not None):
        return _runs(line, path_zs(line, cor.from_z, cor.to_z, half), cor.rough, half)
    winds = winding_legs(cor, rooms, tunnel_for(cor, spec))
    # Past a seam the passage takes the other wall's look, and with it its unevenness.
    seam_leg = (None if t is None or not t.floor_material
                else _seam_leg(points, ((t.x, t.y), None, None), half, zs))
    out: List[Stretch] = []
    for k in range(len(points) - 1):
        if k == carry and (cor.steps != 0 or cor.ladder):
            out += _approaches(cor, rooms) if cor.steps < 0 else []
            continue
        ends = _leg_ends(points, k, half, zs)
        if ends is None or abs(zs[k] - zs[k + 1]) > 0.01:
            continue
        rough = t.rough if seam_leg is not None and k > seam_leg else cor.rough
        if k == seam_leg:
            out += [Stretch(ends[0], (t.x, t.y), zs[k], cor.rough),
                    Stretch((t.x, t.y), ends[1], zs[k], t.rough)]
        elif winds[k] is not None and cor.steps == 0 and rough > 0:
            out += _runs(winds[k], [zs[k]] * len(winds[k]), rough, half)
        else:
            out.append(Stretch(ends[0], ends[1], zs[k], rough))
    return out


def _runs(line, zs, rough, half) -> List[Stretch]:
    """The level runs of a winding line that go along x or y, each shortened by the mitre at a
    turn, two in one line joined."""
    def mitre(i):
        if i <= 0 or i >= len(line) - 1:
            return 0.0
        (ax, ay), (bx, by), (cx, cy) = line[i - 1], line[i], line[i + 1]
        turn = math.atan2(cy - by, cx - bx) - math.atan2(by - ay, bx - ax)
        turn = abs((turn + math.pi) % (2 * math.pi) - math.pi)
        return half * math.tan(min(turn, 2.5) / 2)

    out: List[Stretch] = []
    for i, (p, q) in enumerate(zip(line, line[1:])):
        length, m0, m1 = math.dist(p, q), mitre(i), mitre(i + 1)
        if length - m0 - m1 <= 0.5 or abs(zs[i] - zs[i + 1]) > 0.01:
            continue
        if min(abs(p[0] - q[0]), abs(p[1] - q[1])) > 1e-6:
            continue
        ux, uy = (q[0] - p[0]) / length, (q[1] - p[1]) / length
        a, b = (p[0] + ux * m0, p[1] + uy * m0), (q[0] - ux * m1, q[1] - uy * m1)
        if out and math.dist(out[-1].end, a) < 1e-6 and abs(out[-1].z - zs[i]) < 0.01:
            out[-1] = Stretch(out[-1].start, b, zs[i], rough)
        else:
            out.append(Stretch(a, b, zs[i], rough))
    return out


def _approaches(cor, rooms) -> List[Stretch]:
    """The level ends of a planned stair's leg, before its flights and after them."""
    lay = stair_layout(cor, rooms)
    # a flooded stair runs a channel along its ends
    if lay is None or lay.cramped or lay.dug_ramp or cor.shaft:
        return []
    axis = 0 if lay.along_x else 1
    first, last, cross = lay.start[axis], lay.end[axis], lay.start[1 - axis]
    way = 1.0 if last > first else -1.0
    if lay.plan.switchback:
        x0, y0, x1, y1 = lay.stairwell
        low, high = (x0, x1) if lay.along_x else (y0, y1)
        foot, head = (low, high) if way > 0 else (high, low)
    else:
        plan = lay.plan
        run = plan.risers * plan.tread + (plan.flights - 1) * (plan.landing if plan.flights > 1 else 0.0)
        foot = first + way * (abs(last - first) - run) / 2
        head = foot + way * run
    out = []
    for a, b, z in ((first, foot, lay.from_z), (head, last, lay.to_z)):
        if way * (b - a) > 0.5:
            p, q = ((u, cross) if axis == 0 else (cross, u) for u in (a, b))
            out.append(Stretch(p, q, z, 0.0))
    return out
