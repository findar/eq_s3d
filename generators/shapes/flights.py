"""A planned stair's flights, lanes and well: ``StairPlan``, ``stair_plan``, ``StairLayout``,
``lane_edges``, the well picks and measures, towers' clearances, ``flight_levels``,
``_fold_walk``, the lane and flight constants, and stock's blocks (``_vertical_block``,
``_well_share``).

Moved by S-468 task 5 from ``generators/geometry.py``, which imports every name back. A stair
is kept in a race's body height, so this module imports ``..semantics`` at load; ``well_gaps``
measures an open well on a Switchback's built lanes, importing ``MeshBuilder`` from
``..geometry`` when it runs (geometry imports this module at load).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional, Tuple

from ..semantics import CORRIDOR_HEIGHT_H, DEFAULT_RACE_HEIGHT


# A sloped corridor floor is subdivided so each segment rises at most this much
# in Z. A single tall ramp quad splits into two triangles whose centroids sit
# dz/3 apart in Z; the traversability agent (step-up ~3u) then reads its own
# ramp as an unclimbable gap. Fine segments keep every walkable face within a
# small step of its neighbour so a ramp is actually walkable end to end.
MAX_SEG_RISE = 2.5


# ---------------------------------------------------------------------------
# Planned staircases (verticality step 7, Requirement 3)
# ---------------------------------------------------------------------------
#
# A corridor asks for a planned stair with ``steps = AUTO_STAIRS`` (-1): the
# builder picks the risers itself. ``steps = 0`` (ramp) and ``steps > 0`` (a
# hand-picked count spread over the carry leg) build exactly as before. The
# stair constants live here, in one place, set from task 1's survey (design
# finding 7): over 40 stock stairs risers are 1.0 u median and 2.0 u at p90
# (Chardok's all 2.0), and 3 u treads under 2 u risers give the stock median
# grade, 0.67 (34 deg).

# The tallest riser a generated stair uses: under the walk agent's 3 u step-up
# (archive "Stair collision": real treads and risers are the collision).
RISER_CAP = 2.0
# The run of one tread, in world units (over the gate's 2 u minimum).
TREAD_DEPTH = 3.0


# The narrowest lane a switchback flight is built at. A carry leg shorter
# than two lanes can't fold a switchback; it is built as a stretched straight
# stair (``steps`` = the planned risers), which the gate then names.
MIN_LANE = 6.0


def _vertical_block() -> dict:
    """``styles/dungeon.json``'s ``vertical`` block (step 38 task 1's stock
    survey, ``scripts/stair_survey.py``), or {} when it can't be read."""
    import json
    from pathlib import Path
    try:
        path = Path(__file__).resolve().parent.parent.parent / "styles" / "dungeon.json"
        return dict(json.loads(path.read_text(encoding="utf-8")).get("vertical") or {})
    except (OSError, ValueError):
        return {}


def _stock(block: dict, *keys, default: float) -> float:
    for k in keys:
        block = block.get(k) if isinstance(block, dict) else None
    return float(block) if isinstance(block, (int, float)) else default


# Rests on a long climb (step 38 task 2, S-38-Req-1; real flights since step
# 117, S-117-Req-1). A stair is built in the race's own units: its flights and
# landings are kept in H (a race's body height) and scaled by the corridor's H
# (a corridor is CORRIDOR_HEIGHT_H tall, ``semantics.corridor_size``, so its H
# is its height over that). The risers and treads stay stock's 2 u and 3 u.
#
# A real flight runs 10-16 risers of about a tenth of a body height between
# landings, and building codes stop it at about 12 ft: a flight climbs at most
# about 2 body heights, so FLIGHT_RISE_H is 2 (a human's flight 12 u, six of
# stock's 2 u risers; a giant's, H 22, 44 u). Step 38 took stock's big-climb
# longest flight, 25 u (4.2 H), which the user read as stops that don't make
# sense: a 100 u climb in five flights of 22 u, landings shallower than the
# stair is wide, and a Switchback's second lane starting with a long level
# stretch where it held a flight fewer. A Switchback holds as many flights in
# each lane (an even count), so every stop is a landing a real flight needs and
# none is a level pause. A landing is LANDING_H deep, stock's landing p50; the
# one where a Switchback turns (its far landing) is as deep as the stair is
# wide too. Building codes ask a landing in a straight run for no more than
# about 4 ft, so the landings between two flights in a line stay at stock's
# depth: as deep as the corridor is wide, a human's 102 u climb took a
# stairwell 22 u deeper than at stock's, and it stood in rooms and loops the
# layout then dropped (step 117: ogre fortress 20 rooms seed 0).
_VERTICAL = _vertical_block()
#: The most one flight climbs between landings, in H (a real flight's).
FLIGHT_RISE_H = 2.0
#: The least depth of a landing between two flights, in H (stock's landing
#: p50); a Switchback's turning landing is never less than its lane either.
LANDING_H = _stock(_VERTICAL, "landing_depth", "p50", default=13.0) / DEFAULT_RACE_HEIGHT


