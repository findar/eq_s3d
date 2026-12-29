"""The shape of a boulder (step 497 task 3): two rocks grown together, a big peaked one and a
small one, with a saddle between them.

``room_rock`` gives the faces of one boulder of a room. The mesh builder lays them
(``generators/mesh/features.py``) and the readers of floor find them again
(``generators/shapes/tops.py``), so both call it and get the same rock.

A boulder's plan is its foot. Every face stands on the plan or inside it and none leans out.
Each rock rises steeply to a wide shoulder, closes in over it to a low crown and ends in a
blunt top, so it reads as weathered rock and not as a tent.
"""

from __future__ import annotations

import heapq
import math
import random
from collections import Counter
from typing import Dict, List, NamedTuple, Sequence, Tuple

import numpy as np

from ..zone_spec import RoomSpec
from .relax import keep_size, relax

Flat = Tuple[float, float]
Point = Tuple[float, float, float]
Triangle = Tuple[Point, Point, Point]

FULL_TURN = 2 * math.pi
CLEFT_HEIGHT = 0.46             # how high the cleft stands between the two rocks, of the height
CLEFT_SHIFT = (0.22, 0.30)      # how far the cleft passes from the middle, of the plan's reach
SMALL_HEIGHT = 0.58             # the small rock's height, of the big one's
BIG_SHOULDER, SMALL_SHOULDER = 5, 4     # corners in the ring of each rock's shoulder
BIG_CROWN, SMALL_CROWN = 4, 3   # corners in the ring round each rock's peak
SHOULDER_SPREAD = (0.80, 0.92)  # how far a shoulder corner stands from its rock's middle to the foot
SHOULDER_HEIGHT = (0.44, 0.66)  # a shoulder corner's height, of its rock's
CROWN_SPREAD = (0.52, 0.72)     # how far a crown corner stands from the shoulder's middle to its edge
CROWN_HEIGHT = (0.86, 0.96)     # a crown corner's height, of its rock's
CORNER_JITTER = 0.18            # how far a ring's corner turns from even spacing, either way
CROWN_TURN = 0.6                # how far the crown's ring is turned from the shoulder's
PEAK_LEAN = 0.35                # how far the peak stands from the crown's middle to one corner
SIZE_KEPT = (0.65, 1.45)        # a face's picture at under or over this share of its size is cut free
BETTER = 1e-9                     # one lacing beats another only by more: a tie keeps the first


class Rock(NamedTuple):
    """A boulder's triangles, each counter-clockwise seen from outside: the ``sides`` a player
    sees, and the ``underside`` that closes it on the floor. The sides are its two rocks' one
    after the other, ``first`` of them the first rock's; the two meet at the ``saddle``."""

    sides: List[Triangle]
    underside: List[Triangle]
    first: int
    saddle: Point


def room_rock(room: RoomSpec, outline: Sequence[Flat], height: float) -> Rock:
    """The rock of the boulder of ``room`` that stands on ``outline``, ``height`` tall (0 reaches
    the ceiling), standing on the room's floor. The same room and outline give the same rock."""
    points = " ".join(f"{x:.3f},{y:.3f}" for x, y in outline)
    rock = grown_rock(outline, height if height > 0 else room.height, random.Random(f"{room.id} {points}"))
    def up(point: Point) -> Point:
        return point[0], point[1], point[2] + room.floor_z

    sides, underside = ([tuple(up(p) for p in face) for face in faces]
                        for faces in (rock.sides, rock.underside))
    return Rock(sides, underside, rock.first, up(rock.saddle))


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
    first = 0
    for number, half in enumerate(halves):
        first = len(sides)
        is_big = number == big
        sides += _one_rock(half, saddle, height * (1.0 if is_big else SMALL_HEIGHT),
                           BIG_SHOULDER if is_big else SMALL_SHOULDER,
                           BIG_CROWN if is_big else SMALL_CROWN, rng)
    floor = [(x, y, 0.0) for x, y in foot]
    centre = (middle[0], middle[1], 0.0)
    underside = [(centre, b, a) for a, b in zip(floor, floor[1:] + floor[:1])]
    return Rock(sides, underside, first, saddle)


