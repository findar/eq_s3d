"""A room's real walls in plan (roadmap step 8, design "Outlines").

A room keeps its Box (``RoomSpec.bounds``) as its allotment: placement, stacking,
corridors and the Envelope all use it. An ``Outline`` is what the room actually
is inside that Box: a connected set of convex Cells on shared vertices, so a
floor, a ceiling and a wall weld exactly. A wall is any Cell edge with a chosen
Cell on one side only.

Doors reach the room through Throats, straight strips of floor as wide as the
corridor, and every Throat ends in the Core, the part round the Box's centre that
is always floor (the spawn and labels stand there).
"""

from __future__ import annotations

import itertools
import math
import random
from dataclasses import dataclass, field, replace
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
from scipy.ndimage import binary_dilation, find_objects, label
from scipy.spatial import Voronoi, cKDTree

from .field.noise import _value_noise_3d
from .shape_templates import MIN_WIDTH_H, Placement, ShapeTemplate, reading, template as shape_template, templates

Rect = Tuple[float, float, float, float]    # x0, y0, x1, y1


@dataclass
class Outline:
    verts: List[Tuple[float, float]]        # plan vertices, shared between Cells
    cells: List[List[int]]                  # convex Cells, counter-clockwise from above
    core: Rect                              # always floor; holds the Box's centre
    throats: List[Rect] = field(default_factory=list)   # one per door, Tunnel or slot
    # Relief, per vertex, in u: how far the floor rises and the ceiling falls. Empty
    # is flat, so a flat room's JSON is as short as it can be.
    lift: List[float] = field(default_factory=list)
    drop: List[float] = field(default_factory=list)
    # Doors no corridor makes (an outdoor dungeon's Tunnel): (side, c0, c1).
    extra_doors: List[Tuple[str, float, float]] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Outline":
        return cls(verts=[tuple(v) for v in d["verts"]],
                   cells=[list(c) for c in d["cells"]],
                   core=tuple(d["core"]),
                   throats=[tuple(t) for t in d.get("throats", [])],
                   lift=list(d.get("lift", [])), drop=list(d.get("drop", [])),
                   extra_doors=[tuple(e) for e in d.get("extra_doors", [])])

    def contains(self, pts: np.ndarray, tol: float = 1e-6) -> np.ndarray:
        """Which of the plan points ``pts`` (N, 2) lie on the room's floor. Each
        Cell is tested as the fan the mesh builds, since a wandering wall can bend
        a Cell a little off convex."""
        return contains_many([self], [pts], tol)[0]

    def contains_grid(self, xs: np.ndarray, ys: np.ndarray, tol: float = 1e-6) -> np.ndarray:
        """``contains`` on every point of the grid ``xs`` by ``ys``, as (len(xs), len(ys)),
        the same answers (step 230). Row by row, each fan triangle's three edge tests are
        linear in x, so a row reads as x spans: where all three clear ``-tol`` by a margin
        far past rounding (sure floor), and where none fails by it (maybe floor), inside its
        Cell's box as ``contains`` gates it. Only the points between the two, a hair off an
        edge, are asked of ``contains``."""
        xs = np.asarray(xs, dtype=np.float64).ravel()
        ys = np.asarray(ys, dtype=np.float64).ravel()
        out = np.zeros((len(xs), len(ys)), dtype=bool)
        cells = [c for c in self.cells if len(c)]
        if not out.size or not cells:
            return out
        if not (np.isfinite(xs).all() and np.isfinite(ys).all()):
            return self.contains(np.c_[np.repeat(xs, len(ys)), np.tile(ys, len(xs))], tol).reshape(out.shape)
        # A grid already in order (a room's own) is read as it is (step 234): its stable
        # sort is itself.
        in_order = bool((xs[1:] >= xs[:-1]).all() and (ys[1:] >= ys[:-1]).all())
        if in_order:
            sx, sy = xs, ys
        else:
            ox, oy = np.argsort(xs, kind="stable"), np.argsort(ys, kind="stable")
            sx, sy = xs[ox], ys[oy]
        v = np.asarray(self.verts, dtype=np.float64).reshape(-1, 2)
        m = np.fromiter(map(len, cells), np.int64, len(cells))
        flat = np.fromiter(itertools.chain.from_iterable(cells), np.int64, int(m.sum()))
        first = np.cumsum(m) - m
        a = v[flat]                                        # each Cell's corners in turn
        cell = np.repeat(np.arange(len(m)), m)
        b = v[flat[first[cell] + (np.arange(len(flat)) - first[cell] + 1) % m[cell]]]
        cen = np.add.reduceat(a, first, axis=0) / m[:, None]
        lo = np.minimum.reduceat(a, first, axis=0) - 1e-3  # ``contains_many``'s box gate
        hi = np.maximum.reduceat(a, first, axis=0) + 1e-3
        c = cen[cell]
        band = 1e-4                                       # f's sure margin; rounding is ~1e-9
        # The rows each triangle's Cell box holds (``_box_pairs``' y gate), as (triangle, row).
        r0 = np.searchsorted(sy, lo[cell, 1], side="left")
        r1 = np.searchsorted(sy, hi[cell, 1], side="right")
        # A triangle of twice-area w >= 1e-2 bounds its rows too. Its edge tests are w times
        # its barycentric weights (summing to 1): with every weight >= -band / w a point's y is
        # within 2 band H / w of the triangle's y range (H its height), so a row past twice
        # that fails an edge by band. Turned the other way (w <= -1e-2) no point passes all
        # three (it would need w >= -3 (tol + rounding)). A thinner triangle keeps the box's.
        w = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        ty0 = np.minimum(np.minimum(a[:, 1], b[:, 1]), c[:, 1])
        ty1 = np.maximum(np.maximum(a[:, 1], b[:, 1]), c[:, 1])
        fat = np.abs(w) >= 1e-2
        with np.errstate(divide="ignore", invalid="ignore"):
            pad = np.where(fat, 4.0 * band * (ty1 - ty0) / np.abs(w) + 1e-9, 0.0)
        r0 = np.where(fat, np.maximum(r0, np.searchsorted(sy, ty0 - pad, side="left")), r0)
        r1 = np.where(fat, np.minimum(r1, np.searchsorted(sy, ty1 + pad, side="right")), r1)
        r1 = np.where(fat & (w < 0), r0, r1)
        cnt = np.maximum(r1 - r0, 0)
        t = np.repeat(np.arange(len(flat)), cnt)
        row = np.repeat(r0, cnt) + np.arange(int(cnt.sum())) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        y = sy[row]
        # _in_fan's left_of for the three edges (a, b), (b, c), (c, a) at once, as (edge, pair):
        # f(x) = e0 (y - s1) - e1 (x - s0) >= -tol, linear in x along the row.
        # Each triangle's edge starts and runs are worked out once and read per pair (step
        # 234): the same subtraction of the same corners, so the same values.
        s = np.stack((a, b, c))
        e = np.stack((b, c, a)) - s
        s0, s1, e0, e1 = s[..., 0][:, t], s[..., 1][:, t], e[..., 0][:, t], e[..., 1][:, t]
        k = e0 * (y - s1) + tol                           # f + tol at x = s0
        with np.errstate(divide="ignore", invalid="ignore"):
            x_sure = s0 + (k - band) / e1                 # f + tol = band here
            x_fail = s0 + (k + band) / e1                 # f + tol = -band here
        up, dn, flat_e = e1 > 0, e1 < 0, e1 == 0          # f falls / rises / stays along x
        sure_lo = np.where(dn, x_sure, -np.inf).max(axis=0)
        sure_hi = np.where(up, x_sure, np.inf).min(axis=0)
        # The box's x gate bounds the maybe; a row along an edge has its f all along it.
        may_lo = np.maximum(np.where(dn, x_fail, -np.inf).max(axis=0), lo[cell[t], 0])
        may_hi = np.minimum(np.where(up, x_fail, np.inf).min(axis=0), hi[cell[t], 0])
        sure_hi[(flat_e & (k <= band)).any(axis=0)] = -np.inf
        may_hi[(flat_e & (k < -band)).any(axis=0)] = -np.inf
        # Each row's spans, sure then maybe, as +1/-1 marks summed along the row. Points in a
        # sure span are inside their triangle by the margin, so in its box too.
        nx, ny = len(sx), len(sy)
        i0 = np.searchsorted(sx, np.r_[sure_lo, may_lo], side="left")
        i1 = np.searchsorted(sx, np.r_[sure_hi, may_hi], side="right")
        ok = i1 > i0
        at = (np.r_[row, row + ny] * (nx + 1))[ok]
        size = 2 * ny * (nx + 1)
        d = np.bincount(at + i0[ok], minlength=size) - np.bincount(at + i1[ok], minlength=size)
        sure, near = np.cumsum(d.reshape(2, ny, nx + 1)[:, :, :nx], axis=2) > 0
        near &= ~sure                                     # (row, x), sorted order
        jj, ii = np.nonzero(near)
        if len(jj):
            sure[jj, ii] = self.contains(np.c_[sx[ii], sy[jj]], tol)
        if in_order:
            return sure.T.copy()
        out[np.ix_(ox, oy)] = sure.T
        return out

    def lift_at(self, i: int) -> float:
        return self.lift[i] if self.lift else 0.0

    def drop_at(self, i: int) -> float:
        return self.drop[i] if self.drop else 0.0

    def rise_at(self, x: float, y: float) -> float:
        """The floor's rise at a point, as the mesh's fans have it: each Cell is a fan from
        its centre, at the mean of its corners. Outside every Cell, the nearest corner's."""
        if not self.lift:
            return 0.0
        for cell in self.cells:
            pts = [self.verts[i] for i in cell]
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            mid = sum(self.lift[i] for i in cell) / len(cell)
            for k, (ax, ay) in enumerate(pts):
                bx, by = pts[(k + 1) % len(pts)]
                det = (ax - cx) * (by - cy) - (bx - cx) * (ay - cy)
                if abs(det) < 1e-9:
                    continue
                u = ((x - cx) * (by - cy) - (bx - cx) * (y - cy)) / det
                v = ((ax - cx) * (y - cy) - (x - cx) * (ay - cy)) / det
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
                    return mid + u * (self.lift[cell[k]] - mid) + v * (self.lift[cell[(k + 1) % len(cell)]] - mid)
        return self.lift[min(range(len(self.verts)),
                             key=lambda i: (self.verts[i][0] - x) ** 2 + (self.verts[i][1] - y) ** 2)]

    def relief_at(self, values: Sequence[float], x: float, y: float) -> float:
        """What a per-vertex relief (``lift`` or ``drop``) is at a point, as the mesh's fans have
        it (``rise_at``, for any of the two)."""
        if not values:
            return 0.0
        return replace(self, lift=list(values)).rise_at(x, y)

    def relief_over(self, values: Sequence[float], ring: Sequence[Tuple[float, float]]) -> Tuple[float, float]:
        """The least and the most a per-vertex relief is over the plan polygon ``ring``, on the
        mesh's fans: it is linear over each fan triangle, so both lie on a corner of a triangle
        clipped to the ring."""
        if not values:
            return 0.0, 0.0
        lo = (min(p[0] for p in ring), min(p[1] for p in ring))
        hi = (max(p[0] for p in ring), max(p[1] for p in ring))
        got: List[float] = []
        for cell in self.cells:
            pts = [self.verts[i] for i in cell]
            if (max(p[0] for p in pts) < lo[0] or min(p[0] for p in pts) > hi[0]
                    or max(p[1] for p in pts) < lo[1] or min(p[1] for p in pts) > hi[1]):
                continue
            c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
            mid = sum(values[i] for i in cell) / len(cell)
            for k, a in enumerate(pts):
                b = pts[(k + 1) % len(pts)]
                det = (a[0] - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (a[1] - c[1])
                if abs(det) < 1e-9:
                    continue
                tri = (c, a, b) if det > 0 else (c, b, a)
                poly = [(float(p[0]), float(p[1])) for p in ring]
                for p, q in zip(tri, tri[1:] + tri[:1]):
                    cut = []
                    for u, v in zip(poly, poly[1:] + poly[:1]):
                        fu = (q[0] - p[0]) * (u[1] - p[1]) - (q[1] - p[1]) * (u[0] - p[0])
                        fv = (q[0] - p[0]) * (v[1] - p[1]) - (q[1] - p[1]) * (v[0] - p[0])
                        if fu >= 0:
                            cut.append(u)
                        if (fu > 0 and fv < 0) or (fu < 0 and fv > 0):
                            t = fu / (fu - fv)
                            cut.append((u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t))
                    poly = cut
                    if not poly:
                        break
                va, vb = values[cell[k]], values[cell[(k + 1) % len(cell)]]
                for x, y in poly:
                    s = ((x - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (y - c[1])) / det
                    t = ((a[0] - c[0]) * (y - c[1]) - (x - c[0]) * (a[1] - c[1])) / det
                    got.append(mid + s * (va - mid) + t * (vb - mid))
        return (min(got), max(got)) if got else (0.0, 0.0)

    def fill(self, box: Rect) -> float:
        """The room's floor over its Box."""
        area = sum(_area([self.verts[i] for i in c]) for c in self.cells)
        return area / ((box[2] - box[0]) * (box[3] - box[1]))

    def wall_loops(self) -> List[List[int]]:
        """The walls as closed vertex loops, the floor on the left of each edge. A
        directed edge with its opposite in another Cell is inside the floor; what's
        left always closes. Cells touching at a corner join whichever edge comes first."""
        nexts: Dict[int, List[int]] = {}
        for a, b in _wall_edges(self.cells):
            nexts.setdefault(a, []).append(b)
        loops = []
        for start in sorted(nexts):
            while nexts[start]:
                loop = [start]
                while True:
                    b = nexts[loop[-1]].pop()
                    if b == start:
                        break
                    loop.append(b)
                loops.append(loop)
        return loops


# ---------------------------------------------------------------------------
# Drawing an Outline
# ---------------------------------------------------------------------------

EDGE_MAX = 14.0     # the era's edge: longer Cell edges split (design finding 1)
PLACES = 3          # vertices keep this many decimals
SNAP = 0.01         # points closer than this are one vertex
SLIVER = 0.05       # a Throat's side this near the Box's lies on it
SLOT_HAIR = 1e-3    # a slot's own piece of floor is kept down to this area (u2, ``_weld``)
#: What the slit and door passes must fill of a hewn room's piece off its parts for the rest
#: of the piece to join with it: an area (u2) and a share of the whole piece. A Throat's line
#: cut the tip off a clover's pinch (0.013 u2, and 0.6 u2 of 69), the slit pass filled it,
#: and the whole pinch went with it (S-433).
FILLED_HAIR = 0.5
FILLED_SHARE = 0.02
WOBBLE_SHARE = 0.08 # a wall wanders at most this share of the Box's short side
FILL_FLOOR = 0.65   # a room's floor never goes under this share of its Box
READ_HAIR = 0.01    # a shape that must read (S-433) wanders to no less than the floor and this
WANDER_TAKE = 0.12  # the wander leaves the floor at least the fill asked less this share of the Box
COMPLEXES = ("voronoi", "grid", "facet")
JITTER = {"voronoi": 0.25, "grid": 0.0, "facet": 0.0}   # how far growth strays from its shape

Door = Tuple[str, float, float]             # side (N/S/E/W), c0, c1 along that wall


def __getattr__(name: str):
    """``SHAPES``, the room shapes: the templates in ``rules/shapes/`` (``shape_templates``), in
    their order. Read when first asked for, not as this module loads: the rule checker imports
    the Outline."""
    if name == "SHAPES":
        return tuple(templates())
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

#: A door (S-355-Req-1; a breach's first, S-350-Req-1): the room's own wall stands on the
#: door's plane this far (u) past each end of it, as the room's floor does, this deep, so the
#: corridor meets a stretch of the room's wall, not the end of a door-wide strip of floor
#: (``_door_collar``).
DOOR_COLLAR = 6.0
#: How far (u) past each end of a door its wall's points on the Box's side stay still in the
#: wander (``_door_runs``): the collar's end, the knee the wall leaves the door's plane at
#: (S-388-Req-1). Step 386 held 18 u (a door's width), which cleared the lips (S-386-Req-1)
#: but left walls by corridors boxy (the user, 386: "they look too boxy on walls that connect
#: to corridors"); past the knee ``_door_steps`` clears a lip instead, and ``_door_knees``
#: gives the wall a point to turn in at a few units on.
DOOR_RUN = DOOR_COLLAR
#: The narrowest way a player walks through: the gate's body (``analyzer.traverse.BODY_RADIUS``
#: 2 u either side). A link to the Core, or growth from one Cell to the next, needs this much.
LINK_MIN = 4.0
#: How far (u) a facet room's corner cut stays off the Core, a Throat or a door's collar
#: (``_facet_cells``), so the cut never meets the floor a door needs.
FACET_CLEAR = 1.0
#: The shared edge two Cells need for the gate to walk from one to the other: a body
#: (``LINK_MIN``) and the gate's sampling cell (``analyzer.traverse.CLEAR_CELL``, 2 u), since
#: it reads the floor on a 2 u grid and a gap a body only just fits can fall between its
#: samples (random placement task 12: warren graph flat 17, seed 597651992, room_10's finger
#: joined by a 4.8 u edge read as walled off). Growth across thinner edges strands floor.
PASS_MIN = LINK_MIN + 2.0
#: The shortest a slot's link is made (u), a body's radius: the gate reads a Throat at least
#: this wide (``analyzer.traverse.THROAT_READ``) and room layouts keep floor in it on cells this
#: size, so a shallower one can lose every face of its own to a dais beside it.
LINK_DEPTH = LINK_MIN / 2
#: Floor stranded behind a sliver this big (u^2) is dropped and regrown: the gate's
#: "floor walled off" pocket (``analyzer.traverse.WALLED_OFF``).
STRANDED_POCKET = 64.0


def _in_fan(poly: np.ndarray, p: np.ndarray, tol: float = 1e-6, quick: bool = False) -> np.ndarray:
    """Which of the points ``p`` (N, 2) lie on the Cell ``poly`` (its corners, (M, 2)),
    tested as the fan the mesh builds from the mean of its corners. ``quick`` tests a convex
    Cell as itself, the same floor but for points a hair (``tol``) off its edges."""
    a = poly
    b = np.roll(poly, -1, axis=0)

    def left_of(s, q):
        return ((q[:, 0] - s[:, 0]) * (p[:, 1, None] - s[:, 1])
                - (q[:, 1] - s[:, 1]) * (p[:, 0, None] - s[:, 0])) >= -tol

    e = b - a
    if quick and ((e[:, 0] * np.roll(e[:, 1], -1) - e[:, 1] * np.roll(e[:, 0], -1)) >= 0).all():
        return left_of(a, b).all(axis=1)    # convex: the fan is the Cell itself
    c = np.broadcast_to(poly.mean(axis=0), poly.shape)
    return (left_of(a, b) & left_of(b, c) & left_of(c, a)).any(axis=1)


#: A ``contains`` run with at most this many (pair, corner slot)s tests all its pairs at once;
#: a bigger one goes by corner count, so no slot repeats a triangle (step 204).
_FUSE_SLOTS = 20_000
#: Under this many points, ``_box_pairs`` reads one strip by y; over it, columns of it.
_STRIP_POINTS = 1500


def _in_cycles(g: np.ndarray, c: np.ndarray, q0: np.ndarray, q1: np.ndarray, tol: float) -> np.ndarray:
    """``_in_fan`` for pairs: does point (``q0[i]``, ``q1[i]``) ((P, 1) each) lie on the Cell
    whose corners are ``g[i]`` ((P, M + 1, 2), the first again at the end), with fan centre
    ``c[i]`` ((P, 2))? Each term is ``_in_fan``'s (a corner's offset to the point is worked
    out once for the two edges that share it, the same subtraction), so the answers are."""
    g0, g1 = g[:, :, 0], g[:, :, 1]
    a0, a1, b0, b1 = g0[:, :-1], g1[:, :-1], g0[:, 1:], g1[:, 1:]
    c0, c1 = c[:, 0, None], c[:, 1, None]
    d0, d1 = q0 - g0, q1 - g1
    hit = ((b0 - a0) * d1[:, :-1] - (b1 - a1) * d0[:, :-1]) >= -tol
    hit &= ((c0 - b0) * d1[:, 1:] - (c1 - b1) * d0[:, 1:]) >= -tol
    hit &= ((a0 - c0) * (q1 - c1) - (a1 - c1) * (q0 - c0)) >= -tol
    return hit.any(axis=1)


def _box_pairs(px: np.ndarray, py: np.ndarray, lo: np.ndarray, hi: np.ndarray,
               pg: Optional[np.ndarray] = None, bg: Optional[np.ndarray] = None):
    """Every pair (box ``k``, point ``i``) with ``lo[k] <= (px[i], py[i]) <= hi[k]`` (finite
    points) and, given groups, ``pg[i] == bg[k]``, in no set order. A few ungrouped points
    are read in one strip by y; otherwise they go in columns by x (one column for a few
    points), each column's points in y order, so a box
    reads the points of its own columns and y range, not a whole strip (step 204). A
    point's column only grows with its x, so a box's columns hold every point in its x
    range. Step 215: a group is a run of columns of its own (``contains_many``)."""
    n = len(px)
    oy = np.argsort(py, kind="stable")
    sy = py[oy]
    y0 = np.searchsorted(sy, lo[:, 1], side="left")
    y1 = np.searchsorted(sy, hi[:, 1], side="right")
    if n < _STRIP_POINTS and pg is None:      # one strip by y: each box its y range
        cnt = np.maximum(y1 - y0, 0)
        box = np.repeat(np.arange(len(lo)), cnt)
        at = np.repeat(y0, cnt) + np.arange(int(cnt.sum())) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        pt = oy[at]
        qx = px[pt]
        keep = (qx >= lo[box, 0]) & (qx <= hi[box, 0])
        return box[keep], pt[keep]
    x0 = px.min()
    ncol = 1 if n < _STRIP_POINTS else max(1, int(math.sqrt(n) / 2))
    w = float(px.max() - x0) / ncol or 1.0
    col = np.minimum(np.floor((px - x0) / w).astype(np.int64), ncol - 1)
    if pg is not None:
        col += pg * ncol
    ry = np.empty(n, np.int64)
    ry[oy] = np.arange(n)
    key = col * n + ry
    ok = np.argsort(key)
    sk = key[ok]                                # (group's column, y rank), sorted
    c0 = np.clip(np.floor((lo[:, 0] - x0) / w), 0, ncol - 1).astype(np.int64)
    c1 = np.clip(np.floor((hi[:, 0] - x0) / w), 0, ncol - 1).astype(np.int64)
    nc = np.where(y1 > y0, np.maximum(c1 - c0 + 1, 0), 0)
    if bg is not None:
        c0 += bg * ncol                         # its group's own columns
    b = np.repeat(np.arange(len(lo)), nc)
    cc = c0[b] + np.arange(len(b)) - np.repeat(np.cumsum(nc) - nc, nc)
    s0 = np.searchsorted(sk, cc * n + y0[b], side="left")
    s1 = np.searchsorted(sk, cc * n + y1[b], side="left")
    cnt = s1 - s0
    box = np.repeat(b, cnt)
    pt = ok[np.repeat(s0, cnt) + np.arange(int(cnt.sum())) - np.repeat(np.cumsum(cnt) - cnt, cnt)]
    qx = px[pt]
    keep = (qx >= lo[box, 0]) & (qx <= hi[box, 0])
    return box[keep], pt[keep]


def contains_many(outlines: Sequence["Outline"], pts: Sequence[np.ndarray],
                  tol: float = 1e-6) -> List[np.ndarray]:
    """``[o.contains(p) for o, p in zip(outlines, pts)]`` in one call (step 215): every
    Outline's Cells and every point set at once, a point paired only with its own
    Outline's Cells, so a build's rooms pay the fixed cost once, not once a room.

    Each Cell tests only the points in its own bounding box (plus a margin far wider
    than ``tol`` can reach): the same test, without every point against every Cell's
    edges (a giant's room grid times its Cells took seconds). Each (Cell, point) pair in
    the box is tested with ``_in_fan``'s arithmetic term for term (step 138).
    Step 204: every Cell's corners once, in a cycle as long as the most corners (corner
    j is the Cell's corner j mod its count, so each slot's fan triangle is one of its own
    and a Cell with fewer corners repeats triangles: the same answer); the pairs found by
    ``_box_pairs``; a small call's pairs tested together, a big one's by corner count, so
    no slot is a repeat. Step 215: the cycle is as long as the most corners of any
    Outline's Cell, which repeats more triangles and changes no answer."""
    pts = [np.asarray(p, dtype=np.float64).reshape(-1, 2) for p in pts]
    outs = [np.zeros(len(p), dtype=bool) for p in pts]
    use = [g for g, (o, p) in enumerate(zip(outlines, pts)) if len(p) and o.cells]
    if not use:
        return outs
    ms, flats, vs, cg = [], [], [], []
    off = 0
    for n_, g in enumerate(use):
        o = outlines[g]
        m = np.fromiter(map(len, o.cells), np.int64, len(o.cells))
        flat = np.fromiter(itertools.chain.from_iterable(o.cells), np.int64, int(m.sum()))
        v = np.asarray(o.verts, dtype=np.float64).reshape(-1, 2)
        ms.append(m)
        if off or (flat < 0).any():     # as ``verts[flat]`` read a negative corner
            flat = np.where(flat < 0, flat + len(v), flat) + off
        flats.append(flat)
        vs.append(v)
        cg.append(np.full(len(m), n_, np.int64))
        off += len(v)
    one = len(use) == 1
    m, flat, verts, cg = ((ms[0], flats[0], vs[0], cg[0]) if one else
                          (np.concatenate(ms), np.concatenate(flats), np.concatenate(vs), np.concatenate(cg)))
    mx = int(m.max())
    j = np.arange(mx + 1)
    cyc = verts[flat[(np.cumsum(m) - m)[:, None] + j % m[:, None]]]     # (K, mx + 1, 2)
    # The fan centre, the mean of the corners: summed in corner order, as each Cell's
    # own ``poly.mean(axis=0)`` is (a slot past its last corner adds nothing).
    tot = cyc[:, 0].copy()
    for jj in range(1, mx):
        np.add(tot, cyc[:, jj], out=tot, where=(jj < m)[:, None])
    cen = tot / m[:, None]                                               # (K, 2)
    lo = cyc.min(axis=1) - 1e-3
    hi = cyc.max(axis=1) + 1e-3
    allp = pts[use[0]] if one else np.concatenate([pts[g] for g in use])
    # A point with a NaN in it lies in no box, as the comparisons had it.
    fin = np.isfinite(allp).all(axis=1)
    idx = None if fin.all() else np.flatnonzero(fin)
    p = allp if idx is None else allp[idx]
    if not len(p):
        return outs
    px, py = p[:, 0], p[:, 1]
    if one:
        kk, nn = _box_pairs(px, py, lo, hi)
    else:
        lens = np.fromiter((len(pts[g]) for g in use), np.int64, len(use))
        pg = np.repeat(np.arange(len(use)), lens)
        kk, nn = _box_pairs(px, py, lo, hi, pg if idx is None else pg[idx], cg)
    hit = np.zeros(len(allp), dtype=bool)
    run = max(1, 4_000_000 // (mx + 1))         # pairs in runs of ~4M corner slots
    for s in range(0, len(kk), run):
        ks, ns = kk[s:s + run], nn[s:s + run]
        if len(ks) * (mx + 1) <= _FUSE_SLOTS:
            got = ns[_in_cycles(cyc[ks], cen[ks], px[ns, None], py[ns, None], tol)]
        else:
            mk = m[ks]
            parts = []
            for mv in np.unique(mk).tolist():
                sel = mk == mv
                k2, n2 = ks[sel], ns[sel]
                parts.append(n2[_in_cycles(cyc[k2, :mv + 1], cen[k2], px[n2, None], py[n2, None], tol)])
            got = np.concatenate(parts)
        hit[got if idx is None else idx[got]] = True
    if one:
        outs[use[0]] = hit
        return outs
    at = 0
    for g in use:
        outs[g] = hit[at:at + len(pts[g])].copy()
        at += len(pts[g])
    return outs


def _wall_edges(cells: List[List[int]]) -> List[Tuple[int, int]]:
    """The directed edges with no opposite: each opposite pair is inside the floor."""
    left: Dict[Tuple[int, int], int] = {}
    for c in cells:
        for a, b in zip(c, c[1:] + c[:1]):
            if left.get((b, a), 0) > 0:
                left[(b, a)] -= 1
            else:
                left[(a, b)] = left.get((a, b), 0) + 1
    return [e for e, n in left.items() for _ in range(n)]


def _no_spikes(cell: List[int]) -> List[int]:
    """A cell with its out-and-back runs (a, b, a) taken out: they enclose nothing."""
    out = list(cell)
    changed = True
    while changed and len(out) >= 3:
        changed = False
        for k in range(len(out)):
            if out[k - 1] == out[(k + 1) % len(out)] or out[k] == out[k - 1]:
                del out[k]
                changed = True
                break
    return out


def _area(poly) -> float:
    x, y = zip(*poly)
    return 0.5 * abs(sum(x[i] * y[(i + 1) % len(x)] - x[(i + 1) % len(x)] * y[i]
                         for i in range(len(x))))


def _split(poly, axis: int, at: float):
    """A convex polygon cut by the line ``coord[axis] == at``: (below, above)."""
    lo, hi = [], []
    for k, p in enumerate(poly):
        q = poly[(k + 1) % len(poly)]
        if p[axis] <= at:
            lo.append(p)
        if p[axis] >= at:
            hi.append(p)
        if (p[axis] - at) * (q[axis] - at) < 0:
            t = (at - p[axis]) / (q[axis] - p[axis])
            cut = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            lo.append(cut)
            hi.append(cut)
    return lo, hi


def _clip(poly, r: Rect):
    """``poly`` inside the rect ``r``, and the convex pieces of it outside."""
    outside = []
    for axis, lo_at, hi_at in ((0, r[0], r[2]), (1, r[1], r[3])):
        below, poly = _split(poly, axis, lo_at)
        if len(below) >= 3:
            outside.append(below)
        if len(poly) < 3:
            return [], outside
        poly, above = _split(poly, axis, hi_at)
        if len(above) >= 3:
            outside.append(above)
        if len(poly) < 3:
            return [], outside
    return poly, outside


def _voronoi_cells(box: Rect, spacing: float, relax: int, rng: random.Random):
    """Voronoi Cells over the Box, from a jittered grid of seeds. The seeds are
    mirrored over each side, so every Cell is finite and the sides are real edges."""
    x0, y0, x1, y1 = box
    nx = max(2, round((x1 - x0) / spacing))
    ny = max(2, round((y1 - y0) / spacing))
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    seeds = np.array([(x0 + (i + 0.5 + 0.8 * (rng.random() - 0.5)) * dx,
                       y0 + (j + 0.5 + 0.8 * (rng.random() - 0.5)) * dy)
                      for i in range(nx) for j in range(ny)])
    cells = []
    for _ in range(relax + 1):
        pts = np.vstack([seeds,
                         np.c_[2 * x0 - seeds[:, 0], seeds[:, 1]],
                         np.c_[2 * x1 - seeds[:, 0], seeds[:, 1]],
                         np.c_[seeds[:, 0], 2 * y0 - seeds[:, 1]],
                         np.c_[seeds[:, 0], 2 * y1 - seeds[:, 1]]])
        vor = Voronoi(pts)
        cells = []
        for k in range(len(seeds)):
            region = vor.regions[vor.point_region[k]]
            poly = vor.vertices[region]
            ang = np.arctan2(poly[:, 1] - seeds[k, 1], poly[:, 0] - seeds[k, 0])
            inside, _out = _clip([tuple(p) for p in poly[np.argsort(ang)]], box)
            cells.append(inside)
        seeds = np.array([np.mean(c, axis=0) if len(c) else s for c, s in zip(cells, seeds)])
    return [c for c in cells if len(c) >= 3]


def _voronoi_corners(box: Rect, polys, clear: Sequence[Rect], pins: Optional[List[Rect]] = None):
    """``polys`` (voronoi Cells) with each Box corner's Cell that a rect in ``clear`` (the Core,
    Throats and door collars) reaches into cut in two: the corner's triangle, at 45 degrees on
    the shorter of the Cell's own legs along the Box's sides, its slant moved toward the corner
    until it stands ``FACET_CLEAR`` off them all, as a grid or facet room's corner does
    (``_grid_cells``, ``_facet_cells``); the Cell stays whole where a leg falls under ``LINK_MIN``. A Cell none
    of them reaches is as drawn. Taken whole by a door's floor, the corner Cells left a
    voronoi room with doors on all sides a plain Box (S-385-Req-1: 2 of 490 shaped rooms).

    Each cut's three corners go in ``pins`` (``SNAP`` squares), which the wander keeps still: a
    leg's end on the Box's side moved in stood the wall a step in past the door's collar, a lip
    (S-350-Req-1)."""
    x0, y0, x1, y1 = box
    out = []
    for poly in polys:
        corner = next(((cx, cy) for cx, cy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
                       if any(math.dist(p, (cx, cy)) < SNAP for p in poly)), None)
        if corner is None or not any(_area(_clip(poly, r)[0]) > SNAP for r in clear
                                     if len(_clip(poly, r)[0]) >= 3):
            out.append(poly)
            continue
        cx, cy = corner
        # The Cell's legs: how far it runs along each of the Box's sides from its corner. The
        # cut is at 45 degrees, on the shorter, as a grid room's is: a shallow slant beside a
        # door's collar stood a body's width in along the wall, a lip (S-350-Req-1).
        leg = min(max((abs(p[0] - cx) for p in poly if abs(p[1] - cy) < SNAP), default=0.0),
                  max((abs(p[1] - cy) for p in poly if abs(p[0] - cx) < SNAP), default=0.0))
        dx, dy = (leg if cx == x0 else -leg), (leg if cy == y0 else -leg)
        t = min(_corner_reach(cx, cy, dx, dy, clear), 1.0)
        if leg * max(t, 0.0) < LINK_MIN:
            out.append(poly)
            continue
        keep, off = _halves(poly, (cx + dx * t, cy), (cx, cy + dy * t), corner)
        if len(keep) < 3 or len(off) < 3:
            out.append(poly)
            continue
        out += [off, keep]
        if pins is not None:
            pins += [(px - SNAP, py - SNAP, px + SNAP, py + SNAP)
                     for px, py in (corner, (cx + dx * t, cy), (cx, cy + dy * t))]
    return out


def _halves(poly, a, b, corner):
    """The convex ``poly`` cut along the line ``a``-``b``: the side away from ``corner``, and
    the side with it. A vertex on the line (within ``SNAP``) goes to both."""
    side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])  # noqa: E731
    sign = 1.0 if side(corner) > 0 else -1.0
    tol = SNAP * math.dist(a, b)
    keep, off = [], []
    for k, p in enumerate(poly):
        q = poly[(k + 1) % len(poly)]
        sp, sq = side(p) * sign, side(q) * sign
        if sp > tol:
            off.append(p)
        elif sp < -tol:
            keep.append(p)
        else:
            keep.append(p)
            off.append(p)
        if (sp > tol and sq < -tol) or (sp < -tol and sq > tol):
            u = sp / (sp - sq)
            cut = (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)
            keep.append(cut)
            off.append(cut)
    return keep, off


def _corner_reach(cx: float, cy: float, dx: float, dy: float, clear: Sequence[Rect],
                  margin: float = FACET_CLEAR) -> float:
    """How far along a corner cut's slant (from the corner (``cx``, ``cy``), ``dx`` along X and
    ``dy`` along Y) the cut may reach and stay ``margin`` off every rect in ``clear``: 1 for
    the whole cut, under 1 to stop short."""
    t = 1.0
    for r in clear:
        px, py = min(max(cx, r[0]), r[2]), min(max(cy, r[1]), r[3])
        reach = abs(px - cx) / abs(dx) + abs(py - cy) / abs(dy)
        t = min(t, reach - margin * math.hypot(1 / dx, 1 / dy))
    return t


def _door_legs(cx: float, cy: float, dx: float, dy: float, runs: Sequence[Rect]) -> Tuple[float, float]:
    """A corner cut's legs (``dx`` along X, ``dy`` along Y from the corner (``cx``, ``cy``)),
    the longer cut back to the shorter where it lies along a door's wall and reaches into that
    door's run (``runs``, the ``_door_runs`` lines), so the cut turns off the door's wall at 45
    degrees (S-387-Req-1): slanting off it at a shallower angle, the wall stood a body's width
    in beside the door's collar, a lip (13 of step 355's 1066 doors, all hewn)."""
    for r in runs:
        if _corner_reach(cx, cy, dx, dy, [r], 0.0) >= 1.0:
            continue
        # The run lies on one of the corner's two sides: the leg along it is the one held.
        if r[3] - r[1] <= 2 * SNAP + 1e-9 and abs(dx) > abs(dy):     # a N or S door's
            dx = math.copysign(abs(dy), dx)
        elif r[2] - r[0] <= 2 * SNAP + 1e-9 and abs(dy) > abs(dx):   # an E or W door's
            dy = math.copysign(abs(dx), dy)
    return dx, dy


def _grid_cells(box: Rect, module: float, clear: Sequence[Rect] = (), runs: Sequence[Rect] = ()):
    """A grid of Cells over the Box; each corner Cell is two triangles, so its
    outer half can go and leave a corner cut at 45 degrees.

    A corner's outer triangle that a rect in ``clear`` (the Core, Throats and door collars)
    reaches into stops short of them all by ``FACET_CLEAR``, as a facet room's corner cut does
    (``_facet_cells``): its slant moves toward the corner, the rest of the Cell is one piece, and where either leg
    falls under ``LINK_MIN`` the Cell is whole. Taken whole by a door's floor, the triangle
    left a grid room by its doors a plain Box (S-383-Req-1: 32 of 490 shaped rooms).

    A Cell is square only where the module divides both sides alike, so its diagonal can slant
    off a door's wall well under 45 degrees, a lip beside the door (S-399-Req-1: a 54 by 40 u
    corner Cell 7.7 u past a N door). Where it reaches into a door's run (``runs``), the cut
    is at 45 degrees on the shorter leg (``_door_legs``), as a hewn room's is."""
    x0, y0, x1, y1 = box
    nx, ny = max(2, round((x1 - x0) / module)), max(2, round((y1 - y0) / module))
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    ys = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    cells = []
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = (xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])
            corner = (i in (0, nx - 1)) and (j in (0, ny - 1))
            if not corner:
                cells.append([a, b, c, d])
                continue
            quad = [a, b, c, d]
            k = (0 if j == 0 else 3) if i == 0 else (1 if j == 0 else 2)     # the Box's corner
            cx, cy = quad[k]
            cell_dx, cell_dy = quad[k ^ 1][0] - cx, quad[3 - k][1] - cy
            dx, dy = _door_legs(cx, cy, cell_dx, cell_dy, runs)
            # Only a triangle a rect reaches into moves: one it misses stays as drawn.
            t = 1.0 if _corner_reach(cx, cy, dx, dy, clear, 0.0) >= 1.0 else _corner_reach(cx, cy, dx, dy, clear)
            if t >= 1.0 and (dx, dy) != (cell_dx, cell_dy):
                keep, off = _cut_corner(quad, (cx, cy), dx, dy)
                cells += [off, keep]
            elif t >= 1.0:
                if (i == 0) == (j == 0):    # SW and NE: cut along b-d
                    cells += [[a, b, d], [b, c, d]]
                else:                       # SE and NW: cut along a-c
                    cells += [[a, b, c], [a, c, d]]
            elif min(abs(dx), abs(dy)) * max(t, 0.0) < LINK_MIN:
                cells.append(quad)
            else:
                keep, off = _cut_corner(quad, (cx, cy), dx * t, dy * t)
                cells += [off, keep]
    return cells


