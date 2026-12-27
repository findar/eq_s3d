"""
generators/mapgeom.py
---------------------
Outline extractor and depth bands: the walls and ledges of the walkable floor,
traced from the built TER mesh and the safe point (M2, roadmap step 1b).

The outline is the Floor_Boundary of the Floor_Region: the points on edges of
floor faces where the floor ends. A point is on it when the XY point a short
probe outside the face, across that edge, lies inside no Floor_Region face whose
plane height there is within the agent's step-up of the point. Welded seams,
T-junctions and overlapping corridor ends are therefore not boundary, and the
test is exact: each covering triangle contributes one closed interval of the
edge (Liang-Barsky against its three half-planes, trimmed by two linear height
conditions), so there is no sampling and no raster in the coverage.

Interior welded edges (an edge used by exactly one other region face lying on
its other side) are cancelled vectorised before any geometric test, so on a
terrain only the perimeter reaches the per-edge loop (design finding 6).

Design reference: ``docs/pillars/P-4-true-layout/slices/S-1b-true-layout-artifacts/design.md``
("Outline extractor", "Depth bands", Algorithms, Decisions 1-3 and 7).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from analyzer.traverse import (
    AgentModel,
    WalkSurface,
    build_walk_surface,
    flood_reachable,
    seed_face_for,
)
from core.ter import FLAG_PASSABLE, TerFile

FLOOR_COS = math.cos(math.radians(40.0))      # = AgentModel().min_up_normal
WELD = 0.01                                   # vertex weld grid (u)
PROBE = 0.05                                  # outward probe distance (<= 0.1 by definition)
COLLINEAR_EPS = 0.02                          # max deviation when merging collinear runs
STACK_GAP = 12.0                              # 2 x player height
MAX_BANDS = 4
BAND_CELL = 8.0                               # depth-band raster cell (u)
MIN_SEGMENT = 0.01                            # shortest emitted segment (u)

# Output coordinates are rounded to this grid so the result depends on the
# coordinates alone, not on the ULP noise of the face/vertex order (Req 1.8).
_OUT_DECIMALS = 6
_EPS = 1e-9
# Height slack on the step-up test so a step of exactly ``max_step_up`` is not
# decided by the rounding of a plane evaluation.
_Z_TOL = 1e-6


class EmptyFloorRegion(Exception):
    """No Floor_Face is reachable from the safe point (or none exists)."""


# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------

Point3 = Tuple[float, float, float]


@dataclass(frozen=True)
class Polyline:
    points: Tuple[Point3, ...]   # world coords, >= 2, consecutive >= 0.01 u apart
    kind: str                    # "wall" | "ledge"
    band: int                    # DepthBand.index

    def __post_init__(self) -> None:
        if self.kind not in ("wall", "ledge"):
            raise ValueError(f"Polyline kind must be 'wall' or 'ledge', not {self.kind!r}")
        if len(self.points) < 2:
            raise ValueError("Polyline needs at least 2 points")
        for p, q in zip(self.points, self.points[1:]):
            if math.dist(p, q) < MIN_SEGMENT:
                raise ValueError(f"Polyline points {p} and {q} are closer than {MIN_SEGMENT}")

    @property
    def length(self) -> float:
        return sum(math.dist(p, q) for p, q in zip(self.points, self.points[1:]))


@dataclass(frozen=True)
class DepthBand:
    index: int            # 0 = Main_Band; others in ascending median floor Z order
    z_lo: float           # band height range (-inf/+inf at the ends)
    z_hi: float
    median_z: float       # area-weighted median floor Z of the band
    role: str             # "main" | "above" | "below"
    offset: int           # signed rank from the Main_Band (colour key)

    def contains(self, z: float) -> bool:
        """Half-open membership ``z_lo <= z < z_hi`` used to assign pieces."""
        return self.z_lo <= z < self.z_hi


@dataclass(frozen=True)
class OutlineSet:
    polylines: Tuple[Polyline, ...]
    bands: Tuple[DepthBand, ...]          # 1..4
    bounds: Tuple[float, float, float, float, float, float]   # Floor_Region bbox
    seed_face: int
    reachable_only: bool


@dataclass(frozen=True)
class FloorSet:
    """The Floor_Region as triangles: ``tris`` is (N, 3, 3) world positions."""
    tris: np.ndarray


def with_solids(outline: OutlineSet, spec) -> OutlineSet:
    """The outline plus a wall loop round each free-standing solid (step 9). A solid stands on
    unbroken floor, so the floor's edge never finds it; a dais's edge is found already."""
    from .shapes.pillars import foot_of
    extra = []
    for room in spec.rooms:
        band = next((b.index for b in outline.bands if b.contains(room.floor_z)), outline.bands[0].index)
        for feat in room.features:
            if feat.kind == "dais":
                continue
            pts = tuple((float(x), float(y), room.floor_z) for x, y in foot_of(feat))
            extra.append(Polyline(pts + pts[:1], "wall", band))
    if not extra:
        return outline
    return replace(outline, polylines=tuple(outline.polylines) + tuple(extra))


# ---------------------------------------------------------------------------
# Mesh arrays
# ---------------------------------------------------------------------------

def _arrays(ter: TerFile) -> Tuple[np.ndarray, np.ndarray]:
    """The TER's vertices (V, 3) and faces (F, 3), read as whole columns
    (``TerFile.column``): no Python object per vertex or polygon."""
    V = np.stack([ter.column(c) for c in ("x", "y", "z")], axis=1).reshape(-1, 3)
    F = np.stack([ter.column(c) for c in ("v1", "v2", "v3")], axis=1).reshape(-1, 3)
    return V, F


def _floor_mask(ter: TerFile, V: np.ndarray, F: np.ndarray) -> np.ndarray:
    if len(F) == 0:
        return np.zeros(0, bool)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    n = np.cross(b - a, c - a)
    ln = np.linalg.norm(n, axis=1)
    ok = ln > 1e-9
    nz = np.zeros(len(F))
    nz[ok] = n[ok, 2] / ln[ok]
    passable = (ter.column("flags") & FLAG_PASSABLE) != 0
    # Signed rule (Decision 1): a face pointing DOWN (a box ceiling) is never
    # floor, whatever its |n_z|. Passable faces are walked through, not on.
    return ok & (nz >= FLOOR_COS) & ~passable


def floor_faces(ter: TerFile) -> np.ndarray:
    """Bool mask of Floor_Faces: signed unit normal ``n_z >= cos 40 deg``.

    Non-collidable (``FLAG_PASSABLE``) faces are excluded, as the walk surface
    excludes them: the client walks through them.
    """
    V, F = _arrays(ter)
    return _floor_mask(ter, V, F)


def _lexsorted_tris(T: np.ndarray) -> np.ndarray:
    """Each triangle's vertices in lexicographic (x, y, z) order, then turned
    counter-clockwise in XY. Makes every per-triangle computation independent of
    the face's vertex order (Req 1.8)."""
    out = T.copy()
    # Sort the 3 vertices of each triangle: a 3-element sorting network on
    # (x, y, z) tuples, vectorised.
    def _less(p, q):
        return ((p[:, 0] < q[:, 0])
                | ((p[:, 0] == q[:, 0]) & (p[:, 1] < q[:, 1]))
                | ((p[:, 0] == q[:, 0]) & (p[:, 1] == q[:, 1]) & (p[:, 2] < q[:, 2])))

    def _cswap(i, j):
        sw = _less(out[:, j], out[:, i])
        tmp = out[sw, i].copy()
        out[sw, i] = out[sw, j]
        out[sw, j] = tmp

    _cswap(0, 1)
    _cswap(1, 2)
    _cswap(0, 1)
    e1 = out[:, 1, :2] - out[:, 0, :2]
    e2 = out[:, 2, :2] - out[:, 0, :2]
    cw = (e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) < 0
    tmp = out[cw, 1].copy()
    out[cw, 1] = out[cw, 2]
    out[cw, 2] = tmp
    return out


# ---------------------------------------------------------------------------
# Step 2: weld + vectorised interior-edge cancellation
# ---------------------------------------------------------------------------