def picture_places(rock: Rock, scale: float) -> List[List[Flat]]:
    """Where each corner of ``rock``'s sides lies on its picture, ``scale`` repeats of it a
    world unit, face by face. Each of the two rocks is one piece: cut once, from the saddle up
    to its peak, opened out round the peak like a cone and relaxed (``relax``), so every face
    keeps its size and the picture breaks only along that cut and where the rocks meet. The
    few faces the opened rock can't hold at their size are cut free on their own."""
    out: List[List[Flat]] = []
    for faces in (rock.sides[:rock.first], rock.sides[rock.first:]):
        out += _opened(faces, rock.saddle, scale)
    return out


def _opened(faces: List[Triangle], saddle: Point, scale: float) -> List[List[Flat]]:
    """One rock's picture places, face by face (``picture_places``)."""
    corners = np.array(faces)
    spots, ids = np.unique(np.round(corners.reshape(-1, 3), 4), axis=0, return_inverse=True)
    ids = ids.reshape(-1, 3)
    peak = int(np.argmax(spots[:, 2]))
    foot_of_cut = int(np.argmin(np.linalg.norm(spots - np.array(saddle), axis=1)))
    cut_ids = _cut_open(ids, _way(spots, ids.tolist(), foot_of_cut, peak))
    start = _cone(corners, cut_ids, peak, saddle) * scale
    places = keep_size(corners * scale, relax(corners * scale, start, ids=cut_ids), *SIZE_KEPT)
    return [[tuple(place) for place in face] for face in places.tolist()]


def _way(spots: np.ndarray, faces: List[List[int]], start: int, end: int) -> List[int]:
    """The shortest way from corner ``start`` to corner ``end`` along edges two faces share."""
    shared = Counter(frozenset((f[k], f[(k + 1) % 3])) for f in faces for k in range(3))
    near: Dict[int, set] = {}
    for edge, count in shared.items():
        if count == 2:
            a, b = sorted(edge)
            near.setdefault(a, set()).add(b)
            near.setdefault(b, set()).add(a)
    reached, came, queue = {start: 0.0}, {}, [(0.0, start)]
    while queue:
        length, at = heapq.heappop(queue)
        for to in sorted(near.get(at, ())):
            total = length + math.dist(spots[at], spots[to])
            if total < reached.get(to, math.inf):
                reached[to], came[to] = total, at
                heapq.heappush(queue, (total, to))
    way = [end]
    while way[-1] != start:
        way.append(came[way[-1]])
    return way


def _cut_open(ids: np.ndarray, way: List[int]) -> np.ndarray:
    """``ids`` (faces, 3) with the surface cut along the edges of ``way``: where the faces
    round a corner on it fall apart into two sides, the second side gets a corner of its own."""
    cut = {frozenset(edge) for edge in zip(way, way[1:])}
    faces = ids.tolist()
    out = ids.copy()
    fresh = int(ids.max()) + 1
    for corner in way:
        left = [f for f, face in enumerate(faces) if corner in face]
        sides = 0
        while left:
            side, reach = {left.pop(0)}, True
            while reach:
                reach = [g for g in left
                         if any(_joins(faces[f], faces[g], corner, cut) for f in side)]
                side.update(reach)
                left = [g for g in left if g not in side]
            if sides:
                for f in side:
                    out[f, faces[f].index(corner)] = fresh
                fresh += 1
            sides += 1
    return out


def _joins(a: List[int], b: List[int], corner: int, cut: set) -> bool:
    """Whether faces ``a`` and ``b`` share an edge at ``corner`` that isn't cut."""
    return any(other != corner and other in b and frozenset((corner, other)) not in cut
               for other in a)