def _cut_corner(poly, corner, dx: float, dy: float):
    """``poly`` less the corner ``corner``: the kept side, and the piece cut off,
    along the line from ``dx`` along X to ``dy`` along Y from it. A point on the line is in
    both: a grid's corner Cell cut along its own diagonal, legs a hair off its sides, lost its
    outer half, the off piece only the two points on the line (S-433: a T's bar, 0.08 of
    the Box gone from its floor)."""
    ax, ay, bx, by = corner[0] + dx, corner[1], corner[0], corner[1] + dy
    run = math.hypot(bx - ax, by - ay) or 1.0
    side = lambda p: ((bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)) / run  # noqa: E731
    sign = 1.0 if side(corner) > 0 else -1.0
    keep, off = [], []
    for k, p in enumerate(poly):
        q = poly[(k + 1) % len(poly)]
        sp, sq = side(p) * sign, side(q) * sign
        sp = 0.0 if abs(sp) <= 1e-6 else sp
        sq = 0.0 if abs(sq) <= 1e-6 else sq
        if sp >= 0:
            off.append(p)
        if sp <= 0:
            keep.append(p)
        if sp * sq < 0:
            t = sp / (sp - sq)
            cut = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            keep.append(cut)
            off.append(cut)
    return keep, off


def _facet_cells(box: Rect, shape: ShapeTemplate, rng: random.Random, clear: Sequence[Rect] = (),
                 runs: Sequence[Rect] = ()):
    """A room of a few long facets: the Box with its corners cut at uneven angles.
    Returns the kept polygon and the corner pieces, which only a Throat keeps.

    A cut stops short of every rect in ``clear`` (the Core, Throats and door collars): it
    is drawn as before, then shrunk toward its corner until its slant clears the nearest of
    them by ``FACET_CLEAR``, and left out where that leaves either side under ``LINK_MIN``.
    So a door near a corner keeps the room's facet beside it rather than filling the
    corner whole (S-355: a door's collar took its whole Cell, and a facet room by a door
    became a Box, hewn's axis share 0.62 to 0.73 over stock's 0.69).

    A cut whose leg along a door's wall reaches into that door's run (``runs``, the
    ``_door_runs`` lines) and is the longer of its two legs is first cut back to the shorter,
    so it turns off the door's wall at 45 degrees, as a grid or voronoi room's corner does by a
    door (S-387-Req-1): slanting off it at a shallower angle, the wall stood a body's width in
    beside the door's collar, a lip (13 of step 355's 1066 doors, all hewn)."""
    x0, y0, x1, y1 = box
    w, d = x1 - x0, y1 - y0
    # The template's corner cuts, as shares of the Box's sides: (low, high) at each corner,
    # then one corner's own (an ell's big bite).
    usual, own = shape.facet_cut, shape.facet_bite
    corners = [(x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)]
    big = rng.randrange(4)
    middle = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    pieces = []
    for k, (cx, cy, sx, sy) in enumerate(corners):
        lo, hi = own if own is not None and k == big else usual
        dx, dy = _door_legs(cx, cy, sx * w * rng.uniform(lo, hi), sy * d * rng.uniform(lo, hi), runs)
        t = _corner_reach(cx, cy, dx, dy, clear)
        if t < 1.0:
            dx, dy = dx * max(t, 0.0), dy * max(t, 0.0)
            if min(abs(dx), abs(dy)) < LINK_MIN:
                continue
        middle, off = _cut_corner(middle, (cx, cy), dx, dy)
        pieces.append(off)
    return middle, pieces


def _line_halves(poly, a, b, tol: float = 1e-9):
    """The convex ``poly`` cut by the line through ``a`` and ``b``: the part on its left, and
    the part on its right. A vertex within ``tol`` (u) of the line goes to both."""
    ex, ey = b[0] - a[0], b[1] - a[1]
    norm = math.hypot(ex, ey)
    side = [(ex * (p[1] - a[1]) - ey * (p[0] - a[0])) / norm for p in poly]
    left, right = [], []
    for k, p in enumerate(poly):
        q, sp, sq = poly[(k + 1) % len(poly)], side[k], side[(k + 1) % len(poly)]
        if sp >= -tol:
            left.append(p)
        if sp <= tol:
            right.append(p)
        if (sp > tol and sq < -tol) or (sp < -tol and sq > tol):
            t = sp / (sp - sq)
            cut = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            left.append(cut)
            right.append(cut)
    return left, right


def _clip_convex(poly, region):
    """``poly`` inside the convex, counter-clockwise ``region``, and the convex pieces of it
    outside (``_clip`` for any convex region)."""
    outside = []
    for a, b in zip(region, region[1:] + region[:1]):
        poly, right = _line_halves(poly, a, b)
        if len(right) >= 3 and _area(right) > SNAP * SNAP:
            outside.append(right)
        if len(poly) < 3 or _area(poly) <= SNAP * SNAP:
            return [], outside
    return poly, outside


def _rect_poly(r: Rect) -> List[Tuple[float, float]]:
    return [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]


def _visible_run(p, d, length: float, others) -> float:
    """How far from ``p`` along the unit direction ``d`` (up to ``length``) a wall runs before
    it enters any of the convex, counter-clockwise polygons ``others``."""
    run = length
    for poly in others:
        t0, t1 = 0.0, length
        for a, b in zip(poly, poly[1:] + poly[:1]):
            ex, ey = b[0] - a[0], b[1] - a[1]
            f0 = ex * (p[1] - a[1]) - ey * (p[0] - a[0])     # left of the edge: inside
            df = ex * d[1] - ey * d[0]
            if abs(df) < 1e-12:
                if f0 < 1e-9:
                    t0, t1 = 1.0, 0.0
                    break
                continue
            t = -f0 / df
            t0, t1 = (max(t0, t), t1) if df > 0 else (t0, min(t1, t))
        if t1 - t0 > SNAP:
            run = min(run, t0)
    return run


def _facet_parts(box: Rect, shape: ShapeTemplate, placement: Placement, rng: random.Random,
                 clear: Sequence[Rect] = (), runs: Sequence[Rect] = (), floor: Sequence[Rect] = (),
                 ways: Sequence[Rect] = (), reach: Sequence[Rect] = ()):
    """A hewn room drawn from its template's parts (S-400-Req-1): the parts' outline in the
    Box, each square corner of it cut as ``_facet_cells`` cuts the Box's, as shares (the
    template's ``facet``) of the walls either side of it. Returns the floor's convex pieces
    and the pieces round it, which only a Throat keeps.

    Each part's polygon (``ShapeTemplate.outline``) is cut to the Box. A corner of it is cut
    where its walls run along X and Y and no other part covers it; its legs are shares of the
    stretch of each wall no other part covers (at most half of it, so two cuts on one wall
    never meet), held to 45 degrees by a door's run (``_door_legs``) and stopped
    ``FACET_CLEAR`` short of every rect in ``clear`` (``_corner_reach``), as the Box's corners
    are. Then the Box is split into convex pieces along the cut parts and along ``floor`` (the
    Core, Throats and door collars), and a piece inside any of them is floor: so a door on a
    side the template leaves empty opens onto its own way to the floor, and the pieces round
    it stay out. The pieces off the floor are split along ``ways`` too (each door's clear way,
    ``_door_clear``), so a door whose way the floor doesn't clear takes just that way's pieces
    (``draw_outline``), not the whole side the template left empty."""
    parts = _part_polys(box, shape, placement, reach)
    usual, own = shape.facet_cut, shape.facet_bite
    # Each part's square corners no other part covers: (part, corner, leg along X, along Y).
    corners = []
    for i, poly in enumerate(parts):
        others = parts[:i] + parts[i + 1:]
        n = len(poly)
        for k, p in enumerate(poly):
            prev, nxt = poly[k - 1], poly[(k + 1) % n]
            legs = [(q[0] - p[0], q[1] - p[1]) for q in (prev, nxt)]
            along_x = [l for l in legs if abs(l[1]) <= 1e-9 and abs(l[0]) > SNAP]
            along_y = [l for l in legs if abs(l[0]) <= 1e-9 and abs(l[1]) > SNAP]
            if len(along_x) != 1 or len(along_y) != 1 or any(_in_convex(o, p) for o in others):
                continue
            lx, ly = abs(along_x[0][0]), abs(along_y[0][1])
            sx, sy = math.copysign(1.0, along_x[0][0]), math.copysign(1.0, along_y[0][1])
            rx = _visible_run(p, (sx, 0.0), lx, others)
            ry = _visible_run(p, (0.0, sy), ly, others)
            corners.append((i, p, sx * rx, sy * ry))
    big = rng.randrange(len(corners)) if own is not None and corners else -1
    for k, (i, (px, py), rx, ry) in enumerate(corners):
        lo, hi = own if k == big else usual
        dx = math.copysign(min(abs(rx) * rng.uniform(lo, hi), abs(rx) / 2), rx)
        dy = math.copysign(min(abs(ry) * rng.uniform(lo, hi), abs(ry) / 2), ry)
        dx, dy = _door_legs(px, py, dx, dy, runs)
        t = _corner_reach(px, py, dx, dy, clear)
        if t < 1.0:
            dx, dy = dx * max(t, 0.0), dy * max(t, 0.0)
        if min(abs(dx), abs(dy)) < LINK_MIN:
            continue
        keep, _off = _cut_corner(parts[i], (px, py), dx, dy)
        parts[i] = keep
    pieces = _carve([(_rect_poly(box), False)], parts + [_rect_poly(r) for r in floor], True)
    # A region's side cuts the pieces off the floor right across, past the region's end, so
    # two of them can lie side by side as one convex piece would: join them again. Left cut,
    # a thin one between a door's way and the Box's side stayed out while the way joined
    # (S-400-Req-1: a wall 0.75 u in from a door's plane, a lip).
    floor_pieces = [p for p, inside in pieces if inside]
    off = _join_convex([p for p, inside in pieces if not inside])
    # A notch: a piece on one of the Box's sides with floor all round it otherwise, narrower
    # along the side than the gate walks into (``PASS_MIN``). It is no room's corner, only a
    # gap two floors' sides left in the wall, and by a door the wall stepped in at it, a lip
    # (S-400-Req-1: 4.9 u of the E wall beside a door's collar). It is floor.
    notches = _notches(off, box, floor_pieces, reach)
    floor_pieces += [off[k] for k in notches]
    off = [poly for k, poly in enumerate(off) if k not in notches]
    # The ways split the pieces off the floor last, and nothing joins across them: a piece
    # joined across one reached into its way, and the door took it whole (S-400-Req-1: 3 u of
    # a stem's corner cut line to the next door's way, the side's whole corner its floor).
    off = [p for p, _inside in _carve([(p, False) for p in off], [_rect_poly(r) for r in ways], False)]
    return floor_pieces, off


