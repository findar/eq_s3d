"""Cut stone laid in courses (step 497): what a block and a platform share, the rim round a
drop, and a step's front.

A shape is a list of faces. A face has its corners counter-clockwise from the front, where each
sits on its picture (in tiles, ``v`` down the picture) and whether it wears the floor's picture
in place of the stone's. Heights and places are the caller's.

What the stone looks like is handed in: :class:`CutStone` (dressed stone, whole stones in whole
courses) or :class:`Plain` (a picture at its own size, for rock and for a zone that names no
stone). ``hewn`` says which of the two shapes to build: even and coursed, or rough.
"""

from __future__ import annotations

import math
from typing import Callable, List, NamedTuple, Sequence, Tuple

Flat = Tuple[float, float]
Point = Tuple[float, float, float]

#: A picture is this many pixels square, as every tile of the texture sheet is.
TILE = 256


class Face(NamedTuple):
    """One flat triangle."""

    corners: Tuple[Point, ...]
    uv: Tuple[Flat, ...]
    on_floor: bool = False      # it wears the floor's picture, not the shape's stone


class CutStone(NamedTuple):
    """Dressed stone, a strip of a door frame's picture: stones ``band`` pixels high and ``along``
    pixels wide. A course is about ``course`` u high and a stone ``stretch`` courses long, no
    shorter than ``shortest``; a level face's stones are about ``across`` by ``deep`` u."""

    band: float
    along: float
    course: float
    stretch: float
    shortest: float
    across: float
    deep: float
    hewn: bool = False
    slant: float = 0.0      # the share of a moulded cap's height that slants out under it
    margin: float = 0.0     # how many pixels inside a stone's joints a plain strip stays

    def courses(self, height: float) -> int:
        """How many whole courses a face ``height`` high shows."""
        return max(1, round(height / self.course))

    def length(self, height: float) -> float:
        """How long a stone of a face ``height`` high is."""
        return max(self.stretch * height / self.courses(height), self.shortest)

    def on_side(self, run: float, high: float, height: float, stone: float) -> Flat:
        """The place of a point ``run`` u along a face ``height`` high, ``high`` of the way down
        it, in stones ``stone`` u long."""
        return run / stone * self.along / TILE, high * self.courses(height) * self.band / TILE

    def on_level(self, corners: Sequence[Point], ring: Sequence[Flat]) -> Tuple[Flat, ...]:
        """The places of a level face's corners: whole stones across and back over ``ring``."""
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        wide, deep = max(xs) - min(xs), max(ys) - min(ys)
        across = max(1, round(wide / self.across)) * self.along / TILE
        back = max(1, round(deep / self.deep)) * self.band / TILE
        return tuple(((p[0] - min(xs)) / wide * across, (p[1] - min(ys)) / deep * back)
                     for p in corners)


class Sliced(CutStone):
    """Dressed stone for a face that may be lower than a course, as a block's lip is: such a face
    shows a slice of a stone, from its top joint down, at the stone's own size, where
    :class:`CutStone` would squash a whole course into it."""

    __slots__ = ()

    def courses(self, height: float) -> float:
        """How many courses a face ``height`` high shows: under one, the share of it."""
        return height / self.course if height < self.course else super().courses(height)


class Plain(NamedTuple):
    """A picture at its own size, ``per_unit`` repeats to a unit: the rock a shape is hewn from,
    or a wall's own picture where a zone names no cut stone."""

    per_unit: float
    hewn: bool = True
    slant: float = 0.45     # a block's cap in a plain picture keeps the longer slant


def in_the_plane(corners: Sequence[Point], per_unit: float) -> Tuple[Flat, ...]:
    """The places of a triangle's corners on a picture laid flat in the triangle's own plane, ``u``
    to a viewer's right and ``v`` down the face, so a sloped face keeps the picture's size."""
    a, b, c = corners
    normal = _unit(_cross(_minus(b, a), _minus(c, a)))
    across = _cross((0.0, 0.0, 1.0), normal)
    if math.hypot(*across) < 0.25:          # nearly level: up is no guide, so take north
        across = _cross((0.0, 1.0, 0.0), normal)
    across = _unit(across)
    up = _cross(normal, across)
    return tuple((_dot(p, across) * per_unit, -_dot(p, up) * per_unit) for p in (a, b, c))


