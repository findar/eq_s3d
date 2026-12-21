"""
analyzer/footprints.py
----------------------
The walk gate's Structure check (wilderness POIs spec task 2, Requirement 2).

Placed models (trees, and later a Site's Structures) stand on the ground as ZON
objects. The walk surface alone can't see them: the ground runs on under a hut
wall. This module judges them from the models' OWN collidable triangles, placed
by their ZON objects, so the gate never takes the placer's word for a shape.

Four failures, each named (:class:`GateFailure` ``kind``):

``footprint_cut``
    The Footprints cut reached ground off from Spawn. With every Footprint
    removed, the ground joined to Spawn may lose nothing but the Footprints
    themselves.
``opening_narrow`` / ``opening_low``
    An Enterable's opening is narrower than :data:`CLEAR_WIDTH`, or lower than
    :data:`HEAD_HEIGHT`. Measured on the model at the object's scale, the
    ground (z = 0, the model's origin) as its floor.
``interior_unreached``
    No ground inside an Enterable is reached from Spawn.
``poi_unreached``
    A POI doesn't stand on (or beside) reached ground.

The Footprint
~~~~~~~~~~~~~
A pixel of ground (centre ``p``, ground height ``g``) is covered when a player
standing there would touch a collidable triangle in the band
``[g + max_step_up, g + HEAD_HEIGHT]``: lower than that is stepped over, higher
is over the head. Two rules:

* **Near a triangle.** The triangle, clipped to the pixel's own band, comes
  within the player's half-width of ``p`` in plan. This is a distance test
  against the exact clipped polygon, not a sample of it, so a wall of no
  thickness still covers a strip ``2 x half-width`` wide.
* **Inside a solid.** Looking straight up from the band's floor, the first
  collidable triangle met faces up (its winding's normal): ``p`` is inside a
  closed solid (a trunk, a tower). This is why solids must be closed and
  wound outward (task 3's P3).

The raster
~~~~~~~~~~
The zone is judged at :data:`GATE_STEP` (2 u, the step ``trees_block`` used),
4-connected. A covered strip is at least ``2 x half-width = 3 u`` wide along
any axis, more than the 2 u between 4-neighbours, so no wall slips between
samples. A gap leaves a free strip ``width - 3 u`` wide, and any strip at least
``step x sqrt 2 = 2.83 u`` wide holds a 4-connected run of pixel centres at
any angle, so every gap from 5.83 u up stays open; :data:`CLEAR_WIDTH` (8 u) is
well above that.

Openings are measured on a finer local raster (:data:`OPENING_STEP`, 0.5 u):
the walls grown by ``CLEAR_WIDTH / 2 - OPENING_STEP / sqrt 2`` must leave the
inside joined to the outside. Any opening at least ``CLEAR_WIDTH`` wide passes
whatever its angle to the grid; one narrower than ``CLEAR_WIDTH - 0.71 u``
always fails.

A model is Enterable when its walls enclose free ground: inside the plan hull
of its collidable triangles in the band, not covered, at least
:data:`MIN_INTERIOR` u^2 of it. Trunks are filled and fence runs enclose
nothing, so neither is; anything that does enclose ground must let a player in.

Entry points: :func:`placed_from_zon`, :class:`GroundRaster`,
:func:`check_footprints`.

The room gate
~~~~~~~~~~~~~
Room-graph builds (dungeon, city, an outdoor dungeon's rooms) judge placed
models too (room-decor spec task 5), through :func:`check_room_props`, which
``analyzer.traverse.validate`` runs on every ``.eqg`` whose ZON places a model
in the room graph. Its floor is the mesh's own reached faces, sampled on every
Level at once; its obstacles are the models' collidable triangles beside the
mesh's walls, open shells and odd winding included (no "inside a solid" rule).
Its failures are ``footprint_cut``, ``throat_narrow`` and ``poi_unreached``;
see the section at the end of this module.
"""

from __future__ import annotations

import hashlib
import math
import threading
import weakref
from collections import OrderedDict
from dataclasses import dataclass, field
from functools import cached_property
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
from scipy.ndimage import binary_dilation, label

from analyzer.shipped import ColumnMesh
from analyzer.traverse import AgentModel
from core.ter import FLAG_PASSABLE, TerFile
from core.zon import ZonFile

#: Half the player's width (u): a Footprint is the triangles grown by this.
PLAYER_HALF_WIDTH = 1.5
#: Head height (u): collidable triangles below it, above the ground, block. The
#: player is 6 u tall; 8 u is the headroom the Transition check also asks.
HEAD_HEIGHT = 8.0
#: The clear width an Enterable's opening leaves (u), all the way up to
#: HEAD_HEIGHT.
CLEAR_WIDTH = 8.0
#: Raster step of the zone check (u). Must stay under 2 x PLAYER_HALF_WIDTH.
GATE_STEP = 2.0
#: A cut-off piece of free ground smaller than this (u^2) is not cut-off playable ground:
#: one player footprint, the player's own clearance square (2 x PLAYER_HALF_WIDTH)^2 = 9 u^2
#: (S-254 task 1, after decor's ``traverse.WALLED_OFF``). A piece that small holds the
#: player's centre at a sample or two (4 or 8 u^2 at GATE_STEP) and no more: it is the raster
#: missing the sliver that joins it to the ground beside it, as in a Structure's inside corner
#: whose samples fall a hair either side of PLAYER_HALF_WIDTH (seed 1059's hut: one sample
#: 1.51 and 1.55 u from its walls, its neighbours 1.47-1.50). A bigger piece fails as before.
CUT_MIN_AREA = (2.0 * PLAYER_HALF_WIDTH) ** 2
#: Raster step of the opening measure (u).
OPENING_STEP = 0.5
#: Least enclosed free ground that makes a model Enterable (u^2).
MIN_INTERIOR = 4.0
#: A POI stands on reached ground when reached ground lies this close (u).
POI_REACH = PLAYER_HALF_WIDTH + GATE_STEP
#: Pairs of (triangle, pixel) handled per numpy batch.
_BATCH = 20_000


# ---------------------------------------------------------------------------
# Placed models
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Placed:
    """One object standing in the zone with the model it places."""

    name: str
    model_name: str
    model: ColumnMesh
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    yaw: float = 0.0
    pitch: float = 0.0
    roll: float = 0.0
    scale: float = 1.0
    kind: str = ""                          # ``scene.Model.kind``, where the reader knows it


def placed_from_zon(zon: ZonFile, models: Mapping[str, TerFile]) -> List[Placed]:
    """Every ZON object with its model, looked up by archive filename (case
    doesn't matter). Objects placing the terrain (``*.ter``) are skipped; an
    object whose model the archive doesn't hold raises ``ValueError`` naming
    it, since the gate can't judge what it can't see."""
    lookup = {k.lower(): v for k, v in models.items()}
    out: List[Placed] = []
    for obj in zon.objects:
        fname = zon.models[obj.model_id]
        if fname.lower().endswith(".ter"):
            continue
        model = lookup.get(fname.lower())
        if model is None:
            raise ValueError(f"ZON object {obj.name!r} places {fname!r}, "
                             f"which the archive doesn't hold")
        out.append(Placed(obj.name, fname, model, obj.x, obj.y, obj.z,
                          obj.yaw, obj.pitch, obj.roll, obj.scale))
    return out


def collidable_triangles(model: TerFile) -> np.ndarray:
    """The model's collidable triangles, (T, 3, 3), model space. Read as whole columns
    (``TerFile.column``): no Python object per vertex or polygon."""
    v = np.stack([model.column(c) for c in ("x", "y", "z")], axis=1).reshape(-1, 3)
    f = np.stack([model.column(c) for c in ("v1", "v2", "v3")], axis=1).reshape(-1, 3)
    f = f[(model.column("flags") & FLAG_PASSABLE) == 0]
    return v[f]


def _rotation(yaw: float, pitch: float, roll: float) -> np.ndarray:
    """Yaw about Z, after pitch about Y, after roll about X (all radians)."""
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    rz = np.array([[cy, -sy, 0.0], [sy, cy, 0.0], [0.0, 0.0, 1.0]])
    ry = np.array([[cp, 0.0, sp], [0.0, 1.0, 0.0], [-sp, 0.0, cp]])
    rx = np.array([[1.0, 0.0, 0.0], [0.0, cr, -sr], [0.0, sr, cr]])
    return rz @ ry @ rx


def world_triangles(p: Placed, local: Optional[np.ndarray] = None) -> np.ndarray:
    """``p``'s collidable triangles in world space, (T, 3, 3): scaled, turned
    and moved as the client places the object."""
    tri = collidable_triangles(p.model) if local is None else local
    rot = _rotation(p.yaw, p.pitch, p.roll)
    return tri @ rot.T * p.scale + np.array([p.x, p.y, p.z])


def _placed_triangles(placed: Sequence[Placed], locals_: Dict[int, np.ndarray]):
    """Every placed object's :func:`world_triangles`, concatenated in ``placed`` order,
    and each triangle's owner (its index in ``placed``). ``locals_`` caches each model's
    :func:`collidable_triangles` by ``id``.

    The same floats as calling :func:`world_triangles` per object, but the objects that
    place one model are turned in one stacked ``matmul`` (each 3 x 3 slice is the same
    product as the single one); a huge dense zone's ~8000 trees took ~0.2 s one by one.
    A rotation with no pitch or roll is its yaw matrix: ``rz @ I @ I`` is ``rz``."""
    per_model: Dict[int, List[int]] = {}
    for k, p in enumerate(placed):
        loc = locals_.get(id(p.model))
        if loc is None:
            loc = locals_[id(p.model)] = collidable_triangles(p.model)
        if len(loc):
            per_model.setdefault(id(p.model), []).append(k)
    if not per_model:
        return np.zeros((0, 3, 3)), np.zeros(0, np.int32)
    world: Dict[int, np.ndarray] = {}
    for mid, ks in per_model.items():
        loc = locals_[mid]
        rots = np.empty((len(ks), 3, 3))
        moves = np.empty((len(ks), 3))
        scales = np.empty(len(ks))
        for n, k in enumerate(ks):
            p = placed[k]
            if p.pitch == 0.0 and p.roll == 0.0:
                cy, sy = math.cos(p.yaw), math.sin(p.yaw)
                rots[n] = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
            else:
                rots[n] = _rotation(p.yaw, p.pitch, p.roll)
            moves[n] = (p.x, p.y, p.z)
            scales[n] = p.scale
        out = np.matmul(loc[None], rots.transpose(0, 2, 1)[:, None])
        out = out * scales[:, None, None, None] + moves[:, None, None, :]
        for n, k in enumerate(ks):
            world[k] = out[n]
    order = sorted(world)
    tris = np.concatenate([world[k] for k in order])
    own = np.repeat(np.asarray(order, dtype=np.int32),
                    [len(world[k]) for k in order]).astype(np.int32)
    return tris, own


# ---------------------------------------------------------------------------
# The ground raster
# ---------------------------------------------------------------------------

@dataclass
class GroundRaster:
    """Pixel centres ``xs`` x ``ys``, which pixels are reached ground
    (``walk``), the ground height under each, and Spawn's pixel.

    Ground height comes from ``face_of`` (the TER face under each pixel) and
    ``face_verts`` (each face's corners), or is ``flat_z`` everywhere.
    ``cell_origin`` / ``cell_res`` name a pixel by its terrain cell in
    failures; without them a pixel is named by its world XY."""

    xs: np.ndarray
    ys: np.ndarray
    walk: np.ndarray
    spawn: Tuple[int, int]
    face_of: Optional[np.ndarray] = None
    face_verts: Optional[np.ndarray] = None
    flat_z: float = 0.0
    cell_origin: Optional[Tuple[float, float]] = None
    cell_res: Optional[float] = None

    @property
    def step(self) -> float:
        return float(self.xs[1] - self.xs[0]) if len(self.xs) > 1 else GATE_STEP

    def z_at(self, ii: np.ndarray, jj: np.ndarray) -> np.ndarray:
        """Ground height at pixels (ii, jj): the face's plane at the centre."""
        if self.face_of is None:
            return np.full(np.shape(ii), self.flat_z, dtype=np.float64)
        t = self.face_verts[self.face_of[ii, jj]]
        return _plane_z(t, self.xs[ii], self.ys[jj])

    def index(self, x: float, y: float) -> Tuple[int, int]:
        x0, y0, s = self.xs[0], self.ys[0], self.step
        i = min(max(int(round((x - x0) / s)), 0), len(self.xs) - 1)
        j = min(max(int(round((y - y0) / s)), 0), len(self.ys) - 1)
        return i, j

    def name(self, i: int, j: int) -> str:
        x, y = float(self.xs[i]), float(self.ys[j])
        if self.cell_origin is not None and self.cell_res:
            ox, oy = self.cell_origin
            return f"playable cell ({int((x - ox) // self.cell_res)},{int((y - oy) // self.cell_res)})"
        return f"({x:.0f}, {y:.0f})"


def flat_raster(x0: float, y0: float, x1: float, y1: float, step: float,
                z: float = 0.0) -> GroundRaster:
    """A flat, all-walkable raster over a box (an opening's local frame)."""
    xs = np.arange(x0 + step / 2, x1, step)
    ys = np.arange(y0 + step / 2, y1, step)
    return GroundRaster(xs=xs, ys=ys, walk=np.ones((len(xs), len(ys)), bool),
                        spawn=(0, 0), flat_z=z)