def _part_polys(box: Rect, shape: ShapeTemplate, placement: Placement, reach: Sequence[Rect] = ()):
    """Each part's polygon (``ShapeTemplate.outline``) laid on the Box by ``placement`` and cut
    to it, steepened by the doors (``_steep_by_doors``, ``reach`` their runs)."""
    x0, y0, x1, y1 = box
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    parts = []
    for poly in shape.outline(placement):
        world, _out = _clip([(cx + u * hx, cy + v * hy) for u, v in poly], box)
        if len(world) >= 3 and _area(world) > SNAP * SNAP:
            parts.append(_corners_whole(_steep_by_doors(_no_spikes_pts(world), box, reach), box))
    return parts


def _corners_whole(poly, box: Rect):
    """The convex ``poly`` with each nub it cuts off one of the Box's corners, both legs under a
    body's way (``PASS_MIN``), given back: an octagon's slant off a door's wall, steepened to 45
    degrees (``_steep_by_doors``), cut 2.4 u across a corner, a strip of floor no body fits in
    beside it that the shave took, and the wall stepped in 3 u by the door (S-433: a dog bone's
    end, a lip)."""
    x0, y0, x1, y1 = box
    out = list(poly)
    for corner in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        n = len(out)
        for k in range(n):
            a, b = out[k], out[(k + 1) % n]
            on_a = [axis for axis in (0, 1) if abs(a[axis] - corner[axis]) <= SNAP]
            on_b = [axis for axis in (0, 1) if abs(b[axis] - corner[axis]) <= SNAP]
            if (len(on_a) == 1 and len(on_b) == 1 and on_a != on_b
                    and math.dist(a, corner) < PASS_MIN and math.dist(b, corner) < PASS_MIN):
                out.insert(k + 1, corner)
                break
    return out


def _carve(pieces: List[Tuple[list, bool]], regions, is_floor: bool) -> List[Tuple[list, bool]]:
    """``pieces`` ((convex polygon, is floor)) split along each convex ``region`` in turn: a
    piece not yet floor splits into the part inside it (floor if ``is_floor``) and the convex
    parts outside."""
    for region in regions:
        rx0, ry0 = min(p[0] for p in region), min(p[1] for p in region)
        rx1, ry1 = max(p[0] for p in region), max(p[1] for p in region)
        out = []
        for poly, inside in pieces:
            if inside or (max(p[0] for p in poly) <= rx0 or min(p[0] for p in poly) >= rx1
                          or max(p[1] for p in poly) <= ry0 or min(p[1] for p in poly) >= ry1):
                out.append((poly, inside))
                continue
            inn, outs = _clip_convex(poly, region)
            out += [(o, False) for o in outs] + ([(inn, is_floor)] if inn else [])
        pieces = out
    return pieces


def _notches(off, box: Rect, floor, reach: Sequence[Rect] = ()) -> List[int]:
    """The pieces of ``off`` that are notches in the wall (``_facet_parts``), taken in groups
    of pieces that touch: a group whose sides on the Box's lie on one side of it only, with
    floor past every other side (or another piece of the group), that is under ``PASS_MIN``
    long there in all, or, within a door's reach (``reach``, as ``_steep_by_doors`` reads it),
    no deeper than the lip band (``LIP_BAND``): a dent that shallow beside a door is a lip
    whatever its length (S-402-Req-1: a small clover's dip between two lobes, 3 u deep and
    7.6 u along, 13 u from a door, in three pieces where its foot isn't convex)."""
    x0, y0, x1, y1 = box
    sides = ((0, x0), (0, x1), (1, y0), (1, y1))
    probes = []         # each piece's sides: (side of the Box it lies on, length) or a probe
    for poly in off:
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            side = next((n for n, (axis, at) in enumerate(sides)
                         if abs(a[axis] - at) <= SNAP and abs(b[axis] - at) <= SNAP), None)
            if side is not None:
                out.append((side, math.dist(a, b)))
                continue
            ex, ey = b[0] - a[0], b[1] - a[1]
            n = math.hypot(ex, ey)
            if n > SNAP:
                out.append((None, ((a[0] + b[0]) / 2 + ey / n * 0.05, (a[1] + b[1]) / 2 - ex / n * 0.05)))
        probes.append(out)
    # Pieces touch where a probe off one lands in another; floor past a probe is fine.
    links: List[set] = [set() for _ in off]
    open_ = [False] * len(off)      # a probe lands in neither floor nor another piece
    for i, out in enumerate(probes):
        for side, q in out:
            if side is not None or any(_in_convex(f, q) for f in floor):
                continue
            hit = [j for j, poly in enumerate(off) if j != i and _in_convex(poly, q)]
            if hit:
                links[i].update(hit)
                for j in hit:
                    links[j].add(i)
            else:
                open_[i] = True
    found, seen = [], set()
    for start in range(len(off)):
        if start in seen:
            continue
        group, stack = {start}, [start]
        while stack:
            for j in links[stack.pop()]:
                if j not in group:
                    group.add(j)
                    stack.append(j)
        seen |= group
        on_side = {side for i in group for side, _q in probes[i] if side is not None}
        if any(open_[i] for i in group) or len(on_side) != 1:
            continue
        along = sum(q for i in group for side, q in probes[i] if side is not None)
        axis, at = sides[next(iter(on_side))]
        pts = [q for i in group for q in off[i]]
        lo, hi = min(q[1 - axis] for q in pts), max(q[1 - axis] for q in pts)
        if along < PASS_MIN or (
                max(abs(q[axis] - at) for q in pts) <= LIP_BAND[1]
                and any(min(abs(w[axis] - at), abs(w[axis + 2] - at)) <= 2 * SNAP
                        and w[1 - axis] < hi and lo < w[3 - axis] for w in reach)):
            found += sorted(group)
    return found


def _join_convex(polys):
    """``polys`` (convex, counter-clockwise) with each two sharing a whole side joined where
    the two make one convex polygon, until no two do."""
    polys = [list(p) for p in polys]
    key = lambda q: (round(q[0] / SNAP), round(q[1] / SNAP))     # noqa: E731
    joined = True
    while joined:
        joined = False
        for i in range(len(polys)):
            a = polys[i]
            sides = {(key(a[k]), key(a[(k + 1) % len(a)])): k for k in range(len(a))}
            for j in range(i + 1, len(polys)):
                b = polys[j]
                for m in range(len(b)):
                    k = sides.get((key(b[(m + 1) % len(b)]), key(b[m])))
                    if k is None:
                        continue
                    # a from its side's end round to its start, then b likewise.
                    ring = [a[(k + 1 + t) % len(a)] for t in range(len(a))]
                    ring += [b[(m + 2 + t) % len(b)] for t in range(len(b) - 2)]
                    ring = _no_spikes_pts(ring)
                    ring = [q for n, q in enumerate(ring)
                            if abs(_turn(ring[n - 1], q, ring[(n + 1) % len(ring)])) > 1e-9 * max(1.0, _area(ring))]
                    if len(ring) >= 3 and all(_turn(ring[n - 1], q, ring[(n + 1) % len(ring)]) > 0
                                              for n, q in enumerate(ring)):
                        polys[i] = ring
                        del polys[j]
                        joined = True
                    break
                if joined:
                    break
            if joined:
                break
    return polys


def _turn(a, b, c) -> float:
    """The cross product of a-b and b-c: above 0 where the path turns left at ``b``."""
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


def _steep_by_doors(poly, box: Rect, reach: Sequence[Rect]):
    """The convex ``poly`` with each wall that leaves the Box's side at under 45 degrees to it,
    and lies in the lip band (``LIP_BAND``) within a door's reach (``reach``, the
    ``_door_runs`` lines ``DOOR_REACH`` past each end), cut back to 45: its point on the side
    moves along it toward the wall's far end, as ``_door_legs`` holds a corner cut. A part's
    slant (a round part's octagon) off a door's wall at a shallower angle stood the wall a
    body's width in beside the door's collar, a lip (S-400-Req-1)."""
    x0, y0, x1, y1 = box
    poly = list(poly)
    for k in range(len(poly)):
        p = poly[k]
        on = [(axis, at) for axis, at in ((0, x0), (0, x1), (1, y0), (1, y1)) if abs(p[axis] - at) <= SNAP]
        if len(on) != 1:
            continue
        axis, at = on[0]
        near = (poly[k - 1], poly[(k + 1) % len(poly)])
        side = [q for q in near if abs(q[axis] - at) <= SNAP]
        off = [q for q in near if abs(q[axis] - at) > SNAP]
        if len(side) != 1 or len(off) != 1:
            continue        # a tip on the side, or a point along it
        (q,), (r,) = off, side
        # A point the Box's side cut just inside it (under the band) is the wall's first
        # step, not its slant: read the wall from the point past it, which the move below
        # drops (S-402-Req-1: a clover lobe's octagon 0.3 u in, then 40 degrees off the side).
        n = len(poly)
        way = -1 if q is poly[k - 1] else 1
        skip = None
        if abs(q[axis] - at) <= LIP_BAND[0] and n > 4:
            past = poly[(k + 2 * way) % n]
            if abs(past[axis] - at) > LIP_BAND[0]:
                skip, q = (k + way) % n, past
        depth, along = abs(q[axis] - at), q[1 - axis] - p[1 - axis]
        if abs(along) <= depth or (r[1 - axis] - p[1 - axis]) * along > 0 or depth <= LIP_BAND[0]:
            continue        # steep enough already, the side runs on past it, or no band
        # Where along the side the wall lies in the band, and whether a door reaches it.
        band = sorted(p[1 - axis] + along * min(d, depth) / depth for d in LIP_BAND)
        if not any(min(abs(w[axis] - at), abs(w[axis + 2] - at)) <= 2 * SNAP
                   and w[1 - axis] < band[1] and band[0] < w[3 - axis] for w in reach):
            continue
        moved = list(p)
        moved[1 - axis] = q[1 - axis] - math.copysign(depth, along)
        poly[k] = tuple(moved)
        if skip is not None:
            poly[skip] = poly[k]        # in line now: ``_tidy`` drops it
    return _tidy(poly)


def _tidy(poly):
    """``poly``'s points less any a move left in line with its neighbours or on top of one."""
    out = _no_spikes_pts(poly)
    return [q for n, q in enumerate(out) if abs(_turn(out[n - 1], q, out[(n + 1) % len(out)])) > 1e-9] \
        if len(out) > 3 else out


def _no_spikes_pts(poly):
    """A polygon's points with repeats (within ``SNAP``) taken out."""
    out = []
    for p in poly:
        if not out or math.dist(out[-1], p) > SNAP:
            out.append(p)
    if len(out) > 1 and math.dist(out[0], out[-1]) <= SNAP:
        out.pop()
    return out


def _core_rect(box: Rect, door_width: float) -> Rect:
    """Round the Box's centre: a fifth of the Box each way, and wide enough to take
    any door's strip across it."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx = min(max(0.2 * (x1 - x0), door_width / 2 + 1.0), (x1 - x0) / 2)
    hy = min(max(0.2 * (y1 - y0), door_width / 2 + 1.0), (y1 - y0) / 2)
    return (cx - hx, cy - hy, cx + hx, cy + hy)


#: How far past its parts' polygons, in Box units, a door's way may reach before the door is a
#: shape's misfit (S-433): a hair, for the samples' rounding. The polygons, not the field: a
#: leaf's octagon lies inside its ellipse, and a Throat over a clover's pinch the field held
#: 97% on its leaves filled the pinch.
FIT_PAD = 0.01
#: The share of a door's way (its Throats and collar) a placement may leave off the shape's
#: parts and still keep the door on the shape (S-433).
FIT_MISS = 0.04
#: The share of its rule a shape's parts with the doors' ways on them must keep to fit
#: (S-433): a clover's pinch at most 0.9 of its 0.55, a leaf at least its 0.5 over 0.9.
READ_MARGIN = 0.9
#: The rules read with a margin of their own: a clover's pinch is read on one ray, so the floor a
#: grid's Cells left at its tip past a Throat's end (0.495 on the parts and ways, 0.555 drawn)
#: moves it most.
READ_MARGINS = {"pinch": 0.8}
#: The samples a side the fit reads the parts and ways on (S-433).
FIT_GRID = 64


def _shape_core(box: Rect, door_width: float, shape: ShapeTemplate, placement: Placement) -> Rect:
    """The Core of a room drawn as ``shape`` laid by ``placement``: ``_core_rect``'s, but for a
    shape that must read (its ``reads``, S-433) shrunk toward the Box's centre, no smaller than a
    door's strip, until it lies on the shape's parts' polygons: a Core wider than a T's stem or a
    dog bone's waist filled the floor beside it, and one on a clover's leaves' ellipses but past
    their octagons filled its pinches."""
    core = _core_rect(box, door_width)
    if not shape.reads:
        return core
    x0, y0, x1, y1 = box
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    lo = (min(door_width / 2 + 1.0, hx), min(door_width / 2 + 1.0, hy))
    hi = ((core[2] - core[0]) / 2, (core[3] - core[1]) / 2)
    edge = np.linspace(-1.0, 1.0, 9)

    def on_parts(t: float) -> bool:
        ax = lo[0] + (hi[0] - lo[0]) * t
        ay = lo[1] + (hi[1] - lo[1]) * t
        us = np.r_[edge * ax, edge * ax, np.full(9, -ax), np.full(9, ax)] / hx
        vs = np.r_[np.full(9, -ay), np.full(9, ay), edge * ay, edge * ay] / hy
        return bool(shape.on_parts(us, vs, placement).all())

    if hi[0] <= lo[0] and hi[1] <= lo[1] or on_parts(1.0):
        return core
    t0, t1 = 0.0, 1.0
    for _ in range(12):
        mid = (t0 + t1) / 2
        t0, t1 = (mid, t1) if on_parts(mid) else (t0, mid)
    ax, ay = lo[0] + (hi[0] - lo[0]) * t0, lo[1] + (hi[1] - lo[1]) * t0
    return (cx - ax, cy - ay, cx + ax, cy + ay)


def _placements(shape: ShapeTemplate, wide: bool) -> List[Placement]:
    """Every way the room may lay ``shape`` on its Box: its flips if it mirrors, turned to the
    long side if it turns, and a quarter turn too for a shape that reads (S-433) and doesn't."""
    flips = [(1, 1), (-1, 1), (1, -1), (-1, -1)] if shape.mirror else [(1, 1)]
    if shape.turn == "long_side":
        quarters = [0 if wide else 1]
    else:
        quarters = [0, 1] if shape.reads else [0]
    return [Placement(q, fu, fv) for q in quarters for fu, fv in flips]


def _door_misfit(box: Rect, doors: Sequence[Door], shape: ShapeTemplate, placement: Placement,
                 slots: Sequence[Rect] = ()) -> float:
    """The share of the doors' ways (each door's Throats and clear way, and each slot with its
    link to the Core, sampled) lying off ``shape``'s parts laid by ``placement`` (S-433): a door's
    way off them is floor the shape doesn't have, a strip across a T's shoulder or a clover's
    pinch. A collar is no misfit, a strip along the wall a leaf's or an end's octagon rounds off
    beside the door, but it is floor the shape must still read with (below)."""
    if not doors and not slots:
        return 0.0
    x0, y0, x1, y1 = box
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    door_width = max([c1 - c0 for _s, c0, c1 in doors], default=0.0)
    core = _snap_core(_shape_core(box, door_width, shape, placement), list(doors))
    rects = []
    for door in doors:
        rects += _door_throats(box, door, core) + [_door_clear(box, door, core, door_width * DOOR_CLEAR_SHARE)]
    for slot in slots:
        rects += [slot] + _link(slot, core, max(door_width, 6.0))
    collars = [_door_collar(box, door) for door in doors]
    t = (np.arange(12) + 0.5) / 12
    us, vs = [], []
    for r in rects:
        rx0, ry0, rx1, ry1 = max(r[0], x0), max(r[1], y0), min(r[2], x1), min(r[3], y1)
        if rx1 <= rx0 or ry1 <= ry0:
            continue
        gx, gy = np.meshgrid(rx0 + (rx1 - rx0) * t, ry0 + (ry1 - ry0) * t)
        us.append(((gx - cx) / hx).ravel())
        vs.append(((gy - cy) / hy).ravel())
    if not us:
        return 0.0
    worst = float(1.0 - shape.on_parts(np.concatenate(us), np.concatenate(vs), placement, FIT_PAD).mean())
    if worst > FIT_MISS:
        return worst
    # And the parts with the Core and every way on them must still read, with a margin for the
    # wander (``READ_MARGIN``): a Throat down a clover's side to the Core, 96% on its leaves,
    # held its pinch at 0.57 of the leaf's reach.
    n = FIT_GRID
    c = (np.arange(n) + 0.5) / n * 2 - 1
    mask = shape.ideal_mask(placement, n)
    gx, gy = cx + c * hx, cy + c * hy
    for r in rects + collars + [core]:
        mask |= ((gx >= r[0]) & (gx <= r[2]))[:, None] & ((gy >= r[1]) & (gy <= r[3]))[None, :]
    margin = {**{key: READ_MARGIN for key, _value in shape.reads}, **READ_MARGINS}
    tight = tuple((key, value / margin[key] if key == "leaf_out" else value if key == "leaves"
                   else value * margin[key]) for key, value in shape.reads)
    if not reading(replace(shape, reads=tight), mask, x1 - x0, y1 - y0).holds:
        return 1.0
    return worst


def shape_placement(box: Rect, doors: Sequence[Door], shape: ShapeTemplate,
                    order: Optional[random.Random] = None, slots: Sequence[Rect] = ()) -> Tuple[Placement, float]:
    """The way to lay ``shape`` on ``box`` that keeps the doors' ways on its parts best
    (``_door_misfit``), and that misfit; ties go in ``order``'s shuffle (S-433)."""
    cands = _placements(shape, (box[2] - box[0]) >= (box[3] - box[1]))
    if order is not None:
        order.shuffle(cands)
    scored = [(_door_misfit(box, doors, shape, p, slots), k, p) for k, p in enumerate(cands)]
    miss, _k, best = min(scored)
    return best, miss


def shape_fits(box: Rect, doors: Sequence[Door], shape: Union[str, ShapeTemplate], body_h: float,
               slots: Sequence[Rect] = ()) -> bool:
    """Can a room in ``box`` with ``doors`` (and ``slots``) draw ``shape`` so it reads (S-433):
    its Box at least the shape's smallest (``min_side_h``) and a way to lay it with the doors
    and slots on its parts (``FIT_MISS``)? A shape with no ``reads`` fits any room."""
    shape = shape_template(shape)
    if not shape.reads:
        return True
    if not shape.fits_box((box[2] - box[0]) / body_h, (box[3] - box[1]) / body_h):
        return False
    return shape_placement(box, doors, shape, slots=slots)[1] <= FIT_MISS


def _snap_core(core: Rect, doors: List[Door]) -> Rect:
    """The Core with a side under ``SLIVER`` off a door's jamb (a side of its Throat's stem)
    moved onto it. Both cut the Cells, so the two lines left a hairline Cell between them whose
    fan's near-parallel edges a lava pool's rim crossed a hair apart (S-388-Req-2: lava seed 1
    room_4, a Core side 0.046 u past its S door's jamb, two floor corners 0.00002 u apart)."""
    cx0, cy0, cx1, cy1 = core
    for side, c0, c1 in doors:
        for c in (c0, c1):
            if side in ("N", "S"):
                cx0 = c if 0 < abs(cx0 - c) < SLIVER else cx0
                cx1 = c if 0 < abs(cx1 - c) < SLIVER else cx1
            else:
                cy0 = c if 0 < abs(cy0 - c) < SLIVER else cy0
                cy1 = c if 0 < abs(cy1 - c) < SLIVER else cy1
    return (cx0, cy0, cx1, cy1)


def _overlap(a: Rect, b: Rect, axis: int) -> float:
    return min(a[axis + 2], b[axis + 2]) - max(a[axis], b[axis])


def _deepened(link: Rect, axis: int, into: Rect, depth: float) -> Rect:
    """``link`` at least ``depth`` long on ``axis``, grown away from the Core into ``into``,
    the floor it starts from. A link over a narrower gap held no floor of its own: a dais beside
    it buried every face the gate reads there (sunken ruin seed 5's room_10, a slot 0.12 u off
    the Core, "no walkable path from the core to throat")."""
    lo, hi = link[axis], link[axis + 2]
    if hi - lo >= depth:
        return link
    if into[axis] + into[axis + 2] > lo + hi:       # ``into`` is on the high side
        hi = max(hi, min(into[axis + 2], lo + depth))
    else:
        lo = min(lo, max(into[axis], hi - depth))
    grown = list(link)
    grown[axis], grown[axis + 2] = lo, hi
    return tuple(grown)


def _link(r: Rect, core: Rect, width: float, depth: float = 0.0) -> List[Rect]:
    """The rects joining ``r`` to the Core, none if they already touch: straight
    across when they share a range on one axis wide enough to walk (``LINK_MIN``),
    otherwise an L. A gap under ``SNAP`` (one vertex apart) is touching: linked, it
    made a hairline Throat the gate couldn't read floor in (winding control task 10).
    No straight link, and no L's run to the Core, is shorter than ``depth``."""
    ox, oy = _overlap(r, core, 0), _overlap(r, core, 1)
    if ox > 1e-6 and oy >= -SNAP or oy > 1e-6 and ox >= -SNAP:
        return []
    # A shared range thinner than a player made a hairline "straight" link the gate
    # can't walk (zone-generator-cave task 6: a 0.006 u strip); take the L instead.
    if ox >= LINK_MIN:
        across = (max(r[0], core[0]), min(r[3], core[3]), min(r[2], core[2]), max(r[1], core[1]))
        return [_deepened(across, 1, r, depth)]
    if oy >= LINK_MIN:
        across = (min(r[2], core[2]), max(r[1], core[1]), max(r[0], core[0]), min(r[3], core[3]))
        return [_deepened(across, 0, r, depth)]
    # An L: along Y from ``r`` to the Core's middle, then along X into the Core.
    mx, my = (r[0] + r[2]) / 2, (core[1] + core[3]) / 2
    w = min(width, r[2] - r[0], core[3] - core[1]) / 2
    leg = (mx - w, min(r[3], my - w), mx + w, max(r[1], my + w))
    if r[3] < my - w:           # ``r`` is below the band
        leg = (mx - w, r[3], mx + w, my + w)
    elif r[1] > my + w:
        leg = (mx - w, my - w, mx + w, r[1])
    run = (mx + w, my - w, core[0], my + w) if mx < core[0] else (core[2], my - w, mx - w, my + w)
    if run[2] - run[0] > SNAP:
        run = _deepened(run, 0, leg, depth)
    # A leg already reaching into the Core (``r`` shares a sliver of its range) needs no run.
    return [leg] + ([run] if run[2] >= run[0] else [])


