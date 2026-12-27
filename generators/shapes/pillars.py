"""The shape of a pillar that reaches the roof (step 497, pick a of the owner's five): in a laid
room brick between a stone foot and a moulded stone cap; in raw rock or ice a natural column,
wider at both ends.

:func:`pillar_of` gives the sides of one pillar of a room. It knows no material: a side says what
part of the pillar it is, and how far round it stands, and the mesh builder lays its picture.

z is the world's. The head hangs from the lowest roof over its whole outline and runs on into a
roof that slopes, never over the room's top. The foot goes down to the bed of a sunken floor, and
in a flooded room is measured from the water. All sizes are a man's and grow with the pillar's
own width.
"""

from __future__ import annotations

import math
from typing import Callable, List, NamedTuple, Sequence, Tuple

from ..room_features import CUT_KINDS, PILLAR, Feature
from ..zone_spec import RoomSpec
from .courses import Flat, Point, corners_of, moved, turn
from .plinth import room_rng

#: A side's part: the stone block of the foot, its sloping shoulder, the brick of the body, the
#: stone cap's spread and slab, a level ledge, a natural column's rock, an end nobody sees.
FOOT, SHOULDER, BODY, SPREAD, SLAB, LEDGE, ROCK, HIDDEN = (
    "foot", "shoulder", "body", "spread", "slab", "ledge", "rock", "hidden")

#: How far the foot and the head stand out of the outline, and the least a head stands out.
FOOT_OUT, HEAD_OUT, LEAST_HEAD_OUT, NECK_OUT = 0.45, 1.45, 0.2, -0.6
#: Two heads of neighbouring pillars keep this far apart.
HEADS_APART = 0.3
#: How far a natural column's body may stand inside its outline, and the height up to which it
#: stands no further out than its foot.
INSIDE, FOOT_HIGH = 1.5, 9.0
#: A roof that falls by no more than this over a head is level.
LEVEL = 0.05
#: A roof within this of its highest point counts as level with it, or a sliver is left.
SLIVER = 0.02
#: The body comes in rows about this tall: the game's light is one colour a corner.
ROW = 14.0
#: The widths a man's pillar stands between. A wider one is a bigger race's and a narrower one a
#: smaller's, and its parts are larger or smaller with it.
MANS_WIDTH = (9.0, 16.5)


class Side(NamedTuple):
    """One flat face, its corners counter-clockwise from the front; for a side that stands round
    the pillar, how far round each corner is (0 to 1)."""

    corners: Tuple[Point, ...]
    part: str
    share: Tuple[float, ...] = ()


class Ground(NamedTuple):
    """What a pillar stands on and under, world heights: the lowest floor its foot reaches and the
    floor its foot is measured from, the lowest and the highest roof over its head, and the roof at
    a point. ``sunk``: the foot goes down under the room's floor, into a floor cut."""

    foot: float
    floor: float
    low: float
    high: float
    roof: Callable[[float, float], float]
    sunk: bool = False


# Outlines
# ---------------------------------------------------------------------------

def _width(points: Sequence[Flat]) -> float:
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return min(max(xs) - min(xs), max(ys) - min(ys))


def scale_of(points: Sequence[Flat]) -> float:
    """How much larger than a man's pillar's the parts of this one are."""
    width, (least, most) = _width(points), MANS_WIDTH
    return width / least if width < least else max(1.0, width / most)


def reaches_roof(feature: Feature) -> bool:
    """A pillar with no height of its own stands up to the roof."""
    return feature.kind == PILLAR and feature.height <= 0


def foot_of(feature: Feature) -> List[Flat]:
    """The ground a Feature covers: its plan, or the foot of a pillar that reaches the roof."""
    if not reaches_roof(feature):
        return list(feature.plan)
    points = corners_of(feature.plan)
    return moved(points, FOOT_OUT * scale_of(points))


def reach_of(points: Sequence[Flat]) -> List[Flat]:
    """The outline no part of a pillar on ``points`` stands out of, with no hollow corner."""
    ring = sorted(moved(points, HEAD_OUT * scale_of(points) + 0.05))
    halves: List[Flat] = []
    for run in (ring, ring[::-1]):
        half: List[Flat] = []
        for p in run:
            while len(half) > 1 and turn(half[-2], half[-1], p) <= 1e-9:
                half.pop()
            half.append(p)
        halves += half[:-1]
    return halves


