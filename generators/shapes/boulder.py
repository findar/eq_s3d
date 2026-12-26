"""The shape of a boulder (step 497 task 3): two rocks grown together, a big peaked one and a
small one, with a saddle between them.

``room_rock`` gives the faces of one boulder of a room. The mesh builder lays them
(``generators/mesh/features.py``) and the readers of floor find them again
(``generators/shapes/tops.py``), so both call it and get the same rock.

A boulder's plan is its foot. Every face stands on the plan or inside it and none leans out.
A rock that is tall for its foot keeps a blunt top, its crown wider and higher, so it does not
read as a spike.
"""

from __future__ import annotations

import math
import random
from typing import List, NamedTuple, Sequence, Tuple

from ..zone_spec import RoomSpec

Flat = Tuple[float, float]
Point = Tuple[float, float, float]
Triangle = Tuple[Point, Point, Point]

FULL_TURN = 2 * math.pi
CLEFT_HEIGHT = 0.24             # how high the cleft stands between the two rocks, of the height
CLEFT_SHIFT = (0.22, 0.30)      # how far the cleft passes from the middle, of the plan's reach
SMALL_HEIGHT = 0.62             # the small rock's height, of the big one's
BIG_CROWN, SMALL_CROWN = 4, 3   # corners in the ring round each rock's peak
CROWN_SPREAD = (0.54, 0.66)     # how far a crown corner stands from its rock's middle to the foot
CROWN_HEIGHT = (0.66, 0.84)     # a crown corner's height, of its rock's
TALL_CROWN_SPREAD = (0.76, 0.86)    # CROWN_SPREAD of a tall rock
TALL_CROWN_HEIGHT = (0.80, 0.92)    # CROWN_HEIGHT of a tall rock
# A rock's tallness is its height over the width of a round foot as big as its own. Up to the
# first of these it has the crown above, from the second on the tall one, and between them a
# crown part of the way.
TALLNESS = (0.8, 1.4)


class Rock(NamedTuple):
    """A boulder's triangles, each counter-clockwise seen from outside: the ``sides`` a player
    sees, and the ``underside`` that closes it on the floor."""

    sides: List[Triangle]
    underside: List[Triangle]


def room_rock(room: RoomSpec, outline: Sequence[Flat], height: float) -> Rock:
    """The rock of the boulder of ``room`` that stands on ``outline``, ``height`` tall (0 reaches
    the ceiling), standing on the room's floor. The same room and outline give the same rock."""
    points = " ".join(f"{x:.3f},{y:.3f}" for x, y in outline)
    rock = grown_rock(outline, height if height > 0 else room.height, random.Random(f"{room.id} {points}"))
    return Rock(*([tuple((x, y, z + room.floor_z) for x, y, z in face) for face in faces] for faces in rock))


def grown_rock(outline: Sequence[Flat], height: float, rng: random.Random) -> Rock:
    """Two rocks grown together on ``outline``, its foot at z 0 and the big one's peak at
    ``height``."""
    foot_outline = _counter_clockwise(outline)
    middle = _mean(foot_outline)
    turn = rng.uniform(0, FULL_TURN)
    shift = rng.choice((-1, 1)) * rng.uniform(*CLEFT_SHIFT)
    foot, halves = _cleave(foot_outline, turn, shift)
    ends = [half[0] for half in halves]
    saddle = ((ends[0][0] + ends[1][0]) / 2, (ends[0][1] + ends[1][1]) / 2, CLEFT_HEIGHT * height)
    big = max((0, 1), key=lambda i: _area(halves[i]))
    sides: List[Triangle] = []
    for number, half in enumerate(halves):
        is_big = number == big
        sides += _one_rock(half, saddle, height * (1.0 if is_big else SMALL_HEIGHT),
                           BIG_CROWN if is_big else SMALL_CROWN, rng)
    floor = [(x, y, 0.0) for x, y in foot]
    centre = (middle[0], middle[1], 0.0)
    underside = [(centre, b, a) for a, b in zip(floor, floor[1:] + floor[:1])]
    return Rock(sides, underside)


def _one_rock(half: List[Flat], saddle: Point, height: float, corners: int,
              rng: random.Random) -> List[Triangle]:
    """One of the two rocks: from its half of the foot and the saddle up to a ring of
    ``corners`` crown points, and from those to a peak over one of them."""
    spread_range, height_range = _crown_ranges(half, height)
    ring = [(x, y, 0.0) for x, y in half] + [saddle]
    middle = _mean(half)
    start = rng.uniform(0, FULL_TURN)
    crown = []
    for k in range(corners):
        turn = start + k * FULL_TURN / corners + rng.uniform(-0.25, 0.25)
        edge = _edge_hit(half, middle, turn)
        spread = rng.uniform(*spread_range)
        crown.append(_toward(middle, edge, spread, height * rng.uniform(*height_range)))
    over = crown[rng.randrange(corners)]
    peak = _toward(middle, over, rng.uniform(0.0, 0.3), height)
    return _lace(ring, crown) + [(a, b, peak) for a, b in zip(crown, crown[1:] + crown[:1])]


