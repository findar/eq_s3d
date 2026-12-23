"""A digging race's climb, laid as a pit ramp or a dug ramp: ``_PitDraw``, ``_layout_pit``,
``_pit_fit``, ``_pit_screen``, ``_layout_dug_ramp``, ``pit_point``, ``pit_drop``, the ``PIT_*``
constants and ``DUG_RAMP_GRADE``.

Moved by S-468 task 9 from ``generators/geometry.py``, which imports every name back;
``digging_races`` and ``digs`` (which races dig, read from the theme map's race rules) stay
there. Imports ``flights`` and ``spirals`` of ours.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import List, Optional, Tuple

from .flights import (LEG_TOUCH, MAX_SEG_RISE, RAIL_H, RISER_CAP, TOWER_SLAB_H, StairLayout,
                      StairPlan, _overlap_area, _overlap_depth, _route_draw, _uv_rect,
                      _uv_to_xy, least_lane)
from .spirals import _spiral_axis, _spiral_opening


# ---------------------------------------------------------------------------
# Pit ramps (step 218, S-218-Req-1/2)
# ---------------------------------------------------------------------------
#
# The user, 2026-12-04, on a goblin warren's stair towers: "consider a pit with a
# spiral rim around the edge a goblin would walk up with". A climb a digging race
# made (``digs``: a race whose home theme is a warren, ``rules/topology/
# themes.toml`` ``[races]``) is a dug pit in a square beside its carry leg, framed
# as a spiral is (``_spiral_frame``): the walk turns out of the leg's low square
# onto the pit's floor, climbs a ramp cut round the pit's wall, ``turns`` laps
# stacked one over another, and turns back into the leg's high square. The ramp
# is a ledge round an open shaft: each lap's floor a corridor's height and a slab
# (``TOWER_SLAB_H``) over the lap under it (``pit_clears``), a rubble lip along
# the shaft's edge wherever the drop past it is over a riser (the fall to the
# pit's floor would hurt past ``SAFE_FALL``: the lip stands over the walk
# agent's step-up, so no one walks off). The pit reads as dug: the wall's
# radius, the ledge's width and its grade each wander round a lap (whole-lap
# harmonics, so every lap climbs the same: ``pit_clears`` holds everywhere it
# holds once), drawn per route as ``well_pick``'s draw is. The ramp is cut in
# sections of about ``PIT_RUN`` along its walk line, each climbing under
# ``MAX_SEG_RISE`` (LESSONS: a ramp the walk agent climbs), with no floor
# triangle over ``PIT_SLOPE``.
#: The shaft's least radius, in H (drawn per pit).
PIT_VOID_H = (0.9, 1.6)
#: The ledge's mean width, lip included, in H (drawn per pit; a corridor is 3 H).
PIT_WIDTH_H = (1.8, 2.3)
#: The walk line's mean grade (drawn per pit; a corridor's ramp is at most 0.5).
PIT_GRADE = (0.24, 0.34)
#: How far the wall's radius (H), the ledge's width (H) and the grade (a share)
#: wander round a lap.
PIT_WOBBLE_R_H = 0.3
PIT_WOBBLE_W_H = 0.2
PIT_WOBBLE_G = 0.25
#: The square's margin past the rough wall's widest, in H.
PIT_MARGIN_H = 0.25
#: The angle (rad) over which the wall eases out to the square by a doorway.
PIT_DOOR_EASE = 0.3
#: The steepest floor triangle a pit lays (tan; the walk agent's cap is 40°, 0.84).
PIT_SLOPE = 0.75
#: The lip's height, in H (a railed well's rail, over the step-up for every race),
#: and how much higher it heaps in places.
PIT_LIP_H = RAIL_H
PIT_LIP_VARY = 0.3
#: The walk line's run of one section (u).
PIT_RUN = 3.0
#: The most angle one section spans (rad).
PIT_STEP = 0.25
#: A pit that can't meet its grade and headroom at its draw widens its shaft by
#: this, at most ``PIT_TRIES`` times; then the climb is a built stair.
PIT_GROW = 1.25
PIT_TRIES = 6
# Uneven pits (step 239, S-239-Req-1; the user, 2026-12-05: "some irregularity in
# them to make them more natural feeling.. overall shape slightly oval vs perfect
# round) as well as width of path over time"). The pit is an oval along a drawn
# axis (its wall's whole-lap waves are then 3, 4 and 5 a lap, the oval being the
# 2-a-lap term), its shortest radius the round pit's, so the shaft keeps its drawn
# least radius and the square grows to hold the long one. The path narrows and
# widens smoothly along the climb (not lap by lap): from the width the lap-periodic
# draw gives down towards a floor the corridor's race (the biggest that uses it)
# still walks, eased in from both doorways. Only the ledge narrows, so its walk
# line moves out to a longer, gentler line; the climb per radian is the round
# draw's, so every lap still rises the same (``pit_clears``).
#: The oval's long radius over its short one (drawn per pit). Under 1.1 it is
#: lost in the wall's ±0.3 H wobble (±8 % of a pit's ~4 H radius); over 1.25 the
#: square grows by more than 2 H a side at worst (12 u for a goblin, past stock's
#: spiral p50-p90 spread of 46-55 u).
PIT_ASPECT = (1.1, 1.25)
#: The narrowest walkable path (the wall to the lip's foot), in the corridor
#: race's H and in u: a body height of floor for the race the corridor is sized
#: for (the biggest of the two it joins), and a human's 6 u for any pit (an ogre,
#: the biggest player race, is about 4.5 u across the shoulders).
PIT_PATH_H = 1.0
PIT_PATH_LEAST = 6.0
#: The path's narrowing along the climb: two slow waves (rad a radian of climb: periods
#: of 1.4-2.5 laps and 0.65-0.9 of a lap), and the angle over which it eases in
#: from each doorway.
PIT_NARROW_F = ((0.4, 0.7), (1.1, 1.55))
PIT_NARROW_EASE = 1.0
# Breathing paths (step 259, S-259-Req-1; P-2-99): a pit whose drawn width sits near
# the floor (a kobold's: its 6 u floor is over a body height) barely narrows, so
# the path also widens where the narrowing waves ebb, by as much as its drawn mean
# width falls short of ``PIT_BREATHE`` times the floor's walkable: the ledge eats
# into the shaft (the wall stays, so the square still holds it), never past a
# least shaft radius. The walk line then moves in; the climb per radian stays the
# round draw's (``pit_clears``). Over 20 draws a kobold path's widest is 1.37-2.08
# times its narrowest at a one-lap climb (1.16-1.61 before), 1.78-2.13 at 30 H.
#: The walkable path the waves widen toward, over the floor's walkable.
PIT_BREATHE = 2.0
#: The shaft's least radius where the path widens into it, in H.
PIT_SHAFT_KEEP_H = 0.5


def _harmonics(rng: random.Random, amp: float, ks) -> Tuple[Tuple[float, float, float], ...]:
    """Whole-lap waves (k, amplitude, phase) summing to at most ``amp``."""
    u = [rng.uniform(0.3, 1.0) for _ in ks]
    total = sum(u)
    return tuple((float(k), amp * x / total, rng.uniform(0.0, 2 * math.pi))
                 for k, x in zip(ks, u))


def _wave(h, t: float) -> float:
    # A plain loop, not ``sum`` over a generator: the same additions in the same order
    # (so the same floats), without a generator per call (step 362: a pit's draw calls
    # this millions of times on a raced plan).
    s = 0
    for k, a, p in h:
        s += a * math.sin(k * t + p)
    return s


def _door_gap(t: float) -> float:
    """How far angle ``t`` is from the dividing wall (0), either way (rad)."""
    m = math.fmod(t, 2 * math.pi)
    if m < 0:
        m += 2 * math.pi
    return min(m, 2 * math.pi - m)


def _square_radius(half: float, t: float) -> float:
    """Where the ray at ``t`` meets a square ``half`` from its centre (``spiral_outer``)."""
    return half / max(abs(math.cos(t)), abs(math.sin(t)))


@dataclass(frozen=True)
class _PitDraw:
    """A pit's draw (``_layout_pit``), all in world units."""
    r0: float              # the rough wall's mean radius
    width: float           # the ledge's mean width, lip included
    grade: float           # the walk line's mean grade
    wr: tuple              # the wall's wave
    ww: tuple              # the width's wave
    wg: tuple              # the grade's wave (a share)
    lip: float             # the lip's height
    lip_base: float        # how far the lip reaches in over the ledge
    lip_phase: float
    aspect: float = 1.0    # the oval's long radius over its short (step 239)
    axis: float = 0.0      # the oval's long axis (rad)
    narrow: tuple = ()     # the path's narrowing waves along the climb (f, a, p)
    floor: float = 0.0     # the narrowest ledge, lip included
    wide: float = 0.0      # the ledge the path widens toward, lip included (step 259)
    keep: float = 0.0      # the shaft's least radius where it widens (step 259)
    span: Tuple[float, float] = (0.0, 0.0)   # the ramp's climb, first..end (rad)

    def oval(self, t):
        """The oval's radius at ``t`` over its short radius's (1 on the short axis)."""
        if self.aspect == 1.0:
            return 1.0
        c, s = math.cos(t - self.axis), math.sin(t - self.axis)
        return self.aspect / math.sqrt(c * c + s * s * self.aspect * self.aspect)

    def rough(self, t):
        return self.r0 * self.oval(t) + _wave(self.wr, t)

    def ledge0(self, t):
        """The ledge's width, lip included, as the lap-periodic draw gives it."""
        return self.width + _wave(self.ww, t)

    def _tide(self, t):
        """The narrowing waves' share (0-1) at climb angle ``t`` and the doorways'
        ease (0 at a doorway, 1 a ``PIT_NARROW_EASE`` in), or None off the climb."""
        a, b = self.span
        if not self.narrow or b - a <= 1e-9:
            return None
        e = min(1.0, max(0.0, min(t - a, b - t) / PIT_NARROW_EASE))
        u = min(1.0, max(0.0, 0.5 + _wave(self.narrow, t)))
        return u, e * e * (3.0 - 2.0 * e)

    def squeeze(self, t):
        """How far (0-1) the path has narrowed toward ``floor`` at climb angle ``t``."""
        tide = self._tide(t)
        return 0.0 if tide is None else tide[0] * tide[1]

    def swell(self, t):
        """How far (0-1) the path has widened toward ``wide`` at climb angle ``t``:
        where the narrowing ebbs (step 259)."""
        tide = self._tide(t)
        return 0.0 if tide is None else (1.0 - tide[0]) * tide[1]

    def _ledge(self, t, rough, now=None):
        """:meth:`ledge` given the wall's radius ``rough`` at ``t`` (and :meth:`ledge0`'s
        ``now``, when the caller has it)."""
        if now is None:
            now = self.ledge0(t)
        room = min(max(0.0, self.wide - self.width), max(0.0, rough - now - self.keep))
        tide = self._tide(t)
        if tide is None:
            return now - max(0.0, now - self.floor) * 0.0 + room * 0.0
        u, e = tide
        return now - max(0.0, now - self.floor) * (u * e) + room * ((1.0 - u) * e)

    def ledge(self, t):
        return self._ledge(t, self.rough(t))

    def inner(self, t):
        return self.inner_rough(t)[0]

    def inner_rough(self, t):
        """(:meth:`inner`, :meth:`rough`) at ``t``, the wall's wave summed once (step
        362: the same floats as each alone)."""
        rough = self.rough(t)
        return rough - self._ledge(t, rough), rough

    def walk(self, t):
        inner, rough = self.inner_rough(t)
        return (inner + self.lip_base + rough) / 2

    def walk0(self, t):
        """The walk line the lap-periodic draw gives (no narrowing)."""
        return (2 * self.rough(t) - self.ledge0(t) + self.lip_base) / 2

    def rate(self, t):
        """The walk line's climb per radian, before the pit's scale: the
        lap-periodic line's, so every lap rises the same."""
        return self.grade * (1.0 + _wave(self.wg, t)) * self.walk0(t)

    def lip_at(self, t):
        u = 0.5 + 0.25 * (math.sin(1.7 * t + self.lip_phase) + math.sin(0.63 * t + 2 * self.lip_phase))
        return self.lip * (1.0 + PIT_LIP_VARY * u)