def _minus(a, b):
    return tuple(p - q for p, q in zip(a, b))


def _dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    size = math.sqrt(_dot(a, a)) or 1.0
    return tuple(p / size for p in a)


# Outlines
# ---------------------------------------------------------------------------

def turn(a: Flat, b: Flat, p: Flat) -> float:
    """Above zero where ``p`` lies left of the line from ``a`` to ``b``, below zero right of it."""
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def corners_of(outline: Sequence[Flat]) -> List[Flat]:
    """The outline's corners counter-clockwise: a point given twice, or in the middle of a straight
    side, is no corner and is left out."""
    points = [(float(p[0]), float(p[1])) for p in outline]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    points = points if area > 0 else points[::-1]
    points = [p for i, p in enumerate(points) if math.dist(p, points[i - 1]) > 0.05]
    return [p for i, p in enumerate(points)
            if abs(turn(points[i - 1], p, points[(i + 1) % len(points)])) > 1e-4]


def _mitred(points: Sequence[Flat], out: float) -> List[Flat]:
    """The outline with every side moved ``out`` outward (inward when negative)."""
    moved = []
    for i in range(len(points)):
        a, b, c = points[i - 1], points[i], points[(i + 1) % len(points)]
        normals = []
        for p, q in ((a, b), (b, c)):
            size = math.dist(p, q)
            normals.append(((q[1] - p[1]) / size, -(q[0] - p[0]) / size))
        (ax, ay), (bx, by) = normals
        scale = out / max(1 + ax * bx + ay * by, 0.2)
        moved.append((b[0] + (ax + bx) * scale, b[1] + (ay + by) * scale))
    return moved


def _sound(ring: Sequence[Flat], points: Sequence[Flat]) -> bool:
    """Whether a moved outline is still one: every side runs the way it did and no two cross."""
    count = len(ring)
    for i in range(count):
        a, b = ring[i], ring[(i + 1) % count]
        p, q = points[i], points[(i + 1) % count]
        if (b[0] - a[0]) * (q[0] - p[0]) + (b[1] - a[1]) * (q[1] - p[1]) <= 0.05:
            return False
        for j in range(i + 2, count if i else count - 1):
            c, d = ring[j], ring[(j + 1) % count]
            if turn(a, b, c) * turn(a, b, d) < 0 and turn(c, d, a) * turn(c, d, b) < 0:
                return False
    return True


def moved(points: Sequence[Flat], out: float) -> List[Flat]:
    """The outline's corners with every side moved ``out``, or as much of ``out`` as it can take
    where it has sides too short for all of it."""
    for share in (1.0, 0.7, 0.45, 0.25, 0.1):
        ring = _mitred(points, out * share)
        if not out or _sound(ring, points):
            return ring
    return list(points)


def _mitred_sides(points: Sequence[Flat], outs: Sequence[float]) -> List[Flat]:
    """The outline with its side from corner ``i`` moved ``outs[i]`` outward, each side on its
    own: the corners are where the moved lines meet."""
    ring = []
    for i, corner in enumerate(points):
        (ax, ay), (bx, by) = _outward(points[i - 1], corner), _outward(corner, points[(i + 1) % len(points)])
        before, after = outs[i - 1], outs[i]
        across = ax * by - ay * bx
        if abs(across) < 0.05:          # the two sides all but run on: move only as both do
            both = after if before == after else 0.0
            ring.append((corner[0] + bx * both, corner[1] + by * both))
        else:
            ring.append((corner[0] + (before * by - after * ay) / across,
                         corner[1] + (ax * after - bx * before) / across))
    return ring


def moved_sides(points: Sequence[Flat], outs: Sequence[float]) -> List[Flat]:
    """:func:`moved` with a distance for each side: ``outs[i]`` is the side from corner ``i``'s."""
    for share in (1.0, 0.7, 0.45, 0.25, 0.1):
        ring = _mitred_sides(points, [out * share for out in outs])
        if _sound(ring, points):
            return ring
    return list(points)