#: A Throat's side this near a door's end (u) lies on it (step 415): one door's Throat ended
#: 0.01005 u from another door's end, a hair past ``SNAP``, so the two stayed two vertices and
#: the sliver Cell between them left an open seam in the wall (gnoll seed 73's room_0).
THROAT_SNAP = 2 * SNAP


def _snap_to_doors(throats: List[Rect], doors: Sequence[Door],
                   core: Optional[Rect] = None, slots: Sequence[Rect] = ()) -> List[Rect]:
    """Each Throat's side ``SNAP`` to ``THROAT_SNAP`` from a door's end on its axis moved onto
    it (a N or S door's ends are x's, an E or W door's y's): a door's end stays where the door
    is. Nearer than ``SNAP``, ``_weld`` makes the two one vertex already. A side as near the
    Core's (``core``) lies on it too: a slot's side 0.01008 u past the Core's left two lines
    and a hairline Cell between them, folded back on itself, an open seam at the ceiling
    (S-426: temple seed 62's room_4). Failing both, a side as near an earlier Throat's lies on
    that: two W doors' links ending 0.0104 u apart left the same hairline Cells, a wall across
    the S door's Throat (S-432: gnoll seed 44's room_10).

    A slot (``slots``, a Bridge's Rect of floor) only grows by it, never shrinks: it must lie
    wholly on the floor, and one slot's top 0.012 u under another's bottom across the room
    left 1% of it off the floor (a hewn T, S-400's contract). Nor does a side already within
    ``SNAP`` of an earlier Throat's move off it to another: a slot's link moved 0.012 u off its
    own slot's side would leave the hairline the snap is for.

    A side already within ``SNAP`` of a door's end is not moved at all: it lies on its own door,
    and two doors in facing walls a hair apart would otherwise swap lines, leaving half of each
    doorway walled up (S-489: mine delve seed 1765348383's room_1)."""
    door_xs = [c for side, c0, c1 in doors if side in ("N", "S") for c in (c0, c1)]
    door_ys = [c for side, c0, c1 in doors if side in ("E", "W") for c in (c0, c1)]
    xs, ys = list(door_xs), list(door_ys)
    if core is not None:
        xs += [core[0], core[2]]
        ys += [core[1], core[3]]
    keep = {tuple(s) for s in slots}

    def snap(v: float, ends: List[float], k: int, grow: bool) -> float:
        near = [e for e in ends if SNAP <= abs(e - v) < THROAT_SNAP]    # nearer, ``_weld`` joins them
        if grow:    # a slot's low sides move only down, its high sides only up
            near = [e for e in near if (e < v if k < 2 else e > v)]
        return min(near, key=lambda e: abs(e - v)) if near else v

    out: List[Rect] = []
    for t in throats:
        tx = [e for u in out for e in (u[0], u[2])]
        ty = [e for u in out for e in (u[1], u[3])]
        grow = tuple(t) in keep
        sides = []
        for k, v in enumerate(t):
            ends, earlier, on_door = (xs, tx, door_xs) if k % 2 == 0 else (ys, ty, door_ys)
            if any(abs(e - v) < SNAP for e in on_door):
                sides.append(v)
                continue
            w = snap(v, ends, k, grow)
            if w == v and not any(abs(e - v) < SNAP for e in earlier):
                w = snap(v, earlier, k, grow)
            sides.append(w)
        out.append(tuple(sides))
    return out


def _door_throats(box: Rect, door: Door, core: Rect) -> List[Rect]:
    """A door's strip from its wall to the Core's middle band, and any run across
    to the Core from there."""
    x0, y0, x1, y1 = box
    side, c0, c1 = door
    w = c1 - c0
    if side in ("N", "S"):
        m = (core[1] + core[3]) / 2
        stem = (c0, m - w / 2, c1, y1) if side == "N" else (c0, y0, c1, m + w / 2)
    else:
        m = (core[0] + core[2]) / 2
        stem = (m - w / 2, c0, x1, c1) if side == "E" else (x0, c0, m + w / 2, c1)
    return [stem] + _link(stem, core, w)


def _door_collar(box: Rect, door: Door) -> Rect:
    """The floor kept along a door (S-355-Req-1): ``DOOR_COLLAR`` past each end of it along
    the wall and as deep in, so the room's wall stands on the door's plane either side of it
    and no wander pulls it in at the door's end."""
    x0, y0, x1, y1 = box
    side, c0, c1 = door
    a0, a1, d = c0 - DOOR_COLLAR, c1 + DOOR_COLLAR, DOOR_COLLAR
    if side == "N":
        return (a0, y1 - d, a1, y1)
    if side == "S":
        return (a0, y0, a1, y0 + d)
    if side == "E":
        return (x1 - d, a0, x1, a1)
    return (x0, a0, x0 + d, a1)


def _door_runs(box: Rect, door: Door, reach: float) -> Rect:
    """The line of the door's wall on the Box's side, ``reach`` past each end of it, ``SNAP``
    thick: the wander keeps its points still (S-386-Req-1). Moved in, a point just past the
    door's collar stood the wall a step in beside the door, a lip (S-350-Req-1)."""
    x0, y0, x1, y1 = box
    side, c0, c1 = door
    a0, a1 = c0 - reach, c1 + reach
    if side in ("N", "S"):
        y = y1 if side == "N" else y0
        return (max(a0, x0) - SNAP, y - SNAP, min(a1, x1) + SNAP, y + SNAP)
    x = x1 if side == "E" else x0
    return (x - SNAP, max(a0, y0) - SNAP, x + SNAP, min(a1, y1) + SNAP)


def _on_side(box: Rect, side: str):
    """For the Box's ``side``: a point's (along the side, depth in from it)."""
    x0, y0, x1, y1 = box
    return {"N": lambda p: (p[0], y1 - p[1]), "S": lambda p: (p[0], p[1] - y0),
            "E": lambda p: (p[1], x1 - p[0]), "W": lambda p: (p[1], p[0] - x0)}[side]


#: A wall vertex the wander moves goes in this far (u) past each collar's knee
#: (``_door_knees``), so the wall can turn in a few units past the door (S-388-Req-1), unless
#: another vertex already lies within ``DOOR_STEP_GAP`` of it.
DOOR_STEP = 3.0
DOOR_STEP_GAP = 1.5
#: The most rounds ``_door_steps`` reads every door's ends in.
DOOR_STEP_ROUNDS = 4


def _door_knees(verts: list, cells: List[List[int]], box: Rect, doors: List[Door]):
    """``verts`` and ``cells`` with wall vertices on the Box's side by each end of every
    door, where a wall edge runs on through the spot: the knee at the collar's end
    (``DOOR_COLLAR`` past the door's end), which lies in the collar so the wander keeps it
    still and draws nothing for it, and a step ``DOOR_STEP`` past it, which the wander moves
    like any wall point (S-388-Req-1). The wall leaves the door's plane at the knee
    (``_door_steps``) and can turn in at the step, a few units on, not a Cell's width on."""
    verts = list(verts)
    cells = [list(c) for c in cells]
    for side, c0, c1 in doors:
        at = _on_side(box, side)
        lo, hi = (box[0], box[2]) if side in "NS" else (box[1], box[3])
        spots = [(c0 - DOOR_COLLAR, SNAP), (c1 + DOOR_COLLAR, SNAP)]
        if DOOR_STEP > 0:
            spots += [(c0 - DOOR_COLLAR - DOOR_STEP, DOOR_STEP_GAP),
                      (c1 + DOOR_COLLAR + DOOR_STEP, DOOR_STEP_GAP)]
        for a, gap in spots:
            if not lo + LINK_MIN < a < hi - LINK_MIN:
                continue
            spot = {"N": (a, box[3]), "S": (a, box[1]), "E": (box[2], a), "W": (box[0], a)}[side]
            spot = (round(spot[0], PLACES), round(spot[1], PLACES))
            if any(math.dist(spot, v) < gap for v in verts):
                continue
            edge = next(((p, q) for p, q in _wall_edges(cells)
                         if abs(at(verts[p])[1]) < SNAP and abs(at(verts[q])[1]) < SNAP
                         and min(at(verts[p])[0], at(verts[q])[0]) + gap < a
                         < max(at(verts[p])[0], at(verts[q])[0]) - gap), None)
            if edge is None:
                continue
            for c in cells:
                j = next((j for j in range(len(c)) if (c[j], c[(j + 1) % len(c)]) == edge), None)
                if j is not None:
                    verts.append(spot)
                    c.insert(j + 1, len(verts) - 1)
                    break
    return verts, cells


#: A lip (step 355's sweep): the wall between ``LIP_BAND`` u in from a door's plane along
#: ``LIP_RUN`` u or more of it (out of the band for under ``LIP_GAP`` u counts on), within
#: ``DOOR_REACH`` u past the door's end: a shallow slant or a shallow dent beside the door,
#: read as a step in its wall. The sweep reads floor 2.5 u in but none 0.5 u in, along 4 u.
LIP_BAND = (0.4, 2.6)
LIP_RUN = 3.5
LIP_GAP = 1.0
DOOR_REACH = 22.0
#: How far past a door's ends a hewn or grid room's corner cut is kept from slanting in (step
#: 387 measured 18 u, a door's width; lips 13 to 0 over step 355's sweep). A slant leaving the
#: door's plane ``s`` u past the door's end lies in ``LIP_BAND`` along ``DOOR_REACH - s`` of the
#: lip's window at most, so past ``DOOR_REACH - LIP_RUN`` no slant is a lip (S-399-Req-1: a
#: hewn cut 18.5 u past its door, a 3.5 u lip).
FACET_DOOR_RUN = DOOR_REACH - LIP_RUN


def _lip_run(pts: List[Tuple[float, float]], lo: float, hi: float) -> float:
    """The longest run (along the plane) of the wall ``pts`` ((along, depth) in wall order)
    between ``lo`` and ``hi`` along that lies in ``LIP_BAND``, across a dip out of it shorter
    than ``LIP_GAP`` (2010 raced room_3's N door: a dent 2.61 u deep read as a lip)."""
    best = run = gap = 0.0
    for (a0, d0), (a1, d1) in zip(pts, pts[1:]):
        if a1 == a0:        # straight in or out: no length along the plane
            continue
        # The part of the segment inside the band and the window, as a share of it.
        ts = [0.0, 1.0]
        if d1 != d0:
            ts += [(b - d0) / (d1 - d0) for b in LIP_BAND]
        ts += [(w - a0) / (a1 - a0) for w in (lo, hi)]
        ts = sorted(t for t in ts if 0.0 <= t <= 1.0)
        for t0, t1 in zip(ts, ts[1:]):
            m = (t0 + t1) / 2
            a, d = a0 + (a1 - a0) * m, d0 + (d1 - d0) * m
            length = abs(a1 - a0) * (t1 - t0)
            if lo <= a <= hi and LIP_BAND[0] <= d <= LIP_BAND[1]:
                run, gap = run + gap + length, 0.0
                best = max(best, run)
            else:
                gap += length
                if gap >= LIP_GAP:
                    run = gap = 0.0
    return best


def _lips(verts: list, cells: List[List[int]], box: Rect, doors: Sequence[Door]):
    """Each lip beside a door (steps 355, 386 to 388): (side, c0, c1, sign, run) for each end of
    a door (``sign`` -1 before it, 1 past it) whose wall lies in ``LIP_BAND`` of the door's
    plane along ``LIP_RUN`` or more within ``DOOR_REACH``. The contract's ``lip``."""
    loops = [[verts[i] for i in loop] for loop in Outline(verts=verts, cells=cells, core=(0, 0, 0, 0)).wall_loops()]
    for side, c0, c1 in doors:
        at = _on_side(box, side)
        for sign, end in ((-1.0, c0), (1.0, c1)):
            lo, hi = sorted((end, end + sign * DOOR_REACH))
            worst = 0.0
            for loop in loops:
                pts = [at(p) for p in loop]
                # Start the walk at a point out of the band, so no run is split at the seam.
                k = next((j for j, (a, d) in enumerate(pts)
                          if not (LIP_BAND[0] <= d <= LIP_BAND[1] and lo <= a <= hi)), 0)
                pts = pts[k:] + pts[:k + 1]
                worst = max(worst, _lip_run(pts, lo, hi))
            if worst >= LIP_RUN:
                yield side, c0, c1, sign, worst


def _door_steps(before: list, moved: list, cells: List[List[int]], box: Rect,
                doors: List[Door]) -> list:
    """``moved`` (the wander's) with no lip beside a door (S-388-Req-1): along the wall from
    each door's collar knee (``_door_knees``) out to ``DOOR_REACH`` past the door, while the
    wall lies in ``LIP_BAND`` of the door's plane along ``LIP_RUN`` or more (or a floor corner
    there is sharper than ``SPIKE_ANGLE``), the wander's point whose return clears the most
    goes back onto the plane where it came from. The wall stays
    straight to the knee and leaves it as the wander moved it, only where it doesn't slant or
    dent shallowly by the door. A point the Cells drew off the plane stays as drawn."""
    if moved is before or not doors:
        return moved
    moved = list(moved)
    nxt: Dict[int, int] = {}
    prv: Dict[int, int] = {}
    for p, q in _wall_edges(cells):
        nxt.setdefault(p, q)
        prv.setdefault(q, p)
    # Again round every door while one's put-back point makes a lip by another, as a door's
    # point put back can (S-399-Req-1: two doors 69 u apart on an E wall, the second's point
    # back on the plane stood a 2.9 u dent by the first). Points only go back, so it settles.
    put_back = True
    for _round in range(DOOR_STEP_ROUNDS):
        if not put_back:
            break
        put_back = False
        for side, c0, c1 in doors:
            at = _on_side(box, side)
            for sign, end in ((-1.0, c0), (1.0, c1)):
                starts = [(sign * (at(before[i])[0] - end), i) for i in nxt
                          if abs(at(before[i])[1]) < SNAP and abs(at(moved[i])[1]) < SNAP
                          and -SNAP <= sign * (at(before[i])[0] - end) <= DOOR_COLLAR + SNAP]
                if not starts:
                    continue
                start = max(starts)[1]
                ways = [w for w in (nxt.get(start), prv.get(start)) if w is not None]
                if not ways:
                    continue
                way = nxt if max(ways, key=lambda w: sign * at(before[w])[0]) == nxt.get(start) else prv
                seq, cur = [start], start
                while len(seq) < 64:
                    cur = way.get(cur)
                    if cur is None or cur == start:
                        break
                    seq.append(cur)
                    if sign * (at(before[cur])[0] - end) > DOOR_REACH and                         sign * (at(moved[cur])[0] - end) > DOOR_REACH:
                        break
                lo, hi = sorted((end, end + sign * DOOR_REACH))

                def sharp() -> bool:
                    """A floor corner in the window sharper than ``SPIKE_ANGLE``, which
                    ``_blunt_spikes`` would cut to a shallow slant (graph seed 9 room_10's E door)."""
                    for v in seq:
                        p, n = prv.get(v), nxt.get(v)
                        if p is None or n is None or not lo <= at(moved[v])[0] <= hi:
                            continue
                        e1 = np.subtract(moved[n], moved[v])
                        e2 = np.subtract(moved[p], moved[v])
                        turn = math.atan2(e1[0] * e2[1] - e1[1] * e2[0], float(e1 @ e2)) % (2 * math.pi)
                        if turn < SPIKE_ANGLE:
                            return True
                        # A flat-ended finger, its end ``v``-``n`` under a body, whose side walls
                        # meet past it at an angle that sharp: ``_blunt_spikes`` cuts it too
                        # (S-399-Req-1: a 2.5 u end on the plane between two dents, cut to a slant).
                        nn = nxt.get(n)
                        if nn is None or math.dist(moved[v], moved[n]) >= LINK_MIN:
                            continue
                        u1 = np.subtract(moved[p], moved[v])
                        u2 = np.subtract(moved[nn], moved[n])
                        n1, n2 = float(np.hypot(*u1)), float(np.hypot(*u2))
                        if n1 < 1e-9 or n2 < 1e-9:
                            continue
                        u1, u2 = u1 / n1, u2 / n2
                        den = u1[0] * u2[1] - u1[1] * u2[0]
                        if abs(den) < 1e-6:
                            continue
                        d = np.subtract(moved[n], moved[v])
                        if (d[0] * u2[1] - d[1] * u2[0]) / den > 0 or (d[0] * u1[1] - d[1] * u1[0]) / den > 0:
                            continue
                        turn = math.atan2(u2[0] * u1[1] - u2[1] * u1[0], float(u2 @ u1)) % (2 * math.pi)
                        if turn < SPIKE_ANGLE:
                            return True
                    return False

                def bad() -> Tuple[bool, float]:
                    # Read as the wall will stand: its long edges split (``_split_long_edges``), and
                    # both ways. A run takes in a dip shorter than ``LIP_GAP`` before it, so a wall
                    # coming in steeply and then slanting out reads longer from the far side, and a
                    # split's point just past the window shortens the dip it reads (S-399-Req-1: a
                    # voronoi wall 0.9 u along on its way in, then 2.9 u in the band; an 82 u edge
                    # 3.0 u in the band, read 3.7 u once split). And back on the Box's sides
                    # (``_on_box``), as the outline gives it: a point rounded 0.0005 u off the
                    # plane read a 3.4989 u run the drawn wall holds at 3.5002 (S-433: bone 692).
                    pts = [at(p) for p in _on_box(_split_path([moved[i] for i in seq]), box)]
                    return sharp(), max(_lip_run(pts, lo, hi), _lip_run(pts[::-1], lo, hi))

                free = [i for i in seq if abs(at(before[i])[1]) < SNAP and moved[i] != before[i]]
                now = bad()
                while free and (now[0] or now[1] >= LIP_RUN):
                    # Put back the one point that clears most (the nearest the knee on a tie).
                    best = None
                    for i in free:
                        keep, moved[i] = moved[i], before[i]
                        got = bad()
                        moved[i] = keep
                        if best is None or got < best[0]:
                            best = (got, i)
                    now, i = best
                    moved[i] = before[i]
                    put_back = True
                    free.remove(i)
    return moved


def _door_ways_back(before: list, moved: list, cells: List[List[int]], box: Rect, doors: List[Door],
                    clears: List[Rect], width: float, held: set) -> Optional[list]:
    """``moved`` (the wander's) with each door's floor still ``width`` across (``_doors_unmet``):
    where the wander narrowed a door's way (``clears``) that the Cells held (any door not in
    ``held``), its points in that way go back where they came from (S-399-Req-1: the step past
    a 63 u door's knee wandered into the 84 u of floor the door opens onto). None if that isn't
    enough."""
    if moved is before or not doors:
        return moved
    unmet = [j for j in _doors_unmet(moved, cells, box, doors, width) if j not in held]
    if not unmet:
        return moved
    moved = list(moved)
    for j in unmet:
        r = clears[j]
        for i, p in enumerate(before):
            if r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]:
                moved[i] = before[i]
    if any(j not in held for j in _doors_unmet(moved, cells, box, doors, width)):
        return None
    return moved


def _split_path(pts: list) -> list:
    """The path ``pts`` with each edge over ``EDGE_MAX`` cut evenly, as ``_split_long_edges``
    cuts a wall's."""
    out = list(pts[:1])
    for p, q in zip(pts, pts[1:]):
        n = int(math.ceil(math.dist(p, q) / EDGE_MAX))
        out += [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(1, n)]
        out.append(q)
    return out


def _rect_reach(rects: Sequence[Rect], cx: float, cy: float, hx: float, hy: float) -> float:
    """How far (``cx``, ``cy``) lies from the nearest of ``rects``, on the scale of a Box
    ``hx`` by ``hy`` from its centre to its sides (the shape template's field's)."""
    return min(math.hypot(max(r[0] - cx, 0.0, cx - r[2]) / hx, max(r[1] - cy, 0.0, cy - r[3]) / hy)
               for r in rects)


def _owners(polys, pts: np.ndarray) -> np.ndarray:
    """For each of ``pts``, the index of the convex polygon among ``polys`` it lies in (either
    winding), or -1."""
    out = np.full(len(pts), -1)
    for k, poly in enumerate(polys):
        a = np.asarray(poly, dtype=np.float64)
        b = np.roll(a, -1, axis=0)
        cross = ((b[:, 0] - a[:, 0])[None, :] * (pts[:, 1:2] - a[:, 1][None, :])
                 - (b[:, 1] - a[:, 1])[None, :] * (pts[:, 0:1] - a[:, 0][None, :]))
        inside = (cross >= -1e-6).all(axis=1) | (cross <= 1e-6).all(axis=1)
        out[(out < 0) & inside] = k
    return out