def _pit_rings(draw: _PitDraw, t):
    """(:meth:`_PitDraw.rough`, :meth:`_PitDraw.ledge0`) at the angles ``t`` in
    numpy, the same expressions (step 376): a screen's, not the draw's floats."""
    import numpy as np

    def wave(h):
        s = np.zeros_like(t)
        for k, a, p in h:
            s = s + a * np.sin(k * t + p)
        return s
    if draw.aspect == 1.0:
        oval = 1.0
    else:
        c, s = np.cos(t - draw.axis), np.sin(t - draw.axis)
        oval = draw.aspect / np.sqrt(c * c + s * s * draw.aspect * draw.aspect)
    return draw.r0 * oval + wave(draw.wr), draw.width + wave(draw.ww)


def _screened_extreme(approx, exact, most: bool) -> float:
    """The exact max (``most``) or min of ``exact(i)`` over every index of ``approx``
    (numpy's values of the same, step 376), drawn exactly only where ``approx`` lies
    within rounding of its extreme: the plain draw's own value."""
    import numpy as np
    a = approx if most else -approx
    top = float(a.max())
    near = np.flatnonzero(a >= top - 1e-9 * max(1.0, abs(top)))
    vals = [exact(int(i)) for i in near]
    return max(vals) if most else min(vals)