def narrowest(points: Sequence[Flat]) -> float:
    """The shortest way across the outline, a side to its farthest corner."""
    widths = []
    for i, a in enumerate(points):
        b = points[(i + 1) % len(points)]
        widths.append(max(abs(turn(a, b, p)) / math.dist(a, b) for p in points))
    return min(widths)


def at_height(ring: Sequence[Flat], z: float) -> List[Point]:
    """A ring of floor points lifted to height ``z``."""
    return [(x, y, z) for x, y in ring]


def triangles(ring: Sequence[Point]) -> List[Tuple[Point, ...]]:
    """A ring of points going counter-clockwise, cut into triangles by its ears. A point in the
    middle of a straight side stays a corner of a triangle, so no edge is left unmatched."""
    ring, out = list(ring), []

    def is_ear(i):
        a, b, c = ring[i - 1], ring[i], ring[(i + 1) % len(ring)]
        return turn(a, b, c) > 1e-6 and not any(
            turn(a, b, p) > -1e-6 and turn(b, c, p) > -1e-6 and turn(c, a, p) > -1e-6
            for p in ring if p not in (a, b, c))

    while len(ring) > 3:
        ears = [i for i in range(len(ring)) if is_ear(i)]
        if not ears:
            raise ValueError("a ring that crosses itself")
        i = min(ears, key=lambda i: math.dist(ring[i - 1], ring[(i + 1) % len(ring)]))
        out.append((ring[i - 1], ring[i], ring[(i + 1) % len(ring)]))
        del ring[i]
    out.append(tuple(ring))
    return out


# Faces
# ---------------------------------------------------------------------------

def band(low: Sequence[Point], high: Sequence[Point], stone, long_stone: float = 0.0) -> List[Face]:
    """The faces between two rings with a point each, two to a side: a wall, a slope or a ledge.
    Cut stone: the picture's top is at ``high`` and each side shows whole stones, each about
    ``long_stone`` long where that is given. Rock and a plain picture run on round, level with the
    world."""
    out, begun, count = [], 0.0, len(low)
    for i in range(count):
        a, b = low[i], low[(i + 1) % count]
        c, d = high[(i + 1) % count], high[i]
        size = math.dist(a[:2], b[:2]) or 1.0
        way = ((b[0] - a[0]) / size, (b[1] - a[1]) / size)
        height = max(math.dist(a, d), math.dist(b, c))
        start = 0.0 if isinstance(stone, CutStone) else begun
        run = {a: start, b: start + size}
        for point in (c, d):
            run[point] = start + (point[0] - a[0]) * way[0] + (point[1] - a[1]) * way[1]
        begun += size
        if isinstance(stone, CutStone):
            length = size / max(1, round(size / (long_stone or stone.length(height))))
            down = {a: 1.0, b: 1.0, c: 0.0, d: 0.0}
        for corners in ((a, b, c), (a, c, d)):
            if isinstance(stone, CutStone):
                uv = tuple(stone.on_side(run[p], down[p], height, length) for p in corners)
            else:
                uv = tuple((run[p] * stone.per_unit, -p[2] * stone.per_unit) for p in corners)
            out.append(Face(corners, uv))
    return out


def rock_bands(rings: Sequence[Sequence[Point]], per_unit: float) -> List[Face]:
    """The sides of a shape hewn from the rock, through ``rings`` (the outline at its foot first, a
    point for each corner): each side's picture runs up over every ring with no break, measured
    up the slope. Along a side it is laid by the world, from where the side begins on the
    outline, so it isn't skewed where a ring is drawn in."""
    count = len(rings[0])
    foot = [point[:2] for point in rings[0]]
    begins = [0.0]
    for i in range(count - 1):
        begins.append(begins[-1] + math.dist(foot[i], foot[(i + 1) % count]))
    up = [-rings[0][0][2]]                              # one height round each ring
    for low, high in zip(rings, rings[1:]):
        up.append(up[-1] - sum(math.dist(a, b) for a, b in zip(low, high)) / count)
    out = []
    for k, (low, high) in enumerate(zip(rings, rings[1:])):
        for i in range(count):
            j = (i + 1) % count
            size = math.dist(foot[i], foot[j])
            way = ((foot[j][0] - foot[i][0]) / size, (foot[j][1] - foot[i][1]) / size)
            a, b, c, d = low[i], low[j], high[j], high[i]
            places = {}
            for point, ring in ((a, k), (b, k), (c, k + 1), (d, k + 1)):
                run = begins[i] + (point[0] - foot[i][0]) * way[0] + (point[1] - foot[i][1]) * way[1]
                places[point] = (run * per_unit, up[ring] * per_unit)
            out += [Face(three, tuple(places[p] for p in three)) for three in ((a, b, c), (a, c, d))]
    return out


