"""
generators/vegetation/placement.py
----------------------------------
Where the trees stand (trees spec task 4, Requirements 4 and 5).

:func:`place_trees` is a pure function of the landscape, its built TER, the
vegetation kit, the Density_Level and a seed (the caller salts the seed so the
terrain's random stream never moves, design Decision 4). It returns
Tree_Instances that:

- stand only on Eligible_Ground: TER quads whose two triangles are standable
  and at most 30° steep, whose four corner cells are ``plains`` and not Rim
  seal, and which lie outside Kept_Clear (the Spawn clearing, each zoneline gap
  plus two cells inward, a one-cell band beside water, river and lava, and,
  when the caller passes them, every Site's ground and Site_Clear: roadmap
  step 10, ``keep_clear``);
- keep every Trunk_Disc at least Tree_Clearance from every other Trunk_Disc and
  from all ineligible ground (Req 4.3). Since eligible ground is walkable,
  that leaves every trunk an island inside walkable ground, so trees can't cut
  the walkable region apart (design "Walkability");
- cluster into groves (a Thomas cluster process plus lone trees) so the
  Grove_Ratio reads like the measured Karanas (design "Research findings" 1);
- sit at the TER surface height under their XY, read from the triangle under
  the point.

The draws are made on the ground no height decides, and each tree is then kept by
the quads under its own grown disc (step 258), so a local terrain edit moves only
the trees beside it.

Kit densities are trees per 1e6 u² of Eligible_Ground. If the ground can't hold
75 % of the target under the clearance rule, the result records
``capped`` (Req 5.5).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from scipy.ndimage import binary_dilation

from core.ter import TerFile
from generators.vegetation.kit import VegetationKit

#: Minimum free gap between Trunk_Discs, and from a disc to ineligible ground.
TREE_CLEARANCE = 8.0
#: Steepest ground a tree may stand on.
MAX_TREE_SLOPE_DEG = 30.0
#: Radius of the Spawn clearing.
SPAWN_CLEARING = 120.0
#: Fine cells kept clear inward of a zoneline gap, and beside water/river/lava.
ZONELINE_APPROACH_CELLS = 2
SHORE_CELLS = 1
#: Share of a grove's trees that are its dominant Species.
GROVE_DOMINANCE = 0.7
#: Grove spread: a grove tree is Gaussian around the centre with sigma the larger
#: of ``GROVE_SIGMA x`` the kit's grove radius and ``GROVE_SPREAD x
#: sqrt(n / (pi x density))``, the radius ``n`` trees would cover at the zone's
#: density. Scaling with density keeps the Grove_Ratio level-independent: tight
#: kit radii alone pack sparse zones far more than the Karanas (0.2-0.3 vs
#: 0.44-0.70, task 4 probe).
GROVE_SIGMA = 0.6
GROVE_SPREAD = 0.28
#: Grove_Ratio feedback: the ratio a pass aims for, the window that ends the
#: search, the most passes, and the fewest trees worth measuring (Req 5.2).
RATIO_TARGET = 0.65
RATIO_ACCEPT = (0.5, 0.8)
RATIO_PASSES = 8
RATIO_MIN_TREES = 40
#: Dart-throwing attempts per wanted tree.
ATTEMPTS_PER_TREE = 30
#: Below this share of the target, the result is marked capped.
CAP_SHARE = 0.75

_BUCKET = 32.0

#: A Kept_Clear shape a caller adds (roadmap step 10: a Site's ground, approach
#: and aprons): the capsule of radius ``r`` round the segment ``(x0, y0)-(x1, y1)``;
#: a disc when the two ends coincide.
ClearShape = Tuple[float, float, float, float, float]


@dataclass(frozen=True)
class TreeInstance:
    """One placed tree. ``radius`` is the Trunk_Disc radius (trunk x scale)."""

    species: str
    x: float
    y: float
    z: float
    yaw: float
    scale: float
    radius: float


@dataclass
class Placement:
    """The trees for one zone plus what the sidecar reports about them."""

    instances: List[TreeInstance]
    target: int
    eligible_area: float
    grove_count: int
    capped: bool = False
    counts: Dict[str, int] = field(default_factory=dict)

    @property
    def density(self) -> float:
        """Placed trees per 1e6 u² of Eligible_Ground."""
        return len(self.instances) / self.eligible_area * 1e6 if self.eligible_area else 0.0


# ---------------------------------------------------------------------------
# The ground
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Ground:
    """The TER's vertex heightfield and per-quad eligibility, in world frame.
    Vertex ``(i, j)`` sits at ``origin + (i + 0.5, j + 0.5) * res``."""

    heights: np.ndarray        # (nx, ny) vertex Z from the TER
    origin: Tuple[float, float]
    res: float
    eligible: np.ndarray       # (nx-1, ny-1) bool, quad (i, j) spans vertices i..i+1, j..j+1

    def quad_of(self, x: float, y: float) -> Tuple[int, int, float, float]:
        """Quad indices and the local (fx, fy) in [0, 1) of a world point."""
        gx = (x - self.origin[0]) / self.res - 0.5
        gy = (y - self.origin[1]) / self.res - 0.5
        i, j = int(math.floor(gx)), int(math.floor(gy))
        return i, j, gx - i, gy - j

    def surface_z(self, x: float, y: float) -> float:
        """Z of the TER triangle under (x, y): quads split a-b-c / a-c-d with
        a=(i,j), b=(i+1,j), c=(i+1,j+1), d=(i,j+1), as the TER is built."""
        i, j, fx, fy = self.quad_of(x, y)
        h = self.heights
        ha, hb, hc, hd = h[i, j], h[i + 1, j], h[i + 1, j + 1], h[i, j + 1]
        if fx >= fy:
            return float(ha + fx * (hb - ha) + fy * (hc - hb))
        return float(ha + fy * (hd - ha) + fx * (hc - hd))

    def quad_rect(self, i: int, j: int) -> Tuple[float, float, float, float]:
        x0 = self.origin[0] + (i + 0.5) * self.res
        y0 = self.origin[1] + (j + 0.5) * self.res
        return x0, y0, x0 + self.res, y0 + self.res

    def disc_on_eligible(self, x: float, y: float, r: float) -> bool:
        """True when the disc lies wholly on eligible quads (none of the quads
        it touches is ineligible or off the grid)."""
        nqx, nqy = self.eligible.shape
        i0, j0, _, _ = self.quad_of(x - r, y - r)
        i1, j1, _, _ = self.quad_of(x + r, y + r)
        # Every quad it touches eligible: the loop below would pass each one.
        if 0 <= i0 and 0 <= j0 and i1 < nqx and j1 < nqy \
                and self.eligible[i0:i1 + 1, j0:j1 + 1].all():
            return True
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                if 0 <= i < nqx and 0 <= j < nqy and self.eligible[i, j]:
                    continue
                qx0, qy0, qx1, qy1 = self.quad_rect(i, j)
                dx = max(qx0 - x, 0.0, x - qx1)
                dy = max(qy0 - y, 0.0, y - qy1)
                if dx * dx + dy * dy < r * r:
                    return False
        return True


def ter_heights(ter: TerFile, shape: Tuple[int, int]) -> np.ndarray:
    """The TER's grid vertex heights (the first nx*ny vertices, row-major i, j)."""
    nx, ny = shape
    return ter.column("z", nx * ny).reshape(nx, ny)