def corridor_body_h(height: float) -> float:
    """The H (body height) a corridor ``height`` tall is built for."""
    return height / CORRIDOR_HEIGHT_H


# Stair walls (step 140, S-140-Req-1; the user, 2026-12-03, on step 117's
# Switchback: "the stairs are a bit tight. i would expect some thickness in
# the wall divider"). A Switchback's or tower's two lanes were side by side
# with nothing between them but two walls back to back. Stock's turning
# stairs (S-140 task 1's survey of the 42 Classic-PoP dungeons
# ``scripts/stair_survey.py`` reads: 6 Switchbacks with their two lanes side by
# side, in hole, mistmoore, unrest and highkeep) are 10-12.2 u a lane (12.2
# u p50) and keep them 2, 2, 2, 8, 10 and 12 u apart (5 u p50), every one
# walled on both lanes' sides of the gap (two of them not to full height): no
# open well, so every Switchback here has its dividing wall.
#: A turning stair's dividing wall, in H (stock's p50, 5 u, over a human's).
DIVIDER_H = 5.0 / DEFAULT_RACE_HEIGHT
#: The narrowest lane a dividing wall keeps, in H (stock's lane width, p50): a
#: leg too short for two such lanes and the wall folds its lanes with no wall.
LANE_H = 12.2 / DEFAULT_RACE_HEIGHT
#: The narrowest lane a Switchback folds at all, in H (stock's narrowest, 10 u):
#: a leg too short for two is cramped. Lanes between the two are ``narrow``.
LANE_MIN_H = 10.0 / DEFAULT_RACE_HEIGHT


def least_lane(hw: float, height: Optional[float]) -> float:
    """The narrowest lane a Switchback folds (step 140): stock's narrowest
    (``LANE_MIN_H``), or the corridor's own width where that is narrower;
    ``MIN_LANE`` at least, and with no ``height``."""
    if not height:
        return MIN_LANE
    return max(MIN_LANE, min(2 * hw, LANE_MIN_H * corridor_body_h(height)))


def wide_lane(hw: float, height: Optional[float]) -> float:
    """The lane a Switchback is laid at where its leg holds it (step 140):
    stock's p50 (``LANE_H``), or the corridor's width where that is narrower.
    A leg holding only lanes between ``least_lane`` and this is ``narrow``."""
    if not height:
        return MIN_LANE
    return max(least_lane(hw, height), min(2 * hw, LANE_H * corridor_body_h(height)))


@dataclass(frozen=True)
class StairPlan:
    """How a stair climbs ``rise`` on a carry leg of a given length.

    ``run`` = ceil(rise / RISER_CAP) × tread is the run of one straight
    flight. The stair climbs in ``flights`` flights of ``flight_risers``
    risers each (``risers`` = flights × flight_risers), the fewest that keep
    each flight's rise under the flight cap. Straight when the leg holds them
    in a line with a ``landing`` deep flat between each; else a Switchback
    folded beside the leg: the first half of the flights out in one lane, the
    rest back in the other, a landing between each.
    """
    rise: float          # |dz|
    risers: int          # all risers of the stair
    riser: float         # each riser's height (<= the cap)
    tread: float         # each tread's run
    run: float           # one straight flight's run: ceil(rise / cap) × tread
    switchback: bool
    n_flights: int = 1
    landing: float = 0.0  # the least depth of a landing between flights
    # Each flight's risers, in walk order (step 118: shared out, so they
    # differ by one at most); empty means one flight of all ``risers``.
    counts: Tuple[int, ...] = ()

    @property
    def flights(self) -> int:
        return self.n_flights

    @property
    def flight_counts(self) -> Tuple[int, ...]:
        """Each flight's riser count, in walk order."""
        return self.counts or (self.risers,)

    @property
    def flight_risers(self) -> int:
        """The longest flight's risers."""
        return max(self.flight_counts)

    @property
    def flight_run(self) -> float:
        """The longest flight's run."""
        return self.flight_risers * self.tread

    @property
    def flight_rise(self) -> float:
        """The tallest flight's climb."""
        return self.flight_risers * self.riser