def _pit_angles(draw: _PitDraw, first: float) -> List[float]:
    """A lap's section angles in [0, 2π): even steps of about ``PIT_RUN`` on the
    walk line, the doorways' edges and the square's corners."""
    import numpy as np
    ts = [2 * math.pi * i / 72 for i in range(72)]
    # The narrowest walk line, drawn exactly only near its least (step 376).
    rough, now = _pit_rings(draw, np.array(ts))
    rw = _screened_extreme((2 * rough - now + draw.lip_base) / 2,
                           lambda i: draw.walk0(ts[i]), most=False)
    n = max(12, int(math.ceil(2 * math.pi / min(PIT_STEP, PIT_RUN / max(rw, 1e-6)))))
    out = {2 * math.pi * i / n for i in range(n)}
    out |= {first, 2 * math.pi - first}
    out |= {(0.25 + 0.5 * k) * math.pi for k in range(4)}
    return sorted(out)


def _knot_walk(draw: _PitDraw, knot) -> float:
    """``draw.walk(t)`` at a section ``knot`` (``_pit_sections``'s, on ``draw``'s span):
    the same expression of the inner edge and wall the knot holds (step 362)."""
    return (knot[2] + draw.lip_base + knot[4]) / 2


def _pit_sections(draw: _PitDraw, half: float, first: float, turns: int, lo: float,
                  hi: float, angles):
    """The pit's sections over ``turns`` laps (``StairLayout.pit_knots``), or None
    where the ramp can't climb ``hi - lo`` in them."""
    end = 2 * math.pi * turns - first
    draw = replace(draw, span=(first, end))
    ts = [a + 2 * math.pi * k for k in range(turns) for a in angles] + [2 * math.pi * turns]
    cum = [0.0]
    # Each angle's wall radius and lap-periodic ledge drawn once, for its climb rate and
    # its section both, and each rate once (step 362): :meth:`_PitDraw.rate`'s and
    # :meth:`_PitDraw.inner_rough`'s own expressions, so the same floats.
    parts, rates = {}, {}

    def part(t):
        got = parts.get(t)
        if got is None:
            got = parts[t] = (draw.rough(t), draw.ledge0(t))
        return got

    def rate(t):
        r = rates.get(t)
        if r is None:
            rough, now = part(t)
            r = rates[t] = (draw.grade * (1.0 + _wave(draw.wg, t))
                            * ((2 * rough - now + draw.lip_base) / 2))
        return r
    for a, b in zip(ts, ts[1:]):
        if a >= first - 1e-9 and b <= end + 1e-9:
            cum.append(cum[-1] + (rate(a) + rate(b)) / 2 * (b - a))
        else:
            cum.append(cum[-1])
    total = cum[ts.index(min(ts, key=lambda t: abs(t - end)))]
    if total <= 1e-9:
        return None
    scale = (hi - lo) / total
    out = []
    for t, c in zip(ts, cum):
        z = lo + c * scale if t <= end + 1e-9 else hi
        rr, now = part(t)
        inner = rr - draw._ledge(t, rr, now)
        gap = _door_gap(t)
        if gap <= first + 1e-9:
            bump = 2 * half
        elif gap < first + PIT_DOOR_EASE:
            bump = half * (1.0 + math.cos(math.pi * (gap - first) / PIT_DOOR_EASE))
        else:
            bump = 0.0
        ro = min(_square_radius(half, t), rr + bump)
        lip = draw.lip_at(t) if t > first + 1e-9 and z - lo > RISER_CAP else 0.0
        out.append((t, z, inner, ro, rr, lip))
    return out