def eligible_quads(heights: np.ndarray, node_type: np.ndarray, rim_seal: np.ndarray,
                   origin: Tuple[float, float], res: float,
                   spawn_xy: Tuple[float, float]) -> np.ndarray:
    """Eligible_Ground per quad (Req 4.1), shape ``(nx-1, ny-1)``: the quads
    :func:`growing_quads` allows that are at most ``MAX_TREE_SLOPE_DEG`` steep."""
    return flat_quads(heights, res) & growing_quads(node_type, rim_seal, origin, res, spawn_xy)


def flat_quads(heights: np.ndarray, res: float) -> np.ndarray:
    """Per quad, are both its triangles at most ``MAX_TREE_SLOPE_DEG`` steep? The
    only part of Eligible_Ground the heights decide; each quad reads its own corners."""
    h = heights
    ha, hb, hc, hd = h[:-1, :-1], h[1:, :-1], h[1:, 1:], h[:-1, 1:]
    # Triangle a-b-c normal ~ (-(hb-ha), -(hc-hb), res); a-c-d ~ (-(hc-hd), -(hd-ha), res).
    cos_max = math.cos(math.radians(MAX_TREE_SLOPE_DEG))

    def flat_enough(gx, gy):
        return res / np.sqrt(gx * gx + gy * gy + res * res) >= cos_max

    return flat_enough(hb - ha, hc - hb) & flat_enough(hc - hd, hd - ha)