def _candidate_edges(V: np.ndarray, F: np.ndarray, region: np.ndarray):
    """Region face edges that are NOT a welded interior seam.

    Returns ``(face, a, b, c)`` vertex-index arrays: the edge ``a-b`` of
    ``face`` and its third vertex ``c``.
    """
    q = np.round(V / WELD).astype(np.int64)
    _, W = np.unique(q, axis=0, return_inverse=True)
    W = W.reshape(-1)
    R = np.nonzero(region)[0]
    FR = F[R]
    ea = FR[:, [0, 1, 2]].reshape(-1)
    eb = FR[:, [1, 2, 0]].reshape(-1)
    ec = FR[:, [2, 0, 1]].reshape(-1)
    ef = np.repeat(R, 3)
    wa, wb = W[ea], W[eb]
    keep = wa != wb                                  # drop sub-weld edges
    ea, eb, ec, ef, wa, wb = ea[keep], eb[keep], ec[keep], ef[keep], wa[keep], wb[keep]
    if len(ea) == 0:
        return ef, ea, eb, ec

    # Orient each edge by welded id so both faces of a seam see one direction,
    # then the third vertex's side of it (XY cross sign).
    swap = wa > wb
    lo_v = np.where(swap, eb, ea)
    hi_v = np.where(swap, ea, eb)
    P, Q, C = V[lo_v], V[hi_v], V[ec]
    side = np.sign((Q[:, 0] - P[:, 0]) * (C[:, 1] - P[:, 1])
                   - (Q[:, 1] - P[:, 1]) * (C[:, 0] - P[:, 0]))
    nW = int(W.max()) + 1
    key = np.minimum(wa, wb) * nW + np.maximum(wa, wb)
    order = np.argsort(key, kind="stable")
    sk = key[order]
    # A seam is interior when floor lies on both sides of it. Usually that is two faces, but
    # stacked copies of a floor (coincident duplicate faces) share it among more: cancel every
    # edge of a welded edge whose faces sit on both sides. Counting only pairs left such a
    # diagonal as a candidate, and its probe overshooting the slab's corner made a stray
    # ledge whose length depended on the face order.
    _, grp = np.unique(sk, return_inverse=True)
    grp = grp.reshape(-1)
    s_sorted = side[order]
    has_pos = np.zeros(int(grp.max()) + 1, bool)
    has_neg = np.zeros_like(has_pos)
    np.logical_or.at(has_pos, grp, s_sorted > 0)
    np.logical_or.at(has_neg, grp, s_sorted < 0)
    interior = has_pos[grp] & has_neg[grp]
    cancel = np.zeros(len(ea), bool)
    cancel[order[interior]] = True
    k = ~cancel
    return ef[k], ea[k], eb[k], ec[k]


# ---------------------------------------------------------------------------
# Step 3: exact interval coverage
# ---------------------------------------------------------------------------

#: Cell of the XY bin that finds the boxes that may overlap (u). Any size gives the same
#: pairs; this one keeps both the cells per box and the boxes per cell few.
PAIR_CELL = 32.0