def share_risers(n: int, f: int) -> Tuple[int, ...]:
    """``n`` risers shared over ``f`` flights as evenly as they go, the longer
    flights spread among the shorter (step 118: so two flights in a row climb
    as much as any two, which a stair tower's headroom reads)."""
    return tuple((i + 1) * n // f - i * n // f for i in range(f))


def _shared(rise: float, n: int, f: int, flight_cap: float) -> Tuple[int, ...]:
    """The fewest risers, ``n`` at least, shared over ``f`` flights so none
    climbs over ``flight_cap``: stock's 2 u risers where the cap allows (step
    118, P-2-41: every flight the same count rounded the risers down to about
    1.7 u). Every flight holds a riser at least."""
    N = max(n, f)
    while True:
        counts = share_risers(N, f)
        if max(counts) * rise / N <= flight_cap + 1e-9:
            return counts
        N += 1


def stair_plan(rise: float, leg_length: float, *, riser_cap: float = RISER_CAP,
               tread: float = TREAD_DEPTH, flight_cap: float = math.inf,
               landing: float = 0.0) -> StairPlan:
    """The stair for ``rise`` (either sign) on a leg ``leg_length`` long.

    ``k`` = the fewest flights each climbing at most ``flight_cap``. Straight
    (``k`` flights in a line, ``landing`` between each) when the leg holds
    them; else a Switchback of ``k`` flights rounded up to an even count (two
    at least), as many in each of its two lanes. With no cap (the default)
    that is one straight flight when the leg holds risers × tread, else a
    two-flight Switchback. The risers (the fewest under ``riser_cap``, more
    only where a flight would climb over the cap) are shared out over the
    flights (``share_risers``), so they stay as near ``riser_cap`` as the
    rise allows."""
    rise = abs(rise)
    n = max(1, int(math.ceil(rise / riser_cap - 1e-9)))
    run = n * tread
    k = 1 if not math.isfinite(flight_cap) else max(
        1, int(math.ceil(rise / flight_cap - 1e-9)))
    if k == 1:
        if leg_length + 1e-6 >= run:
            return StairPlan(rise, n, rise / n, tread, run, False)
    else:
        counts = _shared(rise, n, k, flight_cap)
        N = sum(counts)
        if leg_length + 1e-6 >= N * tread + (k - 1) * landing:
            return StairPlan(rise, N, rise / N, tread, run, False, k, landing,
                             counts)
    f = max(2, k + k % 2)
    counts = _shared(rise, n, f, flight_cap)
    N = sum(counts)
    return StairPlan(rise, N, rise / N, tread, run, True, f, landing, counts)


@dataclass(frozen=True)
class StairLayout:
    """Where a planned stair sits on its route (``stair_layout``).

    ``start``/``end`` are the carry leg's built span in route order (from_z
    at ``start``). A straight stair is its flights in a line centred on that
    span, a ``plan.landing`` deep flat between each. A Switchback folds into
    a stairwell box beside the span: two lanes ``lane`` wide side by side
    along the leg (at its ``placement`` end); the walk turns out of the leg
    into lane 1, climbs flight 1 away from the leg, crosses the far landing,
    climbs flight 2 back in lane 2 and rejoins the leg. With more than two
    flights it is a stair ``tower`` (step 118) where every two flights in a
    row clear a corridor's headroom one over the other: each flight turns
    back at its landing, out in lane 1 and back in lane 2 over the flights
    below, turning at the far landing (``far`` deep) and at a ``near``
    landing between the flights and the leg, lane 1's stretch of it at
    from_z the way in and lane 2's at to_z the way out (``tower_levels``).
    Else lane 1 holds the first ``out`` of them in a line, a
    ``plan.landing`` deep flat between each, and lane 2 the rest the same
    way back (a lane a flight shorter starts level: the far landing runs on
    into it); no floor is over another. ``far`` is the far landing's depth
    across the lanes' far end.
    ``side`` is the cross-axis direction (+1/-1) the stairwell lies on, and
    ``stairwell`` its plan rectangle (x0, y0, x1, y1): the box task 5 keeps
    clear of rooms. ``path`` is the walk's centreline through the leg, in
    route order, and ``profile`` the stair's pitch line along it as (arc
    length from ``path[0]``, z) breakpoints: level, each flight from its first
    tread's start to its last riser, level between. The built floor is within
    one riser of it everywhere. ``cramped``: the leg can't hold even two
    lanes, so the stair is built straight with ``plan.risers`` stretched over
    the leg (its profile is then linear over the leg).
    """
    plan: StairPlan
    carry: int
    along_x: bool
    start: Tuple[float, float]
    end: Tuple[float, float]
    from_z: float
    to_z: float
    lane: float
    side: int = 0
    placement: str = ""
    stairwell: Optional[Tuple[float, float, float, float]] = None
    path: Tuple[Tuple[float, float], ...] = ()
    profile: Tuple[Tuple[float, float], ...] = ()
    cramped: bool = False
    out: int = 1
    far: float = 0.0
    tower: bool = False
    near: float = 0.0
    # A short tower's stagger (step 126, ``tower_starts``): how much deeper
    # its stairwell is than one flight's run and its two turning landings.
    stagger: float = 0.0
    # A spiral (step 38 task 3, ``_layout_spiral``): the stair turns round a
    # newel in a square stairwell ``2 × half`` on a side, its walk line
    # ``radius`` from the centre, the newel ``newel`` in radius, ``rest`` the
    # walk-line run of each landing. ``lane`` is then the leg's two squares'
    # length (``half``). It turns ``turns`` times round (step 126): more than
    # once, it is a ``tower`` too (its treads lie over each other, a storey a
    # turn), and ``near`` and ``far`` are then twice the farthest any point of
    # its floor lies from the walk line (the reach the walk gate's own-tube
    # height reads a tower's storeys within).
    spiral: bool = False
    radius: float = 0.0
    newel: float = 0.0
    half: float = 0.0
    rest: float = 0.0
    turns: int = 1
    # A Switchback's or tower's dividing wall (step 140, ``DIVIDER_H``): its
    # thickness between lane 1 and lane 2, along the leg (``lane_edges``).
    divider: float = 0.0
    # Lanes under ``wide_lane`` (step 140): the leg folds no wider two.
    narrow: bool = False
    # The well between the lanes (step 178, ``well_pick``): ``"walled"`` (the
    # dividing wall, full height, ``divider`` thick or none where the leg holds
    # no room for one), ``"railed"`` (a ``RAIL_H`` panel over the higher floor)
    # or ``"open"`` (the lanes abut). A spiral or a water column's is walled.
    well: str = "walled"
    # A partly open well (step 225, ``_part_open``): an open well rails (a
    # ``RAIL_H`` panel) the plane over every floor pair it parts that drops
    # more than this, so only the stretches within it stay open; ``SAFE_FALL``
    # where the whole well would fall past it, else none (inf).
    rail_over: float = math.inf
    # A pit ramp (step 218, ``_layout_pit``): a dug pit in the stairwell's
    # square, a rough ramp round its wall from the low doorway to the high one,
    # ``turns`` laps (a ``tower`` past one), framed as a spiral is
    # (``spiral_point``: ``half``, ``lane``, ``placement``; ``radius`` its mean
    # walk line). ``pit_knots`` are its sections in climbing order, each ``(t,
    # floor, inner, outer, rough, lip)``: ``t`` the climbing angle (0 at the low
    # doorway's dividing wall, ``2π × turns`` at the high one's), the floor's
    # height, the void's edge, the wall's radius (the square's side by the
    # doorways), the rough wall's own, and the lip's height (0: none).
    # ``pit_sign`` is +1 where the climb turns the spiral's way (from_z the low
    # end), else -1.
    pit: bool = False
    pit_knots: Tuple[Tuple[float, float, float, float, float, float], ...] = ()
    pit_sign: int = 1
    # The pit's centre in the leg's (along, cross) coordinates: on the dividing
    # wall's line, half its square past the leg's edge (its doorways, ``lane``
    # long, may be narrower than the leg is wide).
    pit_centre: Tuple[float, float] = (0.0, 0.0)
    # A dug straight ramp (step 304, ``_layout_dug_ramp``): a digging race's climb
    # that fits one straight flight, laid as a ramp on the leg instead (``pit``
    # too, a dug climb, with no ``pit_knots``): level ``profile[1][0]`` from the
    # leg's start and from ``profile[-2][0]`` to its end, sloped between.
    dug_ramp: bool = False


def lane_edges(lay: StairLayout) -> Tuple[float, float, float, float]:
    """A Switchback's or tower's lanes along its leg, (a1, a2, b2, a3): lane 1
    over a1..a2, the dividing wall over a2..b2 (``lay.divider`` thick), lane 2
    over b2..a3, in walk order from the leg's start (step 140)."""
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if lay.along_x else (sy, ey)
    d = 1.0 if ue > us else -1.0
    span = 2 * lay.lane + lay.divider
    a1 = us if lay.placement == "start" else ue - d * span
    a2 = a1 + d * lay.lane
    b2 = a2 + d * lay.divider
    return a1, a2, b2, a1 + d * span
