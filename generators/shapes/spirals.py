"""A spiral stair's plan: ``spiral_pick``, ``_layout_spiral``, ``spiral_clears``,
``spiral_point``, ``spiral_steps``, the lid knots (``_lid_knots``, ``_lid_at``), ``SPIRAL_SHARE``
and the rest.

Moved by S-468 task 7 from ``generators/geometry.py``, which imports every name back;
``spiral_outer`` and ``spiral_lid`` stay there, read only by the mesh's ``stairs`` module.
Imports ``flights`` of ours.
"""

from __future__ import annotations

import bisect
import math
from dataclasses import replace
from typing import Optional, Tuple

from .flights import (LEG_TOUCH, TOWER_SLAB_H, StairLayout, StairPlan, _VERTICAL, _overlap_area,
                      _overlap_depth, _stock, _uv_rect, _uv_to_xy, corridor_body_h,
                      flight_levels)


# A spiral stair (step 38 task 3, S-38-Req-2). The stair turns round a newel
# in a square stairwell beside its carry leg: the walk turns out of the leg's
# first square (a lane long, as a Switchback's) into the stairwell, climbs
# round the newel (flights and landings as task 2 sets them, measured on the
# walk line) and comes back into the leg's second square, a dividing wall
# between the two from the newel across the leg. Only the two squares sit on
# the leg; the stairwell's square may reach past the leg's ends beside the
# bends. Since step 126 (S-126-Req-1, P-2-39) it turns as many times round as
# keeps its square smallest while every turn climbs a corridor's height, a
# riser and the slab (``spiral_clears``, as a tower's two flights in a row): a
# spiral of more than one turn is a tower, its treads over each other a storey
# a turn (stock's spirals turn 284/434/933 degrees, p10/50/90). A spiral is
# chosen where every Switchback (or tower) stairwell overlaps the rooms or the
# route's other legs and a spiral's square overlaps them less (the room the
# stair has), and by a draw (``spiral_pick``) where its square overlaps
# nothing. The draw counts the spirals the overlap already makes (step 131,
# S-131-Req-1, P-2-51): of every stair, ``SPIRAL_OVERLAP`` are spirals for
# the room they have, and of the stairs the draw falls on, ``SPIRAL_FITS``
# have room for a spiral's square, so the draw takes ``SPIRAL_DRAW`` of the
# rest and the two together come out at stock's share (``SPIRAL_SHARE``).
# Before step 131 the draw took stock's share of the rest: 9.8 % in all.
#: The least newel radius, in H.
NEWEL_H = 0.5
#: The share of stock's big climbs built as spirals (step 38's survey).
SPIRAL_SHARE = _stock(_VERTICAL, "big_climb", "shapes", "spiral", default=0.07)
#: The share of planned stairs (water columns aside) that are spirals because every
#: Switchback stairwell overlaps the rooms or the route's other legs, and the share of
#: the rest whose draw falls where a spiral's square overlaps nothing (step 131's
#: sweep of step 118's 240 builds: 20 of 519 stairs; 31 of 47 draws).
SPIRAL_OVERLAP = 20 / 519
SPIRAL_FITS = 31 / 47
#: The draw's share of the stairs the overlap leaves: with the overlap's spirals,
#: stock's share in all (5.0 %).
SPIRAL_DRAW = (SPIRAL_SHARE - SPIRAL_OVERLAP) / ((1.0 - SPIRAL_OVERLAP) * SPIRAL_FITS)
#: The most turns a spiral takes.
MAX_TURNS = 8


def spiral_pick(waypoints) -> bool:
    """Is the stair on this route one of the ``SPIRAL_DRAW`` a builder makes a
    spiral where its square fits and no Switchback's stairwell overlaps (step
    131: with the overlap's spirals, stock's share)? A draw fixed by the
    route's plan (its waypoints), so the layout, the builder and the gate read
    the same stair; the plan changes
    with the seed (step 126). Read from the route's first point, so a stair
    keeps its draw where a build moves the rooms it planned (an outdoor
    dungeon places its levels after laying them out)."""
    import zlib
    x0, y0 = waypoints[0]
    key = ";".join(f"{x - x0:.1f},{y - y0:.1f}" for x, y in waypoints)
    return zlib.crc32(key.encode()) / 2.0 ** 32 < SPIRAL_DRAW