def growing_quads(node_type: np.ndarray, rim_seal: np.ndarray,
                  origin: Tuple[float, float], res: float,
                  spawn_xy: Tuple[float, float]) -> np.ndarray:
    """Per quad, may a tree grow there whatever the heights (step 258): its four
    corner cells ``plains`` and not Rim seal, off the zoneline approaches and the
    shore bands, and wholly outside the Spawn clearing. Eligible_Ground is these
    quads where they are flat (:func:`eligible_quads`)."""
    def corners_all(mask):
        return mask[:-1, :-1] & mask[1:, :-1] & mask[1:, 1:] & mask[:-1, 1:]

    def corners_any(mask):
        return mask[:-1, :-1] | mask[1:, :-1] | mask[1:, 1:] | mask[:-1, 1:]

    ok = corners_all(node_type == "plains")
    ok &= ~corners_any(rim_seal.astype(bool))
    zl = node_type == "zoneline_gap"
    if zl.any():
        ok &= ~corners_any(binary_dilation(zl, iterations=ZONELINE_APPROACH_CELLS))
    wet = np.isin(node_type, ("water", "river", "lava"))
    if wet.any():
        ok &= ~corners_any(binary_dilation(wet, iterations=SHORE_CELLS))

    # Spawn clearing: the whole quad must lie outside the circle.
    nqx, nqy = ok.shape
    qi, qj = np.meshgrid(np.arange(nqx), np.arange(nqy), indexing="ij")
    x0 = origin[0] + (qi + 0.5) * res
    y0 = origin[1] + (qj + 0.5) * res
    sx, sy = spawn_xy
    dx = np.maximum(np.maximum(x0 - sx, 0.0), sx - (x0 + res))
    dy = np.maximum(np.maximum(y0 - sy, 0.0), sy - (y0 + res))
    ok &= dx * dx + dy * dy >= SPAWN_CLEARING ** 2
    return ok


def shapes_touch_quads(shape: Tuple[int, int], origin: Tuple[float, float], res: float,
                       shapes: Iterable[ClearShape]) -> np.ndarray:
    """Per quad (``shape`` is the quad grid's), True where the quad's square comes
    within ``r`` of a shape's segment, i.e. the quad touches the capsule."""
    nqx, nqy = shape
    out = np.zeros(shape, dtype=bool)
    for x0, y0, x1, y1, r in shapes:
        lo_x, hi_x = min(x0, x1) - r, max(x0, x1) + r
        lo_y, hi_y = min(y0, y1) - r, max(y0, y1) + r
        i0 = max(int(math.floor((lo_x - origin[0]) / res - 0.5)), 0)
        i1 = min(int(math.floor((hi_x - origin[0]) / res - 0.5)), nqx - 1)
        j0 = max(int(math.floor((lo_y - origin[1]) / res - 0.5)), 0)
        j1 = min(int(math.floor((hi_y - origin[1]) / res - 0.5)), nqy - 1)
        for i in range(i0, i1 + 1):
            qx0 = origin[0] + (i + 0.5) * res
            for j in range(j0, j1 + 1):
                if out[i, j]:
                    continue
                qy0 = origin[1] + (j + 0.5) * res
                if _rect_segment_distance(qx0, qy0, qx0 + res, qy0 + res, x0, y0, x1, y1) < r:
                    out[i, j] = True
    return out


