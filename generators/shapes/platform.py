"""The shape of a raised platform and its steps (step 497, style c of the owner's five): sides
that lean in under an upright cap one step high, a course of cut stone along the top's edge and
along each tread's front, and flat step fronts. Hewn from rock the same shape is uneven, with no
courses.

:func:`platform` makes it from its outline, its height, its steps' height and what it wears, and
:func:`steps` makes the flight up to it.
The outline, the height and the steps are the layout's, so nothing about the floor moves. The top
inside its border is the floor's own paving, and a side that stands against a wall has no course.
"""

from __future__ import annotations

from typing import List, NamedTuple, Sequence, Tuple

from .courses import (CutStone, Face, Flat, Point, at_height, band, corners_of, in_the_plane, level,
                      moved, moved_sides, rock_bands, rough_ring, to_segment, triangles)
from .flights import TREAD_DEPTH
from .courses import plain_strip

#: How far a side leans in under the cap, and so how far dressed steps run back to meet it.
LEAN = 0.9
#: And how far hewn steps run back, a hewn side being pushed in unevenly past the lean.
HEWN_REACH = 1.3
#: A hewn side's corners are pushed in by at most this.
ROUGH = 0.3


class Flight(NamedTuple):
    """Where a platform's steps stand: ``start`` on the platform's side, ``out`` away from it and
    ``across`` along it, ``width`` wide, ``count`` steps of ``riser``."""

    start: Flat
    out: Flat
    across: Flat
    width: float
    count: int
    riser: float

    def point(self, away: float, along: float, z: float) -> Point:
        """The point ``away`` from the platform's side and ``along`` it, at height ``z``."""
        return (self.start[0] + self.out[0] * away + self.across[0] * along,
                self.start[1] + self.out[1] * away + self.across[1] * along, z)


def flight_of(plans, side: str, riser: float) -> Flight:
    """The flight over the steps' outlines ``plans`` (lowest first), which stand out from the
    platform's ``side`` (N, S, E or W)."""
    xs = [p[0] for plan in plans for p in plan]
    ys = [p[1] for plan in plans for p in plan]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    start, out, across, width = {
        "N": ((x1, y0), (0, 1), (-1, 0), x1 - x0),
        "S": ((x0, y1), (0, -1), (1, 0), x1 - x0),
        "E": ((x0, y0), (1, 0), (0, 1), y1 - y0),
        "W": ((x1, y1), (-1, 0), (0, -1), y1 - y0)}[side]
    return Flight(start, out, across, width, len(plans), riser)


class Top(NamedTuple):
    """How a dressed platform's top is finished: the floor's picture, ``paving`` repeats to a unit,
    with a course of stone ``border`` wide round it and ``nosing`` deep along each tread, its
    stones ``long`` u. ``seen`` says for each side of the outline, in order, whether it can be
    seen: a side against a wall has no course."""

    paving: float
    border: float
    nosing: float
    long: float
    seen: Sequence[bool]


def platform(outline: Sequence[Flat], base: float, height: float, riser: float, stone,
             top: Top, rng) -> List[Face]:
    """The faces of a platform on ``outline``, standing ``height`` over ``base``, its cap ``riser``
    thick: the height of one of its steps. The steps are :func:`steps`."""
    points = corners_of(outline)
    if isinstance(stone, CutStone):
        stone = stone._replace(course=riser)                # the courses meet the steps
    faces = _body(points, base, height, riser, stone, rng, top.seen)
    faces += _top(points, base + height, stone, top)
    return faces + level(points, base, False, stone)


def _body(points: List[Flat], base: float, height: float, riser: float, stone, rng,
          seen: Sequence[bool]) -> List[Face]:
    """The sides: leaning in from the outline up to the cap, and out again to the outline at the
    top. A side that stands against a wall (not ``seen``) goes straight up it, so no groove runs
    along the wall."""
    cap_under = base + height - riser
    if stone.hewn:
        waist = _against_walls(rough_ring(points, -LEAN, cap_under, rng, ROUGH), points, seen)
        return rock_bands([at_height(points, base), waist, at_height(points, base + height)],
                          stone.per_unit)
    waist = _against_walls(at_height(moved(points, -LEAN), cap_under), points, seen)
    faces = band(at_height(points, base), waist, stone)
    return faces + _cap(points, waist, base + height, stone)


def _cap(points: List[Flat], waist: List[Point], top: float, stone) -> List[Face]:
    """The cap over the waist: a short plain slant out to the outline, then upright to the top, so
    its stones' joints stand. A cap in a plain picture is one band out to the outline."""
    crown = at_height(points, top)
    if not isinstance(stone, CutStone):
        return band(waist, crown, stone)
    under = waist[0][2]
    lip = at_height(points, under + stone.slant * (top - under))
    return plain_strip(waist, lip, stone) + band(lip, crown, stone)