def _cell_pairs(amin: np.ndarray, amax: np.ndarray, bmin: np.ndarray, bmax: np.ndarray,
                cell: float = PAIR_CELL) -> Tuple[np.ndarray, np.ndarray]:
    """Every ``(i, j)`` whose XY boxes ``a[i]`` and ``b[j]`` share a ``cell`` bin, sorted by
    ``i`` then ``j``, each once: a superset of the pairs whose closed boxes overlap (two
    boxes that overlap on an axis cover a common bin on it). The callers apply their own
    exact test to these, so they keep the pairs, in the order, that the test over every
    pair kept (step 35 task 14: it was every edge against every triangle)."""
    none = np.zeros(0, np.int64)
    if len(amin) == 0 or len(bmin) == 0:
        return none, none
    amin, amax = amin[:, :2], amax[:, :2]
    bmin, bmax = bmin[:, :2], bmax[:, :2]
    base = np.floor(np.minimum(amin.min(axis=0), bmin.min(axis=0)) / cell).astype(np.int64)
    top = np.floor(np.maximum(amax.max(axis=0), bmax.max(axis=0)) / cell).astype(np.int64)
    width = int(top[1] - base[1] + 1)

    def binned(mn, mx):
        c0 = np.floor(mn / cell).astype(np.int64) - base
        c1 = np.floor(mx / cell).astype(np.int64) - base
        nx = c1[:, 0] - c0[:, 0] + 1
        ny = c1[:, 1] - c0[:, 1] + 1
        cnt = nx * ny
        idx = np.repeat(np.arange(len(mn), dtype=np.int64), cnt)
        k = np.arange(int(cnt.sum()), dtype=np.int64) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        return idx, (c0[idx, 0] + k // ny[idx]) * width + (c0[idx, 1] + k % ny[idx]), c0

    ai, ac, a0 = binned(amin, amax)
    bi, bc, b0 = binned(bmin, bmax)
    order = np.argsort(bc, kind="stable")
    sbc = bc[order]
    s = np.searchsorted(sbc, ac, side="left")
    m = np.searchsorted(sbc, ac, side="right") - s
    if int(m.sum()) == 0:
        return none, none
    pa = np.repeat(ai, m)
    at = np.repeat(ac, m)
    off = np.arange(int(m.sum()), dtype=np.int64) - np.repeat(np.cumsum(m) - m, m)
    pb = bi[order[np.repeat(s, m) + off]]
    # Each pair once, from the first bin the two boxes share (the larger of their first
    # bins on each axis), instead of every shared bin then ``np.unique`` (step 56 task 1):
    # the same pairs, sorted the same.
    first = (np.maximum(a0[pa, 0], b0[pb, 0]) * width + np.maximum(a0[pa, 1], b0[pb, 1]))
    key = np.sort(pa[at == first] * np.int64(len(bmin)) + pb[at == first])
    return key // len(bmin), key % len(bmin)


def _lex_less_rows(P: np.ndarray, Q: np.ndarray) -> np.ndarray:
    return ((P[:, 0] < Q[:, 0])
            | ((P[:, 0] == Q[:, 0]) & (P[:, 1] < Q[:, 1]))
            | ((P[:, 0] == Q[:, 0]) & (P[:, 1] == Q[:, 1]) & (P[:, 2] < Q[:, 2])))


def _coverage_intervals(A, B, out, Tg, step):
    """Closed ``t`` interval per (edge, triangle) pair where the probe
    ``A + t(B - A) + PROBE*out`` lies in triangle ``Tg``'s XY closure with the
    triangle's plane within ``step`` of the edge height. Arrays are aligned
    pair-wise; returns ``(lo, hi)`` with ``lo > hi`` meaning empty."""
    P0 = A[:, :2] + PROBE * out
    D = B[:, :2] - A[:, :2]
    n = len(A)
    lo = np.zeros(n)
    hi = np.ones(n)
    empty = np.zeros(n, bool)

    def _apply(alpha, beta):
        nonlocal lo, hi, empty
        scale = np.maximum(1.0, np.abs(alpha) + np.abs(beta))
        tol = 1e-12 * scale
        pos = beta > tol
        neg = beta < -tol
        zer = ~(pos | neg)
        with np.errstate(divide="ignore", invalid="ignore"):
            r = -alpha / np.where(zer, 1.0, beta)
        lo = np.where(pos, np.maximum(lo, r), lo)
        hi = np.where(neg, np.minimum(hi, r), hi)
        empty |= zer & (alpha < -tol)

    for i, j in ((0, 1), (1, 2), (2, 0)):
        Ti = Tg[:, i, :2]
        E = Tg[:, j, :2] - Ti
        R0 = P0 - Ti
        alpha = E[:, 0] * R0[:, 1] - E[:, 1] * R0[:, 0]
        beta = E[:, 0] * D[:, 1] - E[:, 1] * D[:, 0]
        _apply(alpha, beta)

    # Plane height of Tg along the probe, minus the edge height: h0 + h1*t.
    T0 = Tg[:, 0]
    nrm = np.cross(Tg[:, 1] - T0, Tg[:, 2] - T0)
    gx = -nrm[:, 0] / nrm[:, 2]
    gy = -nrm[:, 1] / nrm[:, 2]
    h0 = T0[:, 2] + gx * (P0[:, 0] - T0[:, 0]) + gy * (P0[:, 1] - T0[:, 1]) - A[:, 2]
    h1 = gx * D[:, 0] + gy * D[:, 1] - (B[:, 2] - A[:, 2])
    _apply(step - h0, -h1)
    _apply(step + h0, h1)
    lo = np.where(empty, 1.0, lo)
    hi = np.where(empty, 0.0, hi)
    return lo, hi


def _boundary_pieces(V, F, region, step) -> List[Tuple[np.ndarray, np.ndarray]]:
    """The Floor_Boundary as 3D segments ``(P, Q)`` (exact, unmerged)."""
    ef, ea, eb, ec = _candidate_edges(V, F, region)
    if len(ef) == 0:
        return []
    A, B, C = V[ea], V[eb], V[ec]
    # Canonical edge direction: lexicographically smaller endpoint first.
    sw = _lex_less_rows(B, A)
    A, B = np.where(sw[:, None], B, A), np.where(sw[:, None], A, B)
    d = B[:, :2] - A[:, :2]
    out = np.stack([d[:, 1], -d[:, 0]], axis=1)
    ln = np.linalg.norm(out, axis=1)
    good = ln > 1e-12
    A, B, C, ef, out, ln = A[good], B[good], C[good], ef[good], out[good], ln[good]
    out = out / ln[:, None]
    flip = ((C[:, 0] - A[:, 0]) * out[:, 0] + (C[:, 1] - A[:, 1]) * out[:, 1]) > 0
    out[flip] *= -1.0

    R = np.nonzero(region)[0]
    Tg_all = _lexsorted_tris(V[F[R]])
    gmin = Tg_all[:, :, :2].min(axis=1)
    gmax = Tg_all[:, :, :2].max(axis=1)
    P0 = A[:, :2] + PROBE * out
    P1 = B[:, :2] + PROBE * out
    pmin = np.minimum(P0, P1) - 1e-9
    pmax = np.maximum(P0, P1) + 1e-9

    # The (edge, triangle) pairs whose boxes overlap, edge then triangle in order: from
    # the pairs that share a bin, not every edge against every triangle.
    pe, pg = _cell_pairs(pmin, pmax, gmin, gmax)
    hit = ((gmin[pg, 0] <= pmax[pe, 0]) & (gmax[pg, 0] >= pmin[pe, 0])
           & (gmin[pg, 1] <= pmax[pe, 1]) & (gmax[pg, 1] >= pmin[pe, 1]))
    pe, pg = pe[hit], pg[hit]
    own = R[pg] == ef[pe]
    pe, pg = pe[~own], pg[~own]
    lo, hi = _coverage_intervals(A[pe], B[pe], out[pe], Tg_all[pg], step)
    keep = hi > lo
    pe, lo, hi = pe[keep], lo[keep], hi[keep]
    order = np.lexsort((lo, pe))
    pe, lo, hi = pe[order], lo[order], hi[order]
    starts = np.searchsorted(pe, np.arange(len(A)), side="left")
    ends = np.searchsorted(pe, np.arange(len(A)), side="right")

    pieces: List[Tuple[np.ndarray, np.ndarray]] = []
    elen = np.linalg.norm(B - A, axis=1)
    for k in range(len(A)):
        free: List[Tuple[float, float]] = []
        cur = 0.0
        for j in range(starts[k], ends[k]):
            if lo[j] > cur:
                free.append((cur, float(lo[j])))
            cur = max(cur, float(hi[j]))
            if cur >= 1.0:
                break
        if cur < 1.0:
            free.append((cur, 1.0))
        for t0, t1 in free:
            if (t1 - t0) * elen[k] <= _EPS:
                continue
            P = A[k] + t0 * (B[k] - A[k]) if t0 > 0.0 else A[k].copy()
            Q = A[k] + t1 * (B[k] - A[k]) if t1 < 1.0 else B[k].copy()
            pieces.append((P, Q))
    return pieces


# ---------------------------------------------------------------------------
# Supporting-line grouping (dedupe overlapping collinear pieces)
# ---------------------------------------------------------------------------

def _line_key(P: np.ndarray, Q: np.ndarray):
    d = Q - P
    d = d / np.linalg.norm(d)
    off = P - np.dot(P, d) * d
    return (tuple(np.round(d * 1e4).astype(np.int64).tolist()),
            tuple(np.round(off / WELD).astype(np.int64).tolist())), d


#: Two angled lines' directions this close (cosine) can be one supporting line.
_FOLD_COS = math.cos(math.radians(1.0))


def _fold_angled_lines(groups: Dict[tuple, list]) -> Dict[tuple, List[tuple]]:
    """Each kept line key with the keys folded into it: an angled line (a winding tunnel's
    wall, a ramp's side) whose pieces keyed apart. Its ends are float32 in the TER, so its
    pieces' directions and offsets differ by noise that ``_line_key`` can round apart; a key
    is folded into an earlier one when it runs within 1 degree of it and every end of its
    pieces lies within WELD of that line. An axis-aligned line keys exactly (its ends share
    the coordinate across it), so it is never folded and keeps its own key."""
    kept: Dict[tuple, List[tuple]] = {}
    # The lines so far, as arrays grown in place (step 56 task 1): ``D[:n]`` is the array
    # of their directions that was rebuilt from a list for every key.
    D = np.zeros((16, 3))
    LP = np.zeros((16, 3))
    n = 0
    lines_k: List[tuple] = []
    for key in sorted(groups):
        kept[key] = [key]
        if sum(1 for c in key[0] if c != 0) < 2:
            continue
        d = np.array(key[0], float)
        d /= np.linalg.norm(d)
        ends = np.array([p for P, Q in groups[key] for p in (P, Q)], float)
        home = None
        if n:
            near = np.nonzero(np.abs(D[:n] @ d) >= _FOLD_COS)[0]
            if len(near):
                near = near[_may_hold(ends, LP[near], D[near])]
            for i in near:
                r = ends - LP[i]
                off = r - np.outer(r @ D[i], D[i])
                if np.all(np.linalg.norm(off, axis=1) <= WELD):
                    home = lines_k[i]
                    break
        if home is not None:
            kept[home].append(key)
            del kept[key]
            continue
        if n == len(D):
            D = np.concatenate([D, np.zeros_like(D)])
            LP = np.concatenate([LP, np.zeros_like(LP)])
        D[n], LP[n] = d, ends[0]
        n += 1
        lines_k.append(key)
    return kept


#: Slack on :func:`_may_hold`'s distances, far above their rounding (u).
_HOLD_SLACK = 1e-6


def _may_hold(ends: np.ndarray, P: np.ndarray, D: np.ndarray) -> np.ndarray:
    """Which lines (through ``P[k]`` along unit ``D[k]``) may hold every one of ``ends``
    within WELD: all at once, and loose by ``_HOLD_SLACK``, so a line it rules out is one
    the exact test in :func:`_fold_angled_lines` fails too; that test then runs on the rest
    in order, alone deciding."""
    r = ends[None, :, :] - P[:, None, :]
    t = (r * D[:, None, :]).sum(axis=2)
    off = r - t[:, :, None] * D[:, None, :]
    return np.sqrt((off * off).sum(axis=2)).max(axis=1) <= WELD + _HOLD_SLACK


def _merge_collinear_pieces(pieces):
    """Union overlapping pieces on one supporting line (an overlapping corridor
    end and the room floor both contribute the same boundary). Pieces that only
    touch end to end stay separate so their junction survives."""
    groups: Dict[tuple, list] = {}
    for P, Q in pieces:
        if _lex_less_rows(Q[None], P[None])[0]:
            P, Q = Q, P
        key, d = _line_key(P, Q)
        groups.setdefault(key, []).append((P, Q))
    folded = _fold_angled_lines(groups)
    merged = []
    for key in sorted(groups):
        if key not in folded:
            continue
        items = [it for k in folded[key] for it in groups[k]]
        d = np.array(key[0], float)
        d = d / np.linalg.norm(d)
        # A folded piece can run the other way along the line (its ends sorted apart).
        items = [(P, Q) if float(np.dot(Q - P, d)) >= 0.0 else (Q, P) for P, Q in items]
        rows = sorted(((float(np.dot(P, d)), float(np.dot(Q, d)),
                        tuple(P.tolist()), tuple(Q.tolist())) for P, Q in items))
        cur = None
        for s0, s1, P, Q in rows:
            if cur is not None and s0 < cur[1] - _EPS:
                if s1 > cur[1]:
                    cur = [cur[0], s1, cur[2], Q]
                continue
            if cur is not None:
                merged.append((np.array(cur[2]), np.array(cur[3])))
            cur = [s0, s1, P, Q]
        if cur is not None:
            merged.append((np.array(cur[2]), np.array(cur[3])))
    return merged


# ---------------------------------------------------------------------------
# Step 4: wall / ledge classification
# ---------------------------------------------------------------------------

def _classify(pieces, V, F, nonfloor):
    """Split each piece into ``(P, Q, kind)``: ``wall`` where a non-floor face
    has an edge collinear with it (within WELD), overlapping it, and a vertex
    more than WELD above it; ``ledge`` elsewhere."""
    NF = np.nonzero(nonfloor)[0]
    if len(NF) and pieces:
        T = V[F[NF]]
        EA = T[:, [0, 1, 2]].reshape(-1, 3)
        EB = T[:, [1, 2, 0]].reshape(-1, 3)
        top = np.repeat(T[:, :, 2].max(axis=1), 3)
        emin = np.minimum(EA, EB) - WELD
        emax = np.maximum(EA, EB) + WELD
        # Each piece's near edges, the test below over every edge (step 35 task 14): only
        # the edges that share an XY bin with the piece can pass it, in edge order.
        PP = np.array([P for P, _Q in pieces])
        QQ = np.array([Q for _P, Q in pieces])
        PMIN, PMAX = np.minimum(PP, QQ), np.maximum(PP, QQ)
        pk, ek = _cell_pairs(PMIN, PMAX, emin, emax)
        hit = (np.all(emin[ek] <= PMAX[pk], axis=1) & np.all(emax[ek] >= PMIN[pk], axis=1)
               & (top[ek] > np.maximum(PP[pk, 2], QQ[pk, 2]) + WELD))
        pk, ek = pk[hit], ek[hit]
        starts = np.searchsorted(pk, np.arange(len(pieces)), side="left")
        ends = np.searchsorted(pk, np.arange(len(pieces)), side="right")
    out = []
    for i, (P, Q) in enumerate(pieces):
        L = float(np.linalg.norm(Q - P))
        walls: List[Tuple[float, float]] = []
        if len(NF):
            near = ek[starts[i]:ends[i]]
            if len(near):
                d = (Q - P) / L
                ra = EA[near] - P
                rb = EB[near] - P
                sa = ra @ d
                sb = rb @ d
                da = np.linalg.norm(ra - sa[:, None] * d, axis=1)
                db = np.linalg.norm(rb - sb[:, None] * d, axis=1)
                ok = (da <= WELD) & (db <= WELD)
                s0 = np.maximum(np.minimum(sa, sb), 0.0)
                s1 = np.minimum(np.maximum(sa, sb), L)
                ok &= (s1 - s0) > _EPS
                walls = sorted(zip((s0[ok] / L).tolist(), (s1[ok] / L).tolist()))
        cuts: List[Tuple[float, float, str]] = []
        cur = 0.0
        for a, b in walls:
            if a > cur:
                cuts.append((cur, a, "ledge"))
                cuts.append((a, b, "wall"))
            elif b > cur:
                cuts.append((cur, b, "wall"))
            cur = max(cur, b)
        if cur < 1.0:
            cuts.append((cur, 1.0, "ledge"))
        for t0, t1, kind in cuts:
            if t1 - t0 <= 0:
                continue
            a = P if t0 == 0.0 else P + t0 * (Q - P)
            b = Q if t1 == 1.0 else P + t1 * (Q - P)
            out.append((a, b, kind))
    return out


# ---------------------------------------------------------------------------
# Depth bands
# ---------------------------------------------------------------------------

#: Most cells a dense per-cell table may hold; past it the sparse (sorted) path runs.
_DENSE_CELLS = 1 << 26


#: About how many (triangle, cell) candidates :func:`_points_in_tris` works on at once: its
#: arrays stay in cache, the batches run in triangle order, so the answer is the same.
_PAIR_BATCH = 1 << 16


def _points_in_tris(pts: np.ndarray, T: np.ndarray):
    """All (point, triangle) pairs with the point in the triangle's XY closure,
    via an 8 u cell bin. Returns ``(pi, ti, z)`` with ``z`` the plane height, in
    triangle order (then cell, then point).

    Each pair's values are one arithmetic expression per pair, the same whatever is
    precomputed: the per-triangle terms (edge differences, determinant, normal) are
    worked out once per triangle, the plane height only for the pairs inside, and the
    triangles go in batches (step 56 task 1)."""
    if len(pts) == 0 or len(T) == 0:
        return np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0)
    pc = np.floor(pts[:, :2] / BAND_CELL).astype(np.int64)
    tmin = np.floor(T[:, :, :2].min(axis=1) / BAND_CELL).astype(np.int64)
    tmax = np.floor(T[:, :, :2].max(axis=1) / BAND_CELL).astype(np.int64)
    base = np.minimum(pc.min(axis=0), tmin.min(axis=0))
    span = np.maximum(pc.max(axis=0), tmax.max(axis=0)) - base + 1
    pid = (pc[:, 0] - base[0]) * span[1] + (pc[:, 1] - base[1])
    porder = np.argsort(pid, kind="stable")
    ncell = int(span[0]) * int(span[1])
    if ncell <= _DENSE_CELLS:
        # The points per cell as a table (first in ``porder``, how many): the runs a
        # search of the sorted cell ids finds.
        per = np.bincount(pid, minlength=ncell)
        first = np.cumsum(per) - per

        def runs(cid):
            return first[cid], per[cid]
    else:
        spid = pid[porder]

        def runs(cid):
            s = np.searchsorted(spid, cid, side="left")
            return s, np.searchsorted(spid, cid, side="right") - s
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    okd = np.abs(det) > 1e-12
    det = np.where(okd, det, 1.0)
    bc1, cb0 = b[:, 1] - c[:, 1], c[:, 0] - b[:, 0]
    ca1, ac0 = c[:, 1] - a[:, 1], a[:, 0] - c[:, 0]
    # Plane height by slopes, not barycentric weights: exact on a flat face.
    n = np.cross(b - a, c - a)
    nz = np.where(np.abs(n[:, 2]) > 1e-12, n[:, 2], 1.0)
    nx = tmax[:, 0] - tmin[:, 0] + 1
    ny = tmax[:, 1] - tmin[:, 1] + 1
    cnt = nx * ny
    ends = np.cumsum(cnt)
    cuts = np.searchsorted(ends, np.arange(_PAIR_BATCH, int(ends[-1]), _PAIR_BATCH), side="left")
    bounds = np.unique(np.r_[0, cuts + 1, len(T)].clip(0, len(T)))
    out_p, out_t, out_z = [], [], []
    for t0, t1 in zip(bounds[:-1].tolist(), bounds[1:].tolist()):
        cn = cnt[t0:t1]
        ti = np.repeat(np.arange(t0, t1), cn)
        k = np.arange(int(cn.sum())) - np.repeat(np.cumsum(cn) - cn, cn)
        cx = tmin[ti, 0] + k // ny[ti]
        cy = tmin[ti, 1] + k % ny[ti]
        s, m = runs((cx - base[0]) * span[1] + (cy - base[1]))
        ti2 = np.repeat(ti, m)
        off = np.arange(int(m.sum())) - np.repeat(np.cumsum(m) - m, m)
        pi2 = porder[np.repeat(s, m) + off]
        p = pts[pi2]
        dx, dy = p[:, 0] - c[ti2, 0], p[:, 1] - c[ti2, 1]
        dt = det[ti2]
        l1 = (bc1[ti2] * dx + cb0[ti2] * dy) / dt
        l2 = (ca1[ti2] * dx + ac0[ti2] * dy) / dt
        l3 = 1.0 - l1 - l2
        tol = -1e-9
        inside = okd[ti2] & (l1 >= tol) & (l2 >= tol) & (l3 >= tol)
        pi2, ti2, p = pi2[inside], ti2[inside], p[inside]
        at, nt = a[ti2], n[ti2]
        out_p.append(pi2)
        out_t.append(ti2)
        out_z.append(at[:, 2] - (nt[:, 0] * (p[:, 0] - at[:, 0])
                                 + nt[:, 1] * (p[:, 1] - at[:, 1])) / nz[ti2])
    return np.concatenate(out_p), np.concatenate(out_t), np.concatenate(out_z)