def level(ring: Sequence[Flat], z: float, up: bool, stone) -> List[Face]:
    """A level face over a ring at height ``z``, seen from above (``up``) or below."""
    out = []
    for triangle in triangles(at_height(ring, z)):
        corners = triangle if up else triangle[::-1]
        uv = (stone.on_level(corners, ring) if isinstance(stone, CutStone)
              else in_the_plane(corners, stone.per_unit))
        out.append(Face(corners, uv))
    return out


def rough_ring(points: Sequence[Flat], out: float, z: float, rng, wobble: float,
               most_out: float = 0.45) -> List[Point]:
    """A ring at height ``z``: the outline moved ``out``, each corner then pushed toward or away
    from the middle unevenly, at most ``wobble`` inward. No corner stands further than
    ``most_out`` out of the outline."""
    middle = (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))
    ring = []
    for (ox, oy), (x, y) in zip(points, moved(points, out)):
        pull = rng.uniform(-wobble, 0.08)
        reach = math.dist((x, y), middle) or 1.0
        if out > 0:
            pull = min(pull, most_out - math.dist((ox, oy), (x, y)))
        ring.append((x + (x - middle[0]) / reach * pull, y + (y - middle[1]) / reach * pull, z))
    return ring


# A course round a hole (step 497, S-497-Req-8)
# ---------------------------------------------------------------------------

class RimCell(NamedTuple):
    """A convex, counter-clockwise part of the course round a hole, and where a plan point on it
    sits on the stone's picture."""

    corners: Tuple[Flat, ...]
    place: Callable[[float, float], Flat]


def rim_corners(rim: Sequence[Flat]) -> List[Flat]:
    """The corners of the counter-clockwise ``rim`` where it turns: a point given twice, or in the
    middle of a straight side, is left out, so a side's stones are fitted to the whole side."""
    points = [(float(p[0]), float(p[1])) for p in rim]
    points = [p for i, p in enumerate(points) if math.dist(p, points[i - 1]) > 1e-6]
    return [p for i, p in enumerate(points)
            if abs(turn(points[i - 1], p, points[(i + 1) % len(points)])) > 1e-4]


def _outward(a: Flat, b: Flat) -> Flat:
    """The way out of a counter-clockwise outline across its side from ``a`` to ``b``."""
    size = math.dist(a, b)
    return (b[1] - a[1]) / size, -(b[0] - a[0]) / size


def _turn_at(points: Sequence[Flat], i: int) -> float:
    """By how many radians the outline turns at corner ``i``."""
    (ax, ay) = _outward(points[i - 1], points[i])
    (bx, by) = _outward(points[i], points[(i + 1) % len(points)])
    return math.acos(max(-1.0, min(1.0, ax * bx + ay * by)))


def mitre_reach(points: Sequence[Flat]) -> float:
    """How far the farthest corner of a course one unit wide stands from its corner of the
    convex outline ``points``: more than one, as the two sides' outer edges meet past it."""
    return max(1.0 / math.cos(_turn_at(points, i) / 2) for i in range(len(points)))