def _weld(polys, keep: Sequence[Tuple[float, float]] = (),
          slots: Sequence[Rect] = ()) -> Tuple[list, list]:
    """Polygons to shared vertices: ids per polygon, no T-junctions. A cluster of points
    holding one of ``keep`` (each door's ends on its wall) takes that point's place. A piece
    of next to no area goes, but for one lying in one of the ``slots`` (``SLOT_HAIR``;
    ``draw_outline`` passes those clear of the Box's sides)."""
    # Points this close are one point. Rounding alone isn't enough: the same corner
    # worked out from two Cells can round to either side of a thousandth, and the two
    # copies leave a sliver whose edges read as walls.
    raw = np.array([p for poly in polys for p in poly], dtype=np.float64)
    parent = list(range(len(raw)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b in sorted(cKDTree(raw).query_pairs(SNAP)):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    # A door's end stays where the door is (S-411): its jamb is drawn from the door's own
    # ends, and a cluster that kept a template part's corner 0.002 u off it rounded to the
    # other side of a hundredth from the jamb, an open seam to the gate (warren seed 6's
    # huge tee hub).
    if keep and len(raw):
        tree = cKDTree(raw)
        for q in keep:
            near = tree.query_ball_point(q, SNAP)
            if near:
                raw[find(min(near, key=lambda i: math.dist(raw[i], q)))] = q
    ids: Dict[Tuple[float, float], int] = {}
    by_id: List[Tuple[float, float]] = []
    cells = []
    k = 0
    for poly in polys:
        cell = []
        for _ in poly:
            x, y = raw[find(k)]
            k += 1
            key = (round(float(x), PLACES), round(float(y), PLACES))
            i = ids.setdefault(key, len(ids))
            if i == len(by_id):
                by_id.append(key)
            if not cell or cell[-1] != i:
                cell.append(i)
        if len(cell) > 1 and cell[0] == cell[-1]:
            cell.pop()
        # A cut through a corner can leave a piece with no area; its edges lie on
        # its neighbours' and would read as walls.
        cell = _no_spikes(cell)
        if len(cell) >= 3:
            area = _area([by_id[v] for v in cell])
            # A slot lies wholly on the floor: a clover's pinch met a slot's corner and left
            # 0.005 u2 of the slot between them, dropped here as a hair (S-396-Req-1).
            if area >= 1e-2 or area >= SLOT_HAIR and _inside_slot([by_id[v] for v in cell], slots):
                cells.append(cell)
    verts = list(ids)
    pts = np.array(verts)

    def on_edge(a: int, b: int) -> List[int]:
        p, q = pts[a], pts[b]
        d = q - p
        length = float(np.hypot(*d))
        if length < 1e-9:
            return []
        t = (pts - p) @ d / length ** 2
        off = np.abs((pts[:, 0] - p[0]) * d[1] - (pts[:, 1] - p[1]) * d[0]) / length
        hit = np.nonzero((off < SNAP) & (t > 1e-9) & (t < 1 - 1e-9))[0]
        return [int(i) for i in hit[np.argsort(t[hit])]]

    out = []
    for c in cells:
        cell = [i for k, a in enumerate(c) for i in [a] + on_edge(a, c[(k + 1) % len(c)])]
        if len(cell) > len(c):
            # A thin piece whose tip lies within ``SNAP`` of its own base takes the tip into
            # the base too: (a, b, c) becomes (a, c, b, c), no area, and the mesh fans it into
            # two facing triangles, one at the ceiling read as floor (P-4-4, step 78). What its
            # out-and-back runs leave is dropped as a cut's piece with no area is above.
            bare = _no_spikes(cell)
            if len(bare) < 3 or _area([verts[v] for v in bare]) < 1e-2:
                continue
            if not _fans_sound(verts, cell) and _fans_sound(verts, bare):
                cell = bare
        out.append(cell)
    return verts, out


def _inside_slot(poly, slots: Sequence[Rect]) -> bool:
    """Does the whole of ``poly`` lie in one of ``slots``, to a vertex's rounding (``SNAP``)?"""
    return any(all(r[0] - SNAP <= x <= r[2] + SNAP and r[1] - SNAP <= y <= r[3] + SNAP for x, y in poly)
               for r in slots)


def _left(verts: list, c: List[int], before: List[List[int]], keep_still: Sequence[Rect]) -> bool:
    """Is ``c`` still a Cell after a cut? One of next to no area is not, but for a slot's hair
    (``_weld``) the cut left as it was: dropped, it left a pinhole in the floor, and every
    cut of the room was refused for it."""
    if len(c) < 3:
        return False
    poly = [verts[i] for i in c]
    area = _area(poly)
    return area >= 1e-2 or area >= SLOT_HAIR and c in before and _inside_slot(poly, keep_still)


def _split_long_edges(verts: list, cells: list) -> Tuple[list, list]:
    """Every wall edge over ``EDGE_MAX`` cut evenly. Only walls: edges inside the floor
    stay whole, since every floor triangle is work for the walk gate."""
    verts = list(verts)
    ids = {v: i for i, v in enumerate(verts)}
    walls = set(_wall_edges(cells))

    def mids(a: int, b: int) -> List[int]:
        if (a, b) not in walls:
            return []
        lo, hi = (a, b) if a < b else (b, a)
        p, q = np.array(verts[lo]), np.array(verts[hi])
        n = int(math.ceil(float(np.hypot(*(q - p))) / EDGE_MAX))
        out = []
        for k in range(1, n):
            key = tuple(round(float(c), PLACES) for c in p + (q - p) * k / n)
            if key not in ids:
                ids[key] = len(verts)
                verts.append(key)
            out.append(ids[key])
        return out if a == lo else out[::-1]

    return verts, [[i for k, a in enumerate(c) for i in [a] + mids(a, c[(k + 1) % len(c)])]
                   for c in cells]


def _Pt(c) -> Tuple[float, float]:
    return float(c[0]), float(c[1])


def _in_convex(poly, p) -> bool:
    """Is ``p`` inside the counter-clockwise convex polygon ``poly``?"""
    return all((q[0] - a[0]) * (p[1] - a[1]) - (q[1] - a[1]) * (p[0] - a[0]) >= -1e-6
               for a, q in zip(poly, poly[1:] + poly[:1]))


def _on_rects(p, rects: Sequence[Rect], tol: float = 1e-3) -> int:
    """How many sides of these rects the point lies on."""
    n = 0
    for r in rects:
        inside_x, inside_y = r[0] - tol <= p[0] <= r[2] + tol, r[1] - tol <= p[1] <= r[3] + tol
        n += inside_y * ((abs(p[0] - r[0]) <= tol) + (abs(p[0] - r[2]) <= tol))
        n += inside_x * ((abs(p[1] - r[1]) <= tol) + (abs(p[1] - r[3]) <= tol))
    return n


def _pinhole_target(verts: list, cells: list, loop: List[int], rects: Sequence[Rect]) -> int:
    """The vertex a pinhole collapses onto: the one on the most sides of ``rects`` whose
    merge keeps every Cell round the pinhole's fan sound, else the loop's first."""
    best = sorted((i for i in loop if i != loop[0]), key=lambda i: -_on_rects(verts[i], rects))
    first = _on_rects(verts[loop[0]], rects)
    around = [c for c in cells if set(c) & set(loop)]

    def sound(i: int) -> bool:
        merged = []
        for c in around:
            cell = []
            for k in c:
                k = i if k in loop else k
                if not cell or cell[-1] != k:
                    cell.append(k)
            if len(cell) > 1 and cell[0] == cell[-1]:
                cell.pop()
            merged.append(cell)
        return all(len(c) < 3 or _fans_sound(verts, c) for c in merged)

    for i in best:
        if _on_rects(verts[i], rects) <= first:
            break
        if sound(i):
            return i
    # The first folds a Cell round the pinhole: one on as many sides that doesn't, if any
    # (S-432: goblin seed 67's room_1, a pinhole's first 0.16 u off a Throat's line, its
    # Cell's fan turned over, and a slime pool cut across it an open seam in the floor).
    if not sound(loop[0]):
        for i in best:
            if _on_rects(verts[i], rects) == first and sound(i):
                return i
    return loop[0]


def _inside_any(p, rects: Sequence[Rect], inset: float = 0.05) -> bool:
    """Is ``p`` inside one of ``rects``, past its very edge (``_segment_enters``'s inset)?"""
    return any(r[0] + inset < p[0] < r[2] - inset and r[1] + inset < p[1] < r[3] - inset for r in rects)


#: A notch's mouth under this wide is closed however shallow it is: the wall beside it stands as
#: a post as thin as a hair, open at the back, and in a doorway the player sees past it.
NOTCH_HAIR = 0.2


def _wall_notches(verts: list, cells: list, outer: List[int], rects: Sequence[Rect],
             keep_still: Sequence[Rect]) -> Dict[int, int]:
    """The merges that close each notch in the outer wall ``outer``: a wall vertex whose two
    neighbours along it lie closer to each other than half the nearer one's run to it, or than
    ``NOTCH_HAIR``, with under a pinhole's area between, and no Cell holding both (a thin tip of
    floor does). The mouth's two vertices merge onto ``_pinhole_target``'s pick, never one inside ``keep_still``
    (the outer wall would move into a Throat). A notch's sides read as a wall into the floor:
    the bone template's corner cut, 0.022 u off the part's line where it met the W wall, left
    a 0.0058 u2 sliver the weld dropped and a fin 0.52 u into a corner door's Throat ("wall
    across throat").

    Where neither vertex of the mouth lies on more sides of ``rects`` (the Bridge slots) than the
    other, the one on the most sides of ``keep_still`` is kept: a door's end is a Throat's
    corner, and a wall ending a hair past it leaves that doorway walled up (S-489)."""
    merge: Dict[int, int] = {}
    n = len(outer)
    if n < 4:
        return merge
    holding: Dict[int, set] = {}
    for k, c in enumerate(cells):
        for i in c:
            holding.setdefault(i, set()).add(k)
    for k in range(n):
        a, s, b = outer[k - 1], outer[k], outer[(k + 1) % n]
        if len({a, s, b}) < 3 or {a, s, b} & set(merge):
            continue
        pa, ps, pb = verts[a], verts[s], verts[b]
        if math.dist(pa, pb) >= max(0.5 * min(math.dist(pa, ps), math.dist(pb, ps)), NOTCH_HAIR):
            continue
        if _area([pa, ps, pb]) >= 0.5 or holding.get(a, set()) & holding.get(b, set()):
            continue
        slot_decides = _on_rects(verts[a], rects) != _on_rects(verts[b], rects)
        onto = _pinhole_target(verts, cells, [a, b], rects if slot_decides else keep_still)
        if keep_still and _inside_any(verts[onto], keep_still):
            continue
        merge.update({a: onto, b: onto})
    return merge


def _close_holes(verts: list, cells: list, rects: Sequence[Rect] = (),
                 keep_still: Sequence[Rect] = ()) -> list:
    """Only the outer wall stays. A dropped sliver can leave a pinhole in the floor:
    a loop with next to no area collapses to one vertex, and anything bigger becomes
    a Cell of its own. The pinhole collapses onto the vertex lying on the most sides of
    ``rects`` (the Bridge slots), its first on a tie: a slot's corner moved off it leaves
    the ceiling hole off the slot, an open seam to the gate (district-looks task 5). Only
    the slots: any other room keeps its Outline exactly, unless the pinhole shares a vertex
    with the outer wall and that target lies inside one of ``keep_still`` (the Core and
    Throats), which would pull the outer wall in after it: then it collapses onto the
    vertex on the most of their sides instead (step 91: a pair zone's Throat corner moved
    0.58 u in, "wall across throat").

    A dropped sliver on the outer wall leaves no loop but a notch: the wall runs in to a
    point and straight back out beside where it went in, a fin of wall with no thickness.
    Its mouth's two vertices are one: they merge as a pinhole's do (``_wall_notches``)."""
    loops = Outline(verts=verts, cells=cells, core=(0, 0, 0, 0)).wall_loops()
    if not loops:
        return cells
    outer = max(loops, key=lambda loop: _area([verts[i] for i in loop]))
    merge: Dict[int, int] = _wall_notches(verts, cells, outer, rects, keep_still)
    if len(loops) < 2 and not merge:
        return cells
    on_outer = set(outer)
    extra = []
    for loop in loops:
        if loop is outer:
            continue
        if _area([verts[i] for i in loop]) < 0.5:
            onto = _pinhole_target(verts, cells, loop, rects)
            if keep_still and _inside_any(verts[onto], keep_still) and (set(loop) - {onto}) & on_outer:
                still = _pinhole_target(verts, cells, [onto] + [i for i in loop if i != onto], keep_still)
                if _on_rects(verts[still], rects) < _on_rects(verts[onto], rects):
                    # Either way a wall moves: the slot's side off the slot (an open seam in
                    # the ceiling) or the outer wall into a Throat. The pinhole stays, a Cell
                    # of its own (step 140: M0 human pass seed 1949459644, room_3, a slot
                    # 0.15 u off a Throat's side, its corner pulled onto the Throat's).
                    extra.append(loop[::-1])
                    continue
                onto = still
            merge.update({i: onto for i in loop})
        else:
            extra.append(loop[::-1])
    out = []
    for c in cells + extra:
        cell = []
        for i in c:
            i = merge.get(i, i)
            if not cell or cell[-1] != i:
                cell.append(i)
        if len(cell) > 1 and cell[0] == cell[-1]:
            cell.pop()
        if len(cell) >= 3:
            out.append(cell)
    return out


def _pinches(before: list, after: list, cells: List[List[int]]) -> bool:
    """Does moving the walls from ``before`` to ``after`` (one Outline's vertices, its
    Cells unchanged) close a way across the floor? A way is a wall vertex facing a wall
    edge at least three edges away along its loop, the line between them over floor (its
    middle on a Cell; a wall across an inlet faces none); closed is under ``PASS_MIN``
    after and not before. Ways narrower to begin with are growth's (it judges them)."""
    loops = Outline(verts=after, cells=cells, core=(0, 0, 0, 0)).wall_loops()
    out = Outline(verts=after, cells=cells, core=(0, 0, 0, 0))
    p0, p1 = np.asarray(before, dtype=np.float64), np.asarray(after, dtype=np.float64)

    def dist(pts, loop, k):
        a = pts[loop]
        ab = pts[loop[1:] + loop[:1]] - a
        p = pts[loop[k]]
        t = np.clip(((p - a) * ab).sum(axis=1) / np.maximum((ab ** 2).sum(axis=1), 1e-12), 0.0, 1.0)
        q = a + t[:, None] * ab
        return np.hypot(*(q - p).T), q
    for loop in loops:
        n = len(loop)
        if n < 6:
            continue
        for k in range(n):
            d1, q = dist(p1, loop, k)
            near = [(k + j) % n for j in (-3, -2, -1, 0, 1, 2)]
            d1[near] = math.inf
            hits = np.nonzero(d1 < PASS_MIN)[0]
            if not len(hits):
                continue
            d0, _q = dist(p0, loop, k)
            for e in hits:
                if d0[e] >= PASS_MIN and out.contains(((p1[loop[k]] + q[e]) / 2)[None])[0]:
                    return True
    return False


def _fans_sound(verts: list, cell: List[int]) -> bool:
    """Does every triangle of the Cell's fan, from the mean of its vertices, keep
    its winding? The mesh fans from there, so this is what must hold."""
    pts = [verts[i] for i in cell]
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return all((a[0] - cx) * (b[1] - cy) - (a[1] - cy) * (b[0] - cx) > 1e-3
               for a, b in zip(pts, pts[1:] + pts[:1]))


def _folds(verts: list, moved: list, cell: List[int], i: int) -> bool:
    """Does a side of the Cell at vertex ``i`` turn back on itself, its end now behind its
    start? A fan sound from the Cell's mean can still fold where a long thin Cell's two near
    points pass each other (S-433: two wall points 1.9 u apart at a clover leaf's wedge each
    wandered toward the wedge's far middle, the second past the first, a spike of floor 4 u
    long the shave can't cut)."""
    k = cell.index(i)
    for j in (cell[k - 1], cell[(k + 1) % len(cell)]):
        was = (verts[j][0] - verts[i][0], verts[j][1] - verts[i][1])
        now = (moved[j][0] - moved[i][0], moved[j][1] - moved[i][1])
        if was[0] * now[0] + was[1] * now[1] <= 0.0:
            return True
    return False


def _segment_enters(p, q, r: Rect, inset: float = 0.05) -> bool:
    """Does the plan segment p..q pass through the rect r, past its very edge?"""
    t0, t1 = 0.0, 1.0
    for axis, lo, hi in ((0, r[0] + inset, r[2] - inset), (1, r[1] + inset, r[3] - inset)):
        d = q[axis] - p[axis]
        if abs(d) < 1e-12:
            if p[axis] <= lo or p[axis] >= hi:
                return False
            continue
        a, b = (lo - p[axis]) / d, (hi - p[axis]) / d
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        if t0 >= t1:
            return False
    return True


def _wander(verts: list, cells: list, keep_still: List[Rect], wobble: float,
            rng: random.Random, order: Optional[List[Tuple[Tuple[float, float], Optional[int]]]] = None) -> list:
    """Move each wall vertex off every Throat and the Core toward the Cells it
    belongs to, by up to ``wobble``, never past 45% of the way to their middle, never so
    far that a Cell's fan folds over, and never so that a wall cuts through a Throat.

    ``order`` is the wall the draws follow, as (point, index or None) pairs: one draw per
    point off the Throats and the Core, in order, a point no longer on the wall (or gone,
    None) drawing but not moving. A wall vertex not in it draws from a side stream, so a
    pass that changes a few Cells moves no vertex but its own (step 39 task 3: the slit
    fill's sliver shifted every later draw, and a Prop 45 u away cut the floor)."""
    if wobble <= 0:
        return verts
    owners: Dict[int, List[List[int]]] = {}
    for c in cells:
        for a in c:
            owners.setdefault(a, []).append(c)
    edges = _wall_edges(cells)
    wall = sorted({i for edge in edges for i in edge})
    along: Dict[int, List[int]] = {}
    for a, b in edges:
        along.setdefault(a, []).append(b)
        along.setdefault(b, []).append(a)

    def crosses_throat(i: int) -> bool:
        """Would a wall from vertex i to a neighbour cut through a Throat or the Core?"""
        return any(_segment_enters(moved[i], moved[n], r) for n in along[i] for r in keep_still)

    # The length two Cells share, by pair, and the pairs each vertex bounds: a wall vertex
    # moving in must not narrow a way between Cells the gate walks under ``PASS_MIN``.
    pair_edges: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}
    seen: Dict[Tuple[int, int], int] = {}
    for k, c in enumerate(cells):
        for a, b in zip(c, c[1:] + c[:1]):
            e = (min(a, b), max(a, b))
            if e in seen and seen[e] != k:
                pair_edges.setdefault((min(seen[e], k), max(seen[e], k)), []).append(e)
            seen[e] = k
    by_vertex: Dict[int, List[Tuple[int, int]]] = {}
    for pair, es in pair_edges.items():
        for e in es:
            for v in e:
                by_vertex.setdefault(v, []).append(pair)

    def shared_len(pair, pts) -> float:
        return sum(math.dist(pts[a], pts[b]) for a, b in pair_edges[pair])

    wide = {pair for pair in pair_edges if shared_len(pair, verts) >= PASS_MIN}

    def narrows(i: int) -> bool:
        return any(shared_len(pair, moved) < PASS_MIN for pair in by_vertex.get(i, ()) if pair in wide)

    moved = list(verts)
    tol = 1e-3
    on_wall = set(wall)
    if order is None:
        order = [(verts[i], i) for i in wall]
    listed = {i for _, i in order if i is not None}
    side = None

    def still(x: float, y: float) -> bool:
        return any(r[0] - tol <= x <= r[2] + tol and r[1] - tol <= y <= r[3] + tol for r in keep_still)

    draws: List[Tuple[int, float]] = []
    for (x, y), i in order:
        if still(x, y):
            continue
        r = rng.random()
        if i is not None and i in on_wall:
            draws.append((i, r))
    for i in wall:
        if i not in listed and not still(*verts[i]):
            if side is None:
                side = random.Random(repr(rng.getstate()))
            draws.append((i, side.random()))
    draws.sort()
    for i, r in draws:
        x, y = verts[i]
        mids = [np.mean([moved[k] for k in c], axis=0) for c in owners[i]]
        to = np.mean(mids, axis=0) - np.array((x, y))
        dist = float(np.hypot(*to))
        step = min(wobble * r, 0.45 * dist)
        if dist <= 1e-6:
            continue
        for scale in (1.0, 0.5, 0.25):
            moved[i] = (round(x + to[0] / dist * step * scale, PLACES),
                        round(y + to[1] / dist * step * scale, PLACES))
            if (all(_fans_sound(moved, c) and not _folds(verts, moved, c, i) for c in owners[i])
                    and not crosses_throat(i)
                    and not narrows(i)):
                break
        else:
            moved[i] = (x, y)
    return moved


#: A Cell left out is a slit when chosen floor holds more than this share of its edge.
SLIT_HELD = 2.0 / 3.0


def _width(poly) -> float:
    """A convex polygon's least width: across it from its nearest-to-flat side."""
    best = math.inf
    for a, b in zip(poly, poly[1:] + poly[:1]):
        run = math.dist(a, b)
        if run < 1e-9:
            continue
        far = max(abs((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) / run
                  for p in poly)
        best = min(best, far)
    return best


def _fill_slits(verts: list, cells: List[List[int]], chosen: np.ndarray,
                edge_cells: Dict[Tuple[int, int], List[int]]) -> None:
    """Choose each Cell no body fits in (under ``LINK_MIN`` wide) whose edge is mostly
    chosen floor's, in place, again until none is left."""
    thin = [k for k, c in enumerate(cells) if _width([verts[i] for i in c]) < LINK_MIN]
    changed = True
    while changed:
        changed = False
        for k in thin:
            if chosen[k]:
                continue
            c = cells[k]
            total = held = 0.0
            for a, b in zip(c, c[1:] + c[:1]):
                run = math.dist(verts[a], verts[b])
                total += run
                if any(chosen[o] for o in edge_cells[(min(a, b), max(a, b))] if o != k):
                    held += run
            if total > 0 and held > SLIT_HELD * total:
                chosen[k] = True
                changed = True


#: A chosen Cell is a finger when chosen floor holds less than this share of its edge.
FINGER_HELD = 1.0 / 3.0
#: Rounds of leaving fingers out and growing again.
FINGER_ROUNDS = 3


def _drop_fingers(verts: list, cells: List[List[int]], chosen: np.ndarray, keep: np.ndarray,
                  neighbours: List[set], edge_cells: Dict[Tuple[int, int], List[int]]) -> List[int]:
    """Leave out each finger of floor no body fits in: a chosen Cell under ``LINK_MIN``
    wide, or a run of such Cells side by side still under it across, whose edge is mostly
    wall (chosen floor holds under ``FINGER_HELD`` of it, and under ``LINK_MIN``). A dead
    end no player walks into: a body beside its mouth covers no more than that mouth.
    Never one of ``keep`` (the Core and Throats), nor one whose loss parts the floor round
    it. In place; the Cells left out."""
    thin = {k for k, c in enumerate(cells) if _width([verts[i] for i in c]) < LINK_MIN}
    dropped: List[int] = []

    def held(group: set) -> Tuple[float, float]:
        """How much of the run's edge chosen floor holds: as a share, and in u."""
        total = held = 0.0
        for k in group:
            c = cells[k]
            for a, b in zip(c, c[1:] + c[:1]):
                others = [o for o in edge_cells[(min(a, b), max(a, b))] if o != k]
                if any(o in group for o in others):
                    continue
                run = math.dist(verts[a], verts[b])
                total += run
                if any(chosen[o] for o in others):
                    held += run
        return (held / total if total > 0 else 1.0), held

    def finger(group: set) -> bool:
        share, length = held(group)
        return share < FINGER_HELD and length < LINK_MIN and not parts(group)

    def across(group: set) -> float:
        """The run's width: its area over its length."""
        pts = np.array([verts[i] for k in group for i in cells[k]], float)
        length = float(np.max(np.linalg.norm(pts[:, None] - pts[None], axis=2)))
        area = sum(_area([verts[i] for i in cells[k]]) for k in group)
        return area / length if length > 0 else 0.0

    def parts(group: set) -> bool:
        near = {n for k in group for n in neighbours[k] if chosen[n] and n not in group}
        if not near:
            return False
        start = next(iter(near))
        seen, stack = {start}, [start]
        while stack:
            for n in neighbours[stack.pop()]:
                if chosen[n] and n not in group and n not in seen:
                    seen.add(n)
                    stack.append(n)
        return not near <= seen

    changed = True
    while changed:
        changed = False
        for k in sorted(thin):
            if not chosen[k] or keep[k]:
                continue
            group, stack = {k}, [k]     # the run of thin Cells this one is in
            while stack:
                for n in neighbours[stack.pop()]:
                    if n in thin and chosen[n] and not keep[n] and n not in group:
                        group.add(n)
                        stack.append(n)
            tries = ([group] if len(group) > 1 and across(group) < LINK_MIN else []) + [{k}]
            group = next((g for g in tries if finger(g)), None)
            if group is None:
                continue
            for g in group:
                chosen[g] = False
            dropped.extend(sorted(group))
            changed = True
    return dropped


def _drop_final_fingers(verts: list, cells: List[List[int]], keep_still: List[Rect]) -> List[List[int]]:
    """``_drop_fingers`` on a finished Outline's Cells: the ones it leaves out, gone."""
    edge_cells: Dict[Tuple[int, int], List[int]] = {}
    for k, c in enumerate(cells):
        for a, b in zip(c, c[1:] + c[:1]):
            edge_cells.setdefault((min(a, b), max(a, b)), []).append(k)
    neighbours: List[set] = [set() for _ in cells]
    for owners in edge_cells.values():
        for k in owners:
            neighbours[k].update(o for o in owners if o != k)
    cen = [np.mean([verts[i] for i in c], axis=0) for c in cells]
    keep = np.array([any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in keep_still)
                     for x, y in cen], bool)
    chosen = np.ones(len(cells), bool)
    if not _drop_fingers(verts, cells, chosen, keep, neighbours, edge_cells):
        return cells
    return [c for k, c in enumerate(cells) if chosen[k]]


#: A wall corner sharper than this (radians) is a spike of floor no body fits in: from its
#: tip to where a body (``LINK_MIN`` across) first fits is more than half a body.
SPIKE_ANGLE = math.radians(75.0)
#: The most corners one Outline cuts (each cut reads the walls again).
SPIKE_ROUNDS = 64


def _blunt_spikes(verts: list, cells: List[List[int]], keep_still: List[Rect]) -> Tuple[list, list]:
    """Each wall corner sharper than ``SPIKE_ANGLE`` cut off square to its bisector, at
    the line a body's edge reaches (``LINK_MIN`` across) or less: every Cell in the
    triangle the cut leaves is clipped to the far side. What's cut is floor no body covers,
    so the cut stops short where a wall bends off its straight run, and short of every
    Throat and the Core. A corner the wall meets twice, or whose cut would fold a Cell's
    fan, stays."""
    verts = list(verts)
    cells = [list(c) for c in cells]
    ids = {v: i for i, v in enumerate(verts)}
    tol = 1e-3
    r = LINK_MIN / 2

    def unit(d):
        n = float(np.hypot(*d))
        return d / n if n > 1e-9 else None

    changed = True
    rounds = 0
    while changed and rounds < SPIKE_ROUNDS:
        changed, rounds = False, rounds + 1
        loops = Outline(verts=verts, cells=cells, core=(0, 0, 0, 0)).wall_loops()
        count: Dict[int, int] = {}
        for loop in loops:
            for i in loop:
                count[i] = count.get(i, 0) + 1
        for loop in loops:
            n = len(loop)
            for k, span in ((k, span) for k in range(n) for span in (1, 2)):
                tip = [loop[(k + q) % n] for q in range(span)]
                if span > n - 2 or any(count[v] > 1 for v in tip):
                    continue
                tp = [np.array(verts[v], float) for v in tip]
                if any(t[0] - tol <= q[0] <= t[2] + tol and t[1] - tol <= q[1] <= t[3] + tol
                       for t in keep_still for q in tp):
                    continue
                u1 = unit(np.array(verts[loop[k - 1]], float) - tp[0])
                u2 = unit(np.array(verts[loop[(k + span) % n]], float) - tp[-1])
                if u1 is None or u2 is None:
                    continue
                if span == 1:
                    p = tp[0]
                else:
                    # A flat-ended finger: its two side walls meet past its end, at p.
                    if float(np.hypot(*(tp[1] - tp[0]))) >= LINK_MIN:
                        continue
                    den = u1[0] * u2[1] - u1[1] * u2[0]
                    if abs(den) < 1e-6:
                        continue
                    d = tp[1] - tp[0]
                    t1 = (d[0] * u2[1] - d[1] * u2[0]) / den
                    t2 = (d[0] * u1[1] - d[1] * u1[0]) / den
                    if t1 > 0 or t2 > 0:
                        continue
                    p = tp[0] + u1 * t1
                if u2[0] * u1[1] - u2[1] * u1[0] <= 0:   # floor on the left: a reflex corner
                    continue
                angle = math.acos(max(-1.0, min(1.0, float(u1 @ u2))))
                if angle >= SPIKE_ANGLE:
                    continue
                bis = unit(u1 + u2)
                n1, n2 = unit(u2 - (u2 @ u1) * u1), unit(u1 - (u1 @ u2) * u2)   # into the corner
                if n1 is None or n2 is None:
                    continue
                cut = r / math.sin(angle / 2) - r
                # Each wall runs straight from the corner up to the cut, or the cut stops at
                # its bend.
                for step, u in ((-1, u1), (1, u2)):
                    j = k if step < 0 else k + span - 1
                    while True:
                        j = (j + step) % n
                        w = np.array(verts[loop[j]], float) - p
                        along = float(w @ bis)
                        if along >= cut or loop[j] in tip:
                            break
                        if abs(w[0] * u[1] - w[1] * u[0]) > 0.05:
                            cut = min(cut, along)
                            break
                # ... and short of every Throat and the Core inside the corner.
                for t in keep_still:
                    rect = [(t[0], t[1]), (t[2], t[1]), (t[2], t[3]), (t[0], t[3])]
                    for side in (n1, n2):
                        rect = _halfplane(rect, p, side)
                        if len(rect) < 3:
                            break
                    if len(rect) >= 3:
                        cut = min(cut, min(float((np.array(q) - p) @ bis) for q in rect) - 0.1)
                if cut <= max(float((q - p) @ bis) for q in tp) + 0.05:
                    continue
                at = p + bis * cut

                def in_corner(i):
                    q = np.array(verts[i], float)
                    return (float((q - at) @ bis) < -tol and float((q - p) @ n1) > -tol
                            and float((q - p) @ n2) > -tol)

                fresh = len(verts)
                # Only the corner goes: a non-convex Cell's far side past the line stays (S-399-Req-1:
                # a 9-cornered Cell's reflex corner 7 u off the spike, cut too, left a hole and the
                # spike, a sliver).
                touched = {ci: _clip_cell(verts, ids, c, at, bis, tol, drop=in_corner)
                           for ci, c in enumerate(cells) if any(in_corner(i) for i in c)}
                if (not touched or any(c is None for c in touched.values())
                        or not all(len(c) < 3 or _fans_sound(verts, c) for c in touched.values())):
                    continue
                cut_cells = [touched.get(ci, c) if ci in touched else _weld_onto(verts, c, fresh, tol)
                             for ci, c in enumerate(cells)]
                cut_cells = [c for c in cut_cells if _left(verts, c, cells, keep_still)]
                # A sliver the cut leaves without area drops out; the gap it leaves must not
                # be a pinhole in the floor (step 95: a second wall loop of 0.004 u^2).
                if len(Outline(verts=verts, cells=cut_cells, core=(0, 0, 0, 0)).wall_loops()) > len(loops):
                    continue
                cells = cut_cells
                changed = True
                break
            if changed:
                break
    used = sorted({i for c in cells for i in c})
    remap = {old: new for new, old in enumerate(used)}
    return [verts[i] for i in used], [[remap[i] for i in c] for c in cells]


def _weld_onto(verts: list, c: List[int], fresh: int, tol: float) -> List[int]:
    """The Cell ``c`` with each vertex from ``fresh`` on (the ones a cut just added) that
    lies inside one of its edges put into that edge, in order along it: a cut that splits
    a neighbour's edge leaves the two Cells still sharing what is left of it, not a wall
    between floors (step 95: without it the next round read such an edge as a wall and
    cut into the floor behind it)."""
    if fresh >= len(verts):
        return c
    new = np.array(verts[fresh:], float)
    out: List[int] = []
    for a, b in zip(c, c[1:] + c[:1]):
        out.append(a)
        pa, pb = np.array(verts[a], float), np.array(verts[b], float)
        d = pb - pa
        run = float(d @ d)
        if run < 1e-12:
            continue
        rel = new - pa
        t = (rel @ d) / run
        off = np.abs(rel[:, 0] * d[1] - rel[:, 1] * d[0]) / math.sqrt(run)
        on = np.nonzero((off <= tol) & (t > 1e-6) & (t < 1 - 1e-6))[0]
        for j in on[np.argsort(t[on])]:
            if fresh + int(j) not in (a, b):
                out.append(fresh + int(j))
    return out


def _clip_cell(verts: list, ids: dict, c: List[int], at, normal, tol: float,
               drop=None) -> Optional[List[int]]:
    """The Cell ``c`` clipped to the side of the line through ``at`` that ``normal`` points
    to: its vertices there, and a vertex (welded through ``ids``, added to ``verts``) where
    an edge crosses the line. With ``drop``, only the vertices past the line it names go (a
    corner's, ``_blunt_spikes``): a non-convex Cell's far side past the line stays, and None
    if a kept vertex past the line meets a dropped one (no crossing to cut at)."""
    pts: List[int] = []
    m = len(c)
    for q in range(m):
        a, b = c[q], c[(q + 1) % m]
        pa, pb = np.array(verts[a], float), np.array(verts[b], float)
        da, db = float((pa - at) @ normal), float((pb - at) @ normal)
        gone_a = da < -tol and (drop is None or drop(a))
        gone_b = db < -tol and (drop is None or drop(b))
        if not gone_a:
            pts.append(a)
        if gone_a != gone_b:
            if (da < -tol) == (db < -tol):
                return None
            lo, hi = (a, b) if a < b else (b, a)
            plo, phi = np.array(verts[lo], float), np.array(verts[hi], float)
            dlo, dhi = float((plo - at) @ normal), float((phi - at) @ normal)
            x = plo + (phi - plo) * (dlo / (dlo - dhi))
            key = (round(float(x[0]), PLACES), round(float(x[1]), PLACES))
            if key not in ids:
                ids[key] = len(verts)
                verts.append(key)
            if not pts or pts[-1] != ids[key]:
                pts.append(ids[key])
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts.pop()
    return pts


#: The floor's sampling for the finger shave (u): the step 79 measure's own, fine enough to
#: see a finger ``LINK_MIN`` long.
SHAVE_RES = 0.25
#: How far round a wall corner the shave reads the floor a body reaches.
SHAVE_REACH = 3 * LINK_MIN
#: How near a finger's samples a wall corner is the finger's: a sharp tip's nearest sample
#: lies well in from it.
SHAVE_NEAR = LINK_MIN / 2
#: The most cuts one Outline's shave makes (each samples the floor again).
SHAVE_ROUNDS = 24
#: Rounds of the corner cut and the shave, in turn, until the shave cuts nothing.
SHAVE_PASSES = 4
#: How long a finger the shave cuts: under ``LINK_MIN`` by a margin, so a finger the measure
#: reads on another grid's samples is one here too.
SHAVE_LENGTH = LINK_MIN - 0.5
#: The first look's sampling (u) and finger length: coarse, for a room with no finger at all.
GLANCE_RES, GLANCE_LENGTH = 2 * SHAVE_RES, LINK_MIN - 1.5


def _raster(verts: list, cells: List[List[int]], res: float) -> Tuple[np.ndarray, np.ndarray]:
    """The floor sampled on a ``res`` grid round the Cells, a body and more of empty round
    it, each Cell tested as its fan: (origin, mask), sample [iy, ix] at origin + res (ix, iy).
    Read a row at a time (step 88): a convex Cell is one piece, any other each triangle of
    its fan, and along a row each of a piece's sides tests, the same floats as ``_in_fan``,
    turn at most once, so halving finds where; the row's floor runs from the last start to
    the first end."""
    tol = 1e-6
    v = np.asarray(verts, dtype=np.float64)
    used = v[sorted({i for c in cells for i in c})]     # a Cell's corners, not a cut's spares
    pad = LINK_MIN + 2 * res
    lo = np.floor((used.min(axis=0) - pad) / res) * res + res / 2
    n = np.ceil((used.max(axis=0) + pad - lo) / res).astype(int) + 1
    mask = np.zeros((n[1], n[0]), bool)
    # Every Cell's sides at once: side k runs from corner s[k] by e[k]; nxt[k] is the next.
    sizes = np.array([len(c) for c in cells])
    first = np.cumsum(sizes) - sizes
    corner = np.concatenate([np.asarray(c, dtype=int) for c in cells])
    nxt = np.arange(len(corner)) + 1
    nxt[first + sizes - 1] = first
    s = v[corner]
    e = v[corner[nxt]] - s
    convex = np.logical_and.reduceat(e[:, 0] * e[nxt, 1] - e[:, 1] * e[nxt, 0] >= 0, first)
    a = np.clip(np.floor((np.minimum.reduceat(s, first) - lo) / res).astype(int), 0, n)
    b = np.clip(np.ceil((np.maximum.reduceat(s, first) - lo) / res).astype(int) + 1, 0, n)
    # The pieces: (its sides' starts and runs, its Cell's box on the grid), every Cell's at
    # once (step 113): each convex Cell whole, then each side's fan triangle of the others,
    # its corners a, b, then the middle (the corners' mean, the same sum in the same order
    # as ``mean(axis=0)``). The mask is the pieces' union, so their order doesn't matter.
    live = (b[:, 0] > a[:, 0]) & (b[:, 1] > a[:, 1])
    cell_of = np.repeat(np.arange(len(cells)), sizes)
    whole = np.nonzero((live & convex)[cell_of])[0]     # sides of convex Cells, in order
    fan = np.nonzero((live & ~convex)[cell_of])[0]      # sides of the others
    if not len(whole) and not len(fan):
        return lo, mask
    mid = (np.add.reduceat(s, first) / sizes[:, None])[cell_of[fan]]
    nb = s[nxt[fan]]
    S = np.concatenate([s[whole], np.stack([s[fan], nb, mid], axis=1).reshape(-1, 2)])
    E = np.concatenate([e[whole], np.stack([e[fan], mid - nb, s[fan] - mid], axis=1).reshape(-1, 2)])
    whole_cells = np.nonzero(live & convex)[0]
    box = np.concatenate([whole_cells, cell_of[fan]])
    m_of = np.concatenate([sizes[whole_cells], np.full(len(fan), 3)])
    side_first = np.cumsum(m_of) - m_of
    # One entry per piece's row (rp its piece, iy the row), then per row's side.
    h = b[box, 1] - a[box, 1]
    rp = np.repeat(np.arange(len(box)), h)
    iy = a[box[rp], 1] + np.arange(len(rp)) - np.repeat(np.cumsum(h) - h, h)
    m = m_of[rp]
    row_first = np.cumsum(m) - m
    pr = np.repeat(np.arange(len(rp)), m)
    k = side_first[rp][pr] + np.arange(len(pr)) - row_first[pr]
    sx, sy, ex, ey = S[k, 0], S[k, 1], E[k, 0], E[k, 1]
    across = ex * ((lo[1] + res * iy[pr]) - sy)
    x0, x1 = a[box[rp], 0][pr], b[box[rp], 0][pr]

    def left_of(ix, k=slice(None)):  # _in_fan's left_of at sample ix of each row, side by side
        return (across[k] - ey[k] * ((lo[0] + res * ix) - sx[k])) >= -tol

    # True then false along the row (ey > 0), false then true (ey < 0): the first sample
    # past the turn (x1 if none). With ey == 0 the test is the same all along the row.
    # The test is monotone along the row in floats too, so the turn is the sample past where
    # the line crosses, checked on both sides by the test itself (step 113); the few the
    # estimate misses by rounding are found by halving, as step 88 found them all.
    want = ey < 0
    tilted = ey != 0
    est = ((across + tol) / np.where(tilted, ey, 1.0) + sx - lo[0]) / res
    low = np.ceil(np.clip(np.where(tilted, est, x0), x0, x1)).astype(x0.dtype)
    sure = (((low == x0) | (left_of(np.maximum(low - 1, x0)) != want))
            & ((low == x1) | (left_of(low) == want)))
    k = np.nonzero(tilted & ~sure)[0]
    if len(k):
        lo_k, hi_k = x0[k], x1[k]
        while True:
            live = lo_k < hi_k
            if not live.any():
                break
            half = (lo_k + hi_k) // 2
            hit = left_of(half, k) == want[k]
            hi_k = np.where(live & hit, half, hi_k)
            lo_k = np.where(live & ~hit, half + 1, lo_k)
        low[k] = lo_k
    start = np.where(want, low, x0)
    end = np.where(ey > 0, low, x1)
    flat = np.nonzero(~tilted)[0]
    off = flat[~left_of(x0[flat], flat)]    # a level side the row lies wholly outside
    start[off], end[off] = x1[off], x0[off]
    start = np.maximum.reduceat(start, row_first)
    end = np.minimum.reduceat(end, row_first)
    on = start < end
    if not on.any():
        return lo, mask
    # The union of each row's runs: merged where they overlap or touch, so their starts and
    # ends fall on distinct samples and one running sum over the grid marks the floor.
    width = n[0] + 1
    ks = iy[on] * width + start[on]
    ke = iy[on] * width + end[on]
    order = np.argsort(ks, kind="stable")
    ks, ke = ks[order], ke[order]
    reach = np.maximum.accumulate(ke)
    new = np.r_[True, ks[1:] > reach[:-1]]
    edge = np.zeros(n[1] * width + 1, np.int8)
    edge[ks[new]] = 1
    edge[reach[np.r_[np.nonzero(new)[0][1:] - 1, len(ks) - 1]]] = -1
    mask |= np.cumsum(edge, dtype=np.int8)[:-1].reshape(n[1], width)[:, :n[0]] > 0
    return lo, mask


def _feret(pts: np.ndarray) -> float:
    """The longest distance across a set of grid samples (plan points on a power-of-two
    grid, so every squared distance is exact). The longest pair are corners of the hull,
    and every hull corner is a row's first or last sample: only those are compared (step
    88; step 79 took the hull, the same pairs among more)."""
    if len(pts) > 3:
        order = np.lexsort((pts[:, 0], pts[:, 1]))
        p = pts[order]
        new_row = np.r_[True, p[1:, 1] != p[:-1, 1]]
        ends = new_row | np.r_[new_row[1:], True]       # each row's first and last
        pts = p[ends]
    return float(np.sqrt(((pts[:, None] - pts[None]) ** 2).sum(-1)).max())


def _spans(pts: np.ndarray, length: float) -> bool:
    """``_feret(pts) >= length``, from the points' box where it settles it (step 88): the
    longest distance is at least the box's longer side (two points lie on its opposite
    sides) and at most its diagonal, in the same floats."""
    w, h = pts.max(axis=0) - pts.min(axis=0)
    if max(w, h) >= length:
        return True
    if np.sqrt(w * w + h * h) < length:
        return False
    return _feret(pts) >= length


def _by_disc(mask: np.ndarray, r: int, grow: bool) -> np.ndarray:
    """``mask`` eroded (or, ``grow``, dilated) by the disc of samples ``r`` from its middle
    (dx^2 + dy^2 <= r^2), for a ``mask`` with no floor within ``r`` of the grid's edge (the
    raster's pad): each of the disc's rows a run along a mask row, counted from the row's
    running total (step 88: the same samples as the distances step 79 thresholded, in a
    fraction of the time). The runs are grown a sample a side at a time (step 113): the run
    ``w`` either side of a sample is the runs ``w - 1`` either side of its two neighbours
    (with the sample itself at ``w = 1``), off the grid counting as no floor, as the
    running total counted it."""
    ny, nx = mask.shape
    join = np.logical_or if grow else np.logical_and
    widths = {math.isqrt(r * r - dy * dy) for dy in range(-r, r + 1)}
    runs: Dict[int, np.ndarray] = {0: mask}
    cur = mask
    edged = np.zeros((ny, nx + 2), bool)    # a row with no floor either side of the grid
    for w in range(1, max(widths) + 1):
        edged[:, 1:-1] = cur
        nxt = join(edged[:, :-2], edged[:, 2:])
        if w == 1:  # [x - 1, x + 1] needs x itself; past it the two halves overlap
            join(nxt, mask, out=nxt)
        cur = nxt
        if w in widths:
            runs[w] = cur
    out = np.zeros_like(mask) if grow else np.ones_like(mask)
    for dy in range(-r, r + 1):
        w = math.isqrt(r * r - dy * dy)
        src = runs[w][dy:] if dy >= 0 else runs[w][:ny + dy]
        dst = out[:ny - dy] if dy >= 0 else out[-dy:]
        if grow:
            dst |= src
        else:
            dst &= src
    return out


def _floor_fingers(mask: np.ndarray, res: float, length: float = LINK_MIN
                   ) -> Tuple[np.ndarray, List[Tuple[np.ndarray, np.ndarray]]]:
    """The floor a body reaches (``mask`` opened by a disc ``LINK_MIN`` across), and each
    dead-end finger of floor it doesn't: a piece outside that opening, touching it in one
    place, at least ``length`` long. Fingers as (iy, ix) sample indices."""
    r = round(LINK_MIN / 2 / res)
    inner = _by_disc(mask, r, grow=False)
    opened = _by_disc(inner, r, grow=True) & mask if inner.any() else np.zeros_like(mask)
    lab, count = label(mask & ~opened, np.ones((3, 3)))
    out = []
    for k, sl in enumerate(find_objects(lab), 1):
        # Its box's diagonal under ``length``: ``_spans`` says no from the same box (step 113).
        h, w = ((s.stop - s.start - 1) * res for s in sl)
        if math.sqrt(w * w + h * h) < length:
            continue
        iy, ix = np.nonzero(lab[sl] == k)
        if len(iy) < 3 or not _spans(np.c_[ix, iy] * res, length):
            continue
        wide = tuple(slice(max(s.start - 1, 0), s.stop + 1) for s in sl)
        touch = binary_dilation(lab[wide] == k, np.ones((3, 3))) & opened[wide]
        if label(touch, np.ones((3, 3)))[1] > 1:
            continue
        out.append((iy + sl[0].start, ix + sl[1].start))
    return opened, out


def _shave_fingers(verts: list, cells: List[List[int]], keep_still: List[Rect]) -> Tuple[list, list]:
    """Cut off the dead-end fingers of floor no body reaches (``_floor_fingers``) that the
    corner cut leaves: a tip whose wall bends before the cut, an end of three corners, an
    end a little narrower than a body. Each wall corner on such a finger, tip first, is cut
    straight, square to the way to the nearest floor a body reaches beside the finger (its
    mouth), a sample short of it: the corner's Cells, and every Cell joined to them by an
    edge past the line, are clipped to the line. Where that would take floor a body reaches,
    the line backs off before it. The cut stays only if it takes no floor a body reaches,
    nothing of a Throat or the Core, keeps every fan sound and the wall as many loops. What's
    cut is floor no body covers (step 79). No draw: the room's rng is untouched."""
    verts = list(verts)
    cells = [list(c) for c in cells]
    ids = {v: i for i, v in enumerate(verts)}
    res, tol = SHAVE_RES, 1e-3
    tried: set = set()
    if not _floor_fingers(_raster(verts, cells, GLANCE_RES)[1], GLANCE_RES, GLANCE_LENGTH)[1]:
        return verts, cells
    loops = len(Outline(verts=verts, cells=cells, core=(0, 0, 0, 0)).wall_loops())

    def in_keep(piece) -> bool:
        for t in keep_still:
            inside = list(piece)
            for side_p, side_n in (((t[0], 0.0), (1.0, 0.0)), ((t[2], 0.0), (-1.0, 0.0)),
                                   ((0.0, t[1]), (0.0, 1.0)), ((0.0, t[3]), (0.0, -1.0))):
                inside = _halfplane(inside, np.array(side_p), np.array(side_n))
                if len(inside) < 3:
                    break
            if len(inside) >= 3 and _area(inside) > tol:
                return True
        return False

    def cut_at(i: int, open_pts: np.ndarray, mouth: np.ndarray, mouth_tree) -> Optional[List[List[int]]]:
        p = np.array(verts[i], float)
        dist, k = mouth_tree.query(p)
        if not np.isfinite(dist) or dist > SHAVE_REACH or dist < 1e-9:
            return None
        d = (mouth[k] - p) / dist
        edge_cells: Dict[Tuple[int, int], List[int]] = {}
        for ci, c in enumerate(cells):
            for a, b in zip(c, c[1:] + c[:1]):
                edge_cells.setdefault((min(a, b), max(a, b)), []).append(ci)
        reach = dist - res      # less a sample: the floor between is a body's
        for _try in range(4):
            if reach <= 0.05:
                return None
            at = p + d * reach

            def past(j):
                return float((np.array(verts[j], float) - at) @ d) < -tol
            # The corner's Cells, and each Cell joined to them by an edge past the line: every
            # Cell the cut parts, so the floor stays welded, and no more.
            picked = {ci for ci, c in enumerate(cells) if i in c}
            stack = list(picked)
            while stack:
                c = cells[stack.pop()]
                for a, b in zip(c, c[1:] + c[:1]):
                    if not (past(a) or past(b)):
                        continue
                    for o in edge_cells[(min(a, b), max(a, b))]:
                        if o not in picked:
                            picked.add(o)
                            stack.append(o)
            if not picked:
                return None
            removed = [_halfplane([tuple(verts[j]) for j in cells[ci]], at, -d) for ci in picked]
            removed = [piece for piece in removed if len(piece) >= 3]
            hit = []
            for piece in removed:
                poly = np.array(piece)
                lo, hi = poly.min(axis=0), poly.max(axis=0)
                box = open_pts[(open_pts[:, 0] >= lo[0]) & (open_pts[:, 0] <= hi[0])
                               & (open_pts[:, 1] >= lo[1]) & (open_pts[:, 1] <= hi[1])]
                if len(box):
                    hit.extend(box[_in_fan(poly, box)])
            if hit:     # floor a body reaches: back the line off to before it
                reach = min(reach - res, float(((np.array(hit) - p) @ d).min()) - res)
                continue
            if any(in_keep(piece) for piece in removed):
                return None
            new = [_clip_cell(verts, ids, c, at, d, tol) if ci in picked else c
                   for ci, c in enumerate(cells)]
            if not all(len(c) < 3 or _fans_sound(verts, c) for c in new):
                return None
            new = [c for c in new if _left(verts, c, cells, keep_still)]
            if len(Outline(verts=verts, cells=new, core=(0, 0, 0, 0)).wall_loops()) != loops:
                return None
            return new
        return None

    for _round in range(SHAVE_ROUNDS):
        lo, mask = _raster(verts, cells, res)
        opened, fingers = _floor_fingers(mask, res, SHAVE_LENGTH)
        if not fingers:
            break
        oy, ox = np.nonzero(opened)
        open_pts = np.c_[lo[0] + res * ox, lo[1] + res * oy]
        wall = sorted({i for edge in _wall_edges(cells) for i in edge})
        wall_pts = np.array([verts[i] for i in wall], float)
        changed = False
        for iy, ix in fingers:
            tree = cKDTree(np.c_[lo[0] + res * ix, lo[1] + res * iy])
            # Its mouth: the floor a body reaches beside it.
            my = (iy[:, None] + np.array([-1, -1, -1, 0, 0, 1, 1, 1])).ravel()
            mx = (ix[:, None] + np.array([-1, 0, 1, -1, 1, -1, 0, 1])).ravel()
            at_mouth = opened[my, mx]
            mouth = np.unique(np.c_[mx[at_mouth], my[at_mouth]], axis=0)
            if not len(mouth):
                continue
            mouth = lo + res * mouth
            mouth_tree = cKDTree(mouth)
            on = [i for i, dist in zip(wall, tree.query(wall_pts)[0])
                  if dist <= SHAVE_NEAR and verts[i] not in tried
                  and not any(t[0] - tol <= verts[i][0] <= t[2] + tol and t[1] - tol <= verts[i][1] <= t[3] + tol
                              for t in keep_still)]
            # The tip first: the corner farthest from the finger's mouth.
            on.sort(key=lambda i: (-mouth_tree.query(verts[i])[0], i))
            for i in on:
                tried.add(verts[i])
                new = cut_at(i, open_pts, mouth, mouth_tree)
                if new is not None:
                    cells = new
                    changed = True
                    break
            if changed:
                break
        if not changed:
            break
    used = sorted({i for c in cells for i in c})
    remap = {old: new for new, old in enumerate(used)}
    return [verts[i] for i in used], [[remap[i] for i in c] for c in cells]


#: The floor a door opens onto is this many times the door's width across, from the door to the
#: Core: a door is a corridor's width (3 H), and the floor beside it that and a body height more
#: (``shape_templates.MIN_WIDTH_H``, 4 H), the shape contract's ``narrow`` (S-399-Req-1).
DOOR_CLEAR_SHARE = MIN_WIDTH_H / 3.0
#: The grid that floor is read on, as a share of that width (the contract's H / 6 for 4 H).
DOOR_CLEAR_RES = 1.0 / 24.0
#: Rounds of Cells taken for a door's floor (each reads the floor again).
DOOR_CLEAR_ROUNDS = 3


def _door_clear(box: Rect, door: Door, core: Rect, width: float) -> Rect:
    """The floor a door opens onto (``DOOR_CLEAR_SHARE``): ``width`` across, round the door
    and inside the Box, from the door's plane to the Core's middle, as its stem runs."""
    x0, y0, x1, y1 = box
    side, c0, c1 = door
    lo, hi = (x0, x1) if side in "NS" else (y0, y1)
    a0 = min(max((c0 + c1 - width) / 2, lo), max(hi - width, lo))
    a1 = min(a0 + width, hi)
    if side == "N":
        return (a0, min((core[1] + core[3] - width) / 2, y1), a1, y1)
    if side == "S":
        return (a0, y0, a1, max((core[1] + core[3] + width) / 2, y0))
    if side == "E":
        return (min((core[0] + core[2] - width) / 2, x1), a0, x1, a1)
    return (x0, a0, max((core[0] + core[2] + width) / 2, x0), a1)


def _doors_unmet(verts: list, cells: List[List[int]], box: Rect, doors: List[Door],
                 width: float) -> List[int]:
    """The doors (their indices) the floor opened by a disc ``width`` across doesn't join to
    the rest: none meets them, or only a piece of it the other doors' don't (the contract's
    ``narrow``, read on its grid, ``DOOR_CLEAR_RES``)."""
    if not cells or not doors or width <= 0:
        return []
    res = width * DOOR_CLEAR_RES
    lo, mask = _raster(verts, cells, res)
    r = round(0.5 / DOOR_CLEAR_RES)
    inner = _by_disc(mask, r, grow=False)
    if not inner.any():
        return list(range(len(doors)))
    opened = _by_disc(inner, r, grow=True) & mask
    lab, count = label(opened, np.ones((3, 3)))
    ny, nx = mask.shape
    gx, gy = np.meshgrid(lo[0] + res * np.arange(nx), lo[1] + res * np.arange(ny))
    met: List[set] = []
    for side, c0, c1 in doors:
        a, d = _on_side(box, side)((gx, gy))
        near = (a >= c0) & (a <= c1) & (d >= -res) & (d <= 1.5 * res) & opened
        met.append(set(np.unique(lab[near]).tolist()) - {0})
    if count <= 1:
        return [k for k, m in enumerate(met) if not m]
    # The main piece: the one most doors meet (the biggest on a tie).
    sizes = np.bincount(lab.ravel(), minlength=count + 1)
    main = max(range(1, count + 1), key=lambda p: (sum(p in m for m in met), sizes[p]))
    return [k for k, m in enumerate(met) if main not in m]


def _halfplane(poly, p, normal):
    """The convex ``poly`` on the side of the line through ``p`` that ``normal`` points to."""
    out = []
    m = len(poly)
    for q in range(m):
        a, b = np.array(poly[q], float), np.array(poly[(q + 1) % m], float)
        da, db = float((a - p) @ normal), float((b - p) @ normal)
        if da >= 0:
            out.append(tuple(a))
        if da * db < 0:
            out.append(tuple(a + (b - a) * (da / (da - db))))
    return out


def _mostly_filled(whole: list, owner: np.ndarray, filled: np.ndarray,
                   areas: np.ndarray) -> np.ndarray:
    """The numbers of the pieces of ``whole`` whose Cells filled since are no mere tip of them:
    ``FILLED_HAIR`` in area and ``FILLED_SHARE`` of the piece at least. ``owner`` is each
    Cell's piece, ``filled`` which Cells were filled, ``areas`` each Cell's area."""
    got = np.bincount(owner[filled], weights=areas[filled], minlength=1)
    large = np.nonzero(got >= FILLED_HAIR)[0]
    return np.array([k for k in large if got[k] >= FILLED_SHARE * _area(whole[k])], dtype=int)


def draw_outline(box: Rect, doors: List[Door], slots: List[Rect], *, complex: str,
                 cell_size: float, fill: float, shape: Union[str, ShapeTemplate], rng: random.Random,
                 relax: int = 0, wobble: float = 0.0) -> Outline:
    """A room's Outline inside ``box``: Core and Throats first, then neighbouring
    Cells in the order ``shape`` asks for until the floor reaches ``fill`` of the
    Box, then any hole filled. Doors may need more floor than ``fill``. A ``facet``
    room is its middle polygon instead, however much floor that is. Then each wall
    vertex off a Throat moves inward by up to ``wobble``, so no wall keeps to the
    Box's straight side. No body-wide slit of wall is left between floors, nor a
    dead-end finger or sharp corner of floor no body fits in (step 39).

    A door meets the room's real wall, not the end of a door-wide strip (S-355-Req-1; a
    breach's first, S-350-Req-1): the floor along it is kept (``_door_collar``), and Cells
    join as early near it as round the Box's centre, so the room's body reaches the wall
    there. Nor does a door's floor hold the wall out by a sliver no body fits in beside it."""
    x0, y0, x1, y1 = box
    shape = middle = shape_template(shape)
    if shape.banded:
        # Each band in the template's parts, drawn on its own (S-402-Req-3), from a stream of
        # the room's own: its random state, read without advancing it, so every draw the room
        # makes is the one it made before bands, and a template without them draws as it did.
        shape = shape.drawn(random.Random(f"{shape.name} bands {rng.getstate()!r}"))
    # A hewn room cut from its template's parts (S-400-Req-1) lays them on the Box before it
    # cuts, so it draws its flip first; one cut from the Box (today's five) draws it after.
    # A shape that must read (S-433) is laid the way that keeps the doors' ways on its parts,
    # chosen from a stream of the room's own as its bands are, so its draws below are the same:
    # its bands as drawn, else their middles (what ``shape_fits`` read the room with). Where
    # neither fits, its Cells join in its field's order as before (a caller that drew it anyway).
    laid = None
    for cand in ((shape, middle) if shape.reads else ()):
        placed, miss = shape_placement(box, doors, cand, random.Random(f"{cand.name} laid {rng.getstate()!r}"),
                                       slots)
        if miss <= FIT_MISS:
            shape, laid = cand, placed
            break
    parts_flip = ((rng.choice((-1, 1)), rng.choice((-1, 1)))
                  if complex == "facet" and shape.facet_outline == "parts" else None)
    door_width = max([c1 - c0 for _s, c0, c1 in doors], default=0.0)
    core = _snap_core(_core_rect(box, door_width) if laid is None
                      else _shape_core(box, door_width, shape, laid), doors)
    throats: List[Rect] = []
    door_ways: List[Rect] = []    # each door's own Throats, its way to the Core
    for door in doors:
        door_ways += _door_throats(box, door, core)
    throats += door_ways
    for s in slots:
        throats += [s] + _link(s, core, max(door_width, 6.0), LINK_DEPTH)

    def in_box(rects: List[Rect]) -> List[Rect]:
        rects = [(max(t[0], x0), max(t[1], y0), min(t[2], x1), min(t[3], y1)) for t in rects]
        # A Throat's side next to the Box's is on it: the strip between would be a Cell too
        # thin for its fan to keep its winding (step 95: a door 0.011 u in from the Box's corner).
        return [(x0 if t[0] - x0 < SLIVER else t[0], y0 if t[1] - y0 < SLIVER else t[1],
                 x1 if x1 - t[2] < SLIVER else t[2], y1 if y1 - t[3] < SLIVER else t[3]) for t in rects]

    throats = _snap_to_doors(in_box(throats), doors, core, in_box(list(slots)))
    # A link across a gap hardly over ``SNAP`` can end with both its sides on one line, the
    # slot's side moved onto the Core's: no floor, and nothing for a walker to reach (a
    # clover's slot 0.011 u off the Core, "no walkable path from the core to throat").
    throats = [t for t in throats if t[0] < t[2] and t[1] < t[3]]
    collars = in_box([_door_collar(box, door) for door in doors])
    # A strip under a body (``LINK_MIN``) between a Throat's or collar's side and the Box's is
    # floor no one walks, which growth leaves out, so the wall beside the door's floor steps in
    # by it: a lip the link made in the room's wall (S-355-Req-1: 2009 dramatic room_1's W
    # wall, 2 u in past its door). It is floor too, kept as a collar is (not a Throat), and the
    # Throat keeps its own side, so a door's end stays a vertex its wall's jamb meets (moved,
    # it left open seams).
    for t in throats + collars:
        if SLIVER <= t[0] - x0 < LINK_MIN:
            collars.append((x0, t[1], t[0], t[3]))
        if SLIVER <= x1 - t[2] < LINK_MIN:
            collars.append((t[2], t[1], x1, t[3]))
        if SLIVER <= t[1] - y0 < LINK_MIN:
            collars.append((t[0], y0, t[2], t[1]))
        if SLIVER <= y1 - t[3] < LINK_MIN:
            collars.append((t[0], t[3], t[2], y1))

    # Vertices the wander keeps still: each door's wall on the Box's side to its collar's knee,
    # ``DOOR_RUN`` past its ends (``_door_runs``), and a voronoi room's corner cuts
    # (``_voronoi_corners``). A hewn or grid room's corner cuts read each door's longer run
    # (``FACET_DOOR_RUN``, step 387).
    pins: List[Rect] = [_door_runs(box, door, DOOR_RUN) for door in doors]
    runs: List[Rect] = [_door_runs(box, door, FACET_DOOR_RUN) for door in doors]
    if complex == "voronoi":
        polys = _voronoi_corners(box, _voronoi_cells(box, cell_size, relax, rng),
                                 [core] + throats + collars, pins)
    elif complex == "grid":
        polys = _grid_cells(box, cell_size, [core] + throats + collars, runs)
    elif complex == "facet" and parts_flip is not None:
        clears = [_door_clear(box, d, core, door_width * DOOR_CLEAR_SHARE * (1 + 2 * DOOR_CLEAR_RES))
                  for d in doors]
        placement = laid or Placement.today(shape, (x1 - x0) >= (y1 - y0), *parts_flip)
        # A way's side under a body (``LINK_MIN``) off the Box's lies on it, as a collar's does
        # (above): the strip between would stand a wall a step in from a door's plane, a lip.
        ways = [(x0 if t[0] - x0 < LINK_MIN else t[0], y0 if t[1] - y0 < LINK_MIN else t[1],
                 x1 if x1 - t[2] < LINK_MIN else t[2], y1 if y1 - t[3] < LINK_MIN else t[3])
                for t in in_box(clears)]
        state = rng.getstate()
        # A shape that must read is cut no deeper than leaves its floor over the floor and a
        # hair (``READ_HAIR``): its parts cover 0.68 of the Box at least, and a T's corners cut
        # by a fifth to a third of its walls left 0.645 (S-433). Half the cut, then none.
        for scale in ((1.0, 0.5, 0.0) if laid is not None else (1.0,)):
            rng.setstate(state)
            cut = shape if scale == 1.0 else replace(
                shape, facet_cut=tuple(c * scale for c in shape.facet_cut),
                facet_bite=None if shape.facet_bite is None else tuple(c * scale for c in shape.facet_bite))
            middles, corners = _facet_parts(box, cut, placement, rng, [core] + throats + collars, runs,
                                            [core] + throats + collars, ways,
                                            [_door_runs(box, door, DOOR_REACH) for door in doors])
            if sum(_area(m) for m in middles) >= (FILL_FLOOR + READ_HAIR) * (x1 - x0) * (y1 - y0):
                break
        polys = middles + corners
    elif complex == "facet":
        middle, corners = _facet_cells(box, shape, rng, [core] + throats + collars, runs)
        middles = [middle]
        polys = [middle] + corners
    else:
        raise ValueError(f"complex {complex!r}: expected one of {COMPLEXES}")
    if laid is not None and complex != "facet":
        # A shape that must read (S-433) cuts a rough or built room's Cells along its parts'
        # outline, and the pieces inside are its floor, as a hewn room's are: Cells 4 H across
        # joined in the field's order drew a clover's leaves and a T's shoulders as one blob.
        middles = _part_polys(box, shape, laid, [_door_runs(box, door, DOOR_REACH) for door in doors])
        # The door collars cut them too, as a hewn room's (``_facet_parts``): a collar reaching
        # a hair past a T's bar took the whole Cell under it.
        carved = [(poly, inside) for poly, inside in _carve([(poly, False) for poly in polys],
                                                            middles + [_rect_poly(r) for r in collars], True)
                  if len(poly) >= 3 and _area(poly) > SNAP * SNAP]
        # The pieces off the parts join where two make one convex piece: a Cell's strip left
        # between the parts' side and its own was a slit the slit pass filled (a T's stem
        # grown a Cell wide each side).
        polys = [poly for poly, inside in carved if inside]
        off_parts = len(polys)      # the pieces from here on are off the parts
        # Each door's clear way splits them last (as ``_facet_parts``' ways): a way that reached
        # into one took the whole of it (a clover's notch filled beside a door by its corner).
        ways = [_rect_poly(_door_clear(box, d, core, door_width * DOOR_CLEAR_SHARE * (1 + 2 * DOOR_CLEAR_RES)))
                for d in doors]
        polys += [poly for poly, _inside in _carve(
            [(poly, False) for poly in _join_convex([poly for poly, inside in carved if not inside])], ways, False)
            if len(poly) >= 3 and _area(poly) > SNAP * SNAP]
    else:
        off_parts = len(polys)
    forced_rects = [core] + throats + collars
    whole = polys       # the Cells before the forced rects cut them
    # Only the Core and Throats cut the Cells (their floor stays flat, ``add_relief``). A
    # collar takes the Cells it reaches whole (below), so its lines would only add vertices
    # whose short edges cap the floor's relief (hewn's raised rooms 0.097 to 0.091).
    for r in [core] + throats:
        cut = []
        for poly in polys:
            inside, outside = _clip(poly, r)
            cut += ([inside] if len(inside) >= 3 else []) + outside
        polys = cut

    # The Core's and Throats' corners stay where they are too, and a door's ends win over them
    # (``_weld`` takes the last): a cluster that kept a Cell's point 0.01 u off a Throat's
    # corner dropped the sliver between as a piece with no area, a slit of wall into the
    # Throat (S-411: kobold seed 44's room_8, "wall across throat").
    ends = [(x, y) for r in [core] + throats for x in (r[0], r[2]) for y in (r[1], r[3])]
    for side, c0, c1 in doors:
        if side in ("N", "S"):
            y = y1 if side == "N" else y0
            ends += [(c, y) for c in (c0, c1) if x0 <= c <= x1]
        else:
            x = x1 if side == "E" else x0
            ends += [(x, c) for c in (c0, c1) if y0 <= c <= y1]
    # The slots clear of all four of the Box's sides: a link's hole, and a Bridge's ceiling
    # slot where it stops short of the walls (not all run wall to wall).
    holes = [s for s in slots if x0 < s[0] and s[2] < x1 and y0 < s[1] and s[3] < y1]
    verts, cells = _weld(polys, ends, holes)
    pts = np.array(verts)
    cen = np.array([pts[c].mean(axis=0) for c in cells])
    areas = np.array([_area([verts[i] for i in c]) for c in cells])
    box_area = (x1 - x0) * (y1 - y0)
    edge_cells: Dict[Tuple[int, int], List[int]] = {}
    for k, c in enumerate(cells):
        for a, b in zip(c, c[1:] + c[:1]):
            edge_cells.setdefault((min(a, b), max(a, b)), []).append(k)
    neighbours: List[set] = [set() for _ in cells]
    shared: Dict[Tuple[int, int], float] = {}
    for (a, b), owners in edge_cells.items():
        for k in owners:
            neighbours[k].update(o for o in owners if o != k)
        if len(owners) == 2:
            pair = (min(owners), max(owners))
            shared[pair] = shared.get(pair, 0.0) + math.dist(verts[a], verts[b])
    # Cells sharing edges the gate walks through (``PASS_MIN``), for the stranded check below.
    passable: List[set] = [set() for _ in cells]
    for (a, b), length in shared.items():
        if length >= PASS_MIN:
            passable[a].add(b)
            passable[b].add(a)

    chosen = np.zeros(len(cells), bool)
    for r in [core] + throats:
        chosen |= ((cen[:, 0] >= r[0]) & (cen[:, 0] <= r[2]) & (cen[:, 1] >= r[1]) & (cen[:, 1] <= r[3]))

    if complex == "facet" or laid is not None:
        centres = [_Pt(c) for c in cen]
        chosen |= np.array([any(_in_convex(m, p) for m in middles) for p in centres])
    # A Cell the Core, a Throat or a collar reaches into is floor whole (S-355-Req-1): the
    # rest of it, left out, was a door-wide strip of floor to the door (2009 dramatic room_1's
    # N door, 67 u long, as tall as the room), a nub where a collar stood past the floor's
    # edge (its W door, 1.8 u into the Cross's empty corner), or a notch beside a Throat. A
    # facet room's corner cuts stop short of all of them (``_facet_cells``), so its corners
    # stay cut.
    owner = _owners(whole, cen)
    for r in collars:
        reached = [k for k, poly in enumerate(whole)
                   if len(_clip(poly, r)[0]) >= 3 and _area(_clip(poly, r)[0]) > SNAP]
        chosen |= np.isin(owner, reached)
    # A shape that must read keeps its pieces off the parts out (S-433): a Throat a hair past
    # a T's stem took the whole shoulder.
    chosen |= np.isin(owner, [k for k in np.unique(owner[chosen & (owner >= 0)]) if k < off_parts])

    wide = (x1 - x0) >= (y1 - y0)
    su, sv = parts_flip or (rng.choice((-1, 1)), rng.choice((-1, 1)))
    jitter = JITTER[complex]
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    # Each door's way to the Core is a second centre: Cells by it score by how far they lie
    # from it, on the scale of the Box's, so the room's floor grows out round it to its wall
    # and no door-wide strip of floor is left between the door and the room (S-355-Req-1).
    # A piece scores as the whole Cell it was cut from, and joins with the rest of it (``grow``):
    # the forced rects' lines cut a Cell into strips, and strips taken one by one left fins of
    # wall between them (2009 dramatic room_1, 4 and 12 u wide, as tall as the room).
    pieces: Dict[int, List[int]] = {}
    for k, o in enumerate(owner):
        if o >= 0:
            pieces.setdefault(int(o), []).append(k)
    reach = [math.inf] * len(cells)
    if door_ways:
        by_whole = [_rect_reach(door_ways, *np.mean(np.asarray(p), axis=0), hx, hy) for p in whole]
        reach = [by_whole[o] if o >= 0 else _rect_reach(door_ways, cx, cy, hx, hy)
                 for o, (cx, cy) in zip(owner, cen)]
    # The template's field orders the Cells: 0 on its parts' cores, about 1 at the Box's side.
    field_ = shape.field((cen[:, 0] - (x0 + x1) / 2) / hx, (cen[:, 1] - (y0 + y1) / 2) / hy,
                         laid or Placement.today(shape, wide, su, sv))
    # A slot's hair of floor (``_weld``) draws nothing, so it moves no other Cell's place in
    # the order; it lies in a Throat, floor from the start.
    noise = np.array([0.0 if a < 1e-2 and _inside_slot([verts[i] for i in c], holes) else rng.random()
                      for a, c in zip(areas, cells)])
    scores = (np.minimum(field_, np.asarray(reach, dtype=np.float64)) + jitter * noise).tolist()
    # A shape that must read takes no more floor than its parts cover (S-433): the style's
    # fill (0.7 to 0.9) grew a clover's pinches and a T's shoulders full. Never under the floor
    # and a hair (``READ_HAIR``), for the wander and the shave after it.
    if laid is not None:
        fill = FILL_FLOOR + READ_HAIR
    target = 0.0 if complex == "facet" else max(fill, FILL_FLOOR) * box_area
    seeds = chosen.copy()

    banned = np.zeros(len(cells), bool)    # fingers left out (below): growth leaves them

    def grow(links: List[set]) -> None:
        area = float(areas[chosen].sum())
        frontier = {n for k in np.nonzero(chosen)[0] for n in links[k] if not chosen[n] and not banned[n]}
        while area < target and frontier:
            k = min(frontier, key=lambda f: (scores[f], f))
            # The rest of its Cell joins with it, as far as ``links`` reach within the Cell.
            kin = set(pieces.get(int(owner[k]), ())) if owner[k] >= 0 else set()
            stack = [k]
            while stack:
                j = stack.pop()
                if chosen[j] or banned[j]:
                    continue
                frontier.discard(j)
                chosen[j] = True
                area += float(areas[j])
                frontier |= {n for n in links[j] if not chosen[n] and not banned[n]}
                stack += [n for n in links[j] if n in kin and not chosen[n]]

    grow(neighbours)
    # Growth can reach a Cell through a sliver no player fits through, stranding floor the
    # doors can't reach (zone-generator-cave task 6: "floor walled off"). Drop each pocket the
    # seeds don't reach through passable edges, if it's as big as the gate's, and grow on
    # passable edges alone. A room with no such pocket keeps its Cells exactly.
    reach, stack = set(np.nonzero(seeds)[0].tolist()), list(np.nonzero(seeds)[0].tolist())
    while stack:
        for n in passable[stack.pop()]:
            if chosen[n] and n not in reach:
                reach.add(n)
                stack.append(n)
    left = {int(k) for k in np.nonzero(chosen)[0] if k not in reach}
    stranded = []
    while left:     # by pocket: slivers under the gate's pocket size stay
        pocket, stack = {left.pop()}, []
        stack.extend(pocket)
        while stack:
            for n in neighbours[stack.pop()]:
                if n in left:
                    left.discard(n)
                    pocket.add(n)
                    stack.append(n)
        if float(areas[sorted(pocket)].sum()) >= STRANDED_POCKET:
            stranded += sorted(pocket)
    if stranded:
        chosen[stranded] = False
        grow(passable)

    # A slit of wall between floors: a Cell left out though floor holds most of its edge and
    # no body fits in it. Its two sides are a wall fin that can poke into a Throat
    # (step 39 task 1: outdoor dungeon seed 1020's room_1 kept a 0.17 u Cell from the Box's
    # side down to its W Throat, read as a wall across it). Fill it, until none is left.
    before = chosen.copy()      # the wall the wander's draws follow (``_wander`` order)
    _fill_slits(verts, cells, chosen, edge_cells)
    # A finger of floor no body fits in, its edge mostly wall, is a dead end no one walks:
    # leave it out and grow elsewhere (step 39 task 2), a few rounds at most.
    for _round in range(FINGER_ROUNDS):
        dropped = _drop_fingers(verts, cells, chosen, seeds, neighbours, edge_cells)
        if not dropped:
            break
        banned[dropped] = True
        grow(passable)
        _fill_slits(verts, cells, chosen, edge_cells)

    # Each door opens onto floor a corridor's width and a body more across (``DOOR_CLEAR_SHARE``),
    # all the way to the room's floor: where it doesn't, the Cells reaching into the door's way
    # (``_door_clear``) join whole (S-399-Req-1: a door by the Box's corner with a Cell left out
    # 20 u from the wall, under the 24 u its 18 u door needs). A room whose doors all have it
    # keeps its Cells exactly.
    clear_w = door_width * DOOR_CLEAR_SHARE
    # A sample more each side, so a disc that wide fits on the grid it's read on.
    clears = [_door_clear(box, d, core, clear_w * (1 + 2 * DOOR_CLEAR_RES)) for d in doors]
    for _round in range(DOOR_CLEAR_ROUNDS):
        unmet = _doors_unmet(verts, [cells[k] for k in np.nonzero(chosen)[0]], box, doors, clear_w)
        reached = {k for j in unmet for k in np.nonzero(~chosen)[0].tolist()
                   if _area(_clip([verts[i] for i in cells[k]], clears[j])[0] or [(0, 0)] * 3) > SNAP}
        if not reached:
            break
        whole_of = {int(owner[k]) for k in reached if owner[k] >= 0}
        chosen[sorted(reached)] = True
        chosen |= np.isin(owner, sorted(whole_of))
        _fill_slits(verts, cells, chosen, edge_cells)
    if parts_flip is not None:
        # A hewn room cut from its parts takes each piece the slit or door passes filled
        # whole (S-402-Req-1): a Throat's line cuts a piece off the floor across, past the
        # Throat's end, and the strip it left between the line and the Box's side stood a wall
        # a step in from a door's plane, a lip (a dog bone's E door: 2.2 u in along 4.3 u).
        # Fingers dropped above stay out. A tip filled takes nothing with it (``_mostly_filled``).
        filled = chosen & ~before & (owner >= 0)
        chosen |= np.isin(owner, _mostly_filled(whole, owner, filled, areas)) & ~banned

    # A pocket of Cells ringed by chosen ones is a hole; columns are step 9's.
    def holes_filled(chosen: np.ndarray) -> np.ndarray:
        outer = {k for owners in edge_cells.values() if len(owners) == 1 for k in owners if not chosen[k]}
        stack, seen = list(outer), set(outer)
        while stack:
            for n in neighbours[stack.pop()]:
                if not chosen[n] and n not in seen:
                    seen.add(n)
                    stack.append(n)
        return chosen | np.array([not chosen[k] and k not in seen for k in range(len(cells))])

    def wall_of(chosen: np.ndarray):
        keep = [cells[k] for k in np.nonzero(chosen)[0]]
        used = sorted({i for c in keep for i in c})
        remap = {old: new for new, old in enumerate(used)}
        keep = _close_holes([verts[i] for i in used], [[remap[i] for i in c] for c in keep], slots,
                            forced_rects)
        return keep, used, remap

    chosen = holes_filled(chosen)
    keep, used, remap = wall_of(chosen)
    if (before == chosen).all():
        order = None
    else:       # the wall as it stood before the slit and finger passes, in its own order
        b_keep, b_used, _ = wall_of(holes_filled(before))
        b_wall = sorted({b_used[i] for edge in _wall_edges(b_keep) for i in edge})
        order = [(verts[i], remap.get(i)) for i in b_wall]
    # Wandering walls scale down with a small room, or it loses too much of its floor.
    wobble = min(wobble, WOBBLE_SHARE * min(x1 - x0, y1 - y0))
    verts = [verts[i] for i in used]
    # Splitting edges moves a Cell's mean, so judge the fans again afterwards. Nor may the
    # wander pinch the floor: walls moved in from both sides can close a neck growth judged
    # passable (district races task 10: a 7.4 u neck wandered to 5.7 u, "floor walled off").
    # Nor may it take more than ``WANDER_TAKE`` of the Box off the floor asked for (step 95:
    # a small full room's walls all wander in from the Box's sides, 15% of its floor), nor
    # leave it under ``FILL_FLOOR`` (S-399-Req-1: a rough room asked 0.709 wandered to 0.631).
    least = max(fill - WANDER_TAKE, FILL_FLOOR) * box_area if complex != "facet" else 0.0
    if laid is not None and complex != "facet":
        # A shape that must read grows to the floor alone (above), so its wander keeps a hair
        # over it (``READ_HAIR``) for the shave after: a clover left at 0.650 shaved under.
        least = (FILL_FLOOR + READ_HAIR) * box_area
    if wobble > 0:
        verts, keep = _door_knees(verts, keep, box, doors)
        held = set(_doors_unmet(verts, keep, box, doors, clear_w))
    for scale in (1.0, 0.5, 0.25, 0.0):
        moved = _wander(verts, keep, forced_rects + pins, wobble * scale, rng, order)
        moved = _door_steps(verts, moved, keep, box, doors)
        if scale > 0.0 and wobble > 0:
            moved = _door_ways_back(verts, moved, keep, box, doors, clears, clear_w, held)
            if moved is None:
                continue
        final, final_cells = _split_long_edges(moved, keep)
        if not all(_fans_sound(final, c) for c in final_cells):
            continue
        if scale > 0.0 and _pinches(verts, moved, keep):
            continue
        if scale > 0.0 and sum(_area([moved[i] for i in c]) for c in keep) < least:
            continue
        # The wander narrows Cells too: leave out the fingers it made, then cut the spikes.
        final, final_cells = _trim(final, final_cells, forced_rects)
        # ``_door_steps`` read the wall before that cut: a tooth it left by a door, cut off,
        # can leave the wall a step in from the door's plane (S-388-Req-1). Wander less then.
        if scale > 0.0 and wobble > 0 and any(_lips(_on_box(final, box), final_cells, box, doors)):
            continue
        break
    else:       # unsound even unmoved: trimmed as it stands
        final, final_cells = _trim(final, final_cells, forced_rects)
    return Outline(verts=_on_box(final, box), cells=final_cells, core=core, throats=throats)


def _trim(verts: list, cells: List[List[int]], keep_still: List[Rect]) -> Tuple[list, list]:
    """A wandered Outline less the fingers the wander made and its spikes."""
    cells = _drop_final_fingers(verts, cells, keep_still)
    # The shave's cuts can leave a corner sharp enough to cut: cut it, and shave again.
    for _round in range(SHAVE_PASSES):
        verts, cells = _blunt_spikes(verts, cells, keep_still)
        shaved = _shave_fingers(verts, cells, keep_still)
        if shaved == (verts, cells):
            break
        verts, cells = shaved
    return verts, cells


def _on_box(verts: list, box: Rect) -> list:
    """Each vertex the rounding to ``PLACES`` left within half a place of a Box side, back on
    that side exactly (S-403-Req-1). A door's corridor ends its floor at the Box's side, the
    plane itself, so the room's floor edge there is the same number to the bit: rounded, the
    two left a gap of up to half a thousandth that the walk gate's line through a Transition
    could land in ("no floor through the frame", ogre 9 corr_8). Only a side's own vertices
    move, and none by more than the rounding moved it."""
    x0, y0, x1, y1 = box
    near = 0.5 * 10.0 ** -PLACES + 1e-9

    def on(v: float, lo: float, hi: float) -> float:
        return lo if abs(v - lo) <= near else hi if abs(v - hi) <= near else v

    return [(on(x, x0, x1), on(y, y0, y1)) for x, y in verts]


# ---------------------------------------------------------------------------
# Relief (step 8, Requirement 7)
# ---------------------------------------------------------------------------

MAX_GRADE = 0.45        # a floor's rise over run between vertices: about 24 degrees
CEILING_GRADE = 0.8     # a ceiling's, about 39 degrees: any steeper and it reads as wall
FLOOR_PEAK = 1.5        # how far (u) a floor's point inside a room may stand over its neighbours' plane
ROOF_PEAK = 3.0         # how far (u) a roof's point may hang under it, or on a wall past its neighbours


#: The steepest a floor fan's triangle may climb (rise over run, about 35 degrees). The mesh
#: fans each Cell from the mean of its corners, at their mean lift, so a thin fan triangle (a
#: corner nearly in line with the centre and the next corner) climbs far steeper than any of
#: its edges: up to a grade of 6 was seen. That face is no floor to the gate (40 degrees), so
#: its floor samples break along it while decor's 2 u grid reads one floor across it, and
#: Props shut the ways round (winding-tunnels task 5: warren gate failures "footprint_cut" and
#: "throat_narrow").
FAN_GRADE = 0.7
#: Halvings of a steep Cell's lifts before it is laid flat.
FAN_TRIES = 24


def _fan_grades(cells: List[List[int]], pts: np.ndarray, lift: np.ndarray) -> np.ndarray:
    """Each Cell's steepest fan triangle (rise over run), as the mesh fans it."""
    out = np.zeros(len(cells))
    for k, cell in enumerate(cells):
        p = pts[cell]
        z = lift[cell]
        c = p.mean(axis=0)
        cz = z.mean()
        a, b = p - c, np.roll(p, -1, axis=0) - c
        za, zb = z - cz, np.roll(z, -1) - cz
        det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
        gx = za * b[:, 1] - zb * a[:, 1]
        gy = zb * a[:, 0] - za * b[:, 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.where(np.abs(det) > 1e-12, np.hypot(gx, gy) / np.abs(det),
                         np.where(np.abs(za - zb) > 1e-9, np.inf, 0.0))
        out[k] = float(g.max()) if len(g) else 0.0
    return out


def _cap_fans(cells: List[List[int]], pts: np.ndarray, lift: np.ndarray, ea: np.ndarray,
              eb: np.ndarray, cap: np.ndarray) -> np.ndarray:
    """``lift`` lowered until no fan triangle climbs over ``FAN_GRADE``: a steep Cell's lifts
    halve (the edges relaxed again, since a lowered corner can steepen an edge beside it), and
    one still steep after ``FAN_TRIES`` lies flat. A floor only falls here, so it still never
    rises over a Slab. An Outline with no steep fan keeps its lifts exactly."""
    lift = lift.copy()
    for n in range(FAN_TRIES + 1):
        steep = np.nonzero(_fan_grades(cells, pts, lift) > FAN_GRADE)[0]
        if not len(steep):
            break
        for k in steep:
            if n == FAN_TRIES:
                lift[cells[k]] = 0.0
            else:
                lift[cells[k]] *= 0.5
        lift[lift < 0.01] = 0.0
        for _ in range(len(pts)):
            before = lift.copy()
            np.minimum.at(lift, ea, lift[eb] + cap)
            np.minimum.at(lift, eb, lift[ea] + cap)
            if np.array_equal(before, lift):
                break
    return lift


def _pull_lone_points(cells: List[List[int]], pts: np.ndarray, values: np.ndarray, peak: float,
                      hold_walls: bool) -> np.ndarray:
    """``values`` (a floor's rise or a roof's fall at each point) with no point standing alone.
    A point inside the room (each of its edges shared by two Cells) may pass the plane that
    fits its neighbours best, read at the point itself, by ``peak`` at most; a plain slope
    lies on that plane and keeps its shape. A point on a wall is left as it is, unless
    ``hold_walls``: it may then pass its greatest neighbour by ``peak`` at most. Values only
    fall."""
    shared: dict = {}
    for cell in cells:
        for a, b in zip(cell, cell[1:] + cell[:1]):
            shared[(min(a, b), max(a, b))] = shared.get((min(a, b), max(a, b)), 0) + 1
    neighbours: dict = {}
    on_wall = set()
    for (a, b), count in shared.items():
        neighbours.setdefault(a, []).append(b)
        neighbours.setdefault(b, []).append(a)
        if count == 1:
            on_wall.update((a, b))
    pulled = values.copy()
    for point, around in sorted(neighbours.items()):
        if point in on_wall:
            if hold_walls:
                pulled[point] = min(pulled[point], pulled[around].max() + peak)
            continue
        # A plane z = a x + b y + c about the point, so c is its height there. Fewer than
        # three neighbours, or all of them in one line, make no plane: take their mean.
        offsets = np.column_stack([pts[around] - pts[point], np.ones(len(around))])
        level, _, rank, _ = np.linalg.lstsq(offsets, pulled[around], rcond=None)
        height = level[2] if rank == 3 else pulled[around].mean()
        if pulled[point] > height + peak + 1e-6:
            pulled[point] = max(height + peak, 0.0)
    return pulled


def _noise_01(pts: np.ndarray, scale: float, seed: int) -> np.ndarray:
    """Smooth noise over the plan, 0 to 1 (the lower half of the noise reads as flat)."""
    z = np.zeros(len(pts), dtype=np.float32)
    return np.clip(_value_noise_3d(pts[:, 0] / scale, pts[:, 1] / scale, z, seed) * 2.0, 0.0, 1.0)


#: A dome's fall (``add_relief``'s ``dome``) runs from the walls in to this share of the
#: room's deepest point from them, its roof at full height over the room's middle beyond: the
#: middle third step 394's "domed" reads (headroom there over that by the walls).
DOME_REACH = 0.66


def _wall_distance(outline: Outline, pts: np.ndarray) -> np.ndarray:
    """Each point's distance in plan to the Outline's nearest wall edge."""
    segs = [(outline.verts[a], outline.verts[b]) for loop in outline.wall_loops()
            for a, b in zip(loop, loop[1:] + loop[:1])]
    if not segs:
        return np.zeros(len(pts))
    a = np.array([s[0] for s in segs], dtype=np.float64)
    ab = np.array([s[1] for s in segs], dtype=np.float64) - a
    ap = pts[:, None, :] - a[None]
    t = np.clip((ap * ab[None]).sum(2) / np.maximum((ab * ab).sum(1), 1e-12)[None], 0.0, 1.0)
    d = np.hypot(*(ap - t[:, :, None] * ab[None]).transpose(2, 0, 1))
    return d.min(axis=1)


#: Roof variety step 429 (S-429-Req-1): a shaped fall's share of its depth that leans to one
#: side (the rest falls to the room's ends), and the share of the ends' fall along the room's
#: long axis (the rest across it). Stock Guk's and Chardok's rooms, fitted in their own axes:
#: a plane takes about 0.3 of the roof's variance and the bowl to the ends about 0.3 more, the
#: long axis's curve twice the cross axis's (Chardok -0.31 and -0.17, Upper Guk -0.33 and -0.26).
#: These values build that fit once the doors hold the roof up (step 429's commit).
SHAPE_LEAN = 0.7
SHAPE_LONG = 0.8
#: The shape's stretch: where the plain shape is under the first the roof stays at full height
#: (stock's p90 is its top), and past the second it lies at the full fall.
SHAPE_SPAN = (0.1, 0.8)


def _room_axes(outline: Outline, pts: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Each point in the room's own frame, ``(u, v)``: u along its long axis and v across, from
    its floor's middle (Cells weighted by area), each scaled so the farthest point is at 1."""
    cen, area = [], []
    for cell in outline.cells:
        p = pts[cell]
        q = np.roll(p, -1, axis=0)
        cross = p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]
        a = cross.sum() / 2.0
        if abs(a) < 1e-9:
            continue
        cen.append(((p + q) * cross[:, None]).sum(0) / (6.0 * a))
        area.append(abs(a))
    if not area:
        cen, area = [pts.mean(0)], [1.0]
    c = np.array(cen)
    w = np.array(area) / sum(area)
    mid = (c * w[:, None]).sum(0)
    d = c - mid
    cov = (d * w[:, None]).T @ d
    _ev, evec = np.linalg.eigh(cov)
    loc = (pts - mid) @ evec[:, ::-1]
    half = np.maximum(np.abs(loc).max(0), 1e-6)
    return loc[:, 0] / half[0], loc[:, 1] / half[1]


def shaped_fall(outline: Outline, pts: np.ndarray, lean: float) -> np.ndarray:
    """A roof's fall over each point, 0 to 1, in stock's shape (S-429-Req-1): highest near the
    room's middle, falling smoothly to its ends (``SHAPE_LONG`` of it along the long axis) and
    leaning down toward one side, the way ``lean`` (radians) points in the room's own frame
    (``SHAPE_LEAN`` of the fall), stretched by ``SHAPE_SPAN``. A quadratic and a plane, read at
    the Outline's own vertices: no vertex is added, and nothing in it steps."""
    u, v = _room_axes(outline, pts)
    side = (1.0 + math.cos(lean) * u + math.sin(lean) * v) / 2.0
    ends = SHAPE_LONG * u * u + (1.0 - SHAPE_LONG) * v * v
    f = SHAPE_LEAN * side + (1.0 - SHAPE_LEAN) * ends
    top, full = SHAPE_SPAN
    return np.clip((f - top) / (full - top), 0.0, 1.0)


def ceiling_keeps(box: Rect, doors: Sequence[Door], slots: Sequence[Rect]) -> List[Rect]:
    """Where a shaped fall's ceiling stays at full height (S-429-Req-2): each door's collar
    (``_door_collar``: the door, ``DOOR_COLLAR`` past each end and as deep in), so the lintel
    meets the roof and the roof climbs from there to the doorway; and each Bridge's slot whole,
    so its shaft meets the roof. The rest of a door's way to the Core falls with the room."""
    return [_door_collar(box, door) for door in doors] + [tuple(s) for s in slots]


#: A race's varied roof (S-406 task 6): the share of the room's own noise, from its lowest,
#: under which the roof stays at full height; above it, the roof falls over the rest of the
#: room's range.
RACE_FLAT = 0.4


def _spread_fall(pts: np.ndarray, scale: float, seed: int, level: float, full: float = 1.0) -> np.ndarray:
    """A roof's fall over each point, 0 to 1, from the noise spread over the room's own range,
    so every room's roof comes down however little the noise moves across it (the plain
    ``_noise_01`` can lay a whole small room level). ``level`` and ``full`` are shares of the
    room's points: the noise's lowest ``level`` stay at full height, those above its ``full``
    share hang at the whole fall (1: only the highest), and one slope joins the two."""
    z = np.zeros(len(pts), dtype=np.float32)
    n = _value_noise_3d(pts[:, 0] / scale, pts[:, 1] / scale, z, seed).astype(np.float64)
    low = float(np.quantile(n, level))
    high = float(np.quantile(n, full))
    return np.clip((n - low) / max(high - low, 1e-6), 0.0, 1.0)


def add_relief(outline: Outline, height: float, floor_rise: float, ceiling_fall: float,
               min_head: float, scale: float, rng: random.Random, dome: float = 0.0,
               lean: Optional[float] = None, keep: Sequence[Rect] = (),
               race_roof: bool = False, roof_levels: Optional[Tuple[float, float]] = None,
               roof_scale: Optional[float] = None) -> None:
    """Set the Outline's ``lift`` and ``drop``. A floor only rises and a ceiling only
    falls, so a stacked room's Slab stands. Floors stay at their height in the Core
    (the spawn stands there) and every Throat; ceilings stay in Throats, so lintels and
    Bridge shafts meet them. No edge climbs over ``MAX_GRADE``, so the walk gate passes
    the first time rather than on a retry. Headroom stays at least ``min_head``.

    ``dome`` (u; door width and ceiling step 406, S-406-Req-2): the ceiling also falls this
    far at the walls, less with the distance in, none past ``DOME_REACH`` of the way to the
    room's deepest point: a roof higher over its middle. 0 (every room but a domed race's)
    draws nothing more.

    ``lean`` (roof variety step 429, S-429-Req-1): the ceiling falls ``ceiling_fall`` in
    stock's shape (``shaped_fall``) in place of the noise's rises and falls, and stays up only
    over ``keep`` (``ceiling_keeps``: the doors and the Bridges' slots) in place of every
    Throat. None (every room but a froglok's or a sarnak's) keeps the noise and every Throat's
    full height.

    ``race_roof`` (S-406 task 6): a race's roof (a varied fall or a dome) stays up only over
    ``keep``, as a shaped fall does, not over every Throat, which held up nearly half of a small
    room's roof; and a varied fall with no ``lean`` spreads over the room's own noise
    (``_spread_fall``). False (every other room) draws as before.

    ``roof_levels`` (S-505-Req-1): a style whose roof comes down over part of every room
    (``_spread_fall``'s ``level`` and ``full``), its rises and falls ``roof_scale`` u apart
    (``scale`` unless given). None keeps the plain noise; a race's or a shaped roof is its own."""
    if floor_rise <= 0 and ceiling_fall <= 0 and dome <= 0:
        return
    pts = np.array(outline.verts, dtype=np.float64)

    def within(rects: List[Rect]) -> np.ndarray:
        # SNAP, as the mesh merged by: two Throats whose edges differ by less share a
        # vertex, which must count as in both.
        mask = np.zeros(len(pts), bool)
        for r in rects:
            mask |= (pts[:, 0] >= r[0] - SNAP) & (pts[:, 0] <= r[2] + SNAP) & \
                    (pts[:, 1] >= r[1] - SNAP) & (pts[:, 1] <= r[3] + SNAP)
        return mask

    in_throat = within(outline.throats)
    lift = _noise_01(pts, scale, rng.randrange(1 << 30)).astype(np.float64) * floor_rise
    lift[in_throat | within([outline.core])] = 0.0
    drop_seed = rng.randrange(1 << 30)
    drop = _noise_01(pts, scale, drop_seed).astype(np.float64) * ceiling_fall
    pinned = in_throat
    if race_roof:
        pinned = within(list(keep))
        if lean is None and dome <= 0:
            drop = _spread_fall(pts, scale, drop_seed, RACE_FLAT) * ceiling_fall
    elif roof_levels is not None and lean is None:
        drop = _spread_fall(pts, roof_scale or scale, drop_seed, *roof_levels) * ceiling_fall
        # A door's mouth flares past its Throat and its collar, to the next wall vertex.
        pinned = in_throat | within([(x0 - DOOR_STEP, y0 - DOOR_STEP, x1 + DOOR_STEP, y1 + DOOR_STEP)
                                     for x0, y0, x1, y1 in keep])
    if lean is not None:
        drop = shaped_fall(outline, pts, lean) * ceiling_fall
        pinned = within(list(keep))
    if dome > 0:
        dist = _wall_distance(outline, pts)
        reach = max(DOME_REACH * float(dist.max()), 1e-6)
        drop += dome * np.clip(1.0 - dist / reach, 0.0, 1.0)
    drop[pinned] = 0.0

    # The steepest a floor may climb, along each edge of the mesh: relax to the bound. A point
    # that still stands alone over its neighbours is pulled back, which can leave an edge
    # beside it too steep, so the two take turns until nothing moves.
    edges = {(min(a, b), max(a, b)) for c in outline.cells for a, b in zip(c, c[1:] + c[:1])}
    ea = np.array([e[0] for e in edges], dtype=np.int64)
    eb = np.array([e[1] for e in edges], dtype=np.int64)
    cap = np.hypot(*(pts[ea] - pts[eb]).T) * MAX_GRADE
    ceiling_cap = cap / MAX_GRADE * CEILING_GRADE
    for values, limit, peak, hold_walls in ((lift, cap, FLOOR_PEAK, False),
                                            (drop, ceiling_cap, ROOF_PEAK, True)):
        while True:
            for _ in range(len(pts)):
                before = values.copy()
                np.minimum.at(values, ea, values[eb] + limit)
                np.minimum.at(values, eb, values[ea] + limit)
                if np.array_equal(before, values):
                    break
            pulled = _pull_lone_points(outline.cells, pts, values, peak, hold_walls)
            if np.array_equal(pulled, values):
                break
            values[:] = pulled

    if lift.any():
        lift = _cap_fans(outline.cells, pts, lift, ea, eb, cap)

    drop = np.minimum(drop, np.maximum(0.0, height - lift - min_head))
    outline.lift = [round(float(v), PLACES) for v in lift]
    outline.drop = [round(float(v), PLACES) for v in drop]