def _rect_segment_distance(rx0: float, ry0: float, rx1: float, ry1: float,
                           x0: float, y0: float, x1: float, y1: float) -> float:
    """Least distance from an axis-aligned rectangle to a segment (0 if they meet)."""
    def point_rect(px: float, py: float) -> float:
        dx = max(rx0 - px, 0.0, px - rx1)
        dy = max(ry0 - py, 0.0, py - ry1)
        return math.hypot(dx, dy)

    def point_seg(px: float, py: float) -> float:
        vx, vy = x1 - x0, y1 - y0
        ll = vx * vx + vy * vy
        t = 0.0 if ll == 0 else min(max(((px - x0) * vx + (py - y0) * vy) / ll, 0.0), 1.0)
        return math.hypot(px - (x0 + t * vx), py - (y0 + t * vy))

    # A segment end inside, or the segment crossing an edge: they meet. Else the
    # least distance is from a segment end to the rectangle or a corner to the segment.
    best = min(point_rect(x0, y0), point_rect(x1, y1))
    if best == 0.0:
        return 0.0
    corners = ((rx0, ry0), (rx1, ry0), (rx1, ry1), (rx0, ry1))
    for k in range(4):
        (ax, ay), (bx, by) = corners[k], corners[(k + 1) % 4]
        if _segments_cross(ax, ay, bx, by, x0, y0, x1, y1):
            return 0.0
    return min(best, min(point_seg(cx, cy) for cx, cy in corners))


def _segments_cross(ax: float, ay: float, bx: float, by: float,
                    cx: float, cy: float, dx: float, dy: float) -> bool:
    def orient(px, py, qx, qy, rx, ry):
        return (qx - px) * (ry - py) - (qy - py) * (rx - px)
    d1, d2 = orient(cx, cy, dx, dy, ax, ay), orient(cx, cy, dx, dy, bx, by)
    d3, d4 = orient(ax, ay, bx, by, cx, cy), orient(ax, ay, bx, by, dx, dy)
    return d1 * d2 < 0 and d3 * d4 < 0


def ground_for(land, ter: TerFile, spawn_xy: Tuple[float, float],
               keep_clear: Sequence[ClearShape] = ()) -> Ground:
    """The placement ground for a synthesized landscape and its built TER.
    ``keep_clear`` grows Kept_Clear by every quad a shape touches."""
    synth = land.synth
    return _ground(ter_heights(ter, synth.heights.shape), synth.node_type, synth.rim_seal_mask,
                   tuple(synth.origin), float(synth.resolution), spawn_xy, keep_clear)


def ground_of(terrain, spawn_xy: Tuple[float, float],
              keep_clear: Sequence[ClearShape] = ()) -> Ground:
    """:func:`ground_for` from a World's ``Terrain`` (world-sockets task 5): its height
    grid (the TER's grid vertex Zs, with any Terrain edits applied), cell types and Rim
    seal. The same floats as the built TER's grid, so the same ground."""
    return _ground(terrain.heights, terrain.node_type, terrain.rim_seal,
                   tuple(terrain.origin), float(terrain.res), spawn_xy, keep_clear)


def _ground(h: np.ndarray, node_type, rim_seal, origin: Tuple[float, float], res: float,
            spawn_xy: Tuple[float, float], keep_clear: Sequence[ClearShape]) -> Ground:
    elig = eligible_quads(h, node_type, rim_seal, origin, res, spawn_xy)
    if keep_clear:
        elig &= ~shapes_touch_quads(elig.shape, origin, res, keep_clear)
    return Ground(heights=h, origin=origin, res=res, eligible=elig)


def _growing_ground(land, ter: TerFile, spawn_xy: Tuple[float, float]) -> Ground:
    """The ground the trees are DRAWN on (step 258): :func:`growing_quads`, which no
    height and no Kept_Clear shape changes. :func:`place_trees` then keeps the trees
    whose grown disc also lies on Eligible_Ground."""
    synth = land.synth
    h = ter_heights(ter, synth.heights.shape)
    origin, res = tuple(synth.origin), float(synth.resolution)
    return Ground(heights=h, origin=origin, res=res,
                  eligible=growing_quads(synth.node_type, synth.rim_seal_mask, origin, res,
                                         spawn_xy))