def _crown_ranges(half: List[Flat], height: float) -> Tuple[Flat, Flat]:
    """The spread and the height of the crown of a rock ``height`` tall on ``half`` of a foot,
    each as the range a corner is drawn from: wider and higher the taller the rock is."""
    width = 2 * math.sqrt(abs(_area(half)) / math.pi)
    low, full = TALLNESS
    share = min(1.0, max(0.0, (height / width - low) / (full - low)))

    def part_way(usual: Flat, tall: Flat) -> Flat:
        return usual[0] + (tall[0] - usual[0]) * share, usual[1] + (tall[1] - usual[1]) * share

    return part_way(CROWN_SPREAD, TALL_CROWN_SPREAD), part_way(CROWN_HEIGHT, TALL_CROWN_HEIGHT)


def _cleave(outline: List[Flat], turn: float, shift: float) -> Tuple[List[Flat], List[List[Flat]]]:
    """``outline`` cut in two by a line running at ``turn`` and passing ``shift`` (a share of the
    outline's reach) to the left of its middle. Gives the whole foot, with the line's two ends
    on the outline added, and each half of it, counter-clockwise from one end to the other."""
    middle = _mean(outline)
    reach = min(math.dist(middle, _edge_hit(outline, middle, turn + k * math.pi / 8)) for k in range(16))
    left = (-math.sin(turn), math.cos(turn))
    through = (middle[0] + left[0] * shift * reach, middle[1] + left[1] * shift * reach)

    def side(p: Flat) -> float:
        return (p[0] - through[0]) * left[0] + (p[1] - through[1]) * left[1]

    foot: List[Flat] = []
    cuts: List[int] = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        foot.append(a)
        from_a, from_b = side(a), side(b)
        if (from_a > 0) != (from_b > 0):
            share = from_a / (from_a - from_b)
            cuts.append(len(foot))
            foot.append((a[0] + (b[0] - a[0]) * share, a[1] + (b[1] - a[1]) * share))
    first, last = cuts[0], cuts[-1]
    return foot, [foot[first:last + 1], foot[last:] + foot[:first + 1]]


def _lace(outer: List[Point], inner: List[Point]) -> List[Triangle]:
    """The band of faces between two rings, both counter-clockwise: of all the ways to lace
    them in which no face leans out, the one with the shortest lacing."""
    n, m = len(outer), len(inner)
    best = None
    for first in range(m):
        ring = inner[first:] + inner[:first]
        # (corners used of the outer ring, of the inner) -> (length so far, came from, face)
        reach = {(0, 0): (0.0, None, None)}
        for i in range(n + 1):
            for j in range(m + 1):
                if (i, j) not in reach:
                    continue
                cost = reach[i, j][0]
                out, within = outer[i % n], ring[j % m]
                for step, face in (((i + 1, j), (out, outer[(i + 1) % n], within)),
                                   ((i, j + 1), (within, out, ring[(j + 1) % m]))):
                    if step[0] > n or step[1] > m or not _turns_left(*face):
                        continue
                    total = cost + math.dist(outer[step[0] % n], ring[step[1] % m]) ** 2
                    if step not in reach or total < reach[step][0]:
                        reach[step] = (total, (i, j), face)
        if (n, m) in reach and (best is None or reach[n, m][0] < best[0]):
            faces, at = [], (n, m)
            while reach[at][1] is not None:
                faces.append(reach[at][2])
                at = reach[at][1]
            best = (reach[n, m][0], faces[::-1])
    if best is None:
        raise ValueError("a boulder's foot and crown cannot be laced")
    return best[1]


def _turns_left(a, b, c) -> bool:
    """Whether a face is counter-clockwise seen from above, so it does not lean out."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 1e-6


def _area(ring: Sequence[Flat]) -> float:
    """A ring's plan area, positive when it runs counter-clockwise."""
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, list(ring[1:]) + list(ring[:1])))


def _counter_clockwise(outline: Sequence[Flat]) -> List[Flat]:
    """``outline``'s points as floats, counter-clockwise from above."""
    points = [(float(x), float(y)) for x, y in outline]
    return points if _area(points) > 0 else points[::-1]


def _mean(points: Sequence[Flat]) -> Flat:
    """The mean of some points."""
    return sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points)


def _edge_hit(ring: Sequence[Flat], middle: Flat, turn: float) -> Flat:
    """Where the ray from ``middle`` at ``turn`` first leaves ``ring``."""
    cx, cy = middle
    dx, dy = math.cos(turn % FULL_TURN), math.sin(turn % FULL_TURN)
    best = None
    for (ax, ay), (bx, by) in zip(ring, list(ring[1:]) + list(ring[:1])):
        ex, ey = bx - ax, by - ay
        det = ex * dy - ey * dx
        if abs(det) < 1e-12:
            continue
        along_ray = (ex * (ay - cy) - ey * (ax - cx)) / det
        along_edge = (dx * (ay - cy) - dy * (ax - cx)) / det
        if along_ray > 0 and -1e-9 <= along_edge <= 1 + 1e-9 and (best is None or along_ray < best):
            best = along_ray
    return cx + dx * best, cy + dy * best


def _toward(middle: Flat, p, share: float, z: float) -> Point:
    """The point ``share`` of the way from ``middle`` to ``p``, at height ``z``."""
    return middle[0] + (p[0] - middle[0]) * share, middle[1] + (p[1] - middle[1]) * share, z