def _covered_cells(cmin: np.ndarray, cmax: np.ndarray) -> np.ndarray:
    """Every integer cell in some box ``cmin[k]``..``cmax[k]`` (inclusive), each once, in
    (x, y) order: ``_unique_rows_int`` of every box's cells, marked on a dense grid by
    a 2D difference table instead of listing each box's cells and sorting them."""
    lo = cmin.min(axis=0)
    w, h = (cmax.max(axis=0) - lo + 1).tolist()
    if (w + 1) * (h + 1) > _DENSE_CELLS:
        nx = cmax[:, 0] - cmin[:, 0] + 1
        ny = cmax[:, 1] - cmin[:, 1] + 1
        cnt = nx * ny
        fi = np.repeat(np.arange(len(cmin)), cnt)
        k = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        cells = np.stack([cmin[fi, 0] + k // ny[fi], cmin[fi, 1] + k % ny[fi]], axis=1)
        return _unique_rows_int(cells)
    x0, y0 = cmin[:, 0] - lo[0], cmin[:, 1] - lo[1]
    x1, y1 = cmax[:, 0] - lo[0] + 1, cmax[:, 1] - lo[1] + 1
    stride = h + 1
    idx = np.concatenate([x0 * stride + y0, x1 * stride + y1, x1 * stride + y0, x0 * stride + y1])
    sign = np.repeat(np.array([1, 1, -1, -1], np.int64), len(cmin))
    grid = np.bincount(idx, weights=sign, minlength=(w + 1) * stride).reshape(w + 1, stride)
    grid = grid.cumsum(axis=0).cumsum(axis=1)[:w, :h]
    cx, cy = np.nonzero(grid > 0.5)
    return np.stack([cx + lo[0], cy + lo[1]], axis=1)


def _stack_intervals(tris: np.ndarray) -> np.ndarray:
    """Every ``(z_lo, z_hi)`` of a floor height and the nearest height above it
    more than STACK_GAP higher, at the 8 u cell centres and at the centroids of
    faces too small to cover a centre. Not only CONSECUTIVE heights: floors at
    0, 12 and 24 have no consecutive gap over 12 yet 0 and 24 are stacked; the
    nearest-above interval from each height is contained in every wider one,
    so stabbing these stabs every stacked pair."""
    cmin = np.floor(tris[:, :, :2].min(axis=1) / BAND_CELL - 0.5).astype(np.int64)
    cmax = np.floor(tris[:, :, :2].max(axis=1) / BAND_CELL - 0.5).astype(np.int64) + 1
    cells = _covered_cells(cmin, cmax)
    centres = (cells + 0.5) * BAND_CELL
    centres = np.concatenate([centres, np.zeros((len(centres), 1))], axis=1)
    pi, ti, z = _points_in_tris(centres, tris)
    covered = np.zeros(len(tris), bool)
    covered[ti] = True
    small = np.nonzero(~covered)[0]
    if len(small):
        cen = tris[small].mean(axis=1)
        pj, tj, zj = _points_in_tris(cen, tris)
        pi = np.concatenate([pi, pj + len(centres)])
        z = np.concatenate([z, zj])
    if len(z) == 0:
        return np.zeros((0, 2))
    order = np.lexsort((z, pi))
    pi, z = pi[order], z[order]
    zmin = float(z.min())
    K = float(z.max() - zmin) + 2.0 * STACK_GAP + 1.0
    comp = pi.astype(np.float64) * K + (z - zmin)
    j = np.searchsorted(comp, comp + STACK_GAP, side="right")
    ok = j < len(z)
    jj = np.where(ok, j, 0)
    ok &= pi[jj] == pi
    iv = np.stack([z[ok], z[jj[ok]]], axis=1)
    return _unique_rows_float(iv) if len(iv) else np.zeros((0, 2))


def _unique_rows_int(rows: np.ndarray) -> np.ndarray:
    """``np.unique(rows, axis=0)`` for (n, 2) integer rows, through one 1-D key: the same
    rows in the same (lexicographic) order, without the structured sort that cost seconds
    on a giant zone's map (step 35 task 14)."""
    if len(rows) == 0:
        return rows.reshape(0, 2)
    lo = rows.min(axis=0)
    span = int(rows[:, 1].max() - lo[1] + 1)
    key = np.unique((rows[:, 0] - lo[0]) * span + (rows[:, 1] - lo[1]))
    return np.stack([key // span + lo[0], key % span + lo[1]], axis=1)


def _unique_rows_float(rows: np.ndarray) -> np.ndarray:
    """``np.unique(rows, axis=0)`` for (n, 2) float rows: sorted by the first column then
    the second, each distinct row once."""
    order = np.lexsort((rows[:, 1], rows[:, 0]))
    s = rows[order]
    keep = np.ones(len(s), bool)
    keep[1:] = (s[1:, 0] != s[:-1, 0]) | (s[1:, 1] != s[:-1, 1])
    return s[keep]


def _stab(intervals: np.ndarray) -> List[float]:
    """Fewest cut heights so every open interval ``(lo, hi)`` holds one."""
    ivs = sorted((float(h), float(l)) for l, h in intervals)
    cuts: List[float] = []
    for i, (hi, lo) in enumerate(ivs):
        if cuts and lo < cuts[-1]:
            continue
        group_lo = max(l for h, l in ivs[i:] if l < hi)
        # On the output grid, so a polyline split at the cut lands exactly on it.
        cuts.append(round((group_lo + hi) / 2.0, _OUT_DECIMALS))
    return cuts


def _band_extents(zr: np.ndarray, slabs: List[Tuple[float, float]]):
    """Min/max floor Z per slab ``[lo, hi)`` from face z-ranges clipped into it."""
    ext = []
    for lo, hi in slabs:
        m = (zr[:, 0] < hi) & (zr[:, 1] >= lo)
        if not m.any():
            ext.append((math.nan, math.nan))
            continue
        ext.append((float(np.maximum(zr[m, 0], lo).min()),
                    float(np.minimum(zr[m, 1], hi).max())))
    return ext


def _weighted_median(z: np.ndarray, w: np.ndarray) -> float:
    order = np.lexsort((w, z))
    z, w = z[order], w[order]
    cw = np.cumsum(w)
    if cw[-1] <= 0:
        return float(np.median(z))
    return float(z[int(np.searchsorted(cw, cw[-1] / 2.0, side="left"))])


def depth_bands(floor: FloorSet, safe_z: float,
                max_bands: int = MAX_BANDS, stairwells=()) -> List[DepthBand]:
    """Split the Floor_Region into at most ``max_bands`` height bands so the two
    floors of every stacked pair (XY overlap, more than STACK_GAP apart) fall in
    different bands (Req 2, Decision 7). A stair tower's storeys (faces centred
    in one of ``stairwells``, ``geometry.tower_stairwells``) stack one stair,
    not floors to tell apart: they cut no band (step 118)."""
    tris = np.asarray(floor.tris, dtype=np.float64).reshape(-1, 3, 3)
    if len(tris) == 0:
        return [DepthBand(0, -math.inf, math.inf, float(safe_z), "main", 0)]
    stack = tris
    if len(stairwells):
        cen = tris[:, :, :2].mean(axis=1)
        inside = np.zeros(len(tris), bool)
        for x0, y0, x1, y1 in stairwells:
            inside |= ((cen[:, 0] >= x0) & (cen[:, 0] <= x1)
                       & (cen[:, 1] >= y0) & (cen[:, 1] <= y1))
        stack = tris[~inside]
    cuts = _stab(_stack_intervals(stack)) if len(stack) else []
    bounds = [-math.inf] + cuts + [math.inf]
    slabs = list(zip(bounds[:-1], bounds[1:]))
    zr = np.stack([tris[:, :, 2].min(axis=1), tris[:, :, 2].max(axis=1)], axis=1)
    ext = _band_extents(zr, slabs)
    while len(slabs) > max_bands:
        gaps = [ext[i + 1][0] - ext[i][1] for i in range(len(slabs) - 1)]
        i = int(np.argmin(gaps))                    # ties go to the lower pair
        slabs[i:i + 2] = [(slabs[i][0], slabs[i + 1][1])]
        ext[i:i + 2] = [(min(ext[i][0], ext[i + 1][0]), max(ext[i][1], ext[i + 1][1]))]

    cz = tris[:, :, 2].mean(axis=1)
    e1 = tris[:, 1, :2] - tris[:, 0, :2]
    e2 = tris[:, 2, :2] - tris[:, 0, :2]
    area = 0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
    medians = []
    for (lo, hi), (zmin, zmax) in zip(slabs, ext):
        m = (cz >= lo) & (cz < hi)
        if m.any():
            medians.append(_weighted_median(cz[m], area[m]))
        else:
            medians.append((zmin + zmax) / 2.0)
    main = next(i for i, (lo, hi) in enumerate(slabs) if lo <= safe_z < hi)
    others = sorted((i for i in range(len(slabs)) if i != main),
                    key=lambda i: (medians[i], slabs[i][0]))
    index = {main: 0}
    for k, i in enumerate(others, start=1):
        index[i] = k
    bands = []
    for i, (lo, hi) in enumerate(slabs):
        role = "main" if i == main else ("above" if i > main else "below")
        bands.append(DepthBand(index[i], lo, hi, medians[i], role, i - main))
    return sorted(bands, key=lambda b: b.index)


# ---------------------------------------------------------------------------
# Steps 5-7: band split, chaining, simplification, canonical order
# ---------------------------------------------------------------------------

def _split_at_cuts(pieces, cuts: Sequence[float]):
    out = []
    for P, Q, kind in pieces:
        ts = []
        if P[2] != Q[2]:
            for c in cuts:
                if min(P[2], Q[2]) < c < max(P[2], Q[2]):
                    ts.append((c - P[2]) / (Q[2] - P[2]))
        ts = [0.0] + sorted(ts) + [1.0]
        for t0, t1 in zip(ts[:-1], ts[1:]):
            a = P if t0 == 0.0 else P + t0 * (Q - P)
            b = Q if t1 == 1.0 else P + t1 * (Q - P)
            out.append((a, b, kind))
    return out


def _key(p) -> Tuple[int, int, int]:
    return tuple(int(v) for v in np.round(np.asarray(p) / WELD))


def _rnd(p) -> Point3:
    return tuple(float(round(float(v), _OUT_DECIMALS)) + 0.0 for v in p)


def _chain(segs):
    """Maximal paths through welded endpoints of degree 2 with one kind and
    band; breaks at junctions, class changes and band changes."""
    node_pt: Dict[tuple, Point3] = {}
    inc: Dict[tuple, List[int]] = {}
    S = []
    for P, Q, kind, band in segs:
        kp, kq = _key(P), _key(Q)
        if kp == kq:
            continue
        for k, p in ((kp, _rnd(P)), (kq, _rnd(Q))):
            if k not in node_pt or p < node_pt[k]:
                node_pt[k] = p
        S.append((kp, kq, kind, band))
    for i, (kp, kq, _, _) in enumerate(S):
        inc.setdefault(kp, []).append(i)
        inc.setdefault(kq, []).append(i)

    def through(node) -> bool:
        lst = inc[node]
        return (len(lst) == 2 and lst[0] != lst[1]
                and S[lst[0]][2:] == S[lst[1]][2:])

    used = [False] * len(S)
    chains = []

    def walk(start, si):
        nodes = [start]
        node = start
        while True:
            used[si] = True
            kp, kq = S[si][0], S[si][1]
            node = kq if node == kp else kp
            nodes.append(node)
            if not through(node):
                break
            nxt = [j for j in inc[node] if not used[j]]
            if not nxt:
                break
            si = nxt[0]
        return nodes

    for node in sorted(inc):
        if through(node):
            continue
        for si in sorted(inc[node]):
            if not used[si]:
                chains.append(([node_pt[n] for n in walk(node, si)], S[si][2], S[si][3]))
    for si in range(len(S)):                         # leftover closed loops
        if not used[si]:
            start = min(S[si][0], S[si][1])
            kind, band = S[si][2], S[si][3]
            chains.append(([node_pt[n] for n in walk(start, si)], kind, band))
    return chains


def _canonical_points(pts: List[Point3]) -> List[Point3]:
    if len(pts) > 2 and pts[0] == pts[-1]:           # closed loop
        ring = pts[:-1]
        i = min(range(len(ring)), key=lambda k: ring[k])
        ring = ring[i:] + ring[:i]
        if len(ring) > 2 and ring[-1] < ring[1]:
            ring = [ring[0]] + ring[1:][::-1]
        return ring + [ring[0]]
    return pts if pts[0] <= pts[-1] else pts[::-1]


def _seg_dist(p, a, b) -> float:
    p, a, b = np.asarray(p), np.asarray(a), np.asarray(b)
    ab = b - a
    L2 = float(ab @ ab)
    if L2 == 0.0:
        return float(np.linalg.norm(p - a))
    t = min(1.0, max(0.0, float((p - a) @ ab) / L2))
    return float(np.linalg.norm(p - (a + t * ab)))


def _simplify(pts: List[Point3]) -> List[Point3]:
    """Merge collinear runs (every dropped vertex within COLLINEAR_EPS of the
    merged segment), then drop vertices closer than MIN_SEGMENT."""
    out = [pts[0]]
    i = 0
    while i < len(pts) - 1:
        j = i + 1
        while j + 1 < len(pts) and all(
                _seg_dist(pts[k], pts[i], pts[j + 1]) <= COLLINEAR_EPS
                for k in range(i + 1, j + 1)):
            j += 1
        out.append(pts[j])
        i = j
    res = [out[0]]
    for p in out[1:-1]:
        if math.dist(p, res[-1]) >= MIN_SEGMENT:
            res.append(p)
    last = out[-1]
    while len(res) > 1 and math.dist(res[-1], last) < MIN_SEGMENT:
        res.pop()
    if math.dist(res[-1], last) >= MIN_SEGMENT:
        res.append(last)
    return res


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def _plane_z(tri: np.ndarray, x: float, y: float) -> float:
    n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
    if abs(n[2]) < 1e-12:
        return float(tri[:, 2].mean())
    return float(tri[0, 2] - (n[0] * (x - tri[0, 0]) + n[1] * (y - tri[0, 1])) / n[2])


def extract_outline(ter: TerFile, safe_point: Tuple[float, float, float],
                    agent: Optional[AgentModel] = None, *,
                    reachable_only: bool = True,
                    surface: Optional[WalkSurface] = None,
                    spec=None) -> OutlineSet:
    """Trace the walls and ledges of the walkable floor (Req 1, 2).

    ``surface`` is the walk surface the validator already built for this TER
    and agent; when ``None`` it is built here, with ``spec`` (the zone's
    ``ZoneSpec``) as the gate builds it, so a shown Feature top is not floor
    (step 87). A generated zone's caller passes its spec; ``None`` reads a mesh
    with no Features, and no stair towers (whose storeys the spec's bands
    don't split, step 118). Raises ``EmptyFloorRegion`` when no Floor_Face is
    reachable from the safe point.
    """
    agent = agent or AgentModel()
    V, F = _arrays(ter)
    floor = _floor_mask(ter, V, F)
    surf = surface if surface is not None else build_walk_surface(ter, agent, spec=spec)
    # The walk surface appends the floor pieces it cuts from under a low ceiling or out of
    # a solid after the mesh's faces (step 103): the reached floor is read on its faces.
    cut = np.zeros(len(F), bool)
    if len(surf.faces) > len(F):
        n0 = len(F)
        V, F = surf.verts, surf.faces
        floor = np.concatenate([floor, np.full(len(F) - n0, reachable_only)])
        cut = np.arange(len(F)) >= n0
    seed = seed_face_for(surf, safe_point)
    if seed is None:
        raise EmptyFloorRegion("the mesh has no standable face")
    if reachable_only:
        reach = np.zeros(len(F), bool)
        reached = np.fromiter(flood_reachable(surf, seed), dtype=np.int64)
        reach[reached] = True
        region = floor & reach
    else:
        region = floor
    if not region.any():
        raise EmptyFloorRegion("no floor face reachable from the safe point")

    pieces = _boundary_pieces(V, F, region, agent.max_step_up + _Z_TOL)
    pieces = _merge_collinear_pieces(pieces)
    nonfloor = ~floor & ~cut
    nonfloor &= np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]),
                               axis=1) > 1e-9
    pieces = _classify(pieces, V, F, nonfloor)

    tris = V[F[region]]
    safe_z = _plane_z(V[F[seed]], float(safe_point[0]), float(safe_point[1]))
    if spec is not None:
        from generators.geometry import tower_stairwells
        stairwells = tower_stairwells(spec)
    else:
        stairwells = ()
    bands = depth_bands(FloorSet(tris), safe_z, stairwells=stairwells)
    ordered = sorted(bands, key=lambda b: b.offset)
    cuts = [b.z_lo for b in ordered[1:]]
    pieces = _split_at_cuts(pieces, cuts)
    segs = []
    for P, Q, kind in pieces:
        mz = (P[2] + Q[2]) / 2.0
        band = next(b.index for b in bands if b.contains(mz))
        segs.append((P, Q, kind, band))

    polylines = []
    for pts, kind, band in _chain(segs):
        pts = _canonical_points(pts)
        pts = _simplify(pts)
        if len(pts) < 2:
            continue
        polylines.append(Polyline(tuple(pts), kind, band))
    polylines.sort(key=lambda p: (p.band, p.kind, p.points[0], p.length, p.points))

    vr = tris.reshape(-1, 3)
    lo, hi = vr.min(axis=0), vr.max(axis=0)
    bounds = tuple(float(v) for v in (*lo, *hi))
    return OutlineSet(tuple(polylines), tuple(bands), bounds, int(seed), reachable_only)


def outline_summary(outline: OutlineSet) -> dict:
    """The Sidecar ``outline`` block (the Pipeline adds each band's ``file``)."""
    def _num(v: float):
        return None if math.isinf(v) else float(v)

    bands = []
    for b in sorted(outline.bands, key=lambda b: b.index):
        mine = [p for p in outline.polylines if p.band == b.index]
        bands.append({
            "index": b.index,
            "role": b.role,
            "z_lo": _num(b.z_lo),
            "z_hi": _num(b.z_hi),
            "median_z": float(b.median_z),
            "walls": sum(1 for p in mine if p.kind == "wall"),
            "ledges": sum(1 for p in mine if p.kind == "ledge"),
        })
    return {
        "reachable_only": outline.reachable_only,
        "bounds": [float(v) for v in outline.bounds],
        "bands": bands,
    }


# ---------------------------------------------------------------------------
# District regions (the map's District shapes, step 45, P-4-2)
# ---------------------------------------------------------------------------
# A District's shape on the map is the plan area of its own rooms and the corridors
# between them, grown by ``REGION_MARGIN`` (at least a cell), minus every cell another
# District's room touches. It
# replaced a convex hull, which over a District that wraps round another (an L or a
# ring of rooms) covered the other District's rooms. Traced on a grid of ``cell``
# (about ``REGION_CELLS`` across the zone), so its edges step by one cell.
REGION_MARGIN = 4.0                           # growth round a District's own rooms (u)
REGION_CELLS = 400                            # grid cells across the zone's longer side

Loop2 = List[Tuple[float, float]]


@dataclass(frozen=True)
class DistrictPiece:
    """What one District owns on the map: its rooms' footprints (each a list of closed
    loops, filled even-odd), its own corridors (a centreline and a width) and its rooms'
    floor heights (``floors``, one per room in ``rooms``' order; step 78, P-4-7), so where
    two Districts' rooms stack on different Levels the upper one owns the spot. Without
    ``floors`` every room counts as at 0."""
    rooms: Tuple[Tuple[Loop2, ...], ...]
    corridors: Tuple[Tuple[Loop2, float], ...]
    floors: Tuple[float, ...] = ()


@dataclass(frozen=True)
class DistrictRegion:
    """A District's traced shape: closed loops (fill even-odd, the region on the left of
    each); ``top``, a point on its topmost edge (the middle of its highest run of cells),
    where its label goes; and ``cell``, the grid cell it was traced on (u), so its edges
    step by that much."""
    loops: Tuple[Loop2, ...]
    top: Tuple[float, float]
    cell: float


def _window(x0: float, y0: float, cell: float, shape, lo, hi):
    """The (rows, columns) slices of a grid (origin ``x0, y0``, ``cell``) whose cells' centres
    can fall in the box ``lo`` .. ``hi``."""
    j0 = max(int(math.floor((lo[0] - x0) / cell)), 0)
    j1 = min(int(math.ceil((hi[0] - x0) / cell)) + 1, shape[1])
    i0 = max(int(math.floor((lo[1] - y0) / cell)), 0)
    i1 = min(int(math.ceil((hi[1] - y0) / cell)) + 1, shape[0])
    return slice(i0, max(i0, i1)), slice(j0, max(j0, j1))


def _fill_loops(mask: np.ndarray, grid, loops: Sequence[Loop2]) -> None:
    """Set ``mask`` where the cell centres fall inside ``loops`` (even-odd). ``grid`` is
    ``(x0, y0, cell)``: cell (i, j)'s centre is ``x0 + (j + 0.5) cell, y0 + (i + 0.5) cell``."""
    x0, y0, cell = grid
    pts = [p for loop in loops for p in loop]
    if not pts:
        return
    rs, cs = _window(x0, y0, cell, mask.shape, (min(p[0] for p in pts), min(p[1] for p in pts)),
                     (max(p[0] for p in pts), max(p[1] for p in pts)))
    X = (x0 + (np.arange(cs.start, cs.stop) + 0.5) * cell)[None, :]
    Y = (y0 + (np.arange(rs.start, rs.stop) + 0.5) * cell)[:, None]
    inside = np.zeros((rs.stop - rs.start, cs.stop - cs.start), dtype=bool)
    for loop in loops:
        n = len(loop)
        for k in range(n):
            x1, y1 = loop[k]
            x2, y2 = loop[(k + 1) % n]
            if y1 == y2:
                continue
            cross = (Y < y1) != (Y < y2)
            xi = x1 + (Y - y1) * (x2 - x1) / (y2 - y1)
            inside ^= cross & (X < xi)
    mask[rs, cs] |= inside


def _fill_edges(mask: np.ndarray, grid, loops: Sequence[Loop2]) -> None:
    """Set every cell an edge of ``loops`` passes through (``grid`` as ``_fill_loops``):
    with the cells whose centre is inside, the cells the shape touches at all, however thin
    a part of it is."""
    x0, y0, cell = grid
    ny, nx = mask.shape
    for loop in loops:
        for (x1, y1), (x2, y2) in zip(loop, list(loop[1:]) + list(loop[:1])):
            n = int(math.ceil(math.hypot(x2 - x1, y2 - y1) / (cell / 4))) + 1
            t = np.linspace(0.0, 1.0, n + 1)
            j = np.floor((x1 + t * (x2 - x1) - x0) / cell).astype(int)
            i = np.floor((y1 + t * (y2 - y1) - y0) / cell).astype(int)
            ok = (i >= 0) & (i < ny) & (j >= 0) & (j < nx)
            mask[i[ok], j[ok]] = True


def _fill_capsules(mask: np.ndarray, grid, line: Loop2, r: float) -> None:
    """Set ``mask`` within ``r`` of the polyline ``line`` (``grid`` as ``_fill_loops``)."""
    x0, y0, cell = grid
    segs = list(zip(line, line[1:])) or [(line[0], line[0])]
    for (x1, y1), (x2, y2) in segs:
        rs, cs = _window(x0, y0, cell, mask.shape, (min(x1, x2) - r, min(y1, y2) - r),
                         (max(x1, x2) + r, max(y1, y2) + r))
        X = (x0 + (np.arange(cs.start, cs.stop) + 0.5) * cell)[None, :]
        Y = (y0 + (np.arange(rs.start, rs.stop) + 0.5) * cell)[:, None]
        dx, dy = x2 - x1, y2 - y1
        ll = dx * dx + dy * dy
        t = 0.0 if ll == 0 else np.clip(((X - x1) * dx + (Y - y1) * dy) / ll, 0.0, 1.0)
        mask[rs, cs] |= (X - x1 - t * dx) ** 2 + (Y - y1 - t * dy) ** 2 <= r * r


def _grow(mask: np.ndarray, k: int) -> np.ndarray:
    """``mask`` grown by ``k`` cells (a square structuring element)."""
    out = mask.copy()
    for _ in range(k):
        g = out.copy()                  # rows, then columns: the 8 neighbours
        g[1:, :] |= out[:-1, :]
        g[:-1, :] |= out[1:, :]
        h = g.copy()
        h[:, 1:] |= g[:, :-1]
        h[:, :-1] |= g[:, 1:]
        out = h
    return out


def _trace_mask(mask: np.ndarray, x0: float, y0: float, cell: float) -> List[Loop2]:
    """The boundary of ``mask`` (rows along +Y, columns along +X, cell (i, j) spanning
    ``x0 + j*cell`` .. and ``y0 + i*cell`` ..) as closed loops, the region on the left of
    each, with straight runs merged to their end points."""
    m = np.pad(mask, 1)
    nexts: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}

    def edge(a, b):
        nexts.setdefault(a, []).append(b)

    # Vertex (i, j) is the corner at row i, column j of the unpadded grid.
    rows, cols = np.nonzero(m[1:-1, 1:-1])
    for i, j in zip(rows.tolist(), cols.tolist()):
        if not m[i, j + 1]:          # the cell below (-Y) is out: edge along +X
            edge((i, j), (i, j + 1))
        if not m[i + 1, j + 2]:      # the cell to the right (+X) is out: edge along +Y
            edge((i, j + 1), (i + 1, j + 1))
        if not m[i + 2, j + 1]:      # the cell above (+Y) is out: edge along -X
            edge((i + 1, j + 1), (i + 1, j))
        if not m[i + 1, j]:          # the cell to the left (-X) is out: edge along -Y
            edge((i + 1, j), (i, j))
    loops: List[Loop2] = []
    for start in sorted(nexts):
        while nexts[start]:
            vs = [start]
            while True:
                b = nexts[vs[-1]].pop()
                if b == start:
                    break
                vs.append(b)
            keep = []
            n = len(vs)
            for k in range(n):
                a, b, c = vs[k - 1], vs[k], vs[(k + 1) % n]
                if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]):
                    keep.append(b)
            loops.append([(x0 + j * cell, y0 + i * cell) for i, j in keep])
    return loops