def _plane_z(t: np.ndarray, px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """z of each triangle's plane (``t`` (N, 3, 3)) at (px, py); a vertical
    triangle gives its lowest corner."""
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    n = np.cross(b - a, c - a)
    nz = n[:, 2]
    ok = np.abs(nz) > 1e-12
    safe = np.where(ok, nz, 1.0)
    z = a[:, 2] - (n[:, 0] * (px - a[:, 0]) + n[:, 1] * (py - a[:, 1])) / safe
    return np.where(ok, z, t[:, :, 2].min(axis=1))


# ---------------------------------------------------------------------------
# Coverage
# ---------------------------------------------------------------------------

def _next(a: np.ndarray) -> np.ndarray:
    """``np.roll(a, -1, axis=1)``: each row's next corner (the first after the last)."""
    return np.concatenate([a[:, 1:], a[:, :1]], axis=1)


def _clip_cols(cols, sign: float, c: np.ndarray):
    """:func:`_clip` on the corners' coordinates as columns ``(x, y, z)``, each (N, K):
    returns the (N, 2K) columns and which rows are non-empty. The same floats as
    :func:`_clip` (step 127): each corner and cut point is worked out by the same
    arithmetic, only without the (N, K, 3) copies a roll, a stack and a gather made."""
    n, k = cols[2].shape
    d = sign * (cols[2] - c[:, None])
    dn = _next(d)
    keep = d >= 0
    cross = keep != (dn >= 0)
    denom = np.where(cross, d - dn, 1.0)
    t = np.where(cross, d / denom, 0.0)
    ok = np.empty((n, 2 * k), dtype=bool)
    ok[:, 0::2], ok[:, 1::2] = keep, cross
    idx = np.where(ok, np.arange(2 * k)[None, :], -1)
    idx = np.maximum.accumulate(idx, axis=1)
    idx = np.where(idx < 0, idx[:, -1:], idx)
    pick = np.maximum(idx, 0) + (2 * k) * np.arange(n)[:, None]
    out = []
    for p in cols:
        q = np.empty((n, 2 * k))
        q[:, 0::2], q[:, 1::2] = p, p + t * (_next(p) - p)
        out.append(q.ravel()[pick])
    return out, ok.any(axis=1)


def _clip(poly: np.ndarray, sign: float, c: np.ndarray):
    """Clip convex polygons ``poly`` (N, K, 3) to ``sign * (z - c) >= 0``.
    Returns (N, 2K, 3) polygons (missing corners repeat a neighbour) and which
    rows are non-empty."""
    cols, ok = _clip_cols([poly[..., m] for m in range(3)], sign, c)
    return np.stack(cols, axis=-1), ok


def _dist_cols(x: np.ndarray, y: np.ndarray, px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """:func:`_dist_to_polygon` on the corners' columns ``x``, ``y`` (N, M): the same
    floats (step 127), each term written per coordinate (``ab ** 2`` summed over x and
    y is ``abx * abx + aby * aby``; the area's sum is over the same (N, M) array)."""
    abx, aby = _next(x) - x, _next(y) - y
    apx, apy = px[:, None] - x, py[:, None] - y
    l2 = abx * abx + aby * aby
    t = np.clip((apx * abx + apy * aby) / np.where(l2 > 0, l2, 1.0), 0.0, 1.0)
    qx, qy = apx - t * abx, apy - t * aby
    d = np.sqrt(qx * qx + qy * qy).min(axis=1)
    cr = abx * apy - aby * apx
    area = 0.5 * np.abs((x * _next(y) - _next(x) * y).sum(axis=1))
    inside = (area > 1e-9) & ((cr >= -1e-9).all(axis=1) | (cr <= 1e-9).all(axis=1))
    return np.where(inside, 0.0, d)


def _dist_to_polygon(poly: np.ndarray, px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """Plan distance from (px, py) to each convex polygon (N, M, 2+), zero
    inside. A polygon of no area (a wall seen from above) is its edges."""
    return _dist_cols(np.ascontiguousarray(poly[..., 0]), np.ascontiguousarray(poly[..., 1]),
                      px, py)


def _pairs(lo_i, hi_i, lo_j, hi_j):
    """All (row, i, j) with lo <= i < hi, lo <= j < hi per row."""
    ni = np.maximum(hi_i - lo_i, 0)
    nj = np.maximum(hi_j - lo_j, 0)
    n = ni * nj
    total = int(n.sum())
    if total == 0:
        e = np.zeros(0, np.int64)
        return e, e, e
    row = np.repeat(np.arange(len(n)), n)
    off = np.arange(total) - np.repeat(np.cumsum(n) - n, n)
    njr = nj[row]
    return row, lo_i[row] + off // njr, lo_j[row] + off % njr


def _batches(counts: np.ndarray, limit: int = _BATCH):
    """Split rows into consecutive runs of about ``limit`` pairs."""
    start, acc = 0, 0
    for k, c in enumerate(counts.tolist()):
        if acc and acc + c > limit:
            yield start, k
            start, acc = k, 0
        acc += c
    if start < len(counts):
        yield start, len(counts)


class Coverage:
    """Which pixels the triangles cover, and which object (index into the
    owners passed in) last covered each (-1 for none).

    Made from the two rasters, or (:meth:`of_pixels`, step 176) from the covered
    pixels' flat indices and objects alone: each raster is then filled the first time
    it is read, so a caller reading only ``covered`` never fills the int32 ``owner``
    raster (~180 MB at huge)."""

    def __init__(self, covered: np.ndarray, owner: np.ndarray) -> None:
        self.__dict__.update(covered=covered, owner=owner)

    @classmethod
    def of_pixels(cls, shape: Tuple[int, int], pix: np.ndarray, obj: np.ndarray) -> "Coverage":
        """Coverage of the pixels at flat indices ``pix`` (each once), owned by ``obj``."""
        cov = cls.__new__(cls)
        cov._shape, cov._pix, cov._obj = shape, pix, obj
        return cov

    @cached_property
    def covered(self) -> np.ndarray:
        out = np.zeros(self._shape, dtype=bool)
        out.flat[self._pix] = True
        return out

    @cached_property
    def owner(self) -> np.ndarray:
        out = np.full(self._shape, -1, dtype=np.int32)
        out.flat[self._pix] = self._obj
        return out

    def __repr__(self) -> str:
        return f"Coverage(covered={self.covered!r}, owner={self.owner!r})"


def _span_pairs(lo_i, hi_i, lo_j, hi_j):
    """:func:`_pairs`'s (row, i, j), in its order, built by repeats instead of an
    integer division and remainder per pair (step 122): one run of ``j`` per (row, i)."""
    ni = np.maximum(hi_i - lo_i, 0)
    nj = np.maximum(hi_j - lo_j, 0)
    total = int((ni * nj).sum())
    if total == 0:
        e = np.zeros(0, np.int64)
        return e, e, e
    srow = np.repeat(np.arange(len(ni)), ni)
    si = np.arange(len(srow)) - np.repeat(np.cumsum(ni) - ni, ni) + lo_i[srow]
    slen = nj[srow]
    keep = slen > 0
    srow, si, slen = srow[keep], si[keep], slen[keep]
    jj = np.arange(total) - np.repeat(np.cumsum(slen) - slen - lo_j[srow], slen)
    return np.repeat(srow, slen), np.repeat(si, slen), jj


def _ground_z(ground: GroundRaster, ii: np.ndarray, jj: np.ndarray) -> np.ndarray:
    """:meth:`GroundRaster.z_at` (the same floats), each face's plane worked out once per
    run of pixels on it (step 122): pixels come a row at a time, so neighbours mostly
    share a face. The plane is :func:`_plane_z`'s, its ``np.cross`` written out term by
    term (the same products and differences)."""
    if ground.face_of is None or not len(ii):
        return ground.z_at(ii, jj)
    f = ground.face_of[ii, jj]
    start = np.r_[True, f[1:] != f[:-1]]
    run = np.cumsum(start) - 1
    t = ground.face_verts[f[start]]
    a0, a1, a2 = t[:, 0, 0], t[:, 0, 1], t[:, 0, 2]
    u0, u1, u2 = t[:, 1, 0] - a0, t[:, 1, 1] - a1, t[:, 1, 2] - a2
    v0, v1, v2 = t[:, 2, 0] - a0, t[:, 2, 1] - a1, t[:, 2, 2] - a2
    n0, n1, nz = u1 * v2 - u2 * v1, u2 * v0 - u0 * v2, u0 * v1 - u1 * v0
    ok = np.abs(nz) > 1e-12
    safe = np.where(ok, nz, 1.0)
    z = a2[run] - (n0[run] * (ground.xs[ii] - a0[run])
                   + n1[run] * (ground.ys[jj] - a1[run])) / safe[run]
    return np.where(ok[run], z, t[:, :, 2].min(axis=1)[run])


class _Heights:
    """Ground heights round each object, worked out once per :func:`coverage` (step 122):
    every pixel of each owner's box (the union of its triangles' boxes ``i0:i1`` x
    ``j0:j1``) by :func:`_ground_z`, so a pair's ground height is a read, not a plane per
    pair or a sort to find each pixel once. A pixel's height is its own, so the floats
    are :meth:`GroundRaster.z_at`'s. ``at(rows, ii, jj)`` reads triangle
    ``rows``' pixels, each inside its box; ``cell`` gives their indices into the table.

    Step 188 keeps each cell's pixel (``pix``, its flat index in the ground raster) and
    each triangle's owner box's lowest and highest ground (``g_lo``, ``g_hi``, NaNs left
    out): a triangle's pixels lie in that box, so a triangle wholly under
    ``g_lo + low`` or over ``g_hi + high`` meets no pixel's band."""

    def __init__(self, ground: GroundRaster, owners: np.ndarray, i0, i1, j0, j1) -> None:
        n_own = int(owners.max()) + 1 if len(owners) else 0
        big = np.iinfo(np.int64).max
        oi0, oj0 = np.full(n_own, big), np.full(n_own, big)
        oi1, oj1 = np.zeros(n_own, np.int64), np.zeros(n_own, np.int64)
        has = (i1 > i0) & (j1 > j0)
        o = owners[has]
        np.minimum.at(oi0, o, i0[has])
        np.maximum.at(oi1, o, i1[has])
        np.minimum.at(oj0, o, j0[has])
        np.maximum.at(oj1, o, j1[has])
        used = oi1 > 0
        oi0, oj0 = np.where(used, oi0, 0), np.where(used, oj0, 0)
        onj = np.maximum(oj1 - oj0, 0)
        area = np.maximum(oi1 - oi0, 0) * onj
        _, ii, jj = _span_pairs(oi0, oi1, oj0, oj1)
        self.z = _ground_z(ground, ii, jj)
        self.pix = ii * len(ground.ys) + jj
        start = np.cumsum(area) - area
        base = start - oi0 * onj - oj0   # flat index of pixel (0, 0)
        self._base = base[owners]
        self._nj = onj[owners]
        # Each owner's cells are one run of ``z``: its lowest and highest ground.
        g_lo, g_hi = np.full(n_own, np.nan), np.full(n_own, np.nan)
        some = np.flatnonzero(area > 0)
        if len(some):
            g_lo[some] = np.fmin.reduceat(self.z, start[some])
            g_hi[some] = np.fmax.reduceat(self.z, start[some])
        self.g_lo, self.g_hi = g_lo[owners], g_hi[owners]

    def cell(self, rows: np.ndarray, ii: np.ndarray, jj: np.ndarray) -> np.ndarray:
        return self._base[rows] + ii * self._nj[rows] + jj

    def at(self, rows: np.ndarray, ii: np.ndarray, jj: np.ndarray) -> np.ndarray:
        return self.z[self.cell(rows, ii, jj)]


def _band_pairs(ground: GroundRaster, lo: np.ndarray, hi: np.ndarray, low: float,
                high: float, spans, a: int, b: int, skip: Optional[np.ndarray] = None):
    """Rule 1's (triangle, pixel) pairs for triangles ``a:b``: each pixel in the
    triangle's grown box whose band meets the triangle's z span (the quick reject:
    a triangle wholly under or over the band can't touch it), leaving out the
    :class:`_Heights` cells ``skip`` marks (step 188: a flag per cell, not a raster).
    Returns the rows, the pixels, their ground heights (read from ``spans``'
    :class:`_Heights`, built on these same grown boxes) and their cells."""
    i0, i1, j0, j1, _, heights = spans
    row, ii, jj = _span_pairs(i0[a:b], i1[a:b], j0[a:b], j1[a:b])
    row = row + a
    cell = heights.cell(row, ii, jj)
    if skip is not None:
        keep = ~skip[cell]
        row, ii, jj, cell = row[keep], ii[keep], jj[keep], cell[keep]
    g = heights.z[cell]
    keep = (hi[row, 2] >= g + low) & (lo[row, 2] <= g + high)
    return row[keep], ii[keep], jj[keep], g[keep], cell[keep]


def _plan_near(tri: np.ndarray, px: np.ndarray, py: np.ndarray, reach: float) -> np.ndarray:
    """Whether (px, py) lies within ``reach`` of each triangle's plan (inside it, or
    that near an edge): a cheap test that keeps every pair the band's clip could
    find near (its part in the band lies inside the triangle)."""
    r2 = reach * reach
    near = np.zeros(len(tri), dtype=bool)
    pos = np.ones(len(tri), dtype=bool)
    neg = np.ones(len(tri), dtype=bool)
    for k in range(3):
        ax, ay = tri[:, k, 0], tri[:, k, 1]
        ex, ey = tri[:, (k + 1) % 3, 0] - ax, tri[:, (k + 1) % 3, 1] - ay
        wx, wy = px - ax, py - ay
        l2 = ex * ex + ey * ey
        t = np.clip((wx * ex + wy * ey) / np.where(l2 > 0, l2, 1.0), 0.0, 1.0)
        dx, dy = wx - t * ex, wy - t * ey
        near |= dx * dx + dy * dy <= r2
        cr = ex * wy - ey * wx
        pos &= cr >= 0
        neg &= cr <= 0
    return near | pos | neg


def _band_hits(ground: GroundRaster, tris: np.ndarray, radius: float, low: float,
               high: float, row, ii, jj, g) -> np.ndarray:
    """For each pair, whether the triangle clipped to the pixel's band comes within
    ``radius`` of the pixel's centre in plan."""
    return _clip_hits(tris[row], ground.xs[ii], ground.ys[jj], g, radius, low, high)


def _clip_hits(t: np.ndarray, px: np.ndarray, py: np.ndarray, g: np.ndarray, radius: float,
               low: float, high: float) -> np.ndarray:
    """:func:`_band_hits` on the pairs' triangles ``t`` and pixel centres, already read."""
    cols, ok1 = _clip_cols([t[:, :, 0], t[:, :, 1], t[:, :, 2]], 1.0, g + low)
    (x, y, _z), ok2 = _clip_cols(cols, -1.0, g + high)
    ok = ok1 & ok2
    hit = np.zeros(len(t), dtype=bool)
    hit[ok] = _dist_cols(x[ok], y[ok], px[ok], py[ok]) <= radius
    return hit


def _near_each(ground, tris, owners, radius, low, high, lo, hi, spans, covered, owner):
    """Rule 1, every pair clipped and measured, in triangle order (a later
    triangle's object takes the pixel)."""
    for a, b in _batches(spans[4]):
        row, ii, jj, g, _ = _band_pairs(ground, lo, hi, low, high, spans, a, b)
        if len(row) == 0:
            continue
        hit = _band_hits(ground, tris, radius, low, high, row, ii, jj, g)
        ci, cj = ii[hit], jj[hit]
        covered[ci, cj] = True
        owner[ci, cj] = owners[row[hit]]


#: How far past the radius the plan pre-test keeps a pair (u). The triangle's part in
#: a band lies inside the whole triangle, so it is never nearer in plan; the slack only
#: absorbs rounding, so no pair the clip would find near is dropped.
_PLAN_SLACK = 1e-6
#: Pairs per numpy batch of the clip-and-measure step: small enough that its
#: (pairs, 12, 3) temporaries stay in cache.
_CLIP_BATCH = 4_000
#: How far inside the radius :func:`_sure_hits` must find a point (u): far above the
#: rounding of the clip and the distance (~1e-11 u at the zone's ~1e4 u coordinates),
#: so a pair it calls a hit is one the clip calls a hit.
_SURE_MARGIN = 1e-6


def _sure_hits(tri: np.ndarray, px: np.ndarray, py: np.ndarray, g: np.ndarray,
               low: float, high: float, reach: float) -> np.ndarray:
    """Pairs the clip would surely call a hit, found without clipping (step 96): the
    triangle's slice at the band's middle height ``g + (low + high) / 2`` is a segment
    (or a point) inside the triangle's part in the band, so a pixel centre within
    ``reach`` of it in plan is within the radius of that part. Clipping then measures
    that part; ``reach`` is the radius less :data:`_SURE_MARGIN`, so rounding can't
    take the answer back. False where the slice misses the triangle or is too far:
    those pairs are clipped as before. Trunk sides span the band, so most are settled
    here; at huge dense about half the clips go."""
    zm = g + 0.5 * (low + high)
    qs, valid = [], []
    for k in range(3):
        a, b = tri[:, k], tri[:, (k + 1) % 3]
        da, db = a[:, 2] - zm, b[:, 2] - zm
        ok = ((da <= 0) & (db >= 0) | (da >= 0) & (db <= 0)) & (da != db)
        s = np.where(ok, da / np.where(ok, da - db, 1.0), 0.0)
        qs.append(a[:, :2] + s[:, None] * (b[:, :2] - a[:, :2]))
        valid.append(ok)
    p = np.stack([px, py], axis=-1)
    best = np.full(len(tri), np.inf)
    for m, n in ((0, 1), (1, 2), (0, 2)):
        both = valid[m] & valid[n]
        if not both.any():
            continue
        a, ab = qs[m], qs[n] - qs[m]
        ap = p - a
        l2 = (ab * ab).sum(-1)
        t = np.clip((ap * ab).sum(-1) / np.where(l2 > 0, l2, 1.0), 0.0, 1.0)
        d = np.sqrt(((ap - t[:, None] * ab) ** 2).sum(-1))
        best = np.where(both, np.minimum(best, d), best)
    return best <= reach


def _sure_misses(tri: np.ndarray, px: np.ndarray, py: np.ndarray, g: np.ndarray,
                 low: float, high: float, reach: float) -> np.ndarray:
    """Pairs the clip would surely call a miss, found without clipping (step 113): a
    sloped triangle's part in the band lies in the strip of plan where its plane is
    between ``g + low`` and ``g + high``, so a pixel centre farther than ``reach`` from
    that strip is farther from the part. The distance is the plane's height off the band
    over its slope (exact but for rounding far under :data:`_SURE_MARGIN`, which
    ``reach`` adds to the radius). False for a level or upright triangle (no strip, or
    no slope to measure it by) and wherever the strip is in reach: those are clipped."""
    a = tri[:, 0]
    n = np.cross(tri[:, 1] - a, tri[:, 2] - a)
    nh = np.sqrt(n[:, 0] * n[:, 0] + n[:, 1] * n[:, 1])
    nz = np.abs(n[:, 2])
    ok = (nz > 1e-9 * nh) & (nh > 0)
    safe = np.where(ok, n[:, 2], 1.0)
    z = a[:, 2] - (n[:, 0] * (px - a[:, 0]) + n[:, 1] * (py - a[:, 1])) / safe
    off = np.maximum(z - (g + high), (g + low) - z)     # the plane's height off the band
    return ok & (off * nz > reach * np.where(ok, nh, 1.0))


def _near_by_object(ground, tris, owners, radius, low, high, lo, hi, spans, skip):
    """Rule 1 as :func:`_near_each` decides it, for owners in triangle order (each
    object's triangles one run, as ``check_footprints`` passes them): a pixel is the
    last covering object's, so only whether ANY of an object's triangles covers a pixel
    matters, not which. So each (object, pixel) is settled by its triangles nearest in
    plan first, and the rest are clipped only where that one misses; a pair whose whole
    triangle is beyond the radius in plan is never clipped (its band part can't be
    nearer), nor one in a cell ``skip`` marks (Rule 2 takes its pixel, whatever Rule 1
    says).
    The pairs clipped are clipped by the same arithmetic, so the pixels covered and
    their owners are :func:`_near_each`'s.

    Each (object, pixel) is one cell of ``spans``' :class:`_Heights` table (each
    object's grown box, pixel by pixel, objects in order), so the pairs are grouped by
    that cell's index, not sorted (step 176): the nearest triangle of each cell is found
    by a least-per-cell pass, ties to the earliest pair as the old stable sort took them.
    Returns the covered pixels' flat indices and their objects, one per pixel.

    A triangle wholly under or over every band of its owner's box (its
    :class:`_Heights` ``g_lo`` and ``g_hi``) has no pair the band keeps, so its pixels
    are never listed (step 188): at huge dense, the canopies, about half the pairs."""
    ny = len(ground.ys)
    heights = spans[5]
    n_cell = len(heights.z)
    live = (hi[:, 2] >= heights.g_lo + low) & (lo[:, 2] <= heights.g_hi + high)
    i0, i1, j0, j1, counts, _ = spans
    spans = (i0, np.where(live, i1, i0), j0, j1, np.where(live, counts, 0), heights)
    # Each triangle's box centre in plan, as ``(lo + hi) * 0.5`` per pair made it.
    cx, cy = ((lo[:, :2] + hi[:, :2]) * 0.5).T.copy()
    rows, iis, jjs, gs, pres, cells = [], [], [], [], [], []
    for a, b in _runs_of(spans[4]):
        row, ii, jj, g, cell = _band_pairs(ground, lo, hi, low, high, spans, a, b, skip)
        if len(row) == 0:
            continue
        px, py = ground.xs[ii], ground.ys[jj]
        keep = _plan_near(tris[row], px, py, radius + _PLAN_SLACK)
        row, ii, jj, g, px, py, cell = (row[keep], ii[keep], jj[keep], g[keep], px[keep],
                                        py[keep], cell[keep])
        # Plan distance to the triangle's box centre: which of an object's triangles
        # to clip first (any order gives the same answer; the nearest usually hits).
        rows.append(row)
        iis.append(ii)
        jjs.append(jj)
        gs.append(g)
        pres.append((cx[row] - px) ** 2 + (cy[row] - py) ** 2)
        cells.append(cell)
    if not rows:
        return _EMPTY_HITS
    row, ii, jj, g, pre, cell = (np.concatenate(p) if len(p) > 1 else p[0]
                                 for p in (rows, iis, jjs, gs, pres, cells))
    n = len(row)
    if n == 0:
        return _EMPTY_HITS
    # Each cell's nearest pair (the earliest of equals): the old (cell, pre) sort's first.
    best = np.full(n_cell, np.inf)
    np.minimum.at(best, cell, pre)
    tie = np.flatnonzero(pre == best[cell])
    pick = np.full(n_cell, n, dtype=np.int64)
    np.minimum.at(pick, cell[tie], tie)
    first = pick[pick < n]                  # one pair per cell, by cell

    def hits(sel, pretest):
        out = np.zeros(len(sel), dtype=bool)
        for s in range(0, len(sel), _CLIP_BATCH):
            k = sel[s:s + _CLIP_BATCH]
            # Each pair's triangle and pixel read once for all three tests (step 188).
            t, px, py, gk = tris[row[k]], ground.xs[ii[k]], ground.ys[jj[k]], g[k]
            res = np.zeros(len(k), dtype=bool)
            todo = np.ones(len(k), dtype=bool)
            if pretest:
                # A pair the mid-band slice already settles needs no clip (step 96).
                res = _sure_hits(t, px, py, gk, low, high, radius - _SURE_MARGIN)
                todo = ~res
                t, px, py, gk = t[todo], px[todo], py[todo], gk[todo]
            # Nor one the triangle's band strip keeps out of reach (step 113).
            far = _sure_misses(t, px, py, gk, low, high, radius + _SURE_MARGIN)
            todo[todo] = ~far
            if not far.all():
                near = ~far
                res[todo] = _clip_hits(t[near], px[near], py[near], gk[near],
                                       radius, low, high)
            out[s:s + len(res)] = res
        return out

    # The nearest triangles mostly hit, so they are tried by the slice first; the
    # rest mostly miss, which the slice can't tell, so they go straight to the clip.
    hit = np.zeros(n_cell, dtype=bool)      # one flag per (object, pixel)
    hit[cell[first]] = hits(first, True)
    rest = np.ones(n, dtype=bool)
    rest[first] = False
    rest = np.flatnonzero(rest & ~hit[cell])
    hit[cell[rest[hits(rest, False)]]] = True
    sel = first[hit[cell[first]]]           # ascending: object, then pixel
    if not len(sel):                        # pairs near in plan, none in the band
        return _EMPTY_HITS
    obj = owners[row[sel]].astype(np.int64)
    pix = ii[sel] * ny + jj[sel]
    by_pix = np.argsort(pix, kind="stable")  # objects stay ascending within a pixel
    pix, obj = pix[by_pix], obj[by_pix]
    last = np.r_[pix[1:] != pix[:-1], True]  # the last object covering each pixel
    return pix[last], obj[last]


_EMPTY_HITS = (np.zeros(0, np.int64), np.zeros(0, np.int64))


def coverage(ground: GroundRaster, tris: np.ndarray, owners: np.ndarray,
             radius: float, low: float, high: float, *, by_object: bool = True) -> Coverage:
    """Pixels a body of ``radius`` can't stand on: near a triangle clipped to
    the band ``[g + low, g + high]`` above the pixel's ground ``g``, or inside a
    solid (see the module docstring).

    ``by_object`` False clips every (triangle, pixel) pair (:func:`_near_each`), the
    reference :func:`_near_by_object` must equal; owners out of triangle order
    always take that path."""
    nx, ny = len(ground.xs), len(ground.ys)
    if len(tris) == 0:
        return Coverage.of_pixels((nx, ny), *_EMPTY_HITS)
    x0, y0, s = float(ground.xs[0]), float(ground.ys[0]), ground.step
    # ``tris.min(axis=1)`` and ``max``, corner by corner in the same order (the same
    # floats), without the reduction's slow stride over three corners (step 176).
    lo = np.minimum(np.minimum(tris[:, 0], tris[:, 1]), tris[:, 2])
    hi = np.maximum(np.maximum(tris[:, 0], tris[:, 1]), tris[:, 2])

    def span(a, b, x00, n):
        i0 = np.clip(np.ceil((a - x00) / s).astype(np.int64), 0, n)
        i1 = np.clip(np.floor((b - x00) / s).astype(np.int64) + 1, 0, n)
        return i0, i1

    # Rule 1 reads pixels in each triangle's box grown by the radius; Rule 2 in its
    # box. Both read their ground heights from one table over the grown boxes.
    i0, i1 = span(lo[:, 0] - radius, hi[:, 0] + radius, x0, nx)
    j0, j1 = span(lo[:, 1] - radius, hi[:, 1] + radius, y0, ny)
    heights = _Heights(ground, owners, i0, i1, j0, j1)

    # Rule 2 (inside a solid) is found first and written last: the pixels it takes
    # are its whatever Rule 1 says of them, so Rule 1 can leave them out.
    inside = _inside_solids(ground, tris, owners, low, lo, hi, span, heights)

    # Rule 1: near a triangle's part in the band.
    counts = np.maximum(i1 - i0, 0) * np.maximum(j1 - j0, 0)
    spans = (i0, i1, j0, j1, counts, heights)
    if by_object and (len(owners) < 2 or bool((np.diff(owners) >= 0).all())):
        # Rule 1 leaves Rule 2's pixels out, so the two pixel sets are apart and the
        # rasters need only be filled when read (step 176).
        # Rule 2's pixels as flags on the height table's cells, not a full-size raster
        # (step 188): each cell is one pixel of one object's box.
        skip = None
        if inside is not None and len(inside[0]):
            keys = inside[0] * ny + inside[1]           # ascending, each once
            at = np.minimum(np.searchsorted(keys, heights.pix), len(keys) - 1)
            skip = keys[at] == heights.pix
        pix, obj = _near_by_object(ground, tris, owners, radius, low, high, lo, hi,
                                   spans, skip)
        if inside is not None:
            fi, fj, o = inside
            pix = np.concatenate([pix, fi * ny + fj])
            obj = np.concatenate([obj, o.astype(np.int64)])
        return Coverage.of_pixels((nx, ny), pix, obj)
    covered = np.zeros((nx, ny), dtype=bool)
    owner = np.full((nx, ny), -1, dtype=np.int32)
    _near_each(ground, tris, owners, radius, low, high, lo, hi,
               spans, covered, owner)
    if inside is not None:
        fi, fj, o = inside
        covered[fi, fj] = True
        owner[fi, fj] = o
    return Coverage(covered, owner)


def _runs_of(counts: np.ndarray, limit: int = _BATCH):
    """Consecutive runs of rows holding at most ``limit`` pairs (a row over it alone),
    found by a search per run, not a step per row as :func:`_batches` takes (step 127).
    Runs only bound the memory: the pairs, and their order, are the same however cut."""
    ends = np.cumsum(counts)
    a = 0
    while a < len(counts):
        base = int(ends[a - 1]) if a else 0
        b = max(int(np.searchsorted(ends, base + limit, side="right")), a + 1)
        yield a, b
        a = b


def _inside_solids(ground: GroundRaster, tris: np.ndarray, owners: np.ndarray,
                   low: float, lo: np.ndarray, hi: np.ndarray, span, heights: _Heights):
    """Rule 2: inside a solid. The first triangle above the band's floor, in plan
    over the pixel, faces up. Returns those pixels and their objects, or None.

    Each triangle's corners, edges and normal are read per pair from arrays made once
    (step 122), by the same arithmetic as before: the edge test's terms, and
    :func:`_plane_z`'s with its normal (every triangle here has ``|nz| > 1e-9``, so the
    plane, never the corner fallback); ground heights come from ``heights``."""
    nx, ny = len(ground.xs), len(ground.ys)
    x0, y0 = float(ground.xs[0]), float(ground.ys[0])
    # The corners as columns, and ``np.cross``'s normal written out term by term (the
    # same products and differences, step 188), without its stacked copies.
    vx = [np.ascontiguousarray(tris[:, k, 0]) for k in range(3)]
    vy = [np.ascontiguousarray(tris[:, k, 1]) for k in range(3)]
    vz = [np.ascontiguousarray(tris[:, k, 2]) for k in range(3)]
    u0, u1, u2 = vx[1] - vx[0], vy[1] - vy[0], vz[1] - vz[0]
    w0, w1, w2 = vx[2] - vx[0], vy[2] - vy[0], vz[2] - vz[0]
    n2 = u0 * w1 - u1 * w0
    flat = np.abs(n2) > 1e-9
    idx = np.nonzero(flat)[0]
    if len(idx):
        n0, n1 = u1 * w2 - u2 * w1, u2 * w0 - u0 * w2
        if len(idx) < len(tris):
            vx, vy = [v[idx] for v in vx], [v[idx] for v in vy]
            n0, n1, n2, az = n0[idx], n1[idx], n2[idx], vz[0][idx]
        else:
            az = vz[0]
        i0, i1 = span(lo[idx, 0], hi[idx, 0], x0, nx)
        j0, j1 = span(lo[idx, 1], hi[idx, 1], y0, ny)
        counts = np.maximum(i1 - i0, 0) * np.maximum(j1 - j0, 0)
        ex = [vx[(k + 1) % 3] - vx[k] for k in range(3)]
        ey = [vy[(k + 1) % 3] - vy[k] for k in range(3)]
        up, own = n2 > 0, owners[idx]
        keys, zs, ups, objs = [], [], [], []
        for a, b in _runs_of(counts):
            r, ii, jj = _span_pairs(i0[a:b], i1[a:b], j0[a:b], j1[a:b])
            if len(r) == 0:
                continue
            r = r + a
            px, py = ground.xs[ii], ground.ys[jj]
            # Inside the triangle's plan (either winding).
            w = [ex[k][r] * (py - vy[k][r]) - ey[k][r] * (px - vx[k][r]) for k in range(3)]
            inside = (((w[0] >= 0) & (w[1] >= 0) & (w[2] >= 0))
                      | ((w[0] <= 0) & (w[1] <= 0) & (w[2] <= 0)))
            r, ii, jj, px, py = r[inside], ii[inside], jj[inside], px[inside], py[inside]
            if len(r) == 0:
                continue
            z = az[r] - (n0[r] * (px - vx[0][r]) + n1[r] * (py - vy[0][r])) / n2[r]
            g = heights.at(idx[r], ii, jj)
            above = z >= g + low
            r = r[above]
            keys.append(ii[above] * ny + jj[above])
            zs.append(z[above])
            ups.append(up[r])
            objs.append(own[r])
        if keys:
            keys = np.concatenate(keys)
            zs = np.concatenate(zs)
            ups = np.concatenate(ups)
            objs = np.concatenate(objs)
            if len(keys):
                order = np.lexsort((zs, keys))
                keys, ups, objs = keys[order], ups[order], objs[order]
                first = np.r_[True, keys[1:] != keys[:-1]]
                k, u, o = keys[first], ups[first], objs[first]
                return k[u] // ny, k[u] % ny, o[u]
    return None


# ---------------------------------------------------------------------------
# Enterables
# ---------------------------------------------------------------------------

def _hull(points: np.ndarray) -> np.ndarray:
    """Convex hull of plan points, counter-clockwise (monotone chain)."""
    pts = np.unique(np.round(points, 6), axis=0)
    if len(pts) < 3:
        return pts
    # Python floats (step 222): the same IEEE doubles as numpy's scalars, read ~5x faster.
    pts = pts[np.lexsort((pts[:, 1], pts[:, 0]))].tolist()

    def half(seq):
        out: List[List[float]] = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out

    lower, upper = half(pts), half(pts[::-1])
    return np.array(lower[:-1] + upper[:-1])


def _in_hull(hull: np.ndarray, px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """Which points lie strictly inside a CCW hull."""
    if len(hull) < 3:
        return np.zeros(np.broadcast(px, py).shape, dtype=bool)
    inside = np.ones(np.broadcast(px, py).shape, dtype=bool)
    for k in range(len(hull)):
        a, b = hull[k], hull[(k + 1) % len(hull)]
        inside &= (b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0]) > 1e-9
    return inside


@dataclass(frozen=True)
class Opening:
    """What the opening measure found for one model at one scale."""

    enterable: bool
    hull: np.ndarray = field(default_factory=lambda: np.zeros((0, 2)))
    narrow: bool = False
    low: bool = False
    width: float = 0.0      # the widest body that gets in (u), when narrow
    height: float = 0.0     # the tallest band that lets a body in (u), when low


def _band_points(tris: np.ndarray, low: float, high: float) -> np.ndarray:
    """Plan corners of the triangles' parts between z = low and z = high."""
    if len(tris) == 0:
        return np.zeros((0, 2))
    poly, ok1 = _clip(tris, 1.0, np.full(len(tris), low))
    poly, ok2 = _clip(poly, -1.0, np.full(len(tris), high))
    return poly[ok1 & ok2][..., :2].reshape(-1, 2)


#: :func:`measure_opening`'s answers by the model's content and the measure's
#: arguments (step 235), most recently used last; at most :data:`_OPENINGS_MAX` kept.
_OPENINGS: "OrderedDict[tuple, Opening]" = OrderedDict()
_OPENINGS_MAX = 512
_OPENINGS_LOCK = threading.Lock()


def measure_opening(local: np.ndarray, scale: float = 1.0,
                    agent: Optional[AgentModel] = None,
                    clear_width: float = CLEAR_WIDTH,
                    head_height: float = HEAD_HEIGHT,
                    step: float = OPENING_STEP) -> Opening:
    """Is the model (collidable triangles ``local``, model space, origin on
    the ground) Enterable at ``scale``, and is its way in at least
    ``clear_width`` wide all the way up to ``head_height``?

    Measured once per model content (step 235): the answer is a function of the
    triangles' bytes and the arguments, so the same model judged again (the gate run
    again after an edit, a build of the same seed) reads the first answer. A cached
    :class:`Opening`'s hull is read-only."""
    agent = agent or AgentModel()
    local = np.asarray(local)
    key = (hashlib.blake2b(np.ascontiguousarray(local).tobytes(), digest_size=16).digest(),
           local.shape, local.dtype.str, float(scale), float(agent.max_step_up),
           float(agent.player_height), float(clear_width), float(head_height), float(step))
    with _OPENINGS_LOCK:
        op = _OPENINGS.get(key)
        if op is not None:
            _OPENINGS.move_to_end(key)
            return op
    op = _measure_opening(local, scale, agent, clear_width, head_height, step)
    op.hull.flags.writeable = False
    with _OPENINGS_LOCK:
        _OPENINGS[key] = op
        while len(_OPENINGS) > _OPENINGS_MAX:
            _OPENINGS.popitem(last=False)
    return op


def _measure_opening(local: np.ndarray, scale: float, agent: AgentModel,
                     clear_width: float, head_height: float, step: float) -> Opening:
    """:func:`measure_opening`, measured."""
    tris = local * scale
    low = agent.max_step_up
    pts = _band_points(tris, low, head_height)
    if len(pts) < 3:
        return Opening(enterable=False)
    hull = _hull(pts)
    if len(hull) < 3:
        return Opening(enterable=False)
    pad = clear_width + 4 * step
    (ax, ay), (bx, by) = pts.min(axis=0) - pad, pts.max(axis=0) + pad
    ground = flat_raster(ax, ay, bx, by, step)
    gx, gy = np.meshgrid(ground.xs, ground.ys, indexing="ij")
    in_hull = _in_hull(hull, gx, gy)
    owners = np.zeros(len(tris), dtype=np.int32)

    def free(radius: float, high: float) -> np.ndarray:
        return ~coverage(ground, tris, owners, radius, low, high).covered

    inside = in_hull & free(step, head_height)
    if inside.sum() * step * step < MIN_INTERIOR:
        return Opening(enterable=False)

    def gets_in(radius: float, high: float) -> bool:
        f = free(radius, high)
        labels, _ = label(f)
        border = set(np.unique(np.r_[labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
        border.discard(0)
        reach = np.isin(labels, list(border))
        return bool((reach & in_hull & f).any())

    grain = step / math.sqrt(2.0)
    r_clear = max(clear_width / 2 - grain, 0.0)
    if gets_in(r_clear, head_height):
        return Opening(enterable=True, hull=hull)
    if gets_in(r_clear, agent.player_height):
        # Wide enough at the body, so something over it is too low.
        lo_h, hi_h = agent.player_height, head_height
        for _ in range(6):
            mid = (lo_h + hi_h) / 2
            lo_h, hi_h = (mid, hi_h) if gets_in(r_clear, mid) else (lo_h, mid)
        return Opening(enterable=True, hull=hull, low=True, height=lo_h)
    lo_r, hi_r = 0.0, r_clear
    for _ in range(6):
        mid = (lo_r + hi_r) / 2
        lo_r, hi_r = (mid, hi_r) if gets_in(mid, head_height) else (lo_r, mid)
    return Opening(enterable=True, hull=hull, narrow=True,
                   width=2 * (lo_r + grain) if lo_r > 0 else 0.0)


# ---------------------------------------------------------------------------
# The check
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class GateFailure:
    """One named failure: ``kind`` (see the module docstring), the objects or
    POI it names (``subjects``), and where. ``where`` is the room (or
    corridor) the room gate found it in; "" on the wilderness gate."""

    kind: str
    subjects: Tuple[str, ...]
    detail: str
    where: str = ""

    def __str__(self) -> str:
        names = ", ".join(self.subjects[:3])
        if len(self.subjects) > 3:
            names += f" and {len(self.subjects) - 3} more"
        return f"{self.kind}: {names}: {self.detail}"


class FootprintReport:
    """The check's failures, the covered pixels and ``reached``: the ground joined to
    Spawn with the Footprints removed. ``reached`` may be given as a function, called
    the first time it is read (step 222: the gate reads only the failures)."""

    def __init__(self, failures: List[GateFailure], covered: np.ndarray, reached) -> None:
        self.failures, self.covered, self._reached = failures, covered, reached

    @property
    def reached(self) -> np.ndarray:
        if callable(self._reached):
            self._reached = self._reached()
        return self._reached

    @property
    def passed(self) -> bool:
        return not self.failures

    def of(self, kind: str) -> List[GateFailure]:
        return [f for f in self.failures if f.kind == kind]


@dataclass(frozen=True)
class POI:
    """A named point that must stand on reached ground."""

    name: str
    x: float
    y: float


def _spawn_label(labels: np.ndarray, mask: np.ndarray, si: int, sj: int) -> int:
    """The label of Spawn's component of ``mask`` (``labels`` its :func:`label`), or 0
    when ``mask`` is empty."""
    lab = labels[si, sj]
    if lab == 0:  # Spawn's own pixel isn't in the mask: use the nearest one
        ii, jj = np.nonzero(mask)
        if len(ii) == 0:
            return 0
        k = int(np.argmin((ii - si) ** 2 + (jj - sj) ** 2))
        lab = labels[ii[k], jj[k]]
    return int(lab)


def _spawn_component(mask: np.ndarray, si: int, sj: int) -> np.ndarray:
    labels, _ = label(mask)
    lab = _spawn_label(labels, mask, si, sj)
    return labels == lab if lab else np.zeros_like(mask)


class _Runs:
    """The 4-connected components of a raster ``mask`` (step 222), as :func:`label`
    finds them, worked out on its runs (each row's spans of True pixels) instead of
    pixel by pixel: one pass over the raster to find where it changes, then a graph of
    the runs that touch across rows. At huge the free ground is ~33M pixels in ~30k
    runs, so this is ~0.03 s where :func:`label` took ~0.15 s. Components are numbered
    from 1 (``n`` of them), but not in :func:`label`'s order."""

    def __init__(self, mask: np.ndarray) -> None:
        nx, ny = mask.shape
        f = np.ascontiguousarray(mask).ravel()
        size = f.size
        v = f.view(np.int8)
        chg = np.flatnonzero(v[1:] != v[:-1]) + 1      # where the raster changes
        up = f[chg]
        rows = np.arange(ny, size, ny)                  # each row's first pixel
        both = rows[f[rows] & f[rows - 1]]              # a run cut only by the row's end
        head = np.zeros(0, np.int64) if size == 0 or not f[0] else np.zeros(1, np.int64)
        tail = np.full(1 if size and f[-1] else 0, size, np.int64)
        self.starts = np.sort(np.concatenate([head, chg[up], both]))
        self.ends = np.sort(np.concatenate([chg[~up], both, tail]))
        self.ny, self.size = ny, size
        # Runs in the next row that overlap each run (4-connected: a shared column).
        row = self.starts // ny
        nxt = (row + 1) * ny
        lo = np.searchsorted(self.ends, nxt + (self.starts - row * ny), side="right")
        hi = np.searchsorted(self.starts, nxt + (self.ends - row * ny), side="left")
        a, b = _expand(lo, np.maximum(hi - lo, 0))
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        m = len(self.starts)
        g = coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(m, m))
        self.n, self.comp = connected_components(g, directed=False)
        self.comp = self.comp + 1

    def labels_at(self, p: np.ndarray) -> np.ndarray:
        """The component of each flat index ``p``, 0 off the mask."""
        r = np.searchsorted(self.starts, p, side="right") - 1
        rc = np.maximum(r, 0)
        on = (r >= 0) & (p < self.ends[rc]) if len(self.starts) else np.zeros(len(p), bool)
        return np.where(on, self.comp[rc] if len(self.starts) else 0, 0)

    def window(self, lab: int, i0: int, i1: int, j0: int, j1: int) -> np.ndarray:
        """``labels[i0:i1, j0:j1] == lab``, :func:`label`'s labels."""
        keys = (np.arange(i0, i1)[:, None] * self.ny + np.arange(j0, j1)[None, :]).ravel()
        return (self.labels_at(keys) == lab).reshape(i1 - i0, j1 - j0)

    def raster(self, lab: int, shape: Tuple[int, int]) -> np.ndarray:
        """``labels == lab``: the component's runs filled in."""
        sel = self.comp == lab
        delta = np.zeros(self.size + 1, np.int8)
        delta[self.starts[sel]] = 1
        delta[self.ends[sel]] -= 1       # an end may meet the next run's start: 0 there
        return np.cumsum(delta[:-1], dtype=np.int8).view(bool).reshape(shape)


def _cut_labels(walk: np.ndarray, labels, n: int, pix: np.ndarray,
                lab_after: int, si: int, sj: int) -> Optional[np.ndarray]:
    """The components of the free ground (``labels``, ``n`` of them: ``walk`` less the
    covered pixels at flat indices ``pix``) that the Footprints cut off: those joined to
    Spawn through ``walk`` but not Spawn's own free one (``lab_after``). None when it
    can't tell without labelling ``walk`` (Spawn's pixel off ``walk``). ``labels`` is
    :func:`label`'s raster, or (step 222) a :class:`_Runs` of the free ground.

    Step 211: ``check_footprints``' ``before & ~covered & ~after`` without labelling
    ``walk`` a second time (~0.15 s at huge). Each free component lies in one component
    of ``walk``, and two free components join in ``walk`` only through covered walk
    pixels, so ``walk``'s components are the free ones joined by a graph over the covered
    walk pixels and their 4-neighbours (the 4-connected :func:`label` both use)."""
    nx, ny = walk.shape
    if not walk[si, sj]:
        return None
    if n == 1 and lab_after == 1:   # the one free component is Spawn's
        return np.zeros(0, np.int64)
    flat_walk = walk.ravel()
    cw = np.unique(pix)
    cw = cw[flat_walk[cw]]          # covered walk pixels, ascending
    lab_at = labels.labels_at if isinstance(labels, _Runs) else labels.ravel().__getitem__

    def node(p):
        """Each pixel's node: its free label, or ``n + 1 +`` its place in ``cw``."""
        at = np.minimum(np.searchsorted(cw, p), max(len(cw) - 1, 0))
        hit = (cw[at] == p) if len(cw) else np.zeros(len(p), bool)
        return np.where(hit, n + 1 + at, lab_at(p))

    ci, cj = cw // ny, cw % ny
    src, dst = [], []
    for ok, q in ((ci > 0, cw - ny), (ci < nx - 1, cw + ny),
                  (cj > 0, cw - 1), (cj < ny - 1, cw + 1)):
        q = np.where(ok, q, cw)
        ok = ok & flat_walk[q]
        src.append(cw[ok])
        dst.append(q[ok])
    src, dst = np.concatenate(src), np.concatenate(dst)
    m = n + 1 + len(cw)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    g = coo_matrix((np.ones(len(src), np.int8), (node(src), node(dst))), shape=(m, m))
    _, comp = connected_components(g, directed=False)
    home = comp[node(np.array([si * ny + sj]))[0]]
    labs = np.arange(1, n + 1)
    return labs[(comp[1:n + 1] == home) & (labs != lab_after)]


def check_footprints(ground: GroundRaster, placed: Sequence[Placed],
                     pois: Sequence[POI] = (),
                     agent: Optional[AgentModel] = None) -> FootprintReport:
    """Judge the placed models on the ground (see the module docstring)."""
    agent = agent or AgentModel()
    low, high = agent.max_step_up, HEAD_HEIGHT
    locals_: Dict[int, np.ndarray] = {}
    tris, own = _placed_triangles(placed, locals_)
    cov = coverage(ground, tris, own, PLAYER_HALF_WIDTH, low, high)
    covered = cov.covered

    si, sj = ground.spawn
    walk = ground.walk
    failures: List[GateFailure] = []
    pix = getattr(cov, "_pix", None)
    if pix is None:
        pix = np.flatnonzero(covered)
    runs = None                     # the free ground's runs, when ``after`` is left unfilled
    after = cut = None
    if len(pix):
        # Labelled once (step 211): Spawn's free component, then which free components
        # the cut took from Spawn's ground, without labelling ``walk`` as well.
        free = walk.copy()
        free.flat[pix] = False                          # walk & ~covered
        # Step 222: labelled by its runs, ``after`` filled only when read, when Spawn
        # stands on free ground and nothing is cut (every passing build). Otherwise
        # :func:`label` as before, so a failure reads the same pixels.
        if free[si, sj]:
            runs = _Runs(free)
            home = int(runs.labels_at(np.array([si * walk.shape[1] + sj]))[0])
            if len(_cut_labels(walk, runs, runs.n, pix, home, si, sj)):
                runs = None
            elif runs.n == 1:
                after, runs = free, None
        if runs is None and after is None:
            labels, n = label(free)
            lab = _spawn_label(labels, free, si, sj)
            after = (free if n == 1 else labels == lab) if lab else np.zeros_like(free)
            taken = _cut_labels(walk, labels, n, pix, lab, si, sj)
            if taken is None or len(taken):
                before = _spawn_component(walk, si, sj)
                cut = before & ~covered & ~after
    else:
        after = _spawn_component(walk, si, sj)
        cut = None                  # nothing covered: before is after

    def after_in(i0: int, i1: int, j0: int, j1: int) -> np.ndarray:
        if runs is not None:
            return runs.window(home, i0, i1, j0, j1)
        return after[i0:i1, j0:j1]

    if cut is not None and cut.any():
        labels, n = label(cut)
        area = np.bincount(labels.ravel(), minlength=n + 1) * ground.step ** 2
        for lab in range(1, n + 1):
            if area[lab] < CUT_MIN_AREA:
                continue            # under one player footprint: a raster sliver, not ground
            piece = labels == lab
            ring = binary_dilation(piece, iterations=2) & covered
            who = sorted({placed[o].name for o in np.unique(cov.owner[ring]) if o >= 0})
            ci, cj = (int(v[0]) for v in np.nonzero(piece))
            failures.append(GateFailure("footprint_cut", tuple(who),
                                        f"cuts off {ground.name(ci, cj)} from Spawn"))

    # Enterables: each model at each scale it's placed at, measured once.
    measured: Dict[Tuple[int, float], Opening] = {}
    probe: Dict[int, Opening] = {}
    for k, p in enumerate(placed):
        loc = locals_.get(id(p.model))
        if loc is None or not len(loc):
            continue
        if id(p.model) not in probe:  # cheap: is it Enterable at all, at scale 1?
            probe[id(p.model)] = measure_opening(loc, 1.0, agent)
        if not probe[id(p.model)].enterable:
            continue
        key = (id(p.model), round(float(p.scale), 4))
        if key not in measured:
            # At scale 1 the probe is that measure (step 222: a hut was measured twice).
            measured[key] = (probe[id(p.model)] if float(p.scale) == 1.0
                             else measure_opening(loc, float(p.scale), agent))
        op = measured[key]
        if not op.enterable:
            continue
        if op.narrow:
            failures.append(GateFailure(
                "opening_narrow", (p.name,),
                f"its opening lets in {op.width:.1f} u, under the {CLEAR_WIDTH:g} u clear width"))
        elif op.low:
            failures.append(GateFailure(
                "opening_low", (p.name,),
                f"its opening is {op.height:.1f} u high, under the {HEAD_HEIGHT:g} u head height"))
        # Its interior on the ground: the hull, turned and moved as placed.
        rot = _rotation(p.yaw, 0.0, 0.0)[:2, :2]
        hull = op.hull @ rot.T + np.array([p.x, p.y])
        (ax, ay), (bx, by) = hull.min(axis=0), hull.max(axis=0)
        s = ground.step
        i0 = max(int(np.floor((ax - ground.xs[0]) / s)), 0)
        i1 = min(int(np.ceil((bx - ground.xs[0]) / s)) + 1, len(ground.xs))
        j0 = max(int(np.floor((ay - ground.ys[0]) / s)), 0)
        j1 = min(int(np.ceil((by - ground.ys[0]) / s)) + 1, len(ground.ys))
        reached_in = False
        if i0 < i1 and j0 < j1:
            px, py = np.meshgrid(ground.xs[i0:i1], ground.ys[j0:j1], indexing="ij")
            inside = _in_hull(hull, px, py)
            reached_in = bool((inside & after_in(i0, i1, j0, j1)
                               & ~covered[i0:i1, j0:j1]).any())
        if not reached_in:
            failures.append(GateFailure("interior_unreached", (p.name,),
                                        f"no ground inside it at ({p.x:.0f}, {p.y:.0f}) "
                                        f"is reached from Spawn"))

    # POIs: reached ground within POI_REACH.
    if pois:
        s = ground.step
        r = int(math.ceil(POI_REACH / s))
        nx, ny = walk.shape
        for poi in pois:
            i, j = ground.index(poi.x, poi.y)
            win = after_in(max(i - r, 0), min(i + r + 1, nx), max(j - r, 0), min(j + r + 1, ny))
            px, py = np.meshgrid(ground.xs[max(i - r, 0):i + r + 1],
                                 ground.ys[max(j - r, 0):j + r + 1], indexing="ij")
            near = np.hypot(px - poi.x, py - poi.y) <= POI_REACH
            if not (win & near).any():
                failures.append(GateFailure("poi_unreached", (poi.name,),
                                            f"at ({poi.x:.0f}, {poi.y:.0f}) is not on "
                                            f"reached ground"))
    if runs is not None:          # filled when read (step 222)
        return FootprintReport(failures, covered, lambda: runs.raster(home, walk.shape))
    return FootprintReport(failures=failures, covered=covered, reached=after)


# ---------------------------------------------------------------------------
# The room gate (room-decor spec task 5, Requirement 2)
# ---------------------------------------------------------------------------
#
# Room-graph builds (dungeon, city, an outdoor dungeon's rooms) have no ground
# raster: their floor is the mesh's own reached faces, on any number of Levels
# at one XY. So the room gate samples the reached faces at points (a 2.5D
# raster: each sample keeps its own floor height, and two samples join when
# they are 4-neighbours within a step of each other in height). The placed
# models' collidable triangles are obstacles beside the mesh's own walls, by
# the "near a triangle" rule above. There is no "inside a solid" rule here:
# stock models are open shells wound any way, so a solid's inside is told by
# its plan instead (a cut-off piece inside one model's plan hull is that
# model's inside, not floor anyone lost).
#
# Every verdict compares the floor with the models to the floor without them,
# on the same samples and the same mesh walls, so the raster's own artefacts
# (a narrow nook, a seam) never fail a build: only what the models change can.

#: Sample step of the room gate's clear-width check (u): an opening at least
#: CLEAR_WIDTH wide always passes, one under CLEAR_WIDTH - 2 x step / sqrt 2
#: (6.6 u) always fails.
ROOM_WIDE_STEP = 1.0
#: How far round a placed model the room gate reads the mesh's own walls (u).
ROOM_WINDOW = CLEAR_WIDTH + 2 * GATE_STEP
#: How far off a room's floor height a door or core sample may stand (u).
FLOOR_LEVEL_TOL = 4.0
#: Floor samples at one XY closer than this in height are one sample (u).
_SAME_FLOOR = 0.5


@dataclass
class FloorSamples:
    """Points on a mesh's floor faces: pixel ``(i, j)`` of a grid at ``step``
    from ``(x0, y0)``, its floor height ``z`` and the ``face`` it lies on,
    sorted by ``key`` (``i * ny + j``). One XY may hold several samples, one per
    Level."""

    x0: float
    y0: float
    step: float
    ny: int
    i: np.ndarray
    j: np.ndarray
    z: np.ndarray
    face: np.ndarray
    key: np.ndarray

    # Worked out once: the samples are never changed in place.
    @cached_property
    def x(self) -> np.ndarray:
        return self.x0 + (self.i + 0.5) * self.step

    @cached_property
    def y(self) -> np.ndarray:
        return self.y0 + (self.j + 0.5) * self.step

    def __len__(self) -> int:
        return len(self.z)

    def lookup(self, keys: np.ndarray):
        """For each key: the first sample holding it, and how many do."""
        lo = np.searchsorted(self.key, keys, side="left")
        hi = np.searchsorted(self.key, keys, side="right")
        return lo, hi - lo


def floor_samples(tris: np.ndarray, faces: np.ndarray, step: float,
                  box: Optional[Tuple[float, float, float, float]] = None) -> FloorSamples:
    """Sample the floor triangles ``tris`` (F, 3, 3), whose face ids are
    ``faces``, at ``step``, inside the plan ``box`` (x0, y0, x1, y1) if given.
    The grid is anchored at a multiple of ``step``."""
    if box is None and len(tris):
        lo, hi = tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0)
        box = (float(lo[0]), float(lo[1]), float(hi[0]), float(hi[1]))
    elif box is None:
        box = (0.0, 0.0, 0.0, 0.0)
    gx0 = math.floor(box[0] / step) * step - step
    gy0 = math.floor(box[1] / step) * step - step
    ni = int(math.ceil((box[2] - gx0) / step)) + 2
    ny = int(math.ceil((box[3] - gy0) / step)) + 2
    ints = np.zeros(0, np.int64)
    empty = FloorSamples(gx0, gy0, step, ny, ints, ints, np.zeros(0), ints, ints)
    if len(tris) == 0:
        return empty
    lo, hi = tris.min(axis=1), tris.max(axis=1)

    def span(a, b, origin, n):
        k0 = np.clip(np.ceil((a - origin) / step - 0.5), 0, n).astype(np.int64)
        k1 = np.clip(np.floor((b - origin) / step - 0.5) + 1, 0, n).astype(np.int64)
        return k0, k1

    i0, i1 = span(np.maximum(lo[:, 0], box[0]), np.minimum(hi[:, 0], box[2]), gx0, ni)
    j0, j1 = span(np.maximum(lo[:, 1], box[1]), np.minimum(hi[:, 1], box[3]), gy0, ny)
    counts = np.maximum(i1 - i0, 0) * np.maximum(j1 - j0, 0)
    out_i, out_j, out_z, out_f = [], [], [], []
    for a, b in _batches(counts):
        row, ii, jj = _pairs(i0[a:b], i1[a:b], j0[a:b], j1[a:b])
        if len(row) == 0:
            continue
        t = tris[row + a]
        px, py = gx0 + (ii + 0.5) * step, gy0 + (jj + 0.5) * step
        e = [(t[:, (k + 1) % 3, :2] - t[:, k, :2]) for k in range(3)]
        w = [e[k][:, 0] * (py - t[:, k, 1]) - e[k][:, 1] * (px - t[:, k, 0]) for k in range(3)]
        inside = (((w[0] >= -1e-9) & (w[1] >= -1e-9) & (w[2] >= -1e-9))
                  | ((w[0] <= 1e-9) & (w[1] <= 1e-9) & (w[2] <= 1e-9)))
        if not inside.any():
            continue
        out_i.append(ii[inside])
        out_j.append(jj[inside])
        out_z.append(_plane_z(t[inside], px[inside], py[inside]))
        out_f.append(faces[row[inside] + a])
    if not out_i:
        return empty
    i, j = np.concatenate(out_i), np.concatenate(out_j)
    z, f = np.concatenate(out_z), np.concatenate(out_f)
    key = i * ny + j
    order = np.lexsort((z, key))
    i, j, z, f, key = i[order], j[order], z[order], f[order], key[order]
    new = np.r_[True, (key[1:] != key[:-1]) | (z[1:] - z[:-1] > _SAME_FLOOR)]
    return FloorSamples(gx0, gy0, step, ny, i[new], j[new], z[new], f[new], key[new])


def _expand(first: np.ndarray, count: np.ndarray):
    """(which row, which index) for rows each naming ``count`` consecutive
    indices from ``first``."""
    total = int(count.sum())
    row = np.repeat(np.arange(len(count)), count)
    return row, np.repeat(first, count) + (np.arange(total) - np.repeat(np.cumsum(count) - count, count))


def _sample_edges(fs: FloorSamples, step_up: float):
    """4-neighbour sample pairs (a, b) whose floors are within ``step_up``."""
    aa, bb = [], []
    for dk in (fs.ny, 1):
        first, count = fs.lookup(fs.key + dk)
        a, b = _expand(first, count)
        ok = np.abs(fs.z[a] - fs.z[b]) <= step_up
        aa.append(a[ok])
        bb.append(b[ok])
    return np.concatenate(aa), np.concatenate(bb)


def _sample_labels(n: int, edges, free: np.ndarray) -> np.ndarray:
    """Component label of each free sample (-1 for the rest)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    a, b = edges
    m = free[a] & free[b]
    g = coo_matrix((np.ones(int(m.sum()), np.int8), (a[m], b[m])), shape=(n, n))
    _, lab = connected_components(g, directed=False)
    return np.where(free, lab, -1)


def _first_order(lab: np.ndarray, free: np.ndarray, count: int) -> np.ndarray:
    """``lab`` (component ids below ``count``) renumbered by each component's lowest free
    sample, -1 off ``free``: the numbering :func:`_sample_labels` gives, since scipy labels
    components in the order of their lowest node."""
    idx = np.nonzero(free)[0]
    first = np.full(count, len(lab), dtype=np.int64)
    np.minimum.at(first, lab[idx], idx)
    used = np.nonzero(first < len(lab))[0]
    rank = np.full(count, -1, dtype=np.int64)
    rank[used[np.argsort(first[used], kind="stable")]] = np.arange(len(used))
    return np.where(free, rank[lab], -1)


class _BlockLabels:
    """:func:`_sample_labels` on one floor's samples and edges for any ``free`` mask that
    leaves out only a few samples (S-65-Req-1), with the same verdicts: each component the
    same samples, numbered in the same order (by its lowest sample).

    The samples are cut into blocks of ``BLOCK`` x ``BLOCK`` grid cells. Each block's own
    components (its inner edges only) are worked out once, for every sample free; a call
    works out again only the blocks holding a sample that isn't free, then joins the blocks'
    components across their edges."""

    BLOCK = 32

    def __init__(self, fs: FloorSamples, edges) -> None:
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components

        n = self.n = len(fs)
        a, b = edges
        nbj = int(fs.j.max()) // self.BLOCK + 1 if n else 1
        block = (fs.i // self.BLOCK) * nbj + fs.j // self.BLOCK
        inner = block[a] == block[b]
        g = coo_matrix((np.ones(int(inner.sum()), np.int8), (a[inner], b[inner])), shape=(n, n))
        self.count, self.lab = connected_components(g, directed=False)
        self.ca, self.cb = a[~inner], b[~inner]
        ia, ib = a[inner], b[inner]
        eo = np.argsort(block[ia], kind="stable")
        self.ia, self.ib, self.eblock = ia[eo], ib[eo], block[ia][eo]
        so = np.argsort(block, kind="stable")
        self.sorder, self.sblock = so, block[so]
        self.block = block

    def labels(self, free: np.ndarray) -> np.ndarray:
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components

        n = self.n
        if n == 0:
            return np.zeros(0, dtype=np.int64)
        dirty = np.unique(self.block[~free])
        ids = self.lab
        count = self.count
        if len(dirty):
            # The dirty blocks' samples and inner edges, their components among the free.
            s0 = np.searchsorted(self.sblock, dirty, side="left")
            s1 = np.searchsorted(self.sblock, dirty, side="right")
            _r, si = _expand(s0, s1 - s0)
            samples = self.sorder[si]
            e0 = np.searchsorted(self.eblock, dirty, side="left")
            e1 = np.searchsorted(self.eblock, dirty, side="right")
            _r, ei = _expand(e0, e1 - e0)
            ea, eb = self.ia[ei], self.ib[ei]
            keep = free[ea] & free[eb]
            local = np.full(n, -1, dtype=np.int64)
            local[samples] = np.arange(len(samples))
            m = len(samples)
            g = coo_matrix((np.ones(int(keep.sum()), np.int8), (local[ea[keep]], local[eb[keep]])),
                           shape=(m, m))
            c, sub = connected_components(g, directed=False)
            ids = self.lab.copy()
            ids[samples] = count + sub
            count += c
        # Join the blocks' components across their edges.
        keep = free[self.ca] & free[self.cb]
        g = coo_matrix((np.ones(int(keep.sum()), np.int8), (ids[self.ca[keep]], ids[self.cb[keep]])),
                       shape=(count, count))
        c, joined = connected_components(g, directed=False)
        return _first_order(joined[ids], free, c)


def cover_samples(fs: FloorSamples, tris: np.ndarray, owners: np.ndarray,
                  radius: float, low: float, high: float) -> Coverage:
    """:func:`coverage`'s "near a triangle" rule on floor samples: a sample
    (floor ``g``) is covered when a triangle, clipped to ``[g + low, g + high]``,
    comes within ``radius`` of it in plan. ``Coverage`` arrays are per sample."""
    n = len(fs)
    covered = np.zeros(n, dtype=bool)
    owner = np.full(n, -1, dtype=np.int32)
    for row, p in _cover_hits(fs, tris, radius, low, high):
        covered[p] = True
        owner[p] = owners[row]
    return Coverage(covered, owner)


def _cover_hits(fs: FloorSamples, tris: np.ndarray, radius: float, low: float, high: float):
    """:func:`cover_samples`'s hits, a batch at a time: (which triangle, which sample) for
    each sample a triangle covers. A pair's hit depends on that triangle and sample alone."""
    if len(fs) == 0 or len(tris) == 0:
        return
    s = fs.step
    ni = int(fs.i.max()) + 1
    lo, hi = tris.min(axis=1), tris.max(axis=1)

    def span(a, b, origin, m):
        k0 = np.clip(np.ceil((a - origin) / s - 0.5), 0, m).astype(np.int64)
        k1 = np.clip(np.floor((b - origin) / s - 0.5) + 1, 0, m).astype(np.int64)
        return k0, k1

    i0, i1 = span(lo[:, 0] - radius, hi[:, 0] + radius, fs.x0, ni)
    j0, j1 = span(lo[:, 1] - radius, hi[:, 1] + radius, fs.y0, fs.ny)
    counts = np.maximum(i1 - i0, 0) * np.maximum(j1 - j0, 0)
    for a, b in _batches(counts):
        row, ii, jj = _pairs(i0[a:b], i1[a:b], j0[a:b], j1[a:b])
        if len(row) == 0:
            continue
        first, count = fs.lookup(ii * fs.ny + jj)
        k, p = _expand(first, count)
        row = row[k] + a
        g = fs.z[p]
        # Quick reject: the triangle lies wholly under or over the band.
        keep = (hi[row, 2] >= g + low) & (lo[row, 2] <= g + high)
        row, p, g = row[keep], p[keep], g[keep]
        if len(row) == 0:
            continue
        poly, ok1 = _clip(tris[row], 1.0, g + low)
        poly, ok2 = _clip(poly, -1.0, g + high)
        ok = ok1 & ok2
        if not ok.any():
            continue
        d = _dist_to_polygon(poly[ok], fs.x[p[ok]], fs.y[p[ok]])
        hit = d <= radius
        yield row[ok][hit], p[ok][hit]


class _WallCover:
    """:func:`cover_samples`'s ``covered`` on one floor's samples for any subset of one
    mesh's triangles, each triangle's hits worked out once (S-65-Req-1): a sample is
    covered when any chosen triangle covers it, so the union of their hits is exact."""

    def __init__(self, fs: FloorSamples, radius: float, low: float, high: float, n_tris: int):
        self.fs, self.radius, self.low, self.high = fs, radius, low, high
        self.done = np.zeros(n_tris, dtype=bool)
        self.tri = np.zeros(0, np.int64)
        self.sample = np.zeros(0, np.int64)
        self._lock = threading.Lock()       # the Server's room views may judge at once

    def covered(self, mesh: np.ndarray, chosen: np.ndarray) -> np.ndarray:
        """Samples covered by ``mesh[chosen]`` (``chosen`` a mask over the mesh)."""
        with self._lock:
            new = np.nonzero(chosen & ~self.done)[0]
            if len(new):
                tri, sample = [self.tri], [self.sample]
                for row, p in _cover_hits(self.fs, mesh[new], self.radius, self.low, self.high):
                    tri.append(new[row])
                    sample.append(p)
                self.tri, self.sample = np.concatenate(tri), np.concatenate(sample)
                self.done[new] = True
            tri, sample = self.tri, self.sample
        out = np.zeros(len(self.fs), dtype=bool)
        out[sample[chosen[tri]]] = True
        return out


def _boxes_hit(lo: np.ndarray, hi: np.ndarray, boxes: np.ndarray) -> np.ndarray:
    """Which 3D boxes ``lo``..``hi`` (N, 3) meet any of ``boxes`` (M, 6:
    x0 y0 z0 x1 y1 z1)."""
    out = np.zeros(len(lo), dtype=bool)
    for k in range(0, len(boxes), 64):
        b = boxes[k:k + 64]
        m = ((lo[:, None, 0] <= b[None, :, 3]) & (hi[:, None, 0] >= b[None, :, 0])
             & (lo[:, None, 1] <= b[None, :, 4]) & (hi[:, None, 1] >= b[None, :, 1])
             & (lo[:, None, 2] <= b[None, :, 5]) & (hi[:, None, 2] >= b[None, :, 2]))
        out |= m.any(axis=1)
    return out


def _region_boxes(spec) -> np.ndarray:
    """The room graph's 3D boxes: each room's, and each corridor leg's from its
    lower floor to its ceiling. A placed model meeting none (an outdoor
    dungeon's trees) is the wilderness gate's, not the room gate's."""
    from generators.routing import corridor_route, route_footprint

    rooms = {r.id: r for r in spec.rooms}
    out = []
    for r in spec.rooms:
        (x0, y0, z0), (x1, y1, z1) = r.bounds
        out.append((x0, y0, z0 - 1.0, x1, y1, z1))
    for c in spec.corridors:
        if c.from_room not in rooms or c.to_room not in rooms:
            continue
        z0 = min(c.from_z, c.to_z) - 1.0
        z1 = max(c.from_z, c.to_z) + c.height
        for x0, y0, x1, y1 in route_footprint(corridor_route(c, rooms), c.width / 2):
            out.append((x0, y0, z0, x1, y1, z1))
    return np.array(out, dtype=np.float64).reshape(-1, 6)


def _where(spec, x: float, y: float, z: float) -> str:
    """The room whose Box holds (x, y, z), else the nearest one."""
    best, dist = "", math.inf
    for r in spec.rooms:
        (x0, y0, z0), (x1, y1, z1) = r.bounds
        if x0 <= x <= x1 and y0 <= y <= y1 and z0 - 1.0 <= z <= z1:
            return r.id
        d = math.hypot(max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1)) + abs(z - z0)
        if d < dist:
            best, dist = r.id, d
    return best


def _nearest(fs: FloorSamples, mask: np.ndarray, x: float, y: float, z: float,
             limit: float = math.inf) -> int:
    """The masked sample nearest (x, y) in plan within ``limit``, preferring
    those within FLOOR_LEVEL_TOL of ``z``; -1 when there is none."""
    idx = np.nonzero(mask)[0]
    if len(idx) == 0:
        return -1
    d = np.hypot(fs.x[idx] - x, fs.y[idx] - y)
    dz = np.abs(fs.z[idx] - z)
    k = int(np.argmin(d + np.where(dz <= FLOOR_LEVEL_TOL, 0.0, 1e6 + dz)))
    return int(idx[k]) if d[k] <= limit else -1


#: How far into its room a door's way runs, for the clear-width check (u).
DOOR_WAY = 2 * CLEAR_WIDTH


def _door_way(room, door, margin: float) -> Tuple[float, float, float, float]:
    """The plan rect a door's way into ``room`` takes: the door's strip,
    ``margin`` wider each side, DOOR_WAY deep."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    side, c0, c1 = door
    a, b = c0 - margin, c1 + margin
    return {"S": (a, y0, b, y0 + DOOR_WAY), "N": (a, y1 - DOOR_WAY, b, y1),
            "W": (x0, a, x0 + DOOR_WAY, b), "E": (x1 - DOOR_WAY, a, x1, b)}[side]


def _in_doorway(fs: FloorSamples, room, side: str, c0: float, c1: float,
                depth: float) -> np.ndarray:
    """Samples in a door's strip, at most ``depth`` into the room."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    along, d = {"S": (fs.x, fs.y - y0), "N": (fs.x, y1 - fs.y),
                "W": (fs.y, fs.x - x0), "E": (fs.y, x1 - fs.x)}[side]
    return (along >= c0) & (along <= c1) & (d >= -ROOM_WIDE_STEP) & (d <= depth)


def _in_room_graph(placed: Sequence[Placed], spec):
    """The placed models standing in the room graph: (their indices, their
    world triangles, each triangle's owner)."""
    grown = _region_boxes(spec) + np.array(
        [-ROOM_WINDOW, -ROOM_WINDOW, 0.0, ROOM_WINDOW, ROOM_WINDOW, 0.0])
    locals_: Dict[int, np.ndarray] = {}
    kept, parts, owners = [], [], []
    for k, p in enumerate(placed):
        loc = locals_.get(id(p.model))
        if loc is None:
            loc = locals_[id(p.model)] = collidable_triangles(p.model)
        if not len(loc):
            continue
        w = world_triangles(p, loc)
        if not _boxes_hit(w.min(axis=(0, 1))[None], w.max(axis=(0, 1))[None], grown)[0]:
            continue
        kept.append(k)
        parts.append(w)
        owners.append(np.full(len(w), k, dtype=np.int32))
    if not parts:
        return kept, np.zeros((0, 3, 3)), np.zeros(0, np.int32)
    return kept, np.concatenate(parts), np.concatenate(owners)


def check_room_props(surf, reached, spec, placed: Sequence[Placed], mesh: np.ndarray,
                     seed_face: Optional[int],
                     agent: Optional[AgentModel] = None) -> List[GateFailure]:
    """The room gate's verdict on placed models (Requirement 2): every
    failure, named, its ``where`` the room it's in. Empty when no placed
    model stands in the room graph, whatever else the zone holds.

    ``surf`` and ``reached`` are the walk surface and the faces reached from
    the entrance (``analyzer.traverse``), ``mesh`` the mesh's own collidable
    triangles (T, 3, 3), ``seed_face`` the face the walk starts on.

    ``footprint_cut``
        Floor joined to the entrance without the models is cut off with them:
        at least ``WALLED_OFF`` u^2 of it (step 9's walled-off pocket), not
        inside one model's plan.
    ``throat_narrow``
        A door's way to its room's Core (its Throat, and the Spine on) let a
        body CLEAR_WIDTH wide through without the models and doesn't with them.
    ``poi_unreached``
        A POI on reached floor without the models isn't with them.

    The verdict reads only the models standing in the room graph, so it is kept per walk
    surface (:class:`_Verdicts`): judging the same of them again on the same floor (an
    outdoor dungeon's gate after the decor cut check, its ZON placing trees and Sites
    beside the same Props) gives the kept findings without sampling the floor again.
    The floor itself is kept per walk surface too (:class:`_Floor`): judging other models
    on it (a room view reroll, the build's next cut-check pass) pays only for the models.
    """
    agent = agent or AgentModel()
    if not placed or seed_face is None:
        return []
    kept, props, own = _in_room_graph(placed, spec)
    if not kept:
        return []
    key = _Verdicts.key(surf, reached, spec, placed, kept, props, own, mesh, seed_face, agent)
    found = _VERDICTS.get(key)
    if found is None:
        found = _judge_room_props(surf, reached, spec, placed, kept, props, own, mesh,
                                  seed_face, agent)
        _VERDICTS.put(key, found)
    return list(found)


#: How wide a ring of floor round a change :func:`cuts_nothing_new` reads (u): its pieces of
#: free floor stand for the floor beyond it (S-112-Req-1).
LOCAL_RING = 12.0
#: The most floor samples :func:`cuts_nothing_new` reads; a change touching more is left to
#: the whole floor (False).
LOCAL_MAX = 150_000


def cuts_nothing_new(surf, reached, spec, common: Sequence[Placed], old: Sequence[Placed],
                     new: Sequence[Placed], mesh: np.ndarray, seed_face: Optional[int],
                     agent: Optional[AgentModel] = None) -> bool:
    """True when :func:`check_room_props` on ``common + new`` finds no ``footprint_cut``,
    given that on ``common + old`` it found none (the gate's verdict on a build), worked out
    on the floor round the change alone (S-112-Req-1: a room view reroll judging a room's new
    Props without the whole zone's floor). False is "not shown", never "cuts": the caller
    judges the whole floor then. The arguments are :func:`check_room_props`'s.

    The change touches the floor only inside a box W: the old and new models' cover, and
    the cover of the mesh walls whose triangles only their windows pick. W and a ring
    ``LOCAL_RING`` round it are sampled as the whole floor is (the same grid, the same
    samples). Outside W, both floors are the same. The new floor cuts nothing when:

    1. the entrance (the seed face, its nearest free sample and the reach round it) is
       clear of the box with its ring, and a free sample joined to it is within reach;
    2. the ring's samples join through the box (without the models) exactly as they did,
       and every pair of them joined through it (with the models) before still is: so the
       floor outside W is joined to the entrance as before;
    3. every free sample in W joins, through the box, a piece of the ring's own free floor
       at least ``WALLED_OFF`` big and not inside one model's plan: before, that piece was
       joined to the entrance or not on reached floor at all (a piece that big, cut off,
       would have failed), so the sample is too; else its piece is shut in the box and
       smaller than ``WALLED_OFF``.

    A piece cut off outside W was a piece cut off before, as big, so it passed then."""
    from analyzer.traverse import WALLED_OFF

    agent = agent or AgentModel()
    if seed_face is None:
        return True
    low, high, r = agent.max_step_up, HEAD_HEIGHT, PLAYER_HALF_WIDTH
    step = GATE_STEP
    parts = [_in_room_graph(list(group), spec) for group in (common, old, new)]
    if not len(parts[2][0]) and not len(parts[1][0]):
        return True                         # neither touches the room graph: as before
    mlo, mhi = mesh.min(axis=1), mesh.max(axis=1)

    def windows(part) -> np.ndarray:
        kept, props, own = part
        out = []
        for k in kept:
            t = props[own == k]
            a, b = t.min(axis=(0, 1)), t.max(axis=(0, 1))
            out.append((a[0] - ROOM_WINDOW, a[1] - ROOM_WINDOW, a[2] - HEAD_HEIGHT,
                        b[0] + ROOM_WINDOW, b[1] + ROOM_WINDOW, b[2] + HEAD_HEIGHT))
        return np.array(out, dtype=np.float64).reshape(-1, 6)

    picked = [_boxes_hit(mlo, mhi, windows(p)) for p in parts]
    walls_a, walls_n = picked[0] | picked[1], picked[0] | picked[2]
    diff = walls_a ^ walls_n
    changed = [parts[1][1], parts[2][1], mesh[diff]]
    tris = np.concatenate([t.reshape(-1, 3, 3) for t in changed])
    if not len(tris):
        return True
    grow = r + step
    lo, hi = tris.min(axis=(0, 1)), tris.max(axis=(0, 1))
    box = (lo[0] - grow, lo[1] - grow, hi[0] + grow, hi[1] + grow)          # W
    ring = (box[0] - LOCAL_RING, box[1] - LOCAL_RING, box[2] + LOCAL_RING, box[3] + LOCAL_RING)
    if (ring[2] - ring[0]) * (ring[3] - ring[1]) / step ** 2 > LOCAL_MAX:
        return False

    faces = np.array(sorted(int(f) for f in reached), dtype=np.int64)
    ftri = surf.verts[surf.faces[faces]]
    flo, fhi = ftri.min(axis=1), ftri.max(axis=1)

    def sample(b):
        near = (flo[:, 0] <= b[2]) & (fhi[:, 0] >= b[0]) & (flo[:, 1] <= b[3]) & (fhi[:, 1] >= b[1])
        return floor_samples(ftri[near], faces[near], step, b)

    def covered(fs, t) -> np.ndarray:
        out = np.zeros(len(fs), dtype=bool)
        for _row, p in _cover_hits(fs, t, r, low, high):
            out[p] = True
        return out

    def near(t, b) -> np.ndarray:
        a, c = t.min(axis=1), t.max(axis=1)
        return t[(a[:, 0] <= b[2] + r) & (c[:, 0] >= b[0] - r) & (a[:, 1] <= b[3] + r)
                 & (c[:, 1] >= b[1] - r)]

    # 1. The entrance, clear of the ring: its seed face's samples there, as the whole floor's.
    seed = surf.verts[surf.faces[seed_face]]
    reach = POI_REACH + 2 * step
    sbox = (seed[:, 0].min() - reach, seed[:, 1].min() - reach, seed[:, 0].max() + reach, seed[:, 1].max() + reach)
    if sbox[0] <= ring[2] and sbox[2] >= ring[0] and sbox[1] <= ring[3] and sbox[3] >= ring[1]:
        return False
    fs = sample(sbox)
    if not len(fs):
        return False
    props_n = np.concatenate([parts[0][1], parts[2][1]])
    walled = covered(fs, near(mesh[walls_n], sbox))
    free = ~walled & ~covered(fs, near(props_n, sbox))
    on_seed = (fs.face == seed_face) & ~walled
    if not on_seed.any():
        return False
    safe = np.asarray(spec.safe_point, dtype=np.float64)
    s0 = _nearest(fs, on_seed, safe[0], safe[1], float(np.median(fs.z[on_seed])))
    edges = _sample_edges(fs, low)
    before = _sample_labels(len(fs), edges, ~walled)
    d = np.hypot(fs.x - fs.x[s0], fs.y - fs.y[s0])
    if not (free & (before == before[s0]) & (d <= POI_REACH) & (np.abs(fs.z - fs.z[s0]) <= FLOOR_LEVEL_TOL)).any():
        return False

    # The box with its ring, sampled as the whole floor is, with both sets of models.
    fs = sample(ring)
    n = len(fs)
    if n == 0:
        return True
    inner = (fs.x >= box[0]) & (fs.x <= box[2]) & (fs.y >= box[1]) & (fs.y <= box[3])
    outer = ((fs.x - step < ring[0]) | (fs.x + step > ring[2]) | (fs.y - step < ring[1])
             | (fs.y + step > ring[3]))
    props_a = np.concatenate([parts[0][1], parts[1][1]])
    walled_a = covered(fs, near(mesh[walls_a], ring))
    walled_n = covered(fs, near(mesh[walls_n], ring))
    free_a = ~walled_a & ~covered(fs, near(props_a, ring))
    free_n = ~walled_n & ~covered(fs, near(props_n, ring))
    if (walled_a != walled_n)[~inner].any() or (free_a != free_n)[~inner].any():
        return False                        # W was drawn too small (it never is)
    edges = _sample_edges(fs, low)

    def same_parts(a: np.ndarray, b: np.ndarray, m: np.ndarray, both: bool) -> bool:
        """Do the samples ``m`` fall in parts of ``b`` as they do in parts of ``a`` (``both``),
        or at least as joined (each part of ``a`` within one of ``b``)?"""
        pairs = np.unique(np.stack([a[m], b[m]], axis=1), axis=0)
        if len(np.unique(pairs[:, 0])) != len(pairs):
            return False
        return not both or len(np.unique(pairs[:, 1])) == len(pairs)

    # 2. The ring joins through the box as it did: without the models, the same; with them,
    # at least as well.
    ring_base = ~inner & ~walled_n
    if not same_parts(_sample_labels(n, edges, ~walled_a), _sample_labels(n, edges, ~walled_n),
                      ring_base, True):
        return False
    lab_n = _sample_labels(n, edges, free_n)
    if not same_parts(_sample_labels(n, edges, free_a), lab_n, ~inner & free_n, False):
        return False

    # 3. Every free sample in W joins a big piece of the ring's own free floor.
    own = _sample_labels(n, edges, free_n & ~inner)
    big = int(math.ceil(WALLED_OFF / step ** 2 - 1e-9))
    ids, counts = np.unique(own[own >= 0], return_counts=True)
    hulls = []
    for k in list(parts[0][0]):
        hulls.append(parts[0][1][parts[0][2] == k])
    for k in list(parts[1][0]):
        hulls.append(parts[1][1][parts[1][2] == k])
    hulls = [_hull(t[..., :2].reshape(-1, 2)) for t in hulls]
    anchors = set()
    for lab, c in zip(ids, counts):
        if c < big:
            continue
        m = own == lab
        if any(len(h) >= 3 and _in_hull(h, fs.x[m], fs.y[m]).all() for h in hulls):
            continue
        anchors.add(int(lab))
    tied = np.zeros(n, dtype=bool)
    if anchors:
        tied_parts = np.unique(lab_n[np.isin(own, list(anchors))])
        tied = np.isin(lab_n, tied_parts) & (lab_n >= 0)
    loose = free_n & inner & ~tied
    for lab in np.unique(lab_n[loose]):
        m = lab_n == lab
        if (m & outer).any() or m.sum() >= big:
            return False
    return True


class _Verdicts:
    """:func:`check_room_props`'s last few verdicts (P-9-25). A verdict is a function of the
    floor (walk surface, reached faces, mesh triangles, seed face, agent), the spec and the
    models standing in the room graph, in order: their names, origins and turns, and their
    world triangles. ``placed`` round them (a tree or a Site's Prop far from every room)
    changes nothing, nor do the indices in ``placed`` (the triangles' owners are kept by
    rank). The floor and spec are matched by identity, held weakly; a mutable ``reached``
    is never kept. The spec's safe point and each room's box and POIs are matched by value
    too, in case the spec changed in between."""

    SIZE = 4

    def __init__(self) -> None:
        self._entries: list = []

    @staticmethod
    def key(surf, reached, spec, placed, kept, props, own, mesh, seed_face, agent):
        if not isinstance(reached, frozenset):
            return None
        try:
            refs = tuple(weakref.ref(o) for o in (surf, reached, mesh, spec))
        except TypeError:
            return None
        models = tuple((placed[k].name, placed[k].model_name.lower(), placed[k].x,
                        placed[k].y, placed[k].z, placed[k].yaw, placed[k].pitch,
                        placed[k].roll, placed[k].scale) for k in kept)
        rooms = tuple((r.id, r.bounds, tuple((q.purpose, q.x, q.y, q.z) for q in r.pois))
                      for r in spec.rooms)
        rank = np.searchsorted(np.asarray(kept), own)
        return refs, (seed_face, repr(agent), tuple(spec.safe_point), rooms, models), props, rank

    def _match(self, entry, key) -> bool:
        refs, values, props, rank = key
        erefs, evalues, eprops, erank = entry[0]
        return (all(a() is not None and a() is b() for a, b in zip(erefs, refs))
                and evalues == values and np.array_equal(erank, rank)
                and np.array_equal(eprops, props))

    def get(self, key) -> Optional[tuple]:
        if key is None:
            return None
        for entry in list(self._entries):
            if self._match(entry, key):
                return entry[1]
        return None

    def put(self, key, found) -> None:
        if key is None:
            return
        live = [e for e in self._entries if all(r() is not None for r in e[0][0])]
        self._entries = (live + [(key, tuple(found))])[-self.SIZE:]


_VERDICTS = _Verdicts()


class _Floor:
    """The reached floor of one walk surface, as :func:`_judge_room_props` samples it, made on
    first use and kept (S-65-Req-1): its samples at GATE_STEP, their 4-neighbour edges per
    step-up, and per room the reached faces in it, sampled at ROOM_WIDE_STEP, with their
    edges. None of it depends on the models judged, so a room view reroll judging new Props
    on the build's floor pays only for the Props."""

    def __init__(self, surf, reached) -> None:
        # Weak references when kept (:class:`_Floors`): a kept floor never keeps its surface.
        self._surf, self._reached = surf, reached
        self._fs: Optional[FloorSamples] = None
        self._edges: Dict[float, tuple] = {}
        self._rooms: Dict[tuple, tuple] = {}
        self._walls: Dict[tuple, tuple] = {}
        self._boxes: Dict[int, tuple] = {}
        self._near: Dict[tuple, np.ndarray] = {}
        self._models: Dict[tuple, tuple] = {}
        self._labels: Dict[float, _BlockLabels] = {}

    @property
    def surf(self):
        return self._surf() if isinstance(self._surf, weakref.ref) else self._surf

    @property
    def reached(self):
        return self._reached() if isinstance(self._reached, weakref.ref) else self._reached

    def samples(self) -> FloorSamples:
        if self._fs is None:
            faces = np.array(sorted(int(f) for f in self.reached), dtype=np.int64)
            self._fs = floor_samples(self.surf.verts[self.surf.faces[faces]], faces, GATE_STEP)
        return self._fs

    def edges(self, step_up: float):
        if step_up not in self._edges:
            self._edges[step_up] = _sample_edges(self.samples(), step_up)
        return self._edges[step_up]

    def labels(self, step_up: float, free: np.ndarray) -> np.ndarray:
        """``_sample_labels(len(fs), self.edges(step_up), free)``, by :class:`_BlockLabels`."""
        if step_up not in self._labels:
            self._labels[step_up] = _BlockLabels(self.samples(), self.edges(step_up))
        return self._labels[step_up].labels(free)

    def room(self, spec, room, step_up: float):
        """(the room's reached faces, their samples, the samples' edges); the samples and
        edges are None when there are no faces."""
        from analyzer.traverse import _faces_in_room

        key = (room.id, room.bounds, id(room.outline), step_up,
               tuple((r.id, r.bounds, id(r.outline)) for r in spec.rooms))
        got = self._rooms.get(key)
        if got is None:
            (x0, y0, _), (x1, y1, _) = room.bounds
            rf = np.array([int(f) for f in _faces_in_room(self.surf, room, spec.rooms)
                           if int(f) in self.reached], dtype=np.int64)
            rs = redges = None
            if len(rf):
                rs = floor_samples(self.surf.verts[self.surf.faces[rf]], rf, ROOM_WIDE_STEP,
                                   (x0, y0, x1, y1))
                redges = _sample_edges(rs, step_up)
            # The outlines are held so their ids stay theirs while the entry is kept.
            got = self._rooms[key] = (rf, rs, redges, [r.outline for r in spec.rooms])
        return got[:3]

    def walls(self, fs: FloorSamples, mesh: np.ndarray, radius: float, low: float,
              high: float) -> _WallCover:
        """The :class:`_WallCover` of ``mesh`` on ``fs`` (this floor's samples, or a room's),
        the mesh matched by identity."""
        key = (id(fs), id(mesh), radius, low, high)
        got = self._walls.get(key)
        if got is None or got[0]() is not mesh:
            got = self._walls[key] = (weakref.ref(mesh), _WallCover(fs, radius, low, high, len(mesh)))
        return got[1]

    def mesh_box(self, mesh: np.ndarray):
        """Each of ``mesh``'s triangles' (lowest, highest) corner."""
        got = self._boxes.get(id(mesh))
        if got is None or got[0]() is not mesh:
            got = self._boxes[id(mesh)] = (weakref.ref(mesh), mesh.min(axis=1), mesh.max(axis=1))
        return got[1], got[2]

    #: How many models' hits :meth:`cover` keeps per floor before it starts again.
    MODELS = 4096

    def cover(self, fs: FloorSamples, props: np.ndarray, own: np.ndarray, radius: float,
              low: float, high: float) -> Coverage:
        """``cover_samples(fs, props, own, ...)`` for ``own`` ascending (each model's
        triangles together, in order, as :func:`_in_room_graph` gives them), each model's
        hits kept by its world triangles. ``cover_samples`` names a sample's last covering
        triangle in order, so its owner is the highest; that is what this names."""
        covered = np.zeros(len(fs), dtype=bool)
        owner = np.full(len(fs), -1, dtype=np.int32)
        if len(own) == 0:
            return Coverage(covered, owner)
        cut = np.r_[0, np.nonzero(own[1:] != own[:-1])[0] + 1, len(own)]
        for a, b in zip(cut[:-1], cut[1:]):
            t = props[a:b]
            key = (id(fs), radius, low, high, t.shape, hash(t.tobytes()))
            got = self._models.get(key)
            if got is None or got[2] is not fs or not np.array_equal(got[0], t):
                if len(self._models) >= self.MODELS:
                    self._models.clear()
                hits = [p for _row, p in _cover_hits(fs, t, radius, low, high)]
                got = self._models[key] = (t.copy(), np.unique(np.concatenate(hits)) if hits
                                           else np.zeros(0, np.int64), fs)
            covered[got[1]] = True
            owner[got[1]] = own[a]
        return Coverage(covered, owner)

    def near(self, x: float, y: float, z: float, reach: float, dz: float) -> np.ndarray:
        """Indices of this floor's samples within ``reach`` of (x, y) in plan and ``dz`` of z."""
        key = (x, y, z, reach, dz)
        if key not in self._near:
            fs = self.samples()
            d = np.hypot(fs.x - x, fs.y - y)
            self._near[key] = np.nonzero((d <= reach) & (np.abs(fs.z - z) <= dz))[0]
        return self._near[key]


class _Floors:
    """The last few walk surfaces' :class:`_Floor`, matched by identity of the surface and
    of its reached faces, held weakly; a mutable ``reached`` is never kept (each call makes
    its own)."""

    SIZE = 4

    def __init__(self) -> None:
        self._entries: list = []

    def of(self, surf, reached) -> _Floor:
        if not isinstance(reached, frozenset):
            return _Floor(surf, reached)
        try:
            refs = (weakref.ref(surf), weakref.ref(reached))
        except TypeError:
            return _Floor(surf, reached)
        for (a, b), floor in self._entries:
            if a() is surf and b() is reached:
                return floor
        floor = _Floor(*refs)
        live = [e for e in self._entries if e[0][0]() is not None and e[0][1]() is not None]
        self._entries = (live + [(refs, floor)])[-self.SIZE:]
        return floor


_FLOORS = _Floors()


def _judge_room_props(surf, reached, spec, placed: Sequence[Placed], kept: List[int],
                      props: np.ndarray, own: np.ndarray, mesh: np.ndarray,
                      seed_face: int, agent: AgentModel) -> List[GateFailure]:
    """:func:`check_room_props` on the models ``kept`` (their world triangles ``props``,
    each triangle's index in ``placed`` ``own``)."""
    from analyzer.traverse import WALLED_OFF, _door_strips

    low, high = agent.max_step_up, HEAD_HEIGHT
    names = {k: placed[k].name for k in kept}
    plo, phi = props.min(axis=1), props.max(axis=1)

    # The reached floor, sampled (kept per walk surface, with what each mesh triangle
    # covers of it); the mesh's own walls read round each model.
    floor = _FLOORS.of(surf, reached)
    mlo, mhi = floor.mesh_box(mesh)
    fs = floor.samples()
    if len(fs) == 0:
        return []
    windows = []
    for k in kept:
        m = own == k
        a, b = plo[m].min(axis=0), phi[m].max(axis=0)
        windows.append((a[0] - ROOM_WINDOW, a[1] - ROOM_WINDOW, a[2] - HEAD_HEIGHT,
                        b[0] + ROOM_WINDOW, b[1] + ROOM_WINDOW, b[2] + HEAD_HEIGHT))
    windows = np.array(windows)
    walled = floor.walls(fs, mesh, PLAYER_HALF_WIDTH, low, high).covered(
        mesh, _boxes_hit(mlo, mhi, windows))
    cov = floor.cover(fs, props, own, PLAYER_HALF_WIDTH, low, high)
    edges = floor.edges(agent.max_step_up)
    before = floor.labels(agent.max_step_up, ~walled)
    after = floor.labels(agent.max_step_up, ~walled & ~cov.covered)

    # The entrance: the free sample nearest the safe point on the seed face.
    safe = np.asarray(spec.safe_point, dtype=np.float64)
    on_seed = (fs.face == seed_face) & (before >= 0)
    if on_seed.any():
        s0 = _nearest(fs, on_seed, safe[0], safe[1], float(np.median(fs.z[on_seed])))
    else:
        seed_z = float(surf.centroids[seed_face, 2])
        s0 = _nearest(fs, before >= 0, safe[0], safe[1], seed_z)
    if s0 < 0:
        return []
    joined_before = before == before[s0]
    a0 = _nearest(fs, (after >= 0) & joined_before, fs.x[s0], fs.y[s0], fs.z[s0], POI_REACH)
    joined_after = (after == after[a0]) if a0 >= 0 else np.zeros(len(fs), bool)

    failures: List[GateFailure] = []

    # Footprint cut: reached floor the models cut off.
    cut = joined_before & ~cov.covered & ~joined_after
    if cut.any():
        ea, eb = edges
        hulls: Dict[int, np.ndarray] = {}
        for lab in np.unique(after[cut]):
            piece = cut & (after == lab)
            n = int(piece.sum())
            area = n * fs.step ** 2
            if area < WALLED_OFF:
                continue
            px, py = fs.x[piece], fs.y[piece]
            inside_one = False
            for k in kept:
                if k not in hulls:
                    pts = props[own == k][..., :2].reshape(-1, 2)
                    hulls[k] = _hull(pts) if len(pts) >= 3 else np.zeros((0, 2))
                if len(hulls[k]) >= 3 and _in_hull(hulls[k], px, py).all():
                    inside_one = True
                    break
            if inside_one:
                continue
            ring = np.r_[eb[piece[ea]], ea[piece[eb]]]
            who = sorted({names[o] for o in np.unique(cov.owner[ring]) if o >= 0})
            k0 = int(np.nonzero(piece)[0][0])
            x, y, z = float(fs.x[k0]), float(fs.y[k0]), float(fs.z[k0])
            first = next((placed[k] for k in kept if placed[k].name in who), None)
            room = _where(spec, first.x, first.y, first.z) if first else _where(spec, x, y, z)
            failures.append(GateFailure(
                "footprint_cut", tuple(who),
                f"cuts {area:.0f} u^2 of floor at ({x:.0f}, {y:.0f}, {z:.0f}) in "
                f"{_where(spec, x, y, z)} off from the entrance", where=room))

    # POIs: on reached floor without the models, so on it with them.
    def stands(mask, poi) -> bool:
        return bool(mask[floor.near(poi.x, poi.y, poi.z, POI_REACH, agent.max_step_up)].any())

    for room in spec.rooms:
        for poi in room.pois:
            if stands(joined_before, poi) and not stands(joined_after, poi):
                failures.append(GateFailure(
                    "poi_unreached", (f"{poi.purpose}",),
                    f"the {poi.purpose} POI at ({poi.x:.0f}, {poi.y:.0f}, {poi.z:.0f}) "
                    f"is not on reached floor", where=room.id))

    # Clear width: each door's way to its room's Core, for a body CLEAR_WIDTH
    # wide. Only models near a door's way (its first DOOR_WAY u in, or its
    # Throat) can narrow it, so only rooms holding one are sampled.
    radius = CLEAR_WIDTH / 2 - ROOM_WIDE_STEP / math.sqrt(2.0)
    reach = radius + ROOM_WIDE_STEP
    for room in spec.rooms:
        (x0, y0, z0), (x1, y1, z1) = room.bounds
        extra = list(room.outline.extra_doors) if room.outline is not None else []
        doors = _door_strips(room, spec) + extra
        if not doors:
            continue
        zones = [_door_way(room, d, reach) for d in doors]
        throats = list(room.outline.throats) if room.outline is not None else []
        areas = zones + [(t[0] - reach, t[1] - reach, t[2] + reach, t[3] + reach) for t in throats]
        boxes = np.array([(a, b, z0 - 1.0, c, d, z1) for a, b, c, d in areas])
        grown = boxes + np.array([-radius, -radius, 0.0, radius, radius, 0.0])
        mine = _boxes_hit(plo, phi, grown)
        if not mine.any():
            continue
        rf, rs, redges = floor.room(spec, room, agent.max_step_up)
        if not len(rf) or not len(rs):
            continue
        # The room's walls round those models (far from them, nothing changes).
        win = np.r_[plo[mine].min(axis=0) - ROOM_WINDOW, phi[mine].max(axis=0) + ROOM_WINDOW]
        win[2], win[5] = z0 - HEAD_HEIGHT, z1 + HEAD_HEIGHT
        win = win.reshape(1, 6)
        rwalled = floor.walls(rs, mesh, radius, low, high).covered(mesh, _boxes_hit(mlo, mhi, win))
        rcov = floor.cover(rs, props[mine], own[mine], radius, low, high)
        wide_before = _sample_labels(len(rs), redges, ~rwalled)
        wide_after = _sample_labels(len(rs), redges, ~rwalled & ~rcov.covered)
        if room.outline is not None:
            c = room.outline.core
            core = ((c[0] + c[2]) / 2, (c[1] + c[3]) / 2)
        else:
            core = (room.center_x, room.center_y)
        cb = _nearest(rs, wide_before >= 0, core[0], core[1], z0)
        if cb < 0:
            continue
        ca = _nearest(rs, wide_after >= 0, core[0], core[1], z0)
        for (side, c0, c1), zone in zip(doors, zones):
            at = _in_doorway(rs, room, side, c0, c1, 1.5 * ROOM_WIDE_STEP)
            if not (at & (wide_before == wide_before[cb])).any():
                continue        # no way CLEAR_WIDTH wide without the models either
            if ca >= 0 and (at & (wide_after == wide_after[ca])).any():
                continue
            here = ((rs.x >= zone[0]) & (rs.x <= zone[2]) & (rs.y >= zone[1]) & (rs.y <= zone[3]))
            for t in throats:
                here |= (rs.x >= t[0]) & (rs.x <= t[2]) & (rs.y >= t[1]) & (rs.y <= t[3])
            lost = (wide_before >= 0) & rcov.covered & here
            who = sorted({names[o] for o in np.unique(rcov.owner[lost]) if o >= 0})
            failures.append(GateFailure(
                "throat_narrow", tuple(who),
                f"the way from door {side} {c0:.1f}..{c1:.1f} to the core is under the "
                f"{CLEAR_WIDTH:g} u clear width", where=room.id))
    return failures