# ---------------------------------------------------------------------------
# Spacing
# ---------------------------------------------------------------------------

class _Spacing:
    """Spatial hash over accepted Trunk_Discs for the clearance test."""

    def __init__(self):
        self._cells: Dict[Tuple[int, int], List[Tuple[float, float, float]]] = {}
        self._max_r = 0.0

    def fits(self, x: float, y: float, r: float) -> bool:
        # Only the buckets the square of half-side ``reach`` (+ 1 u for rounding) round the
        # point meets (step 122): a disc in any other is more than ``reach`` + 1 u off on
        # one axis, and its gap is at most ``reach``, so the test below would pass it.
        reach = r + self._max_r + TREE_CLEARANCE + 1.0
        get = self._cells.get
        js = range(math.floor((y - reach) / _BUCKET), math.floor((y + reach) / _BUCKET) + 1)
        for i in range(math.floor((x - reach) / _BUCKET), math.floor((x + reach) / _BUCKET) + 1):
            for j in js:
                cell = get((i, j))
                if cell is None:
                    continue
                for (ox, oy, orad) in cell:
                    gap = r + orad + TREE_CLEARANCE
                    if (x - ox) ** 2 + (y - oy) ** 2 < gap * gap:
                        return False
        return True

    def add(self, x: float, y: float, r: float) -> None:
        key = (int(math.floor(x / _BUCKET)), int(math.floor(y / _BUCKET)))
        self._cells.setdefault(key, []).append((x, y, r))
        self._max_r = max(self._max_r, r)


#: Relative margin round the spacing bound inside which :func:`_clear_of` redoes a
#: centre's test in Python floats. Far wider than the few ulps that ``x ** 2`` (the C
#: library's ``pow``) and numpy's ``x * x`` can differ by.
_SEP_MARGIN = 1e-9


def _clear_of(cx: float, cy: float, ox: np.ndarray, oy: np.ndarray, sep2: float) -> bool:
    """``all((cx - x) ** 2 + (cy - y) ** 2 >= sep2 for x, y in zip(ox, oy))``, with
    the same answer, as arrays (that loop over every grove centre cost ~0.35 s at
    huge dense). Python's ``** 2`` is ``pow`` and can differ from ``x * x`` in the last
    bit, so a centre within :data:`_SEP_MARGIN` of the bound is judged by the Python
    expression itself; every other is on the same side either way."""
    if not len(ox):
        return True
    dx, dy = cx - ox, cy - oy
    d2 = dx * dx + dy * dy
    if bool((d2 < sep2 * (1.0 - _SEP_MARGIN)).any()):
        return False
    near = np.nonzero(d2 < sep2 * (1.0 + _SEP_MARGIN))[0]
    return all((cx - float(ox[k])) ** 2 + (cy - float(oy[k])) ** 2 >= sep2 for k in near)


# ---------------------------------------------------------------------------
# Placement
# ---------------------------------------------------------------------------