def pit_clears(knots, n_lap: int, height: float, slab: float) -> bool:
    """Does every lap of a pit (``pit_knots``, ``n_lap`` sections a lap) clear the
    one under it: each floor a corridor's ``height`` and the ``slab`` under the
    floor a lap over it?"""
    return all(knots[i + n_lap][1] - slab - knots[i][1] >= height - 1e-9
               for i in range(len(knots) - n_lap))


def _pit_slope(knots, lip_base: float) -> float:
    """The steepest floor triangle (tan) of a pit's ramp, either diagonal."""
    worst = 0.0
    for A, B in zip(knots, knots[1:]):
        if B[1] - A[1] <= 1e-12:
            continue
        lipped = A[5] > 0 and B[5] > 0
        ea, eb = (A[2] + lip_base, B[2] + lip_base) if lipped else (A[2], B[2])
        ca, sa, cb, sb = math.cos(A[0]), math.sin(A[0]), math.cos(B[0]), math.sin(B[0])
        q = ((ea * ca, ea * sa, A[1]), (A[3] * ca, A[3] * sa, A[1]),
             (B[3] * cb, B[3] * sb, B[1]), (eb * cb, eb * sb, B[1]))
        for i, j, k in ((0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)):
            p0, p1, p2 = q[i], q[j], q[k]
            ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            if abs(nz) > 1e-12:
                worst = max(worst, math.hypot(nx, ny) / abs(nz))
    return worst


#: How near a test's line (step 376) :func:`_pit_screen` leaves a pass or fail to the
#: exact draw: a height (u), a face's slope (its share), a face's size in plan (u^2).
#: Each is far wider than numpy's sums and sines can round off the plain draw's
#: (~1e-10 u on a pit's heights), and far narrower than anything a pit is drawn to.
PIT_SCREEN_Z = 1e-7
PIT_SCREEN_SLOPE = 1e-5
PIT_SCREEN_FACE = 1e-2