def _gap(one: Sequence[Flat], other: Sequence[Flat]) -> float:
    """How far apart two outlines stand that do not cross."""
    def off(p, a, b):
        ab = (b[0] - a[0], b[1] - a[1])
        along = ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / (ab[0] ** 2 + ab[1] ** 2 or 1.0)
        along = min(1.0, max(0.0, along))
        return math.dist(p, (a[0] + ab[0] * along, a[1] + ab[1] * along))
    return min(off(c, a, b) for p, q in ((one, other), (other, one))
               for a, b in zip(q, list(q[1:]) + list(q[:1])) for c in p)


def head_out(room: RoomSpec, feature: Feature) -> float:
    """How far the head of a pillar of ``room`` stands out: at most half the way to its
    neighbour's."""
    points = corners_of(feature.plan)
    apart = min((_gap(points, corners_of(other.plan)) for other in room.features
                 if other is not feature and reaches_roof(other)), default=math.inf)
    return max(LEAST_HEAD_OUT, min(HEAD_OUT * scale_of(points), (apart - HEADS_APART) / 2))


def _meet(one: Sequence[Flat], other: Sequence[Flat]) -> bool:
    """Whether two outlines with no hollow corner, counter-clockwise, share any ground."""
    for p, q in ((one, other), (other, one)):
        for a, b in zip(p, list(p[1:]) + list(p[:1])):
            if all(turn(a, b, c) <= 1e-6 for c in q):
                return False
    return True


def ground_of(room: RoomSpec, points: Sequence[Flat], out: float, water: float = -math.inf) -> Ground:
    """What a pillar of ``room`` on ``points`` stands on and under, its head ``out`` out. A foot
    over a sunken floor goes down to its bed, and in a flooded room (``water``, its line) the foot
    is as tall over the water as it is over a dry floor."""
    # Plain floats: a spec just planned may hold numpy's, whose sums round another way than a
    # reloaded spec's, and a zone rebuilt from its spec must come out the same.
    z0, z1, water = float(room.floor_z), float(room.floor_z + room.height), float(water)
    base = moved(points, FOOT_OUT * scale_of(points))
    foot, floor = z0, z0
    for cut in room.features:
        if cut.kind in CUT_KINDS and _meet(base, corners_of(cut.plan)):
            foot = min(foot, z0 + float(cut.height))
    if room.outline is None:
        return Ground(foot, max(floor, water), z1, z1, lambda _x, _y: z1, foot < z0 - 0.05)
    outline = room.outline
    floor = max(floor + float(outline.relief_over(outline.lift, base)[1]), water)
    least, most = (float(v) for v in outline.relief_over(outline.drop, moved(points, out)))
    return Ground(foot, floor, z1 - most, z1 - least,
                  lambda x, y: z1 - float(outline.relief_at(outline.drop, x, y)), foot < z0 - 0.05)


def _between(least: float, share: float, most: float) -> float:
    return min(max(share, least), most)


def _foot_height(ground: Ground, scale: float) -> float:
    """How tall a laid pillar's foot block stands over the floor it is measured from."""
    return _between(2.0 * scale, 0.12 * (ground.low - ground.floor), 3.6 * scale)


def lowest_ledge(room: RoomSpec, feature: Feature) -> float:
    """The height no up-facing side of a pillar of ``room`` lies under, laid or hewn: the top of
    its foot block. Read from the floor under the pillar: a room's greatest lift may be
    elsewhere."""
    points = corners_of(feature.plan)
    ground = ground_of(room, points, head_out(room, feature))
    return ground.floor + _foot_height(ground, scale_of(points)) - 0.05


# Faces
# ---------------------------------------------------------------------------

def _shares(ring: Sequence[Point]) -> List[float]:
    """How far round the ring each point stands, and 1 for the way back to the first."""
    runs = [0.0]
    for a, b in zip(ring, list(ring[1:]) + list(ring[:1])):
        runs.append(runs[-1] + math.dist(a[:2], b[:2]))
    return [run / (runs[-1] or 1.0) for run in runs]


def _area(a: Point, b: Point, c: Point) -> float:
    u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
    return math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2


def loft(rings: Sequence[Sequence[Point]], parts: Sequence[str],
         round_of: Sequence[float] = ()) -> List[Side]:
    """The sides through ``rings``, bottom to top, each with as many points as the next, going
    counter-clockwise; ``parts[k]`` is what stands between ring k and the next. Two rings at one
    height make a ledge. ``round_of`` gives how far round each point stands at every height, so
    that a picture runs straight up; without it each ring is measured by itself."""
    out: List[Side] = []
    for low, high, part in zip(rings, rings[1:], parts):
        from_low, from_high = round_of or _shares(low), round_of or _shares(high)
        n = len(low)
        for j in range(n):
            a, b, c, d = low[j], low[(j + 1) % n], high[(j + 1) % n], high[j]
            sa, sb, sc, sd = from_low[j], from_low[j + 1], from_high[j + 1], from_high[j]
            if part == ROCK or min(_area(a, b, c), _area(a, c, d)) < 1e-6:  # twisted, or a point
                for tri, share in (((a, b, c), (sa, sb, sc)), ((a, c, d), (sa, sc, sd))):
                    if _area(*tri) >= 1e-6:
                        out.append(Side(tri, part, share))
            else:
                out.append(Side((a, b, c, d), part, (sa, sb, sc, sd)))
    return out