def place_trees(land, ter: TerFile, kit: Optional[VegetationKit], level: str, seed: int,
                spawn_xy: Optional[Tuple[float, float]] = None,
                keep_clear: Sequence[ClearShape] = ()) -> Placement:
    """The Tree_Instances for one zone (Requirements 4 and 5). Pure.

    ``keep_clear`` (roadmap step 10) adds shapes to Kept_Clear: every Site's
    ground and Site_Clear (``SitePlacement.clear_shapes()``).

    Drawn in two moves (step 258), so a change to the heights or to Kept_Clear
    re-draws only the trees beside it: every draw (the groves, the darts, the
    Grove_Ratio feedback, the Species mix) is made on the ground trees may grow on
    whatever the heights (:func:`growing_quads`), at the zone's density of it; then
    each tree stays only if its Trunk_Disc grown by Tree_Clearance lies on
    Eligible_Ground (flat, and outside Kept_Clear), which reads the quads under the
    disc alone. The trees that stay keep their spacing (Req 4.3)."""
    if spawn_xy is None:
        from generators.wilderness.bowl import _spawn_world_point
        sx, sy, _ = _spawn_world_point(land.synth, land.matrix, land.bowl.heights)
        spawn_xy = (sx, sy)
    ground = ground_for(land, ter, spawn_xy, tuple(keep_clear))
    area = float(ground.eligible.sum()) * ground.res ** 2
    if kit is None or level == "none" or area <= 0:
        return Placement(instances=[], target=0, eligible_area=area, grove_count=0)
    target = int(round(kit.density_for(level) * area / 1e6))
    if target <= 0:
        return Placement(instances=[], target=0, eligible_area=area, grove_count=0)

    grow = _growing_ground(land, ter, spawn_xy)
    grow_area = float(grow.eligible.sum()) * grow.res ** 2
    drawn = _draw(grow, grow_area, int(round(kit.density_for(level) * grow_area / 1e6)),
                  kit, level, seed)
    kept = [t for t in drawn.instances
            if ground.disc_on_eligible(t.x, t.y, t.radius + TREE_CLEARANCE)]
    counts = {k: 0 for k in kit.species}
    for t in kept:
        counts[t.species] += 1
    return Placement(instances=kept, target=target, eligible_area=area,
                     grove_count=drawn.grove_count,
                     capped=len(kept) < CAP_SHARE * target, counts=counts)


def _draw(ground: Ground, area: float, target: int, kit: VegetationKit, level: str,
          seed: int) -> Placement:
    """Step 4's placement on ``ground``: passes of :func:`_place`, with feedback on
    the Grove_Ratio, keeping the pass closest to ``RATIO_TARGET``."""
    if target <= 0:
        return Placement(instances=[], target=0, eligible_area=area, grove_count=0)
    # Feedback on the Grove_Ratio: one pass is noisy (sparse zones hold ~45
    # trees), so a pass outside RATIO_ACCEPT is redone with the spread scaled
    # toward RATIO_TARGET, keeping the pass closest to it. Each pass is ~10 ms.
    spread_factor = GROVE_SPREAD
    best: Optional[Placement] = None
    best_err = math.inf
    for attempt in range(RATIO_PASSES):
        p = _place(ground, area, target, kit, level, spread_factor,
                   np.random.default_rng([seed, attempt]))
        ratio = grove_ratio(p.instances, area)
        if ratio is None or len(p.instances) < RATIO_MIN_TREES:
            return p
        err = abs(ratio - RATIO_TARGET)
        if err < best_err:
            best, best_err = p, err
        if RATIO_ACCEPT[0] <= ratio <= RATIO_ACCEPT[1]:
            break
        # A low ratio is too clustered: widen the groves (and vice versa).
        spread_factor *= (RATIO_TARGET / ratio) ** 0.5
    return best


