"""The shape of a mound (S-505-Req-3): what a platform is in a room of raw rock, earth or ice. It
is a swell of the floor, with a flat top and no edge and no steps.

A mound is the Feature of a platform without a ``steps_side``: its ``plan`` is the flat top, a
convex outline, and its ``height`` the top's height over the room's floor. All else follows from
those two and the room's walls, the same every time: the floor falls from the top in five rings,
each a set way out from the top, and where a wall is nearer than a ring, the ring ends on the
wall, at the height the slope has there. So no face of a mound stands upright in the room.

:func:`faces` is what the mesh lays, :func:`foot` where it meets the floor (what the layout checks
a doorway against) and :func:`height_at` how high it stands at a point.
"""

from __future__ import annotations

import math
from typing import List, NamedTuple, Optional, Sequence, Tuple

from .courses import Face, Flat, Point
from .plinth import room_rng

#: The mound's rings from the top down: how far out, as a share of the slope's run, and how
#: high, as a share of the top's height.
RINGS: Tuple[Tuple[float, float], ...] = ((0.0, 1.0), (0.2, 0.9), (0.45, 0.62), (0.72, 0.27), (1.0, 0.0))
#: The slope runs this far out from the top, in the top's height: its steepest ring then slopes
#: about 30 degrees, under the walk's limit.
RUN = 2.2
#: And up to this share further, unevenly round the mound.
UNEVEN = 0.25
#: A round corner of the top is cut into turns of at most this.
TURN = math.radians(20)
#: A straight side of the top is cut into lengths of at most this.
PIECE = 8.0
#: Corners nearer each other than this are one corner.
WELD = 0.05


class Spoke(NamedTuple):
    """One line down a mound: from ``start`` on the top's edge ``out`` (a unit way), its slope
    running ``run`` to the floor, cut off ``wall`` from the start."""

    start: Flat
    out: Flat
    run: float
    wall: float


def faces(room, plan: Sequence[Flat], height: float, per_unit: float) -> List[Face]:
    """The faces of the mound on the top ``plan``, a closed solid: its top, its slope, an end
    in each wall that cuts it and its underside. It wears the floor's picture, ``per_unit``
    repeats to a unit, laid by the world as the floor is."""
    top, base = _ccw(plan), room.floor_z
    spokes = _spokes(room, top, height)
    weld = _welder()
    rings = [[weld(_point(s, share, base, height)) for s in spokes] for share, _high in RINGS]
    middle = _middle(top)
    under = [weld((x, y, base)) for x, y, _z in rings[-1]]
    solid = []
    for k in range(len(spokes)):
        j = (k + 1) % len(spokes)
        solid.append(((middle[0], middle[1], base + height), rings[0][k], rings[0][j]))
        for high, low in zip(rings, rings[1:]):
            solid += [(high[k], low[k], low[j]), (high[k], low[j], high[j])]
        solid += [(rings[-1][k], under[k], under[j]), (rings[-1][k], under[j], rings[-1][j]),
                  ((middle[0], middle[1], base), under[j], under[k])]
    return [Face(tri, tuple((x * per_unit, -y * per_unit) for x, y, _z in tri), True)
            for tri in solid if _has_area(tri)]


def foot(room, plan: Sequence[Flat], height: float) -> List[Flat]:
    """The mound's outline on the floor: where its slope ends, or the wall that cuts it."""
    base = room.floor_z
    return [_point(s, 1.0, base, height)[:2] for s in _spokes(room, _ccw(plan), height)]


def height_at(room, plan: Sequence[Flat], height: float, x: float, y: float) -> float:
    """How high the mound stands over the room's floor level at (x, y): 0 past its foot."""
    top = _ccw(plan)
    if _inside(top, x, y):
        return height
    near, far = _nearest(top, (x, y))
    way = math.atan2(y - near[1], x - near[0])
    return height * _fall(far / _run(room, top, height)(way))


def _fall(share: float) -> float:
    """The slope's height, as a share of the top's, ``share`` of its run out."""
    for (a, high), (b, low) in zip(RINGS, RINGS[1:]):
        if share <= b:
            return high + (low - high) * (share - a) / (b - a)
    return 0.0


def _welder():
    """A function that gives a point back as the first point it was given within ``WELD`` of it,
    so two lines that all but meet share their corners and no edge is left open."""
    seen: List[Point] = []

    def weld(point: Point) -> Point:
        for other in seen:
            if math.dist(point, other) < WELD:
                return other
        seen.append(point)
        return point

    return weld


def _point(spoke: Spoke, share: float, base: float, height: float) -> Point:
    """Where the ring ``share`` of the run out crosses ``spoke``: on the wall where that is
    nearer."""
    out = min(share * spoke.run, spoke.wall)
    return (spoke.start[0] + spoke.out[0] * out, spoke.start[1] + spoke.out[1] * out,
            base + height * _fall(out / spoke.run))