def _top(points: List[Flat], z: float, stone, top: Top) -> List[Face]:
    """The top. Hewn, it is the rock to its edge. In cut stone a course runs round the paving, the
    paving itself running to the edge of a side that nobody sees."""
    if stone.hewn:
        return level(points, z, True, stone)
    inner = moved(points, -top.border)
    course = band(at_height(points, z), at_height(inner, z), stone, long_stone=top.long)
    faces = []
    for number, face in enumerate(course):
        side = number // 2                                  # two triangles to a side
        if not top.seen[side]:
            faces.append(_paved(face.corners, top.paving))
            continue
        # Where a short side leaves no room for the whole border, show less of the stone.
        a, b = points[side], points[(side + 1) % len(points)]
        share = min(1.0, to_segment(inner[side], a, b) / top.border)
        faces.append(face._replace(uv=tuple((u, v * share) for u, v in face.uv)))
    return faces + [_paved(t, top.paving) for t in triangles(at_height(inner, z))]


def _paved(corners: Sequence[Point], per_unit: float) -> Face:
    """A level face wearing the floor's picture, laid by the world as the room's floor is."""
    return Face(tuple(corners), tuple((p[0] * per_unit, -p[1] * per_unit) for p in corners), True)


def _against_walls(ring: List[Point], points: List[Flat], seen: Sequence[bool]) -> List[Point]:
    """``ring`` with the corners of each side of ``points`` that stands against a wall (not
    ``seen``) set where they are when that side doesn't lean: on the wall's line."""
    upright = moved_sides(points, [-LEAN if side else 0.0 for side in seen])
    return [point if seen[i] and seen[i - 1] else (*upright[i], point[2])
            for i, point in enumerate(ring)]


# Steps
# ---------------------------------------------------------------------------

def steps(flight: Flight, base: float, stone, top: Top) -> List[Face]:
    """The flight as one closed solid: each step's flat front, a course of stone along each
    tread's front, its two ends, its underside and its back, which stands inside the
    platform."""
    reach = -(HEWN_REACH if stone.hewn else LEAN)
    if isinstance(stone, CutStone):
        stone = stone._replace(course=flight.riser)         # one course to a step
    riser, count = flight.riser, flight.count
    faces: List[Face] = []
    for k in range(count):                                  # 0 is the lowest, furthest out
        line = (count - k) * TREAD_DEPTH
        back = (count - k - 1) * TREAD_DEPTH if k < count - 1 else reach
        low, high = base + k * riser, base + (k + 1) * riser
        faces += _across(flight, (line, low), (line, high), stone, top)
        tread = [line, back] if stone.hewn else [line, line - top.nosing, back]
        for number, (near, far) in enumerate(zip(tread, tread[1:])):
            if number == 0:
                faces += _across(flight, (near, high), (far, high), stone, top)
            else:
                faces += [_paved(t, top.paving) for t in _halves(flight, (near, high), (far, high))]
        ring = [(reach, low), (line, low), (line, high)] + [(away, high) for away in tread[1:]]
        if back > reach + 1e-6:                             # the top step's tread ends at the back
            ring.append((reach, high))
        faces += _ends(flight, ring, high, stone, top)
        faces += _across(flight, (reach, high), (reach, low), stone, top)
    under = _halves(flight, (reach, base), (count * TREAD_DEPTH, base))     # wound to face down
    return faces + [_laid(t, stone) for t in under]


def _halves(flight: Flight, first: Tuple[float, float], second: Tuple[float, float]):
    """The two triangles of the face that runs across the flight from the line ``first`` (away
    from the platform, height) to the line ``second``."""
    a, b = flight.point(first[0], 0.0, first[1]), flight.point(first[0], flight.width, first[1])
    c, d = flight.point(second[0], flight.width, second[1]), flight.point(second[0], 0.0, second[1])
    return (a, b, c), (a, c, d)


def _across(flight: Flight, first, second, stone, top: Top) -> List[Face]:
    """A face across the flight, one course of whole stones."""
    halves = _halves(flight, first, second)
    if not isinstance(stone, CutStone):
        return [_laid(t, stone) for t in halves]
    u = max(1, round(flight.width / top.long)) * stone.along / 256
    v = stone.band / 256
    places = ((0.0, v), (u, v), (u, 0.0), (0.0, 0.0))
    return [Face(halves[0], (places[0], places[1], places[2])),
            Face(halves[1], (places[0], places[2], places[3]))]


def _laid(corners, stone) -> Face:
    """A face that wears its picture laid flat in its own plane."""
    if isinstance(stone, CutStone):
        return Face(corners, stone.on_level(corners, [(p[0], p[1]) for p in corners]))
    return Face(corners, in_the_plane(corners, stone.per_unit))


def _ends(flight: Flight, ring, high: float, stone, top: Top) -> List[Face]:
    """A step's two ends, over ``ring`` of (away from the platform, height) points fanned from
    its first, the reach back into the platform. In cut stone each shows whole stones from there
    to the step's front, so a joint turns the outer corner with the front's."""
    faces = []
    back = ring[0][0]
    long = max(away for away, _z in ring) - back
    stones = max(1, round(long / top.long))
    for triangle in ((ring[0], a, b) for a, b in zip(ring[1:], ring[2:])):
        for along, turned in ((0.0, False), (flight.width, True)):
            seen = triangle[::-1] if turned else triangle
            corners = tuple(flight.point(away, along, z) for away, z in seen)
            if isinstance(stone, CutStone):
                uv = tuple(((away - back) / long * stones * stone.along / 256,
                            (high - z) / flight.riser * stone.band / 256)
                           for away, z in seen)
                faces.append(Face(corners, uv))
            else:
                faces.append(Face(corners, in_the_plane(corners, stone.per_unit)))
    return faces