def _place(ground: Ground, area: float, target: int, kit: VegetationKit, level: str,
           spread_factor: float, rng: np.random.Generator) -> Placement:
    """One placement pass at a given grove spread."""
    weights = {k: sp.weight for k, sp in kit.species.items()}
    g = kit.groves

    # Eligible quads in ``np.argwhere`` order, as flat indices: one numpy read a draw,
    # its (i, j) by divmod (step 122). The same quad, so the same point, as before.
    eq = np.flatnonzero(ground.eligible)
    n_eq, nqy_eq = len(eq), ground.eligible.shape[1]
    # ``normal(0.0, sigma)`` is ``0.0 + sigma * standard_normal()`` (numpy's
    # ``random_normal``): the same word of the stream and the same float, at half the
    # call's cost (step 127).
    integers, random_, std_normal = rng.integers, rng.random, rng.standard_normal
    ox0, oy0, res0 = ground.origin[0], ground.origin[1], ground.res

    def random_eligible_point() -> Tuple[float, float]:
        i, j = divmod(int(eq[integers(n_eq)]), nqy_eq)
        x0 = ox0 + (i + 0.5) * res0       # Ground.quad_rect's corner
        y0 = oy0 + (j + 0.5) * res0
        return x0 + random_() * res0, y0 + random_() * res0

    # Grove centres: spaced 2 x the largest grove radius, on eligible ground.
    mean_size = (g.trees_per_grove[0] + g.trees_per_grove[1]) / 2.0
    want_groves = int(round((1.0 - g.lone_share) * target / mean_size))
    if target >= g.trees_per_grove[0]:
        want_groves = max(1, want_groves)
    lam = kit.density_for(level) / 1e6

    def spread(n: float, radius: float) -> float:
        return max(GROVE_SIGMA * radius, spread_factor * math.sqrt(n / (math.pi * lam)))

    centres: List[Tuple[float, float]] = []
    min_sep = 2.0 * max(g.radius[1], 1.5 * spread(mean_size, 0.0))
    sep2 = min_sep ** 2
    acc_x = np.empty(max(want_groves, 1))
    acc_y = np.empty(max(want_groves, 1))
    for _ in range(ATTEMPTS_PER_TREE * max(want_groves, 1)):
        n = len(centres)
        if n >= want_groves:
            break
        cx, cy = random_eligible_point()
        if _clear_of(cx, cy, acc_x[:n], acc_y[:n], sep2):
            acc_x[n], acc_y[n] = cx, cy
            centres.append((cx, cy))

    # Grove sizes and dominants: dominants are apportioned by weight across
    # groves (not drawn independently), so a zone with few groves still gets
    # the kit's species mix (Req 5.6).
    sizes = [int(rng.integers(g.trees_per_grove[0], g.trees_per_grove[1] + 1)) for _ in centres]
    # Groves hold at most their share of the target, so the lone trees (which
    # go to the neediest Species) always have room to even out the mix.
    grove_cap = int(round((1.0 - g.lone_share) * target))
    while sizes and sum(sizes) > grove_cap:
        k = int(np.argmax(sizes))
        sizes[k] -= 1
        if sizes[k] == 0:
            sizes.pop(k)
            centres.pop(k)
    # Dominants go by trees, not groves: largest grove first, each to the
    # Species furthest below its share of the grove trees (sizes vary 4-14, so
    # counting groves alone can hand a big grove to a minor Species).
    wsum = sum(weights.values())
    grove_total = sum(sizes)
    led = {k: 0.0 for k in weights}
    dominants = [""] * len(sizes)
    for k in sorted(range(len(sizes)), key=lambda i: -sizes[i]):
        pick = max(sorted(weights), key=lambda s: weights[s] / wsum * grove_total - led[s])
        dominants[k] = pick
        led[pick] += sizes[k]
    radii = [float(rng.uniform(*g.radius)) for _ in centres]

    # Dart throwing at a Python float a draw (step 113): ``uniform(lo, hi)`` is
    # ``lo + (hi - lo) * random()``, the same word of the stream and the same float, at a
    # third of the call's cost; and a disc on wholly eligible quads is told by a summed
    # count of them (four list reads) instead of a numpy slice. Both give what
    # ``rng.uniform`` and ``Ground.disc_on_eligible`` give, which still judges the rest.
    rand = rng.random
    nqx, nqy = ground.eligible.shape
    count = np.zeros((nqx + 1, nqy + 1), dtype=np.int64)
    np.cumsum(np.cumsum(ground.eligible, axis=0), axis=1, out=count[1:, 1:])
    count = count.tolist()
    ox, oy, res = ground.origin[0], ground.origin[1], ground.res

    def on_eligible(x: float, y: float, r: float) -> bool:
        i0 = math.floor(((x - r) - ox) / res - 0.5)
        j0 = math.floor(((y - r) - oy) / res - 0.5)
        i1 = math.floor(((x + r) - ox) / res - 0.5)
        j1 = math.floor(((y + r) - oy) / res - 0.5)
        if 0 <= i0 and 0 <= j0 and i1 < nqx and j1 < nqy and (
                count[i1 + 1][j1 + 1] - count[i0][j1 + 1] - count[i1 + 1][j0] + count[i0][j0]
                == (i1 - i0 + 1) * (j1 - j0 + 1)):
            return True
        return ground.disc_on_eligible(x, y, r)

    spacing = _Spacing()
    # Each placed tree as columns (step 176): its z and its TreeInstance are made for all
    # trees at once after the draws, which never read them.
    p_species: List[str] = []
    p_x: List[float] = []
    p_y: List[float] = []
    p_yaw: List[float] = []
    p_scale: List[float] = []
    p_r: List[float] = []
    counts = {k: 0 for k in weights}
    names = sorted(weights)

    def neediest() -> str:
        """The Species furthest below its share of what's placed so far."""
        n = len(p_x) + 1
        return max(names, key=lambda k: weights[k] / wsum * n - counts[k])

    sizing = {k: (sp.trunk_radius, sp.scale[0], sp.scale[1]) for k, sp in kit.species.items()}

    def try_place(species_name: str, x: float, y: float) -> bool:
        trunk, lo, hi = sizing[species_name]
        scale = lo + (hi - lo) * rand()
        r = trunk * scale
        if not on_eligible(x, y, r + TREE_CLEARANCE):
            return False
        if not spacing.fits(x, y, r):
            return False
        spacing.add(x, y, r)
        p_species.append(species_name)
        p_x.append(float(x))
        p_y.append(float(y))
        p_yaw.append(-math.pi + (math.pi - -math.pi) * rand())
        p_scale.append(scale)
        p_r.append(r)
        counts[species_name] += 1
        return True

    for (cx, cy), size, dom, rad in zip(centres, sizes, dominants, radii):
        sigma = spread(size, rad)
        for _ in range(size):
            name = dom if random_() < GROVE_DOMINANCE else neediest()
            for _ in range(ATTEMPTS_PER_TREE):
                x, y = cx + (0.0 + sigma * std_normal()), cy + (0.0 + sigma * std_normal())
                if try_place(name, x, y):
                    break

    lone_target = target - len(p_x)
    for _ in range(max(lone_target, 0)):
        name = neediest()
        for _ in range(ATTEMPTS_PER_TREE):
            x, y = random_eligible_point()
            if try_place(name, x, y):
                break

    placed = list(map(TreeInstance, p_species, p_x, p_y, _surface_zs(ground, p_x, p_y),
                      p_yaw, p_scale, p_r))
    return Placement(instances=placed, target=target, eligible_area=area,
                     grove_count=len(centres),
                     capped=len(placed) < CAP_SHARE * target, counts=counts)