def end(ring: Sequence[Point], up: bool) -> List[Side]:
    """The face that closes a solid at ``ring``, looking up or down: two triangles over four
    corners, else fanned from its middle, so it holds for an uneven ring."""
    points = [p for i, p in enumerate(ring) if math.dist(p, ring[i - 1]) > 1e-6]
    if len(points) == 4:
        return [Side(tuple(points) if up else tuple(points[::-1]), HIDDEN)]
    middle = tuple(sum(p[k] for p in points) / len(points) for k in range(3))
    return [Side((middle, a, b) if up else (middle, b, a), HIDDEN)
            for a, b in zip(points, points[1:] + points[:1])]


def _floor_caps(rings: Sequence[Sequence[Point]], ground: Ground) -> List[Side]:
    """Where the skin goes down into a sunken floor, two faces back to back inside it at the
    floor, seen by nobody (``pillar_faces`` keeps the upper one from reading as floor). The walk gate reads a room's faces from its floor up, and without them
    the ring at the floor is an edge only one face uses."""
    if not ground.sunk or rings[0][0][2] >= ground.floor - 0.5:
        return []
    ring = next(r for r in rings[1:] if abs(r[0][2] - ground.floor) < 1e-6)
    return end(ring, True) + end(ring, False)


def _at(points: Sequence[Flat], z: float) -> List[Point]:
    return [(x, y, z) for x, y in points]


# The two pillars
# ---------------------------------------------------------------------------

def foot_and_cap(points: Sequence[Flat], ground: Ground, out: float, scale: float) -> List[Side]:
    """A laid pillar, one closed skin: a stone foot block, its shoulder, the brick body standing
    in from them, a moulded stone cap and its slab under the roof. An outline of more corners than
    four has its foot sloped from the floor, with no block under the slope."""
    h = ground.low - ground.floor
    body = -min(0.11 * _width(points), 1.1 * scale)
    foot_high = _foot_height(ground, scale)
    cap, slab = _between(2.2 * scale, 0.11 * h, 3.6 * scale), _between(1.2 * scale, 0.06 * h, 2.2 * scale)
    block_top, shoulder = ground.floor + foot_high, ground.floor + foot_high + 1.1 * scale
    cap_foot, cap_top = ground.low - slab - cap, ground.low - slab

    def ring(off, z):
        return _at(moved(points, off), z)

    wide = FOOT_OUT * scale
    rings, parts = [ring(wide, ground.foot)], []
    down = ground.floor - ground.foot                   # a foot that goes down into a sunken floor
    if down > 0.5:
        courses = max(1, round(down / (4.5 * scale)))
        rings += [ring(wide, ground.foot + down * k / courses) for k in range(1, courses + 1)]
        parts += [FOOT] * courses
    if len(points) == 4:
        rings.append(ring(wide, block_top))
        parts.append(FOOT)
    rows = max(1, round((cap_foot - shoulder) / ROW))
    for k in range(rows + 1):
        rings.append(ring(body, shoulder + (cap_foot - shoulder) * k / rows))
        parts.append(SHOULDER if k == 0 else BODY)
    rings += [ring(out, cap_top), ring(out, ground.low)]
    parts += [SPREAD, SLAB]
    if ground.high - ground.low > LEVEL:                # run on into a roof that slopes
        neck = ring(NECK_OUT * scale, ground.high)
        if len(points) == 4:
            rings += [ring(NECK_OUT * scale, ground.low), neck]
            parts += [LEDGE, BODY]
        else:                                           # no room in 70 triangles for a ledge
            rings.append(neck)
            parts.append(SPREAD)
    return loft(rings, parts) + end(rings[0], False) + end(rings[-1], True) + _floor_caps(rings, ground)


