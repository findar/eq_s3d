"""
analyzer/closed.py
------------------
Is a built dungeon closed, or can a player standing in it see out of it? The walk gate proves
the floor can be walked; this asks what the player sees (S-489):

1. **Rims.** Every stretch of every edge must meet another edge along it, or lie on another face.
   What is left is a rim.
2. **Hidden rims go.** A rough passage's floor and roof run on behind its walls on purpose: a rim
   is hidden when, going in from it along its own face, the back of a wall is met first.
3. **A rim is a gap when it is seen.** From the nearest places a player can stand, a look just
   past the rim meets nothing, or only the back of a face. A look that gets through only very
   close to the rim is a hairline crack: counted, not a gap.
4. **A ball of looks.** From one place in every room and corridor, looks spread evenly all round
   each meet a face turned to the player. This finds what has no rim of its own: a missing wall,
   a wall facing out. A look that gets out of a slit, where looks a hair to both sides of it,
   across it, meet a face, has gone through a hairline crack: no way out. The hair is never wider
   than a slit under :data:`LOOK_PAST`, however far off.

:func:`closed_report` is the whole check. It reads the mesh as it ships, without what is never
drawn or is seen through, and uses no random numbers.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Dict, List, Mapping, Sequence, Tuple

import numpy as np

from analyzer.shipped import ShippedMesh
from generators.routing import corridor_route
from scene import HIDDEN, SEE_THROUGH, Scene

#: Two edges are one within this: the mesh is rounded to 0.01 u.
SAME_EDGE = 0.02
#: A point lies on a face within this: twice :data:`SAME_EDGE`.
ON_FACE = 0.04
#: A shorter rim can't be seen.
SHORTEST_RIM = 0.15
#: A rim is looked at once for each stretch of this length.
LOOK_EVERY = 1.5
#: How far behind a wall a rim is hidden: the deepest a rough passage runs on is under 8 u.
BEHIND_WALL = 9.0
#: A look this far past a rim finds a gap, and :data:`CRACK_PAST` a hairline crack.
LOOK_PAST = 0.3
CRACK_PAST = 0.06
#: The eye over the floor: the walk gate's player is 6 u tall.
EYE = 5.5
#: A player stands at least this far from a face.
BODY = 1.5
#: The farthest a rim is looked at from, and from how many places.
FARTHEST = 160.0
PLACES_A_RIM = 12
#: Level looks that say whether a player fits at a place, and looks in the ball.
RING_LOOKS = 12
BALL_LOOKS = 160
#: A look of the ball gets out only when one a hair to its side does too: across, and up or down.
#: The hair is this far round (radians), and less for a far face: at the face it is never more
#: than half of :data:`LOOK_PAST`, so no slit that wide is forgiven.
HAIR = 0.005
#: A wall drawn on both sides, this thin, counts as turned to the player.
THIN_WALL = 0.05
#: One standing place is kept for each box of this size, in x, y and z.
PLACE_BOX = (10.0, 10.0, 6.0)
#: Rims seen this close to each other are one gap.
SAME_GAP = 4.0

#: The side of a cell of the grid the faces and edges are filed in: about a passage's width.
_CELL = 6.0
#: Rays and points worked on at once, which bounds the memory the pairs take.
_AT_ONCE = 4096

Point = Tuple[float, float, float]


def _point(values: np.ndarray) -> Point:
    """``values`` as a point to report, to 0.1 u."""
    x, y, z = (round(float(v), 1) + 0.0 for v in values)
    return x, y, z


@dataclass(frozen=True)
class Gap:
    """Somewhere a player sees past the edge of a face."""

    place: str                  # the nearest room's or corridor's id
    at: Point
    size: float                 # its longest side, in u
    seen_from: Point
    materials: Tuple[str, ...]  # of the faces whose rims are seen

    def __str__(self) -> str:
        return (f"gap in {self.place} at {self.at}, {self.size:.1f} u, seen from "
                f"{self.seen_from} ({', '.join(self.materials)})")


@dataclass(frozen=True)
class SeeOut:
    """A room or corridor whose ball of looks leaves the zone."""

    place: str
    seen_from: Point
    towards: Point              # one of the looks that leave
    looks: int                  # how many of the ball's do

    def __str__(self) -> str:
        return (f"{self.place} sees out: {self.looks} of {BALL_LOOKS} looks leave from "
                f"{self.seen_from}, one towards {self.towards}")


@dataclass
class ClosedReport:
    """What :func:`closed_report` found."""

    gaps: List[Gap]
    see_out: List[SeeOut]
    cracks: List[Point]
    seconds: float

    @property
    def closed(self) -> bool:
        """No gap, and no look out of any room or corridor. Cracks don't count."""
        return not self.gaps and not self.see_out