def _pit_screen(draw: _PitDraw, half: float, first: float, turns: int, rise: float,
                angles, height: float, slab: float) -> Optional[bool]:
    """Whether the pit :func:`_pit_sections` draws over ``turns`` laps (from 0 to
    ``rise``) passes :func:`_pit_fit`'s tests (its laps clear, no section climbs over
    ``MAX_SEG_RISE``, its floor never over ``PIT_SLOPE``), on the same expressions
    worked in numpy (step 376), or None where a value lies so near a test's line
    (``PIT_SCREEN_*``) that only the exact draw can tell."""
    import numpy as np
    two_pi = 2 * math.pi
    end = two_pi * turns - first
    # The angles, and each test on them, are the plain draw's own floats.
    t = np.array([a + two_pi * k for k in range(turns) for a in angles] + [two_pi * turns])

    def wave(h):
        s = np.zeros_like(t)
        for k, a, p in h:
            s = s + a * np.sin(k * t + p)
        return s

    rr, now = _pit_rings(draw, t)
    rate = draw.grade * (1.0 + wave(draw.wg)) * ((2 * rr - now + draw.lip_base) / 2)
    on = t <= end + 1e-9
    inside = (t[:-1] >= first - 1e-9) & on[1:]
    cum = np.concatenate(([0.0], np.cumsum(np.where(inside, (rate[:-1] + rate[1:]) / 2
                                                     * np.diff(t), 0.0))))
    total = cum[int(np.argmin(np.abs(t - end)))]
    if abs(total - 1e-9) <= PIT_SCREEN_Z:
        return None
    if total <= 1e-9:
        return False
    z = np.where(on, cum * (rise / total), rise)
    # The ledge as :meth:`_PitDraw._ledge` narrows and widens it over the climb.
    if draw.narrow and end - first > 1e-9:
        room = np.minimum(max(0.0, draw.wide - draw.width),
                          np.maximum(0.0, rr - now - draw.keep))
        e = np.clip(np.minimum(t - first, end - t) / PIT_NARROW_EASE, 0.0, 1.0)
        u = np.clip(0.5 + wave(draw.narrow), 0.0, 1.0)
        ease = e * e * (3.0 - 2.0 * e)
        inner = rr - (now - np.maximum(0.0, now - draw.floor) * (u * ease)
                      + room * ((1.0 - u) * ease))
    else:
        inner = rr - now
    # :func:`_door_gap`: fmod is exact, so these are its own floats.
    gap = np.fmod(t, two_pi)
    gap = np.where(gap < 0, gap + two_pi, gap)
    gap = np.minimum(gap, two_pi - gap)
    bump = np.where(gap <= first + 1e-9, 2 * half,
                    np.where(gap < first + PIT_DOOR_EASE,
                             half * (1.0 + np.cos(math.pi * (gap - first) / PIT_DOOR_EASE)),
                             0.0))
    ro = np.minimum(half / np.maximum(np.abs(np.cos(t)), np.abs(np.sin(t))), rr + bump)
    unsure = False

    def passes(margin, band) -> bool:
        # A margin over 0 fails; one within ``band`` of 0 is the exact draw's call.
        nonlocal unsure
        if margin.size and margin.max() > band:
            return False
        if margin.size and margin.max() >= -band:
            unsure = True
        return True

    n_lap = len(angles)
    if turns > 1 and not passes((height - 1e-9) - (z[n_lap:] - slab - z[:-n_lap]),
                                PIT_SCREEN_Z):
        return False
    dz = np.diff(z)
    if not passes(np.abs(dz) - (MAX_SEG_RISE + 1e-9), PIT_SCREEN_Z):
        return False
    # The floor's slope (:func:`_pit_slope`). Its lip, and which sections climb, are
    # height tests too.
    if np.any(np.abs(z - RISER_CAP) <= PIT_SCREEN_Z):
        unsure = True
    lip = (t > first + 1e-9) & (z > RISER_CAP)
    lipped = lip[:-1] & lip[1:]
    sure = dz > 1e-12 + PIT_SCREEN_Z
    maybe = np.abs(dz - 1e-12) <= PIT_SCREEN_Z
    ea = np.where(lipped, inner[:-1] + draw.lip_base, inner[:-1])
    eb = np.where(lipped, inner[1:] + draw.lip_base, inner[1:])
    ca, sa, cb, sb = np.cos(t[:-1]), np.sin(t[:-1]), np.cos(t[1:]), np.sin(t[1:])
    za, zb = z[:-1], z[1:]
    q = ((ea * ca, ea * sa, za), (ro[:-1] * ca, ro[:-1] * sa, za),
         (ro[1:] * cb, ro[1:] * sb, zb), (eb * cb, eb * sb, zb))
    for i, j, k in ((0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)):
        p0, p1, p2 = q[i], q[j], q[k]
        ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        anz = np.abs(nz)
        face = anz > PIT_SCREEN_FACE
        if np.any((sure | maybe) & ~face):
            unsure = True
        with np.errstate(divide="ignore", invalid="ignore"):
            tan = np.hypot(nx, ny) / anz
        margin = (tan - (PIT_SLOPE + 1e-9)) / np.maximum(1.0, tan)
        if not passes(margin[sure & face], PIT_SCREEN_SLOPE):
            return False
        # A section that may climb or not (its rise near the draw's 1e-12 cut) only
        # counts where it would fail: the exact draw's call.
        if np.any(margin[maybe & face] >= -PIT_SCREEN_SLOPE):
            unsure = True
    return None if unsure else True


def _pit_passes(draw: _PitDraw, half: float, first: float, turns: int, rise: float,
                angles, height: float, slab: float) -> bool:
    """:func:`_pit_screen`'s tests on the exact draw (``_pit_sections``)."""
    knots = _pit_sections(draw, half, first, turns, 0.0, rise, angles)
    if knots is None:
        return False
    if turns > 1 and not pit_clears(knots, len(angles), height, slab):
        return False
    if any(abs(b[1] - a[1]) > MAX_SEG_RISE + 1e-9 for a, b in zip(knots, knots[1:])):
        return False
    return _pit_slope(knots, draw.lip_base) <= PIT_SLOPE + 1e-9