def _way_out(points: Sequence[Flat], middle: Flat, angle: float) -> float:
    """How far it is from ``middle`` to the outline going at ``angle``."""
    way, best = (math.cos(angle), math.sin(angle)), math.inf
    for a, b in zip(points, list(points[1:]) + list(points[:1])):
        edge = (b[0] - a[0], b[1] - a[1])
        cross = way[0] * edge[1] - way[1] * edge[0]
        if abs(cross) < 1e-9:
            continue
        off = (a[0] - middle[0], a[1] - middle[1])
        far = (off[0] * edge[1] - off[1] * edge[0]) / cross
        along = (off[0] * way[1] - off[1] * way[0]) / cross
        if far > 0 and -1e-6 <= along <= 1 + 1e-6:
            best = min(best, far)
    return best


def _depth(points: Sequence[Flat], x: float, y: float) -> float:
    """How far (x, y) stands inside the outline; below zero, outside it."""
    return min(turn(a, b, (x, y)) / math.dist(a, b)
               for a, b in zip(points, list(points[1:]) + list(points[:1])))


class _Column:
    """The eight ways round an uneven column over an outline, the first toward the middle of a
    side, and the rings built on them."""

    def __init__(self, points: Sequence[Flat], rng, scale: float):
        self.points, self.rng, self.scale = points, rng, scale
        self.middle = (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))
        start = math.atan2((points[0][1] + points[1][1]) / 2 - self.middle[1],
                           (points[0][0] + points[1][0]) / 2 - self.middle[0])
        self.angles = [start + (k + rng.uniform(-0.07, 0.07)) * math.tau / 8 for k in range(8)]

    def ring(self, out: float, wobble: float, most: float) -> List[Flat]:
        """A ring each of whose points stands ``out`` from the outline (below zero, inside it),
        give or take ``wobble``, at most ``most`` out and ``INSIDE`` in (a man's)."""
        ring = []
        for angle in self.angles:
            way = (math.cos(angle), math.sin(angle))
            aim = out + self.rng.uniform(-wobble, wobble) * self.scale
            aim = min(max(aim, (LEAST_HEAD_OUT - INSIDE) * self.scale), most)
            step = _way_out(self.points, self.middle, angle) + aim
            for _try in range(8):                   # measured square to the sides
                x, y = self.middle[0] + way[0] * step, self.middle[1] + way[1] * step
                step += _depth(self.points, x, y) + aim
            ring.append((self.middle[0] + way[0] * step, self.middle[1] + way[1] * step))
        return ring


def flared_rock(points: Sequence[Flat], ground: Ground, out: float, scale: float, rng) -> List[Side]:
    """A natural column, one closed skin: wide at its foot, drawn in, and spreading wide into the
    roof, its widest ring following the roof."""
    column = _Column(points, rng, scale)
    h = ground.low - ground.floor
    wide = FOOT_OUT * scale

    def level_ring(z, off, wobble):
        high = z - ground.floor > FOOT_HIGH * scale
        return _at(column.ring(off, wobble, out if high else wide), z)

    rings = [level_ring(ground.foot, wide, 0.0)]
    if ground.floor - ground.foot > 0.5:
        rings.append(level_ring(ground.floor, wide, 0.0))
    rings += [level_ring(ground.floor + min(5.0 * scale, 0.22 * h), -1.3 * scale, 0.15),
              level_ring(ground.floor + 0.5 * h, -1.2 * scale, 0.3),
              level_ring(ground.low - min(9.0 * scale, 0.3 * h), -1.3 * scale, 0.15)]
    top = column.ring(out, 0.02, out)

    def roof(x, y):
        z = ground.roof(x, y)
        return ground.high if ground.high - z < SLIVER else z

    rings.append([(x, y, roof(x, y)) for x, y in top])
    if ground.high - ground.low > LEVEL:                # run on into a roof that slopes
        rings.append(_at(top, ground.high))
    # One share for each way round at every height, the mean of the rings', so the picture runs
    # straight up and no ring is much worse off than another.
    round_of = [sum(shares) / len(rings) for shares in zip(*(_shares(ring) for ring in rings))]
    return (loft(rings, [ROCK] * (len(rings) - 1), round_of)
            + end(rings[0], False) + end(rings[-1], True) + _floor_caps(rings, ground))


def pillar_of(room: RoomSpec, feature: Feature, laid: bool, water: float = -math.inf) -> List[Side]:
    """The sides of a pillar of ``room`` that reaches its roof, in laid stone or hewn from rock.
    ``water``: the line of the room's flood, where it has one."""
    points = corners_of(feature.plan)
    out = head_out(room, feature)
    ground = ground_of(room, points, out, water)
    scale = scale_of(points)
    if laid:
        return foot_and_cap(points, ground, out, scale)
    return flared_rock(points, ground, out, scale, room_rng(room, feature.plan))