# ---------------------------------------------------------------------------
# Boxes and faces, filed in a grid
# ---------------------------------------------------------------------------

def _spread(counts: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """For ``counts[i]`` things of each ``i``: the ``i`` of each thing, and its number among them."""
    owner = np.repeat(np.arange(len(counts)), counts)
    return owner, np.arange(len(owner)) - np.repeat(np.cumsum(counts) - counts, counts)


def _dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The dot product of each row of ``a`` with that row of ``b``."""
    return np.einsum("ij,ij->i", a, b)


class _Grid:
    """Boxes filed by the cells of an even grid they touch, to find which are near."""

    def __init__(self, lo: np.ndarray, hi: np.ndarray):
        self.lo, self.hi = lo, hi
        self.origin = lo.min(axis=0) - 1.0
        self.shape = ((hi.max(axis=0) + 1.0 - self.origin) // _CELL).astype(np.int64) + 1
        box, keys = self._cells(lo, hi)
        order = np.argsort(keys, kind="stable")
        self.items = box[order]
        self.first = np.concatenate([[0], np.cumsum(np.bincount(keys, minlength=self.shape.prod()))])

    def key(self, cells: np.ndarray) -> np.ndarray:
        """The number of each cell (N, 3)."""
        return (cells[:, 0] * self.shape[1] + cells[:, 1]) * self.shape[2] + cells[:, 2]

    def cell_of(self, points: np.ndarray) -> np.ndarray:
        """The cell (N, 3) each point is in, or the nearest one for a point outside."""
        return np.clip((points - self.origin) // _CELL, 0, self.shape - 1).astype(np.int64)

    def _cells(self, lo: np.ndarray, hi: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Every cell each box touches, as (the box, the cell's number)."""
        start = self.cell_of(lo)
        span = self.cell_of(hi) - start + 1
        box, k = _spread(span.prod(axis=1))
        ny, nz = span[box, 1], span[box, 2]
        return box, self.key(start[box] + np.stack([k // (ny * nz), k // nz % ny, k % nz], axis=1))

    def filed_in(self, keys: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """The boxes filed in each of the cells, as (which of ``keys``, the box)."""
        start = self.first[keys]
        which, k = _spread(self.first[keys + 1] - start)
        return which, self.items[start[which] + k]

    def meeting(self, lo: np.ndarray, hi: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """(i, j) of every query box i that meets filed box j. A pair may come more than once."""
        query, keys = self._cells(lo, hi)
        which, j = self.filed_in(keys)
        i = query[which]
        meet = ((self.lo[j] <= hi[i]) & (self.hi[j] >= lo[i])).all(axis=1)
        return i[meet], j[meet]


class _Faces:
    """The drawn triangles, counter-clockwise from the front."""

    def __init__(self, corners: np.ndarray, materials: np.ndarray):
        normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        length = np.linalg.norm(normals, axis=1)
        flat = length <= 1e-6                           # no area: nothing to see
        self.corners = corners[~flat]
        self.normals = normals[~flat] / length[~flat, None]
        self.materials = materials[~flat]
        self.grid = _Grid(self.corners.min(axis=1) - 0.01, self.corners.max(axis=1) + 0.01)

    def cast(self, origins: np.ndarray, directions: np.ndarray,
             reach: float = np.inf) -> Tuple[np.ndarray, np.ndarray]:
        """Along each ray (unit ``directions``), how far the nearest face turned to it is, and the
        nearest turned away; inf where there is none. Each is exact up to :data:`THIN_WALL` past
        the nearer of the two, and nothing past ``reach`` is looked for."""
        front = np.full(len(origins), np.inf)
        back = np.full(len(origins), np.inf)
        for first in range(0, len(origins), _AT_ONCE):
            some = slice(first, first + _AT_ONCE)
            self._march(origins[some], directions[some], reach, front[some], back[some])
        return front, back

    def _march(self, origins: np.ndarray, directions: np.ndarray, reach: float,
               front: np.ndarray, back: np.ndarray) -> None:
        """Walk every ray through the grid a cell at a time, all together, writing the nearest
        hits into ``front`` and ``back``, until each has met a face or left."""
        grid = self.grid
        inverse = 1.0 / np.where(directions == 0.0, 1e-30, directions)
        low = (grid.origin - origins) * inverse
        high = (grid.origin + grid.shape * _CELL - origins) * inverse
        enter = np.maximum(np.minimum(low, high).max(axis=1), 0.0)
        ray = np.nonzero(enter <= np.maximum(low, high).min(axis=1))[0]     # those that meet it
        cell = grid.cell_of(origins[ray] + directions[ray] * enter[ray, None])
        step = np.where(directions[ray] < 0, -1, 1)
        edge = grid.origin + (cell + (step > 0)) * _CELL
        leave = (edge - origins[ray]) * inverse[ray]                        # by each axis
        leave[directions[ray] == 0.0] = np.inf
        while len(ray):
            which, face = grid.filed_in(grid.key(cell))
            if len(which):
                self._hit(origins, directions, ray[which], face, front, back)
            axis = leave.argmin(axis=1)
            row = np.arange(len(ray))
            out = leave[row, axis]
            done = (np.minimum(front[ray], back[ray]) <= out - THIN_WALL) | (out > reach)
            cell[row, axis] += step[row, axis]
            leave[row, axis] += _CELL * np.abs(inverse[ray, axis])
            done |= (cell[row, axis] < 0) | (cell[row, axis] >= grid.shape[axis])
            ray, cell, step, leave = ray[~done], cell[~done], step[~done], leave[~done]

    def _hit(self, origins: np.ndarray, directions: np.ndarray, ray: np.ndarray,
             face: np.ndarray, front: np.ndarray, back: np.ndarray) -> None:
        """Test ray ``ray[k]`` on face ``face[k]``, each ray's pairs together, and keep the
        nearest hits."""
        corner = self.corners[face, 0]
        side1, side2 = self.corners[face, 1] - corner, self.corners[face, 2] - corner
        d, from_corner = directions[ray], origins[ray] - corner
        p = np.cross(d, side2)
        det = _dot(side1, p)
        crosses = np.abs(det) > 1e-10
        inverse = np.where(crosses, 1.0 / np.where(crosses, det, 1.0), 0.0)
        u = _dot(from_corner, p) * inverse
        q = np.cross(from_corner, side1)
        v = _dot(d, q) * inverse
        t = _dot(side2, q) * inverse
        hit = crosses & (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (t > 1e-3)
        ray, t, turned = ray[hit], t[hit], _dot(self.normals[face[hit]], d[hit]) < 0
        for nearest, mine in ((front, turned), (back, ~turned)):
            if mine.any():
                owner, distance = ray[mine], t[mine]
                first = np.concatenate([[0], np.nonzero(np.diff(owner))[0] + 1])
                owner = owner[first]
                nearest[owner] = np.minimum(nearest[owner], np.minimum.reduceat(distance, first))

    def turned_to(self, origins: np.ndarray, directions: np.ndarray) -> Tuple[np.ndarray,
                                                                              np.ndarray]:
        """How far each look goes before a face stops it, and whether that face is turned to the
        eye. A thin wall drawn on both sides counts as turned to it."""
        front, back = self.cast(origins, directions)
        stop = np.minimum(front, back)
        return stop, np.isfinite(front) & (front <= stop + THIN_WALL)

    def lies_on(self, points: np.ndarray, own: np.ndarray) -> np.ndarray:
        """Whether each point lies on a face other than its ``own``."""
        on = np.zeros(len(points), dtype=bool)
        for first in range(0, len(points), _AT_ONCE):
            some = points[first:first + _AT_ONCE]
            i, face = self.grid.meeting(some - ON_FACE, some + ON_FACE)
            i += first
            other = face != own[i]
            i, face = i[other], face[other]
            corner = self.corners[face, 0]
            side1, side2 = self.corners[face, 1] - corner, self.corners[face, 2] - corner
            to = points[i] - corner
            a, b, c = _dot(side1, side1), _dot(side1, side2), _dot(side2, side2)
            d, e = _dot(to, side1), _dot(to, side2)
            area = np.maximum(a * c - b * b, 1e-12)
            u, v = (c * d - b * e) / area, (a * e - b * d) / area
            slack = ON_FACE * np.sqrt(np.maximum(a, c) / area)
            within = ((np.abs(_dot(to, self.normals[face])) < ON_FACE)
                      & (u >= -slack) & (v >= -slack) & (u + v <= 1 + slack))
            on[i[within]] = True
        return on


def _drawn_faces(scene: Scene) -> Tuple[_Faces, List[str]]:
    """The faces of the zone's mesh a player sees, and the materials' names. A face with no
    material stays; what is hidden, see-through or a liquid goes."""
    mesh = ShippedMesh(scene.world)
    names = [m.name for m in mesh.materials] + ["no material"]     # -1, the last
    unseen = np.array([m.surface in (HIDDEN, SEE_THROUGH) or m.name.startswith("liquid")
                       for m in mesh.materials] + [False])
    points = np.stack([mesh.column(k) for k in "xyz"], axis=1)
    triangles = np.stack([mesh.column(k) for k in ("v1", "v2", "v3")], axis=1)
    material = mesh.column("material")
    seen = ~unseen[material]
    return _Faces(points[triangles[seen]], material[seen]), names


# ---------------------------------------------------------------------------
# Rims
# ---------------------------------------------------------------------------

def _lone_edges(corners: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """The edges (E, 2, 3) no other triangle has end for end, and each one's face."""
    rounded = np.round(corners, 2) + 0.0                            # no -0.0
    edges = np.concatenate([rounded[:, [0, 1]], rounded[:, [1, 2]], rounded[:, [2, 0]]])
    face = np.tile(np.arange(len(corners)), 3)
    # Each edge from its lower end, by x, then y, then z.
    order = np.sign(edges[:, 0] - edges[:, 1])
    first = np.where(order[:, 0] != 0, order[:, 0],
                     np.where(order[:, 1] != 0, order[:, 1], order[:, 2]))
    edges[first > 0] = edges[first > 0][:, ::-1]
    _, which, count = np.unique(edges.reshape(-1, 6), axis=0, return_inverse=True,
                                return_counts=True)
    lone = (count[which.ravel()] == 1) & (first != 0)               # 0: no length
    return edges[lone], face[lone]


def _rims(corners: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(from, to, face) of every stretch of an edge that no other edge runs along."""
    edges, face = _lone_edges(corners)
    if not len(edges):
        return np.zeros((0, 3)), np.zeros((0, 3)), face
    a, b = edges[:, 0], edges[:, 1]
    length = np.linalg.norm(b - a, axis=1)
    along = (b - a) / length[:, None]
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    # The stretch [start, end] of edge i that each edge j in line with it covers.
    i, j = _Grid(lo, hi).meeting(lo - SAME_EDGE, hi + SAME_EDGE)
    i, j = i[i != j], j[i != j]
    near, far = a[j] - a[i], b[j] - a[i]
    t_near, t_far = _dot(near, along[i]), _dot(far, along[i])
    in_line = ((np.linalg.norm(near - t_near[:, None] * along[i], axis=1) < SAME_EDGE)
               & (np.linalg.norm(far - t_far[:, None] * along[i], axis=1) < SAME_EDGE))
    i = i[in_line]
    start, end = np.minimum(t_near, t_far)[in_line], np.maximum(t_near, t_far)[in_line]
    order = np.lexsort((start, i))
    i, start, end = i[order], start[order], end[order]
    # How far each edge is covered after each of its stretches, taken from its start: a running
    # maximum that begins again at every edge, by lifting each edge's numbers over the last's.
    end = np.maximum(end, 0.0)
    lift = i * (end.max(initial=0.0) + 1.0)
    covered = np.maximum.accumulate(end + lift) - lift
    follows = np.concatenate([[False], i[1:] == i[:-1]])
    before = np.where(follows, np.concatenate([[0.0], covered[:-1]]), 0.0)
    total = np.zeros(len(edges))
    np.maximum.at(total, i, end)
    # A rim before a stretch that starts past what is covered, and after the last stretch.
    stop = np.minimum(start, length[i])
    hole = (start > before + SAME_EDGE) & (stop - before >= SHORTEST_RIM)
    tail = length - total >= SHORTEST_RIM
    k, x, y = i[hole], before[hole], stop[hole]
    return (np.concatenate([a[k] + along[k] * x[:, None], a[tail] + along[tail] * total[tail, None]]),
            np.concatenate([a[k] + along[k] * y[:, None], b[tail]]),
            np.concatenate([face[k], face[tail]]))


def _open_points(faces: _Faces) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The points of the rims to look at: (point, the way out past it in its face's plane, face).
    Those on another face, and those behind a wall, are left out."""
    a, b, face = _rims(faces.corners)
    count = np.maximum(1, np.linalg.norm(b - a, axis=1) // LOOK_EVERY).astype(np.int64)
    rim, k = _spread(count)
    points = a[rim] + (b - a)[rim] * ((k + 0.5) / count[rim])[:, None]
    face = face[rim]
    along = (b - a)[rim]
    along /= np.maximum(np.linalg.norm(along, axis=1), 1e-9)[:, None]
    free = ~faces.lies_on(points, face)
    points, face, along = points[free], face[free], along[free]

    out = np.cross(faces.normals[face], along)
    out /= np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]
    from_middle = points - faces.corners[face].mean(axis=1)
    out[_dot(from_middle, out) < 0] *= -1.0
    # Back from the rim, a hair inside its face and off it: is a wall's back the first thing met?
    inside = points - out * 0.05 + faces.normals[face] * 0.05
    front, back = faces.cast(inside, -out, reach=BEHIND_WALL)
    shown = ~((back <= front) & (back <= BEHIND_WALL))
    return points[shown], out[shown], face[shown]


# ---------------------------------------------------------------------------
# Where a player stands, and what they see
# ---------------------------------------------------------------------------

def _standing_places(shell) -> np.ndarray:
    """Eyes over the floor the walk gate reached, one for each :data:`PLACE_BOX`, over the
    biggest triangle in it."""
    surface = shell.surface
    reached = np.array(sorted(shell.reachable), dtype=np.int64)
    if not len(reached):
        raise ValueError("no reachable floor to look from")
    corners = surface.verts[surface.faces[reached]]
    area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0],
                                   corners[:, 2] - corners[:, 0]), axis=1)
    middle = surface.centroids[reached]
    biggest = np.argsort(-area)
    boxes = np.floor_divide(middle[biggest], PLACE_BOX).astype(np.int64)
    _, first = np.unique(boxes, axis=0, return_index=True)
    return middle[biggest[np.sort(first)]] + (0.0, 0.0, EYE)


def _routes(spec) -> Dict[str, np.ndarray]:
    """Each corridor's route, by its id: the points it runs through, in plan."""
    rooms = {r.id: r for r in spec.rooms}
    return {c.id: np.array([p[:2] for p in corridor_route(c, rooms).waypoints], dtype=float)
            for c in spec.corridors}


def _posts(spec, routes: Mapping[str, np.ndarray], places: np.ndarray) -> Dict[str, np.ndarray]:
    """The one place each room and corridor is looked round from, by id."""
    posts = {}
    for room in spec.rooms:
        off = (np.maximum(np.abs(places[:, 0] - room.center_x) - room.width / 2 + 3, 0)
               + np.maximum(np.abs(places[:, 1] - room.center_y) - room.depth / 2 + 3, 0)
               + np.abs(places[:, 2] - EYE - room.floor_z) * 0.2)
        posts[room.id] = places[off.argmin()]
    for name, route in routes.items():
        half = len(route) // 2
        middle = (route[half - 1] + route[half]) / 2 if len(route) > 1 else route[0]
        posts[name] = places[np.linalg.norm(places[:, :2] - middle, axis=1).argmin()]
    return posts


def _fitting_posts(faces: _Faces, spec, routes: Mapping[str, np.ndarray],
                   places: np.ndarray) -> Dict[str, np.ndarray]:
    """:func:`_posts` among the places a player fits at: a post inside a dais or a wall sees
    only backs of faces. Only the posts are tried, and picked again without those that fail."""
    left = places
    while len(left):
        posts = _posts(spec, routes, left)
        chosen = np.unique(np.array(list(posts.values())), axis=0)
        unfit = chosen[~_fits(faces, chosen)]
        if not len(unfit):
            return posts
        left = left[~(left[:, None] == unfit[None]).all(axis=2).any(axis=1)]
    return _posts(spec, routes, places)


def _ring() -> np.ndarray:
    """Level looks spread evenly round."""
    turn = np.arange(RING_LOOKS) * (2 * np.pi / RING_LOOKS)
    return np.stack([np.cos(turn), np.sin(turn), np.zeros(RING_LOOKS)], axis=1)


def _ball() -> np.ndarray:
    """Looks spread evenly over every direction (a golden spiral)."""
    i = np.arange(BALL_LOOKS) + 0.5
    z = 1 - 2 * i / BALL_LOOKS
    turn = np.pi * (1 + 5 ** 0.5) * i
    out = np.sqrt(1 - z * z)
    return np.stack([out * np.cos(turn), out * np.sin(turn), z], axis=1)


def _fits(faces: _Faces, places: np.ndarray) -> np.ndarray:
    """Whether a player fits at each place: every level look meets a face turned to them, a
    body's width off or more. (A rough passage's floor runs on behind its walls.)"""
    stop, turned = faces.turned_to(np.repeat(places, RING_LOOKS, axis=0),
                                   np.tile(_ring(), (len(places), 1)))
    return (turned & (stop >= BODY)).reshape(-1, RING_LOOKS).all(axis=1)


def _viewers(faces: _Faces, places: np.ndarray, points: np.ndarray,
             face: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """(point, place): for each point, the :data:`PLACES_A_RIM` nearest places a player fits at
    that see the front of its face."""
    nearest = 4 * PLACES_A_RIM                  # enough to find that many a player fits at
    near, usable = [], []
    for first in range(0, len(points), 256):
        to = places[None] - points[first:first + 256, None]
        distance = np.linalg.norm(to, axis=2)
        front = np.einsum("ijk,ik->ij", to, faces.normals[face[first:first + 256]]) > 0.05
        order = np.argsort(np.where(front, distance, np.inf), axis=1, kind="stable")[:, :nearest]
        distance = np.take_along_axis(distance, order, axis=1)
        near.append(order)
        usable.append(np.take_along_axis(front, order, axis=1)
                      & (distance <= FARTHEST) & (distance > 1.0))
    if not near:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    near, usable = np.concatenate(near), np.concatenate(usable)
    asked = np.unique(near[usable])
    fits = np.zeros(len(places), dtype=bool)
    fits[asked] = _fits(faces, places[asked])
    usable &= fits[near]
    usable &= np.cumsum(usable, axis=1) <= PLACES_A_RIM
    point, k = np.nonzero(usable)
    return point, near[point, k]


def _gets_out(faces: _Faces, eyes: np.ndarray, targets: np.ndarray) -> np.ndarray:
    """Whether each look from an eye to its target meets no face turned to it, before or after."""
    to = targets - eyes
    distance = np.linalg.norm(to, axis=1)
    stop, turned = faces.turned_to(eyes, to / distance[:, None])
    return (stop > distance - 0.02) & ~turned


def _looks_beside(faces: _Faces, eyes: np.ndarray, looks: np.ndarray,
                  offsets: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """:meth:`_Faces.turned_to` along each look moved aside by its offset (unit length again)."""
    beside = looks + offsets
    return faces.turned_to(eyes, beside / np.linalg.norm(beside, axis=1)[:, None])


def _hairline(faces: _Faces, eyes: np.ndarray, looks: np.ndarray) -> np.ndarray:
    """Whether each look that got out (unit, from its own eye) went through a hairline crack:
    across it or up and down, the looks a hair to both sides of it meet a face turned to the
    player. The hair is :data:`HAIR`, or the smaller angle that is ``LOOK_PAST / 2`` wide at the
    farther of the faces those two looks meet, so the two together span less than ``LOOK_PAST``."""
    side = np.cross(looks, (0.0, 0.0, 1.0))
    side /= np.linalg.norm(side, axis=1)[:, None]         # no look of the ball is straight up
    crack = np.zeros(len(looks), dtype=bool)
    for across in (side, np.cross(side, looks)):
        far = np.zeros(len(looks))
        for side_way in (-1.0, 1.0):
            stop, _ = _looks_beside(faces, eyes, looks, across * (side_way * HAIR))
            far = np.maximum(far, np.where(np.isfinite(stop), stop, 0.0))
        turn = np.minimum(HAIR, LOOK_PAST / 2 / np.maximum(far, 1e-9))[:, None]
        held = np.ones(len(looks), dtype=bool)
        for side_way in (-1.0, 1.0):
            held &= _looks_beside(faces, eyes, looks, across * (side_way * turn))[1]
        crack |= held
    return crack


def _leaving(faces: _Faces, posts: Mapping[str, np.ndarray]) -> List[SeeOut]:
    """The rooms and corridors a look of the ball gets out of."""
    ball = _ball()
    eyes = np.array(list(posts.values())).reshape(-1, 3)
    _, turned = faces.turned_to(np.repeat(eyes, BALL_LOOKS, axis=0), np.tile(ball, (len(eyes), 1)))
    lost = np.nonzero(~turned)[0]
    if len(lost):
        turned[lost] = _hairline(faces, eyes[lost // BALL_LOOKS], ball[lost % BALL_LOOKS])
    out = []
    for name, eye, seen in zip(posts, eyes, turned.reshape(-1, BALL_LOOKS)):
        if not seen.all():
            away = np.nonzero(~seen)[0]
            out.append(SeeOut(name, _point(eye), _point(ball[away[0]]), len(away)))
    return out


# ---------------------------------------------------------------------------
# The report
# ---------------------------------------------------------------------------

def _clusters(points: np.ndarray) -> np.ndarray:
    """A number for each point, the same for two within :data:`SAME_GAP` of each other, directly
    or through others."""
    label = np.full(len(points), -1)
    for start in range(len(points)):
        if label[start] >= 0:
            continue
        label[start] = start
        edge = [start]
        while edge:
            near = np.linalg.norm(points - points[edge.pop()], axis=1) < SAME_GAP
            new = np.nonzero(near & (label < 0))[0]
            label[new] = start
            edge.extend(new.tolist())
    return label


def _nearest_place(spec, routes: Mapping[str, np.ndarray], at: np.ndarray) -> str:
    """The id of the room or corridor ``at`` is nearest to, or in."""
    off: Dict[str, float] = {}
    for room in spec.rooms:
        out = (max(abs(at[0] - room.center_x) - room.width / 2, 0),
               max(abs(at[1] - room.center_y) - room.depth / 2, 0),
               max(room.floor_z - at[2], at[2] - room.floor_z - room.height, 0))
        off[room.id] = float(np.linalg.norm(out))
    for cor in spec.corridors:
        route = routes[cor.id]
        start = route[:-1] if len(route) > 1 else route
        run = route[1:] - route[:-1] if len(route) > 1 else np.zeros_like(route)
        share = np.clip(((at[:2] - start) * run).sum(axis=1)
                        / np.maximum((run * run).sum(axis=1), 1e-9), 0, 1)
        plan = np.linalg.norm(at[:2] - start - run * share[:, None], axis=1).min()
        low, high = sorted((cor.from_z, cor.to_z))
        off[cor.id] = float(np.hypot(max(plan - cor.width / 2, 0),
                                     max(low - at[2], at[2] - high - cor.height, 0)))
    return min(off, key=off.__getitem__)


def _gaps(spec, routes: Mapping[str, np.ndarray], points: np.ndarray, eyes: np.ndarray,
          materials: Sequence[str]) -> List[Gap]:
    """One gap for each cluster of the looks that got out (the rim's point, the eye, the face's
    material), the most seen first."""
    label = _clusters(points)
    found = []
    for name in np.unique(label):
        mine = np.nonzero(label == name)[0]
        at = points[mine].mean(axis=0)
        found.append((len(mine), Gap(_nearest_place(spec, routes, at), _point(at),
                                     round(float(np.ptp(points[mine], axis=0).max()), 1),
                                     _point(eyes[mine[0]]),
                                     tuple(sorted({materials[m] for m in mine})))))
    return [gap for _, gap in sorted(found, key=lambda f: -f[0])]


def closed_report(scene: Scene, spec, shell) -> ClosedReport:
    """Where a player in the built dungeon ``scene`` can see out of it.

    ``spec`` is its ZoneSpec and ``shell`` the walk gate's
    (``analyzer.traverse.validate(scene, spec=spec, check_corridors=True).shell``), whose
    reached floor is where the player stands."""
    began = time.perf_counter()
    faces, names = _drawn_faces(scene)
    places = _standing_places(shell)
    routes = _routes(spec)

    points, out, face = _open_points(faces)
    point, place = _viewers(faces, places, points, face)
    eyes, edge, way = places[place], points[point], out[point]
    gap = _gets_out(faces, eyes, edge + way * LOOK_PAST)
    crack = _gets_out(faces, eyes, edge + way * CRACK_PAST)
    gaps = _gaps(spec, routes, edge[gap], eyes[gap],
                 [names[m] for m in faces.materials[face[point[gap]]]])
    cracks = sorted({_point(p) for p in edge[crack]} - {_point(p) for p in edge[gap]})

    see_out = _leaving(faces, _fitting_posts(faces, spec, routes, places))
    return ClosedReport(gaps, see_out, cracks, time.perf_counter() - began)