def _cone(corners: np.ndarray, ids: np.ndarray, peak: int, saddle: Point) -> np.ndarray:
    """(faces, 3, 2): the rock opened round its peak, in world units: each corner as far from
    the peak's place as it is from the peak, turned by its bearing from it, the bearings
    shrunk so that the angles the faces have at the peak add up to what they are. ``v`` runs
    the other way from y, so the picture isn't mirrored seen from outside."""
    apex = corners.reshape(-1, 3)[ids.ravel() == peak][0]
    zero = math.atan2(saddle[1] - apex[1], saddle[0] - apex[0])

    def bearing(point) -> float:
        return (math.atan2(point[1] - apex[1], point[0] - apex[0]) - zero) % FULL_TURN

    middles = [bearing(face.mean(axis=0)) for face in corners]
    facing: Dict[int, List[float]] = {}     # each corner's faces' bearings
    angle = 0.0
    for face, face_ids, middle in zip(corners, ids.tolist(), middles):
        for k, i in enumerate(face_ids):
            facing.setdefault(i, []).append(middle)
            if i == peak:
                a, b = face[(k + 1) % 3] - apex, face[(k + 2) % 3] - apex
                cos = float(a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))
                angle += math.acos(min(1.0, max(-1.0, cos)))
    shrink = angle / FULL_TURN
    out = np.zeros((len(corners), 3, 2))
    for f, (face, face_ids) in enumerate(zip(corners, ids.tolist())):
        for k, i in enumerate(face_ids):
            if i == peak:
                continue
            near = sum(facing[i]) / len(facing[i])
            turn = bearing(face[k])
            turn += FULL_TURN * round((near - turn) / FULL_TURN)    # the side of the cut it is on
            far = math.dist(face[k], apex)
            out[f, k] = far * math.cos(turn * shrink), -far * math.sin(turn * shrink)
    return out


def _one_rock(half: List[Flat], saddle: Point, height: float, shoulders: int, crowns: int,
              rng: random.Random) -> List[Triangle]:
    """One of the two rocks: from its half of the foot and the saddle up to a shoulder of
    ``shoulders`` corners, on to a crown of ``crowns`` and from that to a low peak."""
    ring = [(x, y, 0.0) for x, y in half] + [saddle]
    start = rng.uniform(0, FULL_TURN)
    shoulder = _ring(shoulders, half, _mean(half), SHOULDER_SPREAD, SHOULDER_HEIGHT, height, start, rng)
    # The crown is measured against the shoulder's own edge, so it lies inside it.
    within = [p[:2] for p in shoulder]
    crown = _ring(crowns, within, _mean(within), CROWN_SPREAD, CROWN_HEIGHT, height, start + CROWN_TURN, rng)
    over = crown[rng.randrange(len(crown))]
    peak = _toward(_mean([p[:2] for p in crown]), over, rng.uniform(0.0, PEAK_LEAN), height)
    return (_lace(ring, shoulder) + _lace(shoulder, crown)
            + [(p, q, peak) for p, q in zip(crown, crown[1:] + crown[:1])])


def _ring(count: int, within: List[Flat], centre: Flat, spread: Flat, tall: Flat, height: float,
          first: float, rng: random.Random) -> List[Point]:
    """``count`` corners round ``centre``, the first at about the turn ``first``, each
    ``spread`` of the way out to ``within`` and ``tall`` of ``height`` up (ranges)."""
    out = []
    for k in range(count):
        turn = first + k * FULL_TURN / count + rng.uniform(-CORNER_JITTER, CORNER_JITTER)
        edge = _edge_hit(within, centre, turn)
        share = rng.uniform(*spread)
        out.append(_toward(centre, edge, share, height * rng.uniform(*tall)))
    return out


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
        if (n, m) in reach and (best is None or reach[n, m][0] < best[0] - BETTER):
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
