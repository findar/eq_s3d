"""Where Sites may stand: the World's point Site Sockets (roadmap step 13, Requirement 2;
design "How the World chooses them", "What a point holds").

:func:`site_points` is a pure function of the World's own inputs (its terrain, Spawn and
seed), the biome, and the Site rules' ground needs and the biome's ``groups`` block. It
reads no Sites control, no Inhabitant and no room field (Req 2.1), and draws from its OWN
salted stream (``_salted_seed(seed, *POINTS_SALT)``), so the terrain's stream and the
trees' never move. In five steps:

1. **Ground**: placement's own ``_terrain`` with no Kept_Clear beyond the trees' (Spawn
   clearing, zoneline approaches, shores): Site-eligible quads (the trees' Eligible_Ground,
   reached from Spawn, playable, dry), their slope, height rank, water and zoneline
   distances. Per slope a recipe uses, the eligible mask at that slope.
2. **How many**: ``n_offer = max(2 * dense_top, MIN_OFFER)``, ``dense_top`` the Dense
   control's largest target on this ground (the biome's band, never the Sites control).
3. **Groups**: a size drawn from the biome's shares; its first point drawn from the ground
   still clear of every Group: a uniform quad among those where some recipe could fit whose
   centre is not within ``spacing`` (less half the quad's diagonal) of another Group's point,
   then a uniform spot in it; a quad whose spot fails is not tried again (points only add
   constraints), so the search ends only when no such quad is left (step 35 task 11: 192
   random tries over the whole zone missed the last gaps). Off the hill, the first starts take
   one recipe need each, the biggest first: a uniform quad among the open ones where that
   need fits, while one is (step 60 task 2); given a hill, a start that took the biggest need
   where an Apron can lie (:func:`approach_band`) is followed by one more for it, off that
   band (step 72 task 2; the band since step 94 task 2). Each further point a ``within``
   distance from a point of its Group, no nearer than ``within``'s low to any of them. Every
   point's smallest-outer disc keeps ``CLEAR_WIDTH`` from every other's. A further point not
   placed in ``TRIES`` tries ends its Group.
4. **Until** ``n_offer`` points or no Group can start. Given ``hill`` (a hillside Socket's
   footprint), points over it come last, as spares: they keep ``spacing`` from the Groups off
   the hill, not from each other (the hillside Attachment's Kept_Clear drops the ones over the
   dungeon).
5. Each point's Free radius per recipe slope, height rank, clearing, water and zoneline
   distances, read off step 1.

A point's **Free radius** at a slope is the radius of the largest disc round it whose ground
is all eligible at that slope: the distance to the nearest quad that isn't (or is off the
grid), the disc placement's ``Ground.disc_on_eligible`` tests, rounded down to ``FREE_STEP``
and capped at ``FREE_CAP``. A recipe fits a point when its ``radius + margin`` is within the
Free radius at its own slope.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.ndimage import distance_transform_edt, uniform_filter

from generators.sites.placement import CLEAR_WIDTH, CLEARING_QUADS, _terrain
from generators.sites.rules import DENSITIES, SiteRules, load_sites

#: The points' own stream: ``_salted_seed(seed, "sites", "points")``.
POINTS_SALT: Tuple[str, ...] = ("sites", "points")
#: The fewest points a World offers (design step 2).
MIN_OFFER = 6
#: Tries a Group's further point gets before its Group ends.
TRIES = 48
#: Free radii are measured out to this far (u; past every recipe's outer) and rounded down to
#: ``FREE_STEP``.
FREE_CAP = 160.0
FREE_STEP = 0.25
#: Points are rounded to this many decimals (u): their text stays short.
XY_DIGITS = 2
@dataclass(frozen=True)
class ApproachBand:
    """Where an outdoor dungeon's Apron Kept_Clear can lie (step 94 task 2, S-94-Req-2), in
    the approach's frame: ``a`` along the approach from the hill footprint's centre toward
    the Spawn, ``c`` across it. The Entrance and Apron are planned after the points, so the
    band is every Apron the planner can make on this hill, read off the Apron's own measure
    (``stages.entrance_keep_clear``: a capsule from the portal out over the rows the Apron
    digs and one more, its radius the trench's half-span plus ``SITE_CLEAR``):

    * its line lies across the approach where a Tunnel can leave a room: on a room's wall,
      ``DOOR_MARGIN`` in from its corner, and every room stands on the footprint, so
      ``c_lo <= c <= c_hi`` (the footprint's own extent across, less that margin and half a
      cell);
    * the room's wall it leaves is on the footprint (``reach`` its radius), its Tunnel runs
      at most the planner's bar past it (``plan_dungeon``: the hill's flank plus two cells;
      a longer one is taken only when no try plans under it), and the capsule runs at most
      ``APRON_REACH + 1`` rows past the portal, so ``0 <= a <= sqrt(reach**2 - c**2) +
      run``. Its portal can stand past the hill's foot (goblin 5 seed 18: 140 u past it),
      so the hill's own reach doesn't bound it;
    * its radius is at most ``radius``: the widest Mouth a race whose host this hill can be
      draws (``MOUTH_WIDTH_RANGE``'s top at its ``mouth_scale``), on the grid as
      ``mouth_geometry`` puts it.

    The region is convex; a disc keeps off every such Apron when its centre is at least its
    radius plus ``radius`` from the region (:meth:`distance`)."""
    cx: float
    cy: float
    along_x: bool
    sign: float
    c_lo: float
    c_hi: float
    reach: float
    run: float
    radius: float

    def frame(self, x: float, y: float) -> Tuple[float, float]:
        """``(a, c)`` of world point ``(x, y)``."""
        dx, dy = x - self.cx, y - self.cy
        return ((dx, dy) if self.along_x else (dy, dx))[0] * self.sign, (dy if self.along_x else dx)

    def end(self, c: float) -> float:
        """How far along the region reaches at ``c`` (within ``c_lo..c_hi``)."""
        return math.sqrt(max(self.reach * self.reach - c * c, 0.0)) + self.run

    def distance(self, x: float, y: float) -> float:
        """From world point ``(x, y)`` to the region (0 inside it)."""
        a, c = self.frame(x, y)
        if self.c_lo <= c <= self.c_hi and 0.0 <= a <= self.end(c):
            return 0.0
        best = math.inf
        # Its straight sides: the base (a = 0) and the two edges across.
        for p, q in (((0.0, self.c_lo), (0.0, self.c_hi)),
                     ((0.0, self.c_lo), (self.end(self.c_lo), self.c_lo)),
                     ((0.0, self.c_hi), (self.end(self.c_hi), self.c_hi))):
            best = min(best, _segment_distance(a, c, p, q))
        # Its far side: the arc of the circle of radius ``reach`` about (run, 0).
        va, vc = a - self.run, c
        r = math.hypot(va, vc)
        if r > 0.0 and va > 0.0 and self.c_lo <= self.reach * vc / r <= self.c_hi:
            best = min(best, abs(r - self.reach))
        return best


def _segment_distance(a: float, c: float, p: Tuple[float, float], q: Tuple[float, float]) -> float:
    da, dc = q[0] - p[0], q[1] - p[1]
    ll = da * da + dc * dc
    t = 0.0 if ll <= 0.0 else min(max(((a - p[0]) * da + (c - p[1]) * dc) / ll, 0.0), 1.0)
    return math.hypot(a - p[0] - t * da, c - p[1] - t * dc)


def apron_radius(width: float, res: float) -> float:
    """The Apron Kept_Clear's radius for a Mouth ``width`` wide on a grid of ``res``
    (``stages.entrance_keep_clear``): the trench's half-span about the Tunnel's line (out to
    the vertex column at or past the opening's edge, which ``_opening`` may put up to
    ``MIN_CHEEK`` out; the line runs down a cell's middle) plus ``1.5 * res`` and
    ``SITE_CLEAR``."""
    from generators.outdoor_dungeon import MIN_CHEEK, SITE_CLEAR

    edge = float(width) / 2.0 + MIN_CHEEK
    k = max(0, math.ceil((edge - res / 2.0) / res - 1e-9))
    return res / 2.0 + k * res + 1.5 * res + SITE_CLEAR


def widest_mouth(radius: float) -> float:
    """The widest Mouth on a host hill of ``radius``: ``MOUTH_WIDTH_RANGE``'s top at the
    largest ``mouth_scale`` of the races whose host (``outdoor_dungeon.host_for``, at the
    fewest rooms a plan asks for) is no bigger. The World knows the host, not the race."""
    from ai.schema import VALID_DUNGEON_RACES
    from generators.outdoor_dungeon import MOUTH_WIDTH_RANGE, host_for, mouth_scale

    scale = max(mouth_scale(race) for race in [""] + list(VALID_DUNGEON_RACES)
                if host_for(1, race)[0].radius <= radius + 1e-6)
    return MOUTH_WIDTH_RANGE[1] * scale


def approach_band(hill: Sequence[Sequence[float]], spawn: Tuple[float, float],
                  res: float) -> ApproachBand:
    """The :class:`ApproachBand` of the host whose footprint is ``hill`` (its disc out to
    half relief, ``radius + flank / 2``), the Spawn at ``spawn``, on a grid of ``res``. The
    approach is axis-aligned and the Spawn stands out along it (step 42): along whichever
    axis the Spawn lies farther from the footprint's centre."""
    from generators.outdoor_dungeon import APRON_REACH, DOOR_MARGIN
    from generators.wilderness.matrix import DEFAULT_HOST_HILL

    cx = sum(float(p[0]) for p in hill) / len(hill)
    cy = sum(float(p[1]) for p in hill) / len(hill)
    sx, sy = spawn
    along_x = abs(sx - cx) >= abs(sy - cy)
    sign = 1.0 if ((sx - cx) if along_x else (sy - cy)) >= 0.0 else -1.0
    across = [float(p[1]) - cy if along_x else float(p[0]) - cx for p in hill]
    inset = DOOR_MARGIN + res / 2.0
    reach = max(math.hypot(float(p[0]) - cx, float(p[1]) - cy) for p in hill)
    flank = DEFAULT_HOST_HILL.flank      # every host's (``matrix.host_hill``)
    bar = flank + 2.0 * res              # ``plan_dungeon``'s
    return ApproachBand(cx, cy, along_x, sign, min(across) + inset, max(across) - inset,
                        reach, bar + (APRON_REACH + 1) * res,
                        apron_radius(widest_mouth(reach - flank / 2.0), res))


@dataclass(frozen=True)
class Point:
    """One point Socket's data (design "What a point holds"). ``free`` maps a recipe slope
    (``"8"`` for 8 degrees) to the Free radius there; ``hill`` says it stands over the
    hillside Socket's footprint (a spare)."""
    id: str
    x: float
    y: float
    z: float
    group: int
    rank: int
    free: Dict[str, float]
    height_rank: float
    clearing: float
    water_d: Optional[float]
    zoneline_d: Optional[float]
    hill: bool = False

    def ground(self) -> Dict[str, Any]:
        """The Socket's ``ground``: plain JSON."""
        return {"group": self.group, "rank": self.rank, "free": dict(self.free),
                "height_rank": self.height_rank, "clearing": self.clearing,
                "water_d": self.water_d, "zoneline_d": self.zoneline_d, "hill": self.hill}


def slope_key(slope_deg: float) -> str:
    """A recipe slope as a ``free`` key: ``8.0`` -> ``"8"``."""
    return f"{slope_deg:g}"


def _needs(rules: SiteRules) -> List[Tuple[float, float]]:
    """Each recipe's (slope, outer), outer = ground radius + margin, deduplicated, sorted."""
    return sorted({(r.ground.slope_deg, r.ground.radius + r.ground.margin) for r in rules.kinds.values()})


def offer_count(rules: SiteRules, biome: str, area: float) -> int:
    """``n_offer``: twice the Dense control's largest target on ``area`` u^2 of reached ground,
    at least ``MIN_OFFER``."""
    hi = rules.biomes[biome].density[1] * DENSITIES["dense"]
    return max(2 * int(math.ceil(hi * area / 1e6 - 1e-9)), MIN_OFFER)


def _inside(poly: Sequence[Sequence[float]], x: float, y: float) -> bool:
    """Point in polygon (even-odd)."""
    inside = False
    for k in range(len(poly)):
        x0, y0 = poly[k - 1]
        x1, y1 = poly[k]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def _inside_grid(poly: Sequence[Sequence[float]], xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """:func:`_inside` at every ``(xs[i], ys[j])``."""
    x, y = xs[:, None], ys[None, :]
    inside = np.zeros((len(xs), len(ys)), dtype=bool)
    for k in range(len(poly)):
        x0, y0 = poly[k - 1]
        x1, y1 = poly[k]
        if y0 == y1:
            continue
        inside ^= ((y0 > y) != (y1 > y)) & (x < x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    return inside


class _Hill:
    """Whether a spot stands over the hill's footprint: read off the quad where all its
    corners agree and no footprint vertex lies in it, else tested exactly."""

    def __init__(self, poly: Sequence[Sequence[float]], shape: Tuple[int, int],
                 origin: Tuple[float, float], res: float):
        self.poly = [(float(p[0]), float(p[1])) for p in poly]
        ox, oy = origin
        vx = ox + (np.arange(shape[0] + 1) + 0.5) * res
        vy = oy + (np.arange(shape[1] + 1) + 0.5) * res
        over = _inside_grid(self.poly, vx, vy)
        self.any = over[:-1, :-1] | over[1:, :-1] | over[1:, 1:] | over[:-1, 1:]
        self.all = over[:-1, :-1] & over[1:, :-1] & over[1:, 1:] & over[:-1, 1:]
        self.exact = self.any & ~self.all
        for px, py in self.poly:
            i, j = int(math.floor((px - ox) / res - 0.5)), int(math.floor((py - oy) / res - 0.5))
            if 0 <= i < shape[0] and 0 <= j < shape[1]:
                self.exact[i, j] = True

    def over(self, q: Tuple[int, int], x: float, y: float) -> bool:
        if self.exact[q]:
            return _inside(self.poly, x, y)
        return bool(self.all[q])


class _Free:
    """Free radii on a quad grid: each quad's slope where it is Site-eligible (infinite where
    not), padded with infinite quads past the grid, so a window is a slice."""

    def __init__(self, base: np.ndarray, slope: np.ndarray, keys: Dict[str, float],
                 origin: Tuple[float, float], res: float):
        self.keys = keys
        self.origin, self.res = origin, res
        self.pad = int(math.ceil(FREE_CAP / res)) + 2
        self.level = np.pad(np.where(base, slope, np.inf), self.pad, constant_values=np.inf)

    def at(self, x: float, y: float) -> Dict[str, float]:
        """Per slope key, the Free radius at ``(x, y)``: the distance to the nearest quad not
        eligible at that slope (off the grid counts), measured as ``disc_on_eligible`` does."""
        ox, oy = self.origin
        res, pad = self.res, self.pad
        i0 = int(math.floor((x - FREE_CAP - ox) / res - 0.5))
        i1 = int(math.floor((x + FREE_CAP - ox) / res - 0.5))
        j0 = int(math.floor((y - FREE_CAP - oy) / res - 0.5))
        j1 = int(math.floor((y + FREE_CAP - oy) / res - 0.5))
        qx0 = ox + (np.arange(i0, i1 + 1) + 0.5) * res
        qy0 = oy + (np.arange(j0, j1 + 1) + 0.5) * res
        dx = np.maximum(np.maximum(qx0 - x, 0.0), x - (qx0 + res))
        dy = np.maximum(np.maximum(qy0 - y, 0.0), y - (qy0 + res))
        d2 = dx[:, None] * dx[:, None] + dy[None, :] * dy[None, :]
        win = self.level[i0 + pad:i1 + 1 + pad, j0 + pad:j1 + 1 + pad]
        out = {}
        for k, s in self.keys.items():
            bad = d2[win > s]
            d = FREE_CAP if not len(bad) else min(math.sqrt(float(bad.min())), FREE_CAP)
            # Strictly inside the distance, so ``disc_on_eligible`` (a strict test) agrees.
            out[k] = max(math.floor(d / FREE_STEP - 1e-6) * FREE_STEP, 0.0)
        return out


def _off_approach(hill: Sequence[Sequence[float]], spawn: Tuple[float, float],
                  outer: float, res: float):
    """A test that a disc of radius ``outer`` round ``(x, y)`` keeps off every Apron the
    planner can make on this hill (:func:`approach_band`)."""
    band = approach_band(hill, spawn, res)
    keep = outer + band.radius

    def ok(x: float, y: float) -> bool:
        return band.distance(x, y) >= keep

    return ok


def site_points(terrain, spawn: Sequence[float], seed: int, biome: str = "plains",
                rules: Optional[SiteRules] = None,
                hill: Optional[Sequence[Sequence[float]]] = None) -> List[Point]:
    """The World's point Site Sockets, in rank order (Requirement 2). Pure.

    ``terrain`` is the World's ``Terrain``; ``spawn`` its Spawn (``x, y[, z]``); ``seed`` the
    World's seed (the points salt their own stream from it); ``biome`` names the Site rules'
    biome, whose ``groups`` block shapes the Groups; ``hill`` a hillside Socket's footprint
    polygon, whose points come last as spares."""
    rules = rules or load_sites()
    groups = rules.biomes[biome].groups
    if groups is None:
        raise ValueError(f"biome {biome!r} has no groups block in its Site rules")
    from generators.wilderness.build import _salted_seed

    spawn_xy = (float(spawn[0]), float(spawn[1]))
    t = _terrain(terrain, spawn_xy, ())
    g = t.ground
    res = g.res
    needs = _needs(rules)
    slopes = sorted({s for s, _ in needs})
    masks = {slope_key(s): t.base & (t.slope <= s) for s in slopes}
    free = _Free(t.base, t.slope, {slope_key(s): s for s in slopes}, g.origin, res)
    area = float(t.reached.sum()) * res * res
    n_offer = offer_count(rules, biome, area)

    # Quads where some recipe could fit at some spot: a necessary test (a spot in the quad is
    # at most res/sqrt(2) from its centre), so sampling wastes few tries.
    could = np.zeros(t.base.shape, dtype=bool)
    could_need: Dict[Tuple[float, float], np.ndarray] = {}
    for s, outer in needs:
        m = masks[slope_key(s)]
        edt = distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] * res
        could_need[(s, outer)] = m & (edt + res / math.sqrt(2.0) >= outer)
        could |= could_need[(s, outer)]
    clearing = uniform_filter(t.base.astype(np.float64), size=2 * CLEARING_QUADS + 1, mode="constant")

    rng = random.Random(_salted_seed(int(seed) & 0x7FFFFFFF, *POINTS_SALT))
    sizes = sorted(groups.sizes)
    shares = [groups.sizes[k] for k in sizes]
    lo, hi = groups.within

    # Placed points: x, y, smallest outer, Group, over the hill, free.
    px: List[float] = []
    py: List[float] = []
    p_outer: List[float] = []
    p_group: List[int] = []
    p_hill: List[bool] = []
    p_free: List[Dict[str, float]] = []

    def fit(x: float, y: float, on_hill: bool) -> Optional[Tuple[float, Dict[str, float]]]:
        """The smallest outer of the recipes that fit at ``(x, y)``, and its Free radii."""
        q = t.quad_at(x, y)
        if q is None or not could[q]:
            return None
        if over is not None and over.over(q, x, y) != on_hill:
            return None
        f = free.at(x, y)
        outers = [outer for s, outer in needs if f[slope_key(s)] >= outer]
        return (min(outers), f) if outers else None

    def accept(x: float, y: float, group: int, on_hill: bool) -> Optional[Tuple[float, Dict[str, float]]]:
        got = fit(x, y, on_hill)
        if got is None:
            return None
        outer, _ = got
        if px:
            ax, ay = np.asarray(px), np.asarray(py)
            d = np.hypot(ax - x, ay - y)
            if np.any(d < outer + np.asarray(p_outer) + CLEAR_WIDTH):
                return None
            mine = np.asarray(p_group) == group
            if np.any(d[mine] < lo):
                return None
            others = ~mine
            if on_hill:     # spares keep spacing from the Groups off the hill only
                others &= ~np.asarray(p_hill)
            if np.any(d[others] < groups.spacing):
                return None
        return got

    def add(x: float, y: float, group: int, on_hill: bool, got) -> None:
        px.append(x)
        py.append(y)
        p_outer.append(got[0])
        p_group.append(group)
        p_hill.append(on_hill)
        p_free.append(got[1])

    over = None if hill is None else _Hill(hill, could.shape, g.origin, res)
    if over is not None:
        phases = ((False, could & ~over.all), (True, could & over.any))
    else:
        phases = ((False, could),)
    group = 0
    first = sorted(needs, key=lambda n: (-n[1], n[0]))     # each need once, the biggest first
    # A quad whose centre is nearer than this to a point of another Group holds no spot
    # ``spacing`` from it.
    reach = groups.spacing - res / math.sqrt(2.0)
    # Given a hill, a start that took the biggest need on the approach is followed by one more
    # for it, off the approach (step 72 task 2, P-7-54): the rooms' Kept_Clear takes the Apron
    # in front of the hill, and seed 29's only farmstead point stood there. A World whose
    # first start missed the approach draws as it did.
    biggest = first[0]
    lane = None if hill is None else _off_approach(hill, spawn_xy, biggest[1], res)
    clear = None    # the off-approach test the next start's need must pass, if any
    for on_hill, where in phases:
        clear = None if on_hill else clear
        cells = np.argwhere(where)
        centres = g.origin + (cells + 1.0) * res
        need_at = {n: m[cells[:, 0], cells[:, 1]] for n, m in could_need.items()}
        # The quads a new Group may start in: those still clear of every Group (spares over
        # the hill keep clear of the Groups off it only), less those a start was tried in.
        open_ = np.ones(len(cells), dtype=bool)
        seen = 0
        while len(px) < n_offer and len(cells):
            for k in range(seen, len(px)):
                if not p_hill[k]:
                    near = np.hypot(centres[:, 0] - px[k], centres[:, 1] - py[k]) < reach
                    open_ &= ~near
            seen = len(px)
            size = rng.choices(sizes, weights=shares)[0]
            # Off the hill, the first starts stand where each recipe's ground fits, one need
            # (slope, radius + margin) each, the biggest first, while such a quad is open (step
            # 60 task 2); then a start over every open quad, as before. So every World offers
            # each recipe a point where its ground allows one: a hill's flank leaves little
            # ground a farmstead fits, and starts drawn over all the ground seldom fit one. A
            # spot that fits only a smaller recipe leaves its quad open for the fallback, a
            # start over every open quad. (Drawing a need for every later start as well put
            # Sites further apart: Normal's R pooled 0.88 -> 0.97, over the plains target.)
            if clear is not None:
                need, wants = biggest, ((biggest, clear), (None, None))
                clear = None
            else:
                need = first.pop(0) if not on_hill and first else None
                wants = ((need, None), (None, None)) if need else ((None, None),)
            start = None
            for want, off in wants:
                left = np.flatnonzero(open_ & need_at[want] if want else open_)
                n_left = len(left)
                while n_left:
                    pick = rng.randrange(n_left)
                    c = int(left[pick])
                    i, j = cells[c]
                    x0, y0, _, _ = g.quad_rect(int(i), int(j))
                    x = round(x0 + rng.random() * res, XY_DIGITS)
                    y = round(y0 + rng.random() * res, XY_DIGITS)
                    got = accept(x, y, group, on_hill)
                    if (got is not None
                            and (want is None or got[1][slope_key(want[0])] >= want[1])
                            and (off is None or off(x, y))):
                        start = (x, y, got)
                        break
                    if got is None:
                        # Points only ever add constraints: a quad that missed is not tried again.
                        open_[c] = False
                    n_left -= 1
                    left[pick] = left[n_left]
                if start is not None:
                    break
            if start is None:
                break
            add(start[0], start[1], group, on_hill, start[2])
            if (lane is not None and need == biggest and wants[0][1] is None
                    and start[2][1][slope_key(biggest[0])] >= biggest[1]
                    and not lane(start[0], start[1])):
                clear = lane
            members = [len(px) - 1]
            while len(members) < size and len(px) < n_offer:
                placed = False
                for _ in range(TRIES):
                    m = members[rng.randrange(len(members))]
                    d = rng.uniform(lo, hi)
                    a = rng.uniform(0.0, 2.0 * math.pi)
                    x = round(px[m] + d * math.cos(a), XY_DIGITS)
                    y = round(py[m] + d * math.sin(a), XY_DIGITS)
                    if math.hypot(x - px[m], y - py[m]) > hi:
                        continue
                    got = accept(x, y, group, on_hill)
                    if got is not None:
                        add(x, y, group, on_hill, got)
                        members.append(len(px) - 1)
                        placed = True
                        break
                if not placed:
                    break
            group += 1

    out = []
    for k in range(len(px)):
        x, y = float(px[k]), float(py[k])
        i, j = t.quad_at(x, y)
        out.append(Point(
            id=f"site{k}", x=x, y=y, z=g.surface_z(x, y), group=p_group[k], rank=k,
            free=p_free[k], height_rank=round(float(t.height_rank[i, j]), 4),
            clearing=round(float(clearing[i, j]), 4),
            water_d=None if t.water_d is None else round(float(t.water_d[i, j]), 1),
            zoneline_d=None if t.zoneline_d is None else round(float(t.zoneline_d[i, j]), 1),
            hill=p_hill[k]))
    return out


__all__ = ["ApproachBand", "approach_band", "apron_radius", "widest_mouth", "FREE_CAP", "FREE_STEP", "MIN_OFFER", "POINTS_SALT", "Point", "TRIES", "offer_count",
           "site_points", "slope_key"]