def _split_shared(masks: Dict[int, np.ndarray], cores: Dict[int, np.ndarray],
                  tops: Optional[Dict[int, np.ndarray]] = None) -> None:
    """Give each cell two or more Districts' shapes claim to one of them, in place, so no
    two shapes overlap (step 67, P-4-2): where a District's own room is (``cores``, the
    cells its rooms touch) it keeps the cell, and the rest of a shared patch (two margins,
    a margin and a corridor, two corridors) goes to whichever claimant reaches it first,
    growing a cell at a time from what it holds alone: each side takes its half of a gap.
    Where two Districts' rooms stack on different Levels the upper room's District keeps the
    cell (``tops``, each District's highest room floor over each cell; step 78, P-4-7), its
    rooms' edge cells too (step 164), as a top-down map shows it. A cell two claimants reach
    at once, or rooms of two Districts at one height, goes to the lower District id."""
    ids = sorted(masks)
    if len(ids) < 2:
        return
    claims = np.stack([masks[d] for d in ids])
    shared = claims.sum(axis=0) > 1
    if not shared.any():
        return
    # Work in the shared cells' box, one cell wider, where every decision is made.
    rows, cols = np.nonzero(shared)
    rs = slice(max(int(rows.min()) - 1, 0), int(rows.max()) + 2)
    cs = slice(max(int(cols.min()) - 1, 0), int(cols.max()) + 2)
    claim = claims[:, rs, cs]
    open_ = shared[rs, cs].copy()
    held = claim & ~open_                          # what each holds alone
    core = np.stack([cores[d][rs, cs] for d in ids]) & claim & open_
    if tops is not None:                           # a room's own cells first, the upper one
        z = np.where(core, np.stack([tops[d][rs, cs] for d in ids]), -np.inf)
        best = core & (z == z.max(axis=0))
    else:
        best = core
    for k in range(len(ids)):                      # ... then low id first
        take = best[k] & open_
        held[k] |= take
        open_ &= ~take
    while open_.any():
        moved = False
        for k in range(len(ids)):                  # low id first: it wins a tie
            g = held[k].copy()
            g[1:, :] |= held[k][:-1, :]
            g[:-1, :] |= held[k][1:, :]
            g[:, 1:] |= held[k][:, :-1]
            g[:, :-1] |= held[k][:, 1:]
            take = g & claim[k] & open_
            if take.any():
                held[k] |= take
                open_ &= ~take
                moved = True
        if not moved:                              # cut off from every claimant: lowest id
            for k in range(len(ids)):
                take = claim[k] & open_
                held[k] |= take
                open_ &= ~take
    for k, d in enumerate(ids):
        masks[d][rs, cs] = held[k]