@lru_cache(maxsize=4096)
def _pit_fit(key: float, rise: float, lane: float, h: float, height: float,
             aspect: Optional[float] = None):
    """Where a pit of :func:`_pit_shape`'s fits (step 376): (draw, half, opening angle,
    section angles a lap, laps) of the first shaft and lap count whose ramp passes,
    or None. Its bounds (``half``) without its sections: a seat counts by these,
    and only a pit laid out whole draws its sections (``_pit_shape``). Each try is
    screened in numpy (:func:`_pit_screen`) and drawn exactly only where the
    screen can't tell, so the answer is the exact draw's."""
    rng = random.Random(int(key * 2 ** 53))
    void = rng.uniform(*PIT_VOID_H) * h
    width = rng.uniform(*PIT_WIDTH_H) * h
    lip = PIT_LIP_H * h
    draw = _PitDraw(r0=0.0, width=width, grade=rng.uniform(*PIT_GRADE),
                    wr=_harmonics(rng, PIT_WOBBLE_R_H * h, (3, 4, 5)),
                    ww=_harmonics(rng, PIT_WOBBLE_W_H * h, (3, 4)),
                    wg=_harmonics(rng, PIT_WOBBLE_G, (2, 5)),
                    lip=lip, lip_base=0.5 * lip * (1.0 + PIT_LIP_VARY),
                    lip_phase=rng.uniform(0.0, 2 * math.pi))
    # Step 239: the oval and the path's narrowing (drawn after step 218's draws,
    # so a route keeps its shaft, ledge and grade).
    f1, f2 = (rng.uniform(*f) for f in PIT_NARROW_F)
    u1 = rng.uniform(0.3, 1.0)
    u2 = rng.uniform(0.3, 1.0)
    drawn = rng.uniform(*PIT_ASPECT)
    draw = replace(draw, aspect=drawn if aspect is None else aspect,
                   axis=rng.uniform(0.0, math.pi),
                   narrow=((f1, 0.5 * u1 / (u1 + u2), rng.uniform(0.0, 2 * math.pi)),
                           (f2, 0.5 * u2 / (u1 + u2), rng.uniform(0.0, 2 * math.pi))),
                   floor=max(PIT_PATH_H * h, PIT_PATH_LEAST) + draw.lip_base)
    draw = replace(draw, wide=draw.lip_base + PIT_BREATHE * (draw.floor - draw.lip_base),
                   keep=PIT_SHAFT_KEEP_H * h)
    slab = TOWER_SLAB_H * h
    # The oval at the square's 360 test angles, and how far out the square's side is
    # there: the same at every try, so the angles that can reach farthest are found once
    # (numpy's screen) and only theirs drawn exactly (:func:`_screened_extreme`).
    import numpy as np
    ring = [2 * math.pi * i / 360 for i in range(360)]
    rt = np.array(ring)
    if draw.aspect == 1.0:
        ov = np.ones_like(rt)
    else:
        rc, rs = np.cos(rt - draw.axis), np.sin(rt - draw.axis)
        ov = draw.aspect / np.sqrt(rc * rc + rs * rs * draw.aspect * draw.aspect)
    om = ov * np.maximum(np.abs(np.cos(rt)), np.abs(np.sin(rt)))
    top = float(om.max())
    ring = [(draw.oval(ring[i]), max(abs(math.cos(ring[i])), abs(math.sin(ring[i]))))
            for i in np.flatnonzero(om >= top - 1e-9 * max(1.0, top))]
    for _ in range(PIT_TRIES):
        # The oval's short radius is the round pit's; the square holds its long one.
        draw = replace(draw, r0=void + width + PIT_WOBBLE_W_H * h)
        reach = max(draw.r0 * o * m for o, m in ring)
        half = max(reach + PIT_WOBBLE_R_H * h + PIT_MARGIN_H * h, 1.15 * lane)
        first = _spiral_opening(lane, half)
        angles = _pit_angles(draw, first)
        n_lap = len(angles)
        # The laps nearest the drawn grade first: the first that works is taken.
        walk = sum(draw.walk0(a) for a in angles) / n_lap
        want = (rise / (draw.grade * walk) + 2 * first) / (2 * math.pi)
        top = max(1, int(rise / (height + slab)) + 2)
        for turns in sorted(range(1, top + 1), key=lambda k: (abs(k - want), k)):
            ok = _pit_screen(draw, half, first, turns, rise, angles, height, slab)
            if ok is None:
                ok = _pit_passes(draw, half, first, turns, rise, angles, height, slab)
            if ok:
                return draw, half, first, tuple(angles), turns
        void *= PIT_GROW
    return None