def _side_cell(points: Sequence[Flat], i: int, wide: float, stone: CutStone, long_stone: float,
               ends: Tuple[float, float]) -> RimCell:
    """The course along the side from corner ``i``, in whole stones. ``ends`` says for its two
    corners how far the side's end leans out along it per unit across: the mitre's slant, or
    nothing where the stones stop square."""
    a, b = points[i], points[(i + 1) % len(points)]
    length = math.dist(a, b)
    way = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
    out = _outward(a, b)
    start, stop = ends
    stones = max(1, round((length + wide * (start + stop) / 2) / long_stone))

    def place(x: float, y: float) -> Flat:
        run = (x - a[0]) * way[0] + (y - a[1]) * way[1]
        across = (x - a[0]) * out[0] + (y - a[1]) * out[1]
        # The share of the way from one end's line to the other's, so a joint lies on each.
        share = (run + across * start) / (length + across * (start + stop))
        return stone.on_side(share * length, across / wide, wide, length / stones)

    near = (a[0] + out[0] * wide - way[0] * start * wide, a[1] + out[1] * wide - way[1] * start * wide)
    far = (b[0] + out[0] * wide + way[0] * stop * wide, b[1] + out[1] * wide + way[1] * stop * wide)
    return RimCell((a, near, far, b), place)


def _affine(corners: Sequence[Flat], places: Sequence[Flat]) -> Callable[[float, float], Flat]:
    """The places over a triangle whose three corners sit at ``places``."""
    (ax, ay), (bx, by), (cx, cy) = corners
    whole = turn(corners[0], corners[1], corners[2])

    def place(x: float, y: float) -> Flat:
        second = turn((ax, ay), (x, y), (cx, cy)) / whole
        third = turn((ax, ay), (bx, by), (x, y)) / whole
        return tuple(places[0][k] + second * (places[1][k] - places[0][k])
                     + third * (places[2][k] - places[0][k]) for k in (0, 1))

    return place


def _corner_stone(corner: Flat, first: Flat, point: Flat, second: Flat, wide: float,
                  stone: CutStone) -> List[RimCell]:
    """The one whole stone that fills a sharp corner, between the square ends of the two sides'
    stones (``first`` and ``second``) and their outer edges' meeting ``point``. Its four edges
    are the four edges of one stone of the picture."""
    ring = (corner, first, point, second)
    places = [stone.on_side(run, high, wide, 1.0) for run, high in ((0, 0), (0, 1), (1, 1), (1, 0))]
    return [RimCell(tuple(ring[k] for k in three), _affine([ring[k] for k in three],
                                                          [places[k] for k in three]))
            for three in ((0, 1, 2), (0, 2, 3))]


def rim_course(points: Sequence[Flat], wide: float, stone: CutStone, long_stone: float,
               blunt: float) -> Tuple[List[Flat], List[RimCell]]:
    """A course ``wide`` across round the hole whose corners are ``points`` (:func:`rim_corners`,
    a convex outline): its outer ring, and the cells that share out all the ground between the
    two. Each side shows whole stones about ``long_stone`` long. At a turn of at most ``blunt``
    degrees a joint lies on the mitre; at a sharper one the two sides' stones stop square and one
    whole stone fills the corner."""
    stone = stone._replace(course=wide)                     # one course across
    count = len(points)
    turns = [_turn_at(points, i) for i in range(count)]
    sharp = [turned > math.radians(blunt) + 1e-6 for turned in turns]
    lean = [0.0 if sharp[i] else math.tan(turns[i] / 2) for i in range(count)]
    sides = [_side_cell(points, i, wide, stone, long_stone, (lean[i], lean[(i + 1) % count]))
             for i in range(count)]
    ring: List[Flat] = []
    cells: List[RimCell] = []
    for i, corner in enumerate(points):
        first, second = sides[i - 1].corners[2], sides[i].corners[1]
        if sharp[i]:
            (ax, ay), (bx, by) = _outward(points[i - 1], corner), _outward(corner, points[(i + 1) % count])
            scale = wide / (1 + ax * bx + ay * by)
            point = (corner[0] + (ax + bx) * scale, corner[1] + (ay + by) * scale)
            cells += _corner_stone(corner, first, point, second, wide, stone)
            ring += [first, point, second]
        else:
            ring.append(second)
        cells.append(sides[i])
    return ring, cells


def to_segment(point: Flat, a: Flat, b: Flat) -> float:
    """How far ``point`` is from the line from ``a`` to ``b``, its ends included."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    share = ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / (dx * dx + dy * dy or 1.0)
    share = max(0.0, min(1.0, share))
    return math.dist(point, (a[0] + dx * share, a[1] + dy * share))


def between(a: Sequence[Flat], b: Sequence[Flat]) -> float:
    """The shortest way between two outlines that don't cross."""
    return min(to_segment(point, start, end)
               for first, second in ((a, b), (b, a)) for point in first
               for start, end in zip(second, list(second[1:]) + list(second[:1])))