def _spiral_axis(us: float, ue: float, lane: float, half: float,
                 placement: str) -> float:
    """Where a spiral's dividing wall crosses its leg (its along-leg
    position): a lane in from the leg's ``"start"`` or ``"end"`` (its square
    reaching past that end beside the bend), or ``"start_in"``/``"end_in"`` as
    far in as keeps its square within the leg (step 126: where the leg ends
    at a room's wall)."""
    d = 1.0 if ue > us else -1.0
    inset = half if placement.endswith("_in") else lane
    return us + d * inset if placement.startswith("start") else ue - d * inset


def _spiral_opening(lane: float, half: float) -> float:
    """The angle a spiral's doorway spans from the dividing wall: a lane
    along the stairwell's side ``half`` from its centre."""
    return math.atan2(lane, half)


def _spiral_radius(walk: float, lane: float, hw: float, least: float,
                   turns: int) -> Tuple[float, float]:
    """(walk-line radius, the radius the walk alone asks): a spiral of
    ``turns`` turns whose walk line holds ``walk`` over the sweep between its
    doorways, never under ``least`` (a longer walk line lengthens the
    landings)."""
    rho, want = least, least
    for _ in range(50):              # the sweep shrinks as the square grows
        sweep = 2 * math.pi * turns - 2 * _spiral_opening(lane, rho + hw)
        want = walk / sweep
        nxt = max(want, least)
        if abs(nxt - rho) < 1e-9:
            break
        rho = nxt
    return max(want, least), want


def spiral_clears(lay: StairLayout, height: float) -> bool:
    """Does every turn of spiral ``lay`` clear the one under it: is the floor a
    turn on (or back, walked down) from any point at least the slab
    (``TOWER_SLAB_H``) over the lid there (``spiral_lid``: ``height`` over the
    stair, the entry doorway's level)? One turn stacks nothing. Every point
    is tested at once (step 158, S-158-Req-1): the same sums as ``spiral_lid``
    and a bisect over the wedges, so the answers are the same."""
    if lay.turns <= 1:
        return True
    import numpy as np
    raw, _ = spiral_steps(lay, raw_only=True)
    phis, cs = _lid_knots(lay, height, raw)
    first = _spiral_opening(lay.lane, lay.half)
    lap = 2 * math.pi
    slab = TOWER_SLAB_H * corridor_body_h(height)
    marks = {a for a, _, _ in raw} | {b for _, b, _ in raw}
    marks |= {m - lap for m in marks}
    top = lap * (lay.turns - 1)
    m = np.fromiter(marks, float, len(marks))
    phi = np.concatenate((m - 1e-7, m, m + 1e-7))
    phi = phi[(0.0 <= phi) & (phi <= top)]
    if not phi.size:
        return True
    up = lay.to_z >= lay.from_z
    under, over = (phi, phi + lap) if up else (phi + lap, phi)
    starts = np.array([a for a, _, _ in raw])
    zs = np.array([z for _, _, z in raw])
    floor = zs[np.maximum(0, _sorted_index(starts, over, "right") - 1)]
    ceiling = np.where(under < first, lay.from_z + height, _lid_at(phis, cs, under))
    return not bool(np.any(floor - ceiling < slab - 1e-9))


def _sorted_index(a, x, side: str):
    """``bisect`` (``side`` ``"left"`` or ``"right"``) of each of ``x`` in
    ``a``: numpy's search where ``a`` is in order, else the bisect itself."""
    import numpy as np
    if a.size < 2 or bool(np.all(a[1:] >= a[:-1])):
        return np.searchsorted(a, x, side)
    find = bisect.bisect_left if side == "left" else bisect.bisect_right
    al = a.tolist()
    return np.array([find(al, v) for v in x.tolist()], dtype=np.intp)


def _lid_at(phis, cs, x):
    """``spiral_lid``'s ``lid`` over the stair at each of ``x`` (an array),
    from its knots (``_lid_knots``), with the same sums."""
    import numpy as np
    P, C = np.array(phis), np.array(cs)
    n = len(P)
    i = np.maximum(_sorted_index(P + 1e-12, x, "left"), 1)
    j = np.minimum(i, n - 1)
    span = P[j] - P[j - 1]
    wide = span > 1e-12
    t = np.where(wide, (x - P[j - 1]) / np.where(wide, span, 1.0), 1.0)
    v = C[j - 1] + (C[j] - C[j - 1]) * np.minimum(1.0, np.maximum(0.0, t))
    v = np.where(i >= n, C[-1], v)
    return np.where(x <= P[0], C[0], v)