def _run(room, top: List[Flat], height: float):
    """The slope's run by the way it heads (radians): unevenly round, the same every time."""
    rng = room_rng(room, top)
    waves = [(k, rng.uniform(0.0, 2 * math.pi)) for k in (2, 3)]

    def run(way: float) -> float:
        swell = sum(math.sin(k * way + phase) for k, phase in waves) / len(waves)
        return RUN * height * (1.0 + UNEVEN * (1.0 + swell) / 2.0)

    return run


def _spokes(room, top: List[Flat], height: float) -> List[Spoke]:
    """The lines down the mound on the counter-clockwise ``top``, in order round it: square off
    its sides, fanned round its corners, and one to each corner of the walls, so that a slope
    that meets a wall ends along it."""
    run = _run(room, top, height)
    walls = _walls(room)
    corners = {corner for wall in walls for corner in wall}
    aimed = []                              # (side, along it, turn past its corner, start, way)
    for i, a in enumerate(top):
        b = top[(i + 1) % len(top)]
        arriving = _outward(top[i - 1], a)
        leaving = _outward(a, b)
        sweep = (leaving - arriving) % (2 * math.pi)
        turns = max(1, math.ceil(sweep / TURN))
        aimed += [(i, 0.0, sweep * k / turns, a, arriving + sweep * k / turns) for k in range(turns + 1)]
        pieces = max(1, math.ceil(math.dist(a, b) / PIECE))
        aimed += [(i, k / pieces, 0.0, (a[0] + (b[0] - a[0]) * k / pieces, a[1] + (b[1] - a[1]) * k / pieces),
                   leaving) for k in range(1, pieces)]
    for corner in sorted(corners):
        found = _aim_at(top, corner, RUN * height * (1.0 + UNEVEN))
        if found is not None:
            aimed.append(found)
    out: List[Spoke] = []
    for _side, _along, _turn, start, way in sorted(aimed, key=lambda s: s[:3]):
        heading = (math.cos(way), math.sin(way))
        if out and math.dist(out[-1].start, start) < 0.05 and math.dist(out[-1].out, heading) < 0.01:
            continue
        out.append(Spoke(start, heading, run(way), _to_wall(start, heading, walls)))
    return _with_crossings(out, run, walls)


def _with_crossings(spokes: List[Spoke], run, walls) -> List[Spoke]:
    """``spokes`` with one more wherever the foot meets a wall between two of them, so the slope
    ends along the wall right down to the floor."""
    out: List[Spoke] = []
    for one, other in zip(spokes, spokes[1:] + spokes[:1]):
        out.append(one)
        if (one.wall < one.run) != (other.wall < other.run):
            out.append(_crossing(one, other, run, walls))
    return out


def _crossing(one: Spoke, other: Spoke, run, walls) -> Spoke:
    """The line down the mound between ``one`` and ``other`` whose foot is just on the wall."""
    turn = math.atan2(one.out[0] * other.out[1] - one.out[1] * other.out[0],
                      one.out[0] * other.out[0] + one.out[1] * other.out[1])
    way = math.atan2(one.out[1], one.out[0])

    def between(share: float) -> Spoke:
        start = (one.start[0] + (other.start[0] - one.start[0]) * share,
                 one.start[1] + (other.start[1] - one.start[1]) * share)
        heading = (math.cos(way + turn * share), math.sin(way + turn * share))
        return Spoke(start, heading, run(way + turn * share), _to_wall(start, heading, walls))

    cut, clear = (0.0, 1.0) if one.wall < one.run else (1.0, 0.0)
    for _ in range(24):
        middle = (cut + clear) / 2.0
        spoke = between(middle)
        cut, clear = (middle, clear) if spoke.wall < spoke.run else (cut, middle)
    return between(cut)


def _aim_at(top: List[Flat], corner: Flat, reach: float):
    """The line down the mound that runs through ``corner`` of the walls, as :func:`_spokes`
    orders them, or None where the corner is on the top or past the slope's ``reach``."""
    if _inside(top, *corner):
        return None
    near, far = _nearest(top, corner)
    if not 0.05 < far <= reach:
        return None
    way = math.atan2(corner[1] - near[1], corner[0] - near[0])
    for i, a in enumerate(top):
        if math.dist(near, a) < 1e-6:
            turn = (way - _outward(top[i - 1], a)) % (2 * math.pi)
            return i, 0.0, turn, a, way
    for i, a in enumerate(top):
        b = top[(i + 1) % len(top)]
        if _to_segment(near, a, b)[1] < 1e-6:
            return i, math.dist(a, near) / math.dist(a, b), 0.0, near, _outward(a, b)
    return None


def _walls(room) -> List[Tuple[Flat, Flat]]:
    """The room's wall lines in plan."""
    if room.outline is None:
        (x0, y0, _), (x1, y1, _) = room.bounds
        ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        return list(zip(ring, ring[1:] + ring[:1]))
    from ..outline import _wall_edges
    verts = room.outline.verts
    return [((float(verts[i][0]), float(verts[i][1])), (float(verts[j][0]), float(verts[j][1])))
            for i, j in _wall_edges(room.outline.cells)]