@lru_cache(maxsize=4096)
def _pit_shape(key: float, rise: float, lane: float, h: float, height: float,
               aspect: Optional[float] = None):
    """A pit's shape for draw ``key`` (``_route_draw``'s, salted), a climb of
    ``rise`` from 0, doorways ``lane`` wide, a race of H ``h`` in a corridor
    ``height`` tall: (draw, half, opening angle, sections a lap, laps, sections,
    walk-line run, ramp sections), or None (``_layout_pit``). ``aspect``, when
    given, replaces the drawn oval's (a rounder pit where the drawn one's square
    doesn't fit, step 239); everything else is the draw's. Where it fits is
    :func:`_pit_fit`'s; only that shaft and lap count are drawn (step 376)."""
    fit = _pit_fit(key, rise, lane, h, height, aspect)
    if fit is None:
        return None
    draw, half, first, angles, turns = fit
    knots = _pit_sections(draw, half, first, turns, 0.0, rise, angles)
    end = 2 * math.pi * turns - first
    draw = replace(draw, span=(first, end))
    ramp = [k for k in knots if first - 1e-9 <= k[0] <= end + 1e-9]
    # Each section's walk line from its knot (step 362): :meth:`_PitDraw.walk`
    # of the knot's inner edge and wall, drawn on this same span.
    ws = [_knot_walk(draw, k) for k in ramp]
    run = sum(math.hypot(wa * math.cos(a[0]) - wb * math.cos(b[0]),
                         wa * math.sin(a[0]) - wb * math.sin(b[0]))
              for a, b, wa, wb in zip(ramp, ramp[1:], ws, ws[1:]))
    return draw, half, first, len(angles), turns, tuple(knots), run, len(ramp) - 1


