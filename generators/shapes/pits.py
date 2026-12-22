"""A digging race's climb, laid as a pit ramp or a dug ramp: ``_PitDraw``, ``_layout_pit``,
``_pit_fit``, ``_pit_screen``, ``_layout_dug_ramp``, ``pit_point``, ``pit_drop``, the ``PIT_*``
constants and ``DUG_RAMP_GRADE``.

Moved by S-468 task 9 from ``generators/geometry.py``, which imports every name back;
``PIT_HOME`` and ``digs`` (which races dig, read from the theme map's race rules) stay
there. Imports ``flights`` and ``spirals`` of ours.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, replace
from typing import List, Tuple

from .flights import RAIL_H, RISER_CAP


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