def district_regions(pieces: Dict[int, DistrictPiece],
                     margin: float = REGION_MARGIN) -> Dict[int, DistrictRegion]:
    """Each District's shape on the map (``DistrictRegion``), from what it owns
    (``DistrictPiece``): its rooms and its own corridors, grown by ``margin``, with every
    other District's rooms cut out (but not where one stacks over its own, on another Level),
    so no District's shape covers another's room. Where two shapes still claim one cell (two
    margins in a gap, a corridor along another's margin, rooms stacked on different Levels)
    it goes to one of them (``_split_shared``; a stacked spot to the upper room's District),
    so no two shapes overlap. A
    District with nothing to draw is left out. Draws only: reads the pieces, nothing else."""
    pts = [p for piece in pieces.values() for room in piece.rooms for loop in room for p in loop]
    pts += [p for piece in pieces.values() for line, _w in piece.corridors for p in line]
    if not pts:
        return {}
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    pad = margin + max([w / 2 for piece in pieces.values() for _l, w in piece.corridors] or [0.0]) + 1.0
    span = max(max(xs) - min(xs), max(ys) - min(ys), 1.0) + 2 * pad
    cell = max(span / REGION_CELLS, 0.5)
    x0, y0 = min(xs) - pad, min(ys) - pad
    nx = int(math.ceil((max(xs) + pad - x0) / cell))
    ny = int(math.ceil((max(ys) + pad - y0) / cell))
    grid = (x0, y0, cell)
    # A room's cells: those whose centre is on it, and (``touch``) those it touches at all
    # (its walls' cells too), so the region's one-cell steps never leave out its own floor
    # nor take another's. ``tops``: each District's highest room floor over each cell it
    # touches, so a room stacked over another District's lower room keeps its edge cells
    # too (step 164).
    rooms: Dict[int, np.ndarray] = {}
    touch: Dict[int, np.ndarray] = {}
    tops: Dict[int, np.ndarray] = {}
    for did, piece in pieces.items():
        m = np.zeros((ny, nx), dtype=bool)
        t = np.zeros((ny, nx), dtype=bool)
        top = np.full((ny, nx), -np.inf)
        for k, room in enumerate(piece.rooms):
            r = np.zeros((ny, nx), dtype=bool)
            _fill_loops(r, grid, room)
            m |= r
            _fill_edges(r, grid, room)
            t |= r
            z = piece.floors[k] if k < len(piece.floors) else 0.0
            top[r] = np.maximum(top[r], z)
        rooms[did] = m
        touch[did] = t
        tops[did] = top
    grow = max(int(math.ceil(margin / cell)), 1)
    masks: Dict[int, np.ndarray] = {}
    for did, piece in pieces.items():
        m = _grow(touch[did], grow)
        for line, w in piece.corridors:
            _fill_capsules(m, grid, line, w / 2)
        for other in rooms:
            if other != did:                      # a room stacked over another's stays its own
                m &= ~touch[other] | rooms[did] | (tops[did] > tops[other])
        masks[did] = m
    _split_shared(masks, touch, tops)             # no two shapes overlap (step 67)
    out: Dict[int, DistrictRegion] = {}
    for did, m in masks.items():
        if not m.any():
            continue
        top = int(np.nonzero(m.any(axis=1))[0].max())
        row = np.nonzero(m[top])[0]
        runs = np.split(row, np.nonzero(np.diff(row) > 1)[0] + 1)
        run = max(runs, key=len)
        tx = x0 + (run[0] + run[-1] + 1) / 2 * cell
        out[did] = DistrictRegion(tuple(_trace_mask(m, x0, y0, cell)), (tx, y0 + (top + 1) * cell), cell)
    return out