def _layout_pit(plan: StairPlan, base: dict, along_x: bool, us: float, ue: float,
                c: float, hw: float, length: float, h: float, others, beat: float,
                legs, height: float, waypoints, bounds: bool = False) -> Optional[StairLayout]:
    """A pit ramp (step 218) for a climb of ``plan.rise`` beside the leg us..ue, as
    ``_layout_spiral`` places a spiral's square: when the leg holds the two doorway
    squares, the pit's square overlaps none of ``legs`` deeper than ``LEG_TOUCH``
    and ``others`` no more than ``beat`` (the Switchback's least overlap); else
    None (a built stair). The draw (``_PitDraw``) is fixed by the route's plan.
    Of the lap counts whose laps clear (``pit_clears``), whose floor is never over
    ``PIT_SLOPE`` and whose sections each climb under ``MAX_SEG_RISE``, the one
    nearest the drawn grade; where none, the shaft widens (``PIT_GROW``). Its
    doorways are a corridor wide where the leg holds two, else as wide as the leg's
    half, no narrower than a Switchback's narrowest lane (``least_lane``).
    With ``bounds`` (step 376), the pit's square alone: where it fits is
    :func:`_pit_fit`'s, its sections undrawn, so the layout has no ``pit_knots``,
    ``path`` or ``profile`` (a count of where stairs stand compares nothing else)."""
    lane = min(2 * hw, length / 2)
    if lane < least_lane(hw, height) - 1e-9:
        return None
    z0, z1 = base["from_z"], base["to_z"]
    lo, hi = min(z0, z1), max(z0, z1)
    rise = hi - lo
    d = 1.0 if ue > us else -1.0
    key = _route_draw(waypoints, salt="pit")
    # Step 239: the drawn oval; where its square doesn't fit, the band's roundest
    # oval, then a round pit, before a built stair.
    for aspect in (None, PIT_ASPECT[0], 1.0):
        shape = (_pit_fit if bounds else _pit_shape)(key, rise, lane, h, height, aspect)
        if shape is None:
            continue
        half = shape[1]
        pick = None
        for placement in ("start", "end", "start_in", "end_in"):
            if placement.endswith("_in") and 2 * half > length + 1e-9:
                continue
            a2 = _spiral_axis(us, ue, lane, half, placement)
            for side in (1, -1):
                ve = c + side * hw
                rect = _uv_rect(along_x, a2 - d * half, a2 + d * half, ve, ve + side * 2 * half)
                if any(_overlap_depth(rect, o) > LEG_TOUCH for o in legs):
                    continue
                cost = sum(_overlap_area(rect, o) for o in others)
                if pick is None or cost < pick[0] - 1e-9:
                    pick = (cost, placement, side, a2, rect)
        if pick is not None and pick[0] <= beat + 1e-9:
            break
    else:
        return None
    cost, placement, side, a2, rect = pick
    centre = (a2, c + side * (hw + half))
    sign = 1 if z1 >= z0 else -1
    if bounds:
        turns = shape[4]
        return StairLayout(lane=lane, side=side, placement=placement, stairwell=rect,
                           half=half, turns=turns, tower=turns > 1, pit=True, pit_sign=sign,
                           pit_centre=centre, **base)
    draw, half, first, n_lap, turns, knots, run, sections = shape
    knots = [(t, z + lo, ri, ro, rr, lip) for t, z, ri, ro, rr, lip in knots]
    reach = 2 * max(lane / 2, max(max(w - k[2], k[3] - w)
                                  for k, w in ((k, _knot_walk(draw, k)) for k in knots[:n_lap])))
    pplan = StairPlan(rise, sections, rise / sections, run / sections, run, True, 1, 0.0,
                      (sections,))
    lay = StairLayout(plan=pplan, lane=lane, side=side, placement=placement, stairwell=rect,
                      radius=draw.walk(0.0), half=half, turns=turns, tower=turns > 1,
                      near=reach if turns > 1 else 0.0, far=reach if turns > 1 else 0.0,
                      pit=True, pit_knots=tuple(knots), pit_sign=sign, pit_centre=centre,
                      **{k: v for k, v in base.items() if k != "plan"})
    end = 2 * math.pi * turns - first
    ramp = [k for k in knots if first - 1e-9 <= k[0] <= end + 1e-9]
    if sign < 0:
        ramp = ramp[::-1]
    pts = [pit_point(lay, k[0], _knot_walk(draw, k)) for k in ramp]
    path = ([lay.start, _uv_to_xy(along_x, a2 - d * lane / 2, c)] + pts
            + [_uv_to_xy(along_x, a2 + d * lane / 2, c), lay.end])
    cum = [0.0]
    for p, q in zip(path, path[1:]):
        cum.append(cum[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    profile = ([(0.0, z0)] + [(cum[2 + i], k[1]) for i, k in enumerate(ramp)]
               + [(cum[-1], z1)])
    return replace(lay, path=tuple(path), profile=tuple(profile))


# Dug straight ramps (step 304, S-304-Req-1; P-2-90). A digging race's climb that
# fits one straight flight on its leg was a built flight while its folding climbs
# were dug pits. It is now a ramp on the leg, in the corridor's surfaces as a pit's
# ramp is: level to each doorway's wall plane (``routing.DOOR_INSET`` in from a
# doorway end, as ``_add_straight_leg`` holds a ramp flat there, step 256), sloped
# over the rest, cut so no section climbs over ``MAX_SEG_RISE`` (LESSONS: a ramp
# the walk agent climbs). Where that slope would be over ``DUG_RAMP_GRADE`` the
# climb stays the built flight.
#: The steepest dug straight ramp: a corridor's ramp grade (``layout``'s
#: ``max_grade``, 26.6 deg; the walk agent's cap is 40 deg, 0.84). At it a section
#: rising ``MAX_SEG_RISE`` runs 5 u, so a ramp of two sections or more never reads
#: to the gate as treads under its 2 u least tread.
DUG_RAMP_GRADE = 0.5


def _layout_dug_ramp(base: dict, length: float, hw: float, carry: int,
                     n_legs: int) -> Optional[StairLayout]:
    """A dug straight ramp (step 304) on the carry leg ``length`` long, or None
    where its slope between the doorways' wall planes would pass
    ``DUG_RAMP_GRADE``. Its ``plan`` is the ramp's sections, as a pit's is: each
    rises under ``MAX_SEG_RISE``, no risers to step."""
    from ..routing import DOOR_INSET
    z0, z1 = base["from_z"], base["to_z"]
    rise = abs(z1 - z0)
    r0 = DOOR_INSET if carry == 0 else 0.0
    r1 = DOOR_INSET if carry == n_legs - 1 else 0.0
    span = length - r0 - r1
    if span <= 1e-6 or rise > DUG_RAMP_GRADE * span + 1e-9:
        return None
    n = max(1, int(math.ceil(rise / MAX_SEG_RISE - 1e-9)))
    plan = StairPlan(rise, n, rise / n, span / n, span, False, 1, 0.0, (n,))
    profile = ((0.0, z0), (r0, z0), (length - r1, z1), (length, z1))
    return StairLayout(lane=2 * hw, path=(base["start"], base["end"]),
                       profile=profile, pit=True, dug_ramp=True,
                       **{k: v for k, v in base.items() if k != "plan"}, plan=plan)


def pit_point(lay: StairLayout, t: float, radius: float):
    """World XY ``radius`` from a pit's centre at climbing angle ``t``, turned as
    ``spiral_point`` turns (0 points at the leg, a quarter turn back along it)
    at ``pit_sign`` × ``t``."""
    (sx, sy), (ex, ey) = lay.start, lay.end
    d = 1.0 if ((ex - sx) if lay.along_x else (ey - sy)) > 0 else -1.0
    cu, cv = lay.pit_centre
    phi = lay.pit_sign * t
    return _uv_to_xy(lay.along_x, cu - radius * d * math.sin(phi),
                     cv - radius * lay.side * math.cos(phi))


def pit_drop(lay: StairLayout) -> float:
    """The deepest fall off a pit's ramp with no lip to stop it: off the
    shaft's edge to the pit's floor, or off the high doorway's dividing edge to
    the lap under it (``_add_pit_ramp``). 0 for any other stair (a dug straight
    ramp, step 304, included)."""
    if not lay.pit or lay.dug_ramp:
        return 0.0
    knots = lay.pit_knots
    lo = min(lay.from_z, lay.to_z)
    first = _spiral_opening(lay.lane, lay.half)
    worst = 0.0
    for A, B in zip(knots, knots[1:]):
        if B[0] <= first + 1e-9 or (A[5] > 0 and B[5] > 0):
            continue
        worst = max(worst, A[1] - lo, B[1] - lo)
    return worst