# A step's front (step 497, S-497-Req-9)
# ---------------------------------------------------------------------------

class StepFront(NamedTuple):
    """What the front of each step of a flight wears: whole cut stones of ``material``, one course
    as high as the step, each ``along`` by ``band`` pixels of the picture and drawn out to about
    ``long`` u. With no ``long`` it wears ``material``'s own picture at its own size: the floor's,
    on natural ground."""

    material: object                # the spec's Material
    along: float = 0.0
    band: float = 0.0
    long: float = 0.0

    def first_stone(self, step: int) -> int:
        """Which whole stone of the band the front of step ``step`` of a flight begins with.
        Neighbouring steps begin with different ones wherever the band holds more than one, so
        no stone of the picture stands over itself up a flight."""
        stones = max(1, round(TILE / self.along))
        # Two at a time where that still visits every stone: the eye reads it less as a slant.
        stride = 2 if stones > 3 and stones % 2 else 1
        return step * stride % stones

    def place_by_height(self, low: float, high: float) -> int:
        """The place in its flight of a step's front from ``low`` to ``high``: how many of its
        own heights up it stands. Read from the height, so it counts on through landings and
        from one flight to the next, and a rebuild gives the same."""
        # The risers of a stair stand a whole number of rises apart. The odd fraction keeps
        # their common remainder off the point where the floor steps.
        return math.floor(low / (high - low) + 0.2718)

    def places(self, wide: float, low: float, high: float, left: float,
               per_unit: float, step: int = 0) -> Tuple[Flat, ...]:
        """The places of the corners of a front ``wide`` across from ``low`` to ``high``: foot and
        head at a viewer's right, then head and foot at the left. ``left`` is how far along the
        viewer's right the left end stands, and ``per_unit`` the picture's repeats to a unit,
        both for a picture at its own size."""
        if not self.long:
            u0, u1 = left * per_unit, (left + wide) * per_unit
            return ((u1, -low * per_unit), (u1, -high * per_unit), (u0, -high * per_unit),
                    (u0, -low * per_unit))
        u0 = self.first_stone(step) * self.along / TILE
        u1 = u0 + max(1, round(wide / self.long)) * self.along / TILE
        v = self.band / TILE
        return (u1, v), (u1, 0.0), (u0, 0.0), (u0, v)


# A cap's slant (step 497 task 21)
# ---------------------------------------------------------------------------

def plain_strip(low: Sequence[Point], high: Sequence[Point], stone: CutStone) -> List[Face]:
    """The faces between two rings with a point each, two to a side, as :func:`band` makes them,
    but plain: each side wears the inside of one stone of the picture, the stone's longer way
    along the side, so no joint shows. It is for a slant too low to hold a course."""
    turned = stone.band > stone.along                       # the stone's long way is down the picture
    long, short = max(stone.along, stone.band), min(stone.along, stone.band)
    out, count = [], len(low)
    for i in range(count):
        a, b = low[i], low[(i + 1) % count]
        c, d = high[(i + 1) % count], high[i]
        size = math.dist(a[:2], b[:2]) or 1.0
        way = ((b[0] - a[0]) / size, (b[1] - a[1]) / size)
        run = {p: (p[0] - a[0]) * way[0] + (p[1] - a[1]) * way[1] for p in (a, b, c, d)}
        first, last = min(run.values()), max(run.values())  # the upper ring reaches past the lower
        along = {p: (run[p] - first) / ((last - first) or 1.0) for p in run}
        # As much of the stone up and down as the slant is high, at the stone's own size.
        deep = min(math.dist(a, d) * stone.band / stone.course, short - 2 * stone.margin)
        for corners in ((a, b, c), (a, c, d)):
            places = []
            for point in corners:
                across = (stone.margin + along[point] * (long - 2 * stone.margin)) / TILE
                down = (stone.margin + (0.0 if point in (c, d) else deep)) / TILE
                places.append((down, across) if turned else (across, down))
            out.append(Face(corners, tuple(places)))
    return out