def _surface_zs(ground: Ground, xs: List[float], ys: List[float]) -> List[float]:
    """:meth:`Ground.surface_z` at every point, as Python floats. Float64 heights are
    read for all points at once (step 176): the same float64 operations in the same
    order, so the same floats; heights of another dtype keep ``surface_z``."""
    h = ground.heights
    if h.dtype != np.float64:
        return [ground.surface_z(x, y) for x, y in zip(xs, ys)]
    if not xs:
        return []
    ox, oy, res = ground.origin[0], ground.origin[1], ground.res
    gx = (np.asarray(xs, dtype=np.float64) - ox) / res - 0.5    # Ground.quad_of
    gy = (np.asarray(ys, dtype=np.float64) - oy) / res - 0.5
    fi, fj = np.floor(gx), np.floor(gy)
    fx, fy = gx - fi, gy - fj
    i, j = fi.astype(np.int64), fj.astype(np.int64)
    ha, hb, hc, hd = h[i, j], h[i + 1, j], h[i + 1, j + 1], h[i, j + 1]
    z = np.where(fx >= fy, ha + fx * (hb - ha) + fy * (hc - hb),
                 ha + fy * (hd - ha) + fx * (hc - hd))
    return z.tolist()


def grove_ratio(instances: List[TreeInstance], eligible_area: float) -> Optional[float]:
    """Median nearest-neighbour distance over the uniform-scatter expectation at
    the same density, ``sqrt(ln 2 / (pi * density))`` (requirements glossary)."""
    if len(instances) < 2 or eligible_area <= 0:
        return None
    from scipy.spatial import cKDTree
    pts = np.array([[t.x, t.y] for t in instances])
    d, _ = cKDTree(pts).query(pts, k=2)
    density = len(instances) / eligible_area
    return float(np.median(d[:, 1]) / math.sqrt(math.log(2) / (math.pi * density)))