def _to_wall(start: Flat, way: Flat, walls) -> float:
    """How far it is from ``start`` to the first wall, going ``way``."""
    best = math.inf
    for a, b in walls:
        side = (b[0] - a[0], b[1] - a[1])
        cross = way[0] * side[1] - way[1] * side[0]
        if abs(cross) < 1e-9:
            continue
        gap = (a[0] - start[0], a[1] - start[1])
        out = (gap[0] * side[1] - gap[1] * side[0]) / cross
        along = (gap[0] * way[1] - gap[1] * way[0]) / cross
        if -1e-6 <= out < best and -1e-6 <= along <= 1.0 + 1e-6:
            best = max(0.0, out)
    return best


def _ccw(plan: Sequence[Flat]) -> List[Flat]:
    """``plan`` in plain floats, so a spec just planned and one read back give one shape."""
    return [(float(x), float(y)) for x, y in plan]


def _middle(top: List[Flat]) -> Flat:
    return sum(p[0] for p in top) / len(top), sum(p[1] for p in top) / len(top)


def _outward(a: Flat, b: Flat) -> float:
    """The way out of the side from ``a`` to ``b`` of a counter-clockwise outline, in radians."""
    return math.atan2(a[0] - b[0], b[1] - a[1])


def _inside(top: List[Flat], x: float, y: float) -> bool:
    """Whether (x, y) lies in the convex counter-clockwise outline."""
    return all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) >= 0
               for a, b in zip(top, top[1:] + top[:1]))


def _to_segment(p: Flat, a: Flat, b: Flat) -> Tuple[Flat, float]:
    """The point of the segment ``a`` to ``b`` nearest ``p``, and how far it is."""
    side = (b[0] - a[0], b[1] - a[1])
    long = side[0] ** 2 + side[1] ** 2
    along = 0.0 if long < 1e-18 else max(0.0, min(1.0, ((p[0] - a[0]) * side[0] + (p[1] - a[1]) * side[1]) / long))
    near = (a[0] + side[0] * along, a[1] + side[1] * along)
    return near, math.dist(p, near)


def _nearest(top: List[Flat], p: Flat) -> Tuple[Flat, float]:
    """The point of the outline nearest ``p``, and how far it is."""
    return min((_to_segment(p, a, b) for a, b in zip(top, top[1:] + top[:1])), key=lambda found: found[1])


def _has_area(tri) -> bool:
    """Whether no two corners of the triangle are one welded point."""
    return len(set(tri)) == 3


def top_of(plan: Sequence[Flat], share: float, standing: Sequence[Flat] = ()) -> Optional[List[Flat]]:
    """A mound's flat top for the platform ``plan``: the platform drawn in to ``share`` of
    itself about its middle, and out again round the points of what stands on it, as one
    convex counter-clockwise outline. None where that has no area."""
    plan = _ccw(plan)
    cx, cy = _middle(plan)
    points = sorted({(round(cx + (x - cx) * share, 3), round(cy + (y - cy) * share, 3)) for x, y in plan}
                    | {(round(x, 3), round(y, 3)) for x, y in standing})

    def chain(run):
        out: List[Flat] = []
        for p in run:
            while len(out) > 1 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                    - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 1e-6:
                out.pop()
            out.append(p)
        return out[:-1]

    hull = chain(points) + chain(points[::-1])
    return hull if len(hull) >= 3 else None


def clear_of(ground: Sequence[Flat], other: Sequence[Flat], gap: float) -> bool:
    """Whether the outline ``other`` (a plan, or a line as its two ends) stays more than ``gap``
    off the outline ``ground``, neither over it nor in it."""
    mine = list(zip(ground, list(ground[1:]) + list(ground[:1])))
    theirs = list(zip(other, list(other[1:]) + list(other[:1])))
    if any(_holds(mine, p) for p in other) or (len(other) > 2 and any(_holds(theirs, p) for p in ground)):
        return False
    if any(_cross_over(a, b, c, d) for a, b in mine for c, d in theirs):
        return False
    return (all(_to_segment(p, a, b)[1] > gap for p in other for a, b in mine)
            and all(_to_segment(p, a, b)[1] > gap for p in ground for a, b in theirs))


def top_in_room(room, top: Sequence[Flat]) -> bool:
    """Whether the top's edge lies on the room's floor all the way round, read every 2 u."""
    edge = []
    for a, b in zip(top, list(top[1:]) + list(top[:1])):
        pieces = max(1, math.ceil(math.dist(a, b) / 2.0))
        edge += [(a[0] + (b[0] - a[0]) * k / pieces, a[1] + (b[1] - a[1]) * k / pieces) for k in range(pieces)]
    if room.outline is not None:
        import numpy as np
        return bool(room.outline.contains(np.array(edge), 0.01).all())
    (x0, y0, _), (x1, y1, _) = room.bounds
    return all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in edge)


def _holds(sides, p: Flat) -> bool:
    """Whether the point lies inside the outline with these ``sides``."""
    inside = False
    for (ax, ay), (bx, by) in sides:
        if (ay > p[1]) != (by > p[1]) and p[0] < ax + (p[1] - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def _cross_over(a: Flat, b: Flat, c: Flat, d: Flat) -> bool:
    """Whether the segments ``a`` to ``b`` and ``c`` to ``d`` cross."""
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0