def _layout_spiral(plan: StairPlan, base: dict, along_x: bool, us: float,
                   ue: float, c: float, hw: float, length: float, h: float,
                   others, beat: float, legs=(),
                   height: Optional[float] = None) -> Optional[StairLayout]:
    """A spiral for ``plan`` beside the leg us..ue (cross position ``c``),
    when its two squares fit on the leg, its stairwell overlaps ``others``
    nowhere or less than ``beat`` (the Switchback's least overlap) and none of
    ``legs`` deeper than ``LEG_TOUCH`` (the route's own other legs: the layout
    clears a stairwell of rooms only, so a square over its own leg would rise
    through that leg's floor); else None. The walk line is ``radius`` from the
    centre: the flights' and landings' run over the sweep between the doorways
    (at least half the lane past a newel of NEWEL_H × h); a longer walk line
    than the flights need lengthens the landings. It turns as many times as
    keeps the square smallest while every turn clears the one under it in a
    corridor ``height`` tall (``spiral_clears``; once without a height). The
    treads are a lane wide."""
    lane = 2 * hw
    if 2 * lane > length + 1e-9:
        return None
    f, T = plan.flights, plan.tread
    treads = plan.risers * T
    walk = treads + (f - 1) * plan.landing
    least = lane / 2 + NEWEL_H * h
    rho, _ = _spiral_radius(walk, lane, hw, least, 1)
    turns = 1
    for k in range(2, MAX_TURNS + 1 if height else 2):
        r_k, want = _spiral_radius(walk, lane, hw, least, k)
        half_k = r_k + hw
        sweep_k = 2 * math.pi * k - 2 * _spiral_opening(lane, half_k)
        trial = StairLayout(lane=lane, spiral=True, radius=r_k, newel=r_k - lane / 2,
                            half=half_k, rest=(r_k * sweep_k - treads) / (f - 1),
                            turns=k, **base)
        if not spiral_clears(trial, height):
            break
        rho, turns = r_k, k
        if want <= least + 1e-9:
            break                     # more turns only lengthen the landings
    half = rho + hw
    sweep = 2 * math.pi * turns - 2 * _spiral_opening(lane, half)
    rest = (rho * sweep - treads) / (f - 1)
    d = 1.0 if ue > us else -1.0
    best = None
    for placement in ("start", "end", "start_in", "end_in"):
        if placement.endswith("_in") and 2 * half > length + 1e-9:
            continue
        a2 = _spiral_axis(us, ue, lane, half, placement)
        for side in (1, -1):
            ve = c + side * hw
            rect = _uv_rect(along_x, a2 - d * half, a2 + d * half, ve,
                            ve + side * 2 * half)
            if any(_overlap_depth(rect, o) > LEG_TOUCH for o in legs):
                continue
            cost = sum(_overlap_area(rect, o) for o in others)
            if best is None or cost < best[0] - 1e-9:
                best = (cost, placement, side, a2, rect)
    if best is None:
        return None
    cost, placement, side, a2, rect = best
    if cost > 1e-9 and cost >= beat - 1e-9:
        return None
    reach = 2 * max(lane / 2, half * math.sqrt(2.0) - rho)
    lay = StairLayout(lane=lane, side=side, placement=placement,
                      stairwell=rect, spiral=True, radius=rho,
                      newel=rho - lane / 2, half=half, rest=rest, turns=turns,
                      tower=turns > 1, near=reach if turns > 1 else 0.0,
                      far=reach if turns > 1 else 0.0, **base)
    wedges, flights = spiral_steps(lay)
    first = _spiral_opening(lane, half)
    arc = [w[0] for w in wedges if w[0] >= first - 1e-12]
    path = ([lay.start, _uv_to_xy(along_x, a2 - d * lane / 2, c)]
            + [spiral_point(lay, p, rho) for p in arc]
            + [_uv_to_xy(along_x, a2 + d * lane / 2, c), lay.end])
    cum = [0.0]
    for p, q in zip(path, path[1:]):
        cum.append(cum[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    at = {p: cum[2 + i] for i, p in enumerate(arc)}
    profile = [(0.0, lay.from_z)]
    for a, b, za, zb in flights:
        profile += [(at[a], za), (at[b], zb)]
    profile.append((cum[-1], lay.to_z))
    return replace(lay, path=tuple(path), profile=tuple(profile))


def _spiral_frame(lay: StairLayout):
    """(centre u, centre v, d) of a spiral, in the leg's (along, cross)
    coordinates: ``d`` the walk's direction along the leg; the centre is on
    the dividing wall's line, half the square past the leg's edge."""
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if lay.along_x else (sy, ey)
    c = sy if lay.along_x else sx
    d = 1.0 if ue > us else -1.0
    a2 = _spiral_axis(us, ue, lay.lane, lay.half, lay.placement)
    return a2, c + lay.side * (lay.lane / 2 + lay.half), d


def spiral_point(lay: StairLayout, phi: float, radius: float):
    """World XY of the point ``radius`` from a spiral's centre at angle
    ``phi`` from the dividing wall (0 points at the leg; a quarter turn
    points back along the leg, the way the walk came)."""
    cu, cv, d = _spiral_frame(lay)
    return _uv_to_xy(lay.along_x, cu - radius * d * math.sin(phi),
                     cv - radius * lay.side * math.cos(phi))


def _lid_knots(lay: StairLayout, height: float, raw):
    """``spiral_lid``'s knots, (angles, heights), from the spiral's raw wedges
    (``spiral_steps``): the lid between two knots slopes evenly."""
    z0, z1 = lay.from_z, lay.to_z
    first = _spiral_opening(lay.lane, lay.half)
    end = 2 * math.pi * lay.turns - first
    runs = []                                   # (phi0, phi1, z) level stretches
    for a, b, z in raw:
        if a < first - 1e-9 or b > end + 1e-9:
            continue
        if runs and abs(runs[-1][2] - z) < 1e-9:
            runs[-1] = (runs[-1][0], b, z)
        else:
            runs.append((a, b, z))
    knots = [(runs[0][0], max(z0, runs[0][2]) + height)]
    for (a, b, z), nxt in zip(runs, runs[1:] + [(end, end, z1)]):
        knots.append((b, max(z, nxt[2]) + height))
    return [p for p, _ in knots], [c for _, c in knots]


def spiral_steps(lay: StairLayout, raw_only: bool = False):
    """A spiral's floor wedges in walk order, ``(phi0, phi1, z)``, and its
    flights, ``(phi0, phi1, z0, z1)``. The first wedge (the dividing wall to
    the first doorway's far side) is the level entry from the leg's first
    square, the last (the second doorway) the level exit into its second; a
    wedge never spans a corner of the square (``raw_only``: the wedges before
    that split, one a tread or landing piece). Walked down, a riser stands at
    each tread's start (step 131, as ``MeshBuilder._stair_flight``): a flight's
    last tread is flush with the floor after it, so the level exit's lid meets
    the stair's with no lintel over the last riser."""
    plan = lay.plan
    f = plan.flights
    z0, z1 = lay.from_z, lay.to_z
    r = (z1 - z0) / plan.risers
    lead = 1 if r < 0 else 0                    # walked down: a riser first
    zk = flight_levels(plan, z0, z1)
    dt = plan.tread / lay.radius
    q = max(1, int(math.ceil(lay.rest / plan.tread - 1e-9)))
    dl = lay.rest / lay.radius / q
    first = _spiral_opening(lay.lane, lay.half)
    end = 2 * math.pi * lay.turns - first
    raw = [(0.0, first, z0)]
    flights = []
    phi = first
    for i, m in enumerate(plan.flight_counts):
        zi = zk[i]
        start = phi
        for j in range(m):
            b = end if (i == f - 1 and j == m - 1) else phi + dt
            raw.append((phi, b, zi + (j + lead) * r))
            phi = b
        flights.append((start, phi, zi, zk[i + 1]))
        if i < f - 1:
            zl = zk[i + 1]
            for _ in range(q):
                raw.append((phi, phi + dl, zl))
                phi += dl
    raw.append((end, 2 * math.pi * lay.turns, z1))
    if raw_only:
        return raw, flights
    corners = [(0.25 + 0.5 * m) * math.pi for m in range(4 * lay.turns)]
    out = []
    for a, b, z in raw:
        for k in corners:
            if a + 1e-9 < k < b - 1e-9:
                out.append((a, k, z))
                a = k
        out.append((a, b, z))
    return out, flights
