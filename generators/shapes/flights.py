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
from dataclasses import dataclass, replace
from typing import Dict, List, Optional, Tuple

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


# Built wells (step 178, S-178-Req-1, P-2-66; the user on step 117: "i would
# expect some thickness in the wall divider unless we opted to go without
# which would also look acceptable in some cases"). Step 177's survey of 153
# stock dungeons (``styles/dungeon.json`` ``stair_wells``): of 35 turning
# stairs with a well, 66% are walled (step 140's divider), 9% railed (a 4-4.5
# u divider over the upper lane, highkeep) and 26% open (the lanes abut with
# nothing between them). A Switchback or tower draws its well's kind
# (``well_pick``) at that share: walled keeps step 140's ``DIVIDER_H`` wall;
# railed and open lay their lanes side by side (no wall's thickness) and open
# the plane between them wherever both lanes' spaces meet, a ``RAIL_H`` panel
# over the higher floor where railed (``MeshBuilder._well_walls``).
def _well_share() -> Dict[str, float]:
    """Stock's share of walled, railed and open wells (step 177's survey)."""
    import json
    from pathlib import Path
    out = {"walled": 0.66, "railed": 0.09, "open": 0.26}
    try:
        path = Path(__file__).resolve().parent.parent.parent / "styles" / "dungeon.json"
        share = json.loads(path.read_text(encoding="utf-8"))["stair_wells"]["all"]["share"]
        out = {k: float(share[k]) for k in out}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    total = sum(out.values())
    return {k: v / total for k, v in out.items()}


#: Stock's well shares (walled, railed, open), summing to 1.
WELL_SHARE = _well_share()
#: A railed well's panel over the higher lane's floor, in H (stock's 4-4.5 u).
RAIL_H = 4.25 / DEFAULT_RACE_HEIGHT


def well_pick(waypoints) -> str:
    """The well a Switchback or tower on this route draws, ``"walled"``,
    ``"railed"`` or ``"open"``, at stock's share (``WELL_SHARE``): a draw fixed
    by the route's plan as ``spiral_pick``'s (so the layout, the builder and the
    gate read the same stair, and it changes with the seed), on a hash of its
    own: a CRC of the same key is linear in it, so a CRC draw would follow the
    spiral draw (every route the spiral draw took drew walled)."""
    u = _route_draw(waypoints)
    if u < WELL_SHARE["walled"]:
        return "walled"
    return "railed" if u < WELL_SHARE["walled"] + WELL_SHARE["railed"] else "open"


def closed_well_pick(waypoints) -> str:
    """The well a stair draws where its open well's fall would hurt (step 193,
    ``SAFE_FALL``): ``"walled"`` or ``"railed"`` at stock's share between the
    two (66 to 9), on its own key, so railed stays near stock's share."""
    u = _route_draw(waypoints, salt="closed")
    walled = WELL_SHARE["walled"] / (WELL_SHARE["walled"] + WELL_SHARE["railed"])
    return "walled" if u < walled else "railed"


def _route_draw(waypoints, salt: str = "") -> float:
    """A draw in [0, 1) fixed by a route's waypoints (relative to its start)."""
    import hashlib
    x0, y0 = waypoints[0]
    key = salt + ";".join(f"{x - x0:.1f},{y - y0:.1f}" for x, y in waypoints)
    return int.from_bytes(hashlib.blake2b(key.encode(), digest_size=8).digest(), "big") / 2.0 ** 64


def stair_walls(hw: float, length: float, height: Optional[float],
                well: str = "walled") -> Tuple[float, float]:
    """(lane, divider) of a Switchback on a carry leg ``length`` long, in a
    corridor ``2 × hw`` wide and ``height`` tall (step 140): two lanes as wide
    as the corridor (the leg's half less the wall at most), a ``DIVIDER_H``
    wall between them. Where the wall would narrow the lanes under stock's
    (``LANE_H``) and leaving it out keeps them wider, the lanes are side by
    side with no wall (as before step 140); so too with no ``height``, and in
    a railed or open ``well`` (step 178), whose lanes abut."""
    if not height or well != "walled":
        return min(2 * hw, length / 2), 0.0
    h = corridor_body_h(height)
    wall = DIVIDER_H * h
    lane = min(2 * hw, (length - wall) / 2)
    if lane < min(2 * hw, LANE_H * h) - 1e-9 and length / 2 > lane + 1e-9:
        return min(2 * hw, length / 2), 0.0
    return lane, wall


# Stair towers (step 118, S-118-Req-1/2; the user, 2026-12-02: "Turn at each
# landing"). A Switchback of more than two flights turns at every landing like
# a real stairwell: flight 1 out in lane 1, flight 2 back in lane 2, flight 3
# out in lane 1 again over flight 1, and so on, turning at a far landing past
# the flights and a near landing between them and the leg. Two flights in a
# row then lie one over the other a tower's storey apart: their climb must
# clear the lower flight's lid (a corridor height over the pitch line, a
# riser over its tread's back) and a slab under the upper treads. A stair
# whose flights climb less (a few flights rounded up to an even count) keeps
# step 117's lanes of flights in a line.
#: The least slab, in H, between a stair tower's ceiling and the floor over it
#: (a stone stair's waist: 1 u for a human).
TOWER_SLAB_H = 1.0 / 6.0


# A short tower (step 126, S-126-Req-1, P-2-42). A mid-size climb (a human's
# 32-36 u and 48-54 u) rounds up to four or six flights climbing under 1.5 H
# each: two in a row clear a corridor's height and the slab, not the riser
# more that a sloped lid reaches over a tread's upper end. A short tower
# staggers its storeys a tread apart: in each lane every flight starts a tread
# before the flight under it (in walk order: each lane's later flights start a
# tread sooner), so wherever a flight lies over another it has climbed a riser
# more, and two flights in a row need climb only the corridor's height and the
# slab. Its stairwell is a tread deeper for every storey past the first. A
# stair whose flights clear without it (a long climb's tower) is not
# staggered.
def tower_clears(plan: "StairPlan", height: float, stagger: bool = False) -> bool:
    """Can ``plan`` (a Switchback of more than two flights) stack as a stair
    tower in a corridor ``height`` tall: do every two flights in a row climb
    at least ``height``, a riser and the slab (``TOWER_SLAB_H``)? With
    ``stagger`` (a short tower), ``height`` and the slab."""
    if not plan.switchback or plan.flights <= 2:
        return False
    need = (height + (0.0 if stagger else plan.riser)
            + TOWER_SLAB_H * corridor_body_h(height))
    c = plan.flight_counts
    return all((a + b) * plan.riser >= need - 1e-9 for a, b in zip(c, c[1:]))


def tower_starts(lay: "StairLayout") -> List[float]:
    """Each flight's first tread, as a depth into a tower's stairwell (from the
    leg's edge): lane 1's flights climb away from the leg from there, lane 2's
    back toward it. Unstaggered, every flight starts at its turning landing's
    edge; a short tower's (``lay.stagger``) start a tread sooner per storey up
    their lane, in walk order."""
    plan, T = lay.plan, lay.plan.tread
    near, run, stag = lay.near, plan.flight_run, lay.stagger
    storeys = plan.flights // 2
    out = []
    for i in range(plan.flights):
        o = (storeys - 1 - i // 2) * T if stag > 0 else 0.0
        out.append(near + o if i % 2 == 0 else near + run + stag - o)
    return out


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


def _uv_to_xy(along_x: bool, u: float, v: float) -> Tuple[float, float]:
    """A leg's (along, cross) coordinates to world XY."""
    return (u, v) if along_x else (v, u)


def _uv_rect(along_x, u0, u1, v0, v1):
    """An (along, cross) rectangle as a world (x0, y0, x1, y1)."""
    ua, ub = min(u0, u1), max(u0, u1)
    va, vb = min(v0, v1), max(v0, v1)
    return (ua, va, ub, vb) if along_x else (va, ua, vb, ub)


#: A spiral's square may touch its own route's other legs by this much (a wall line's
#: rounding: the pinned Z-route spirals meet their far leg's bend 0.2 u deep), no more.
LEG_TOUCH = 1.0


def _overlap_depth(a, b) -> float:
    """How deep rectangles ``a`` and ``b`` (x0, y0, x1, y1) overlap: the lesser of the
    overlap's width and depth, 0 when apart."""
    return max(0.0, min(min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])))


def _well_spans(rec, um, eps: float = 1e-6):
    """A railed or open well's lane spaces at each depth (step 178): for each
    stretch ``p..q`` of the plane ``u = um`` between a Switchback's or tower's
    lanes, ``(p, q, spans)``, ``spans[-1]`` (the low-u lane) and ``spans[1]``
    (the high-u lane) each a list of ((floor, floor), (ceiling at p, at q)),
    from the lanes' pieces (``rec``, as ``_stair_piece`` records them). A piece
    across both lanes (a turning landing) counts on both."""
    sides = {-1: [], 1: []}
    for ua, ub, va, vb, fz, cz in rec:
        if ua < um - eps and ub > um + eps:
            both = (va, vb, fz, cz)
            sides[-1].append(both)
            sides[1].append(both)
        elif abs(ub - um) <= eps:
            sides[-1].append((va, vb, fz, cz))
        elif abs(ua - um) <= eps:
            sides[1].append((va, vb, fz, cz))
    cuts = sorted({round(v, 9) for s in sides.values() for p in s for v in p[:2]})
    for p, q in zip(cuts, cuts[1:]):
        if q - p < 1e-6:
            continue
        yield p, q, {k: [((fz, fz), (cz(um, p), cz(um, q)))
                         for va, vb, fz, cz in ps if va <= p + eps and vb >= q - eps]
                     for k, ps in sides.items()}


# Safe wells (step 193, S-193-Req-1, P-2-70). EQEmu's server takes a fall's
# damage from the client as it reports it (``Client::Handle_OP_EnvDamage``,
# zone/client_packet.cpp: the server only scales it, ``Character:
# EnvironmentDamageMulipliter``, and takes off Safe Fall's spell bonus), so
# the height is the client's. Its landing rule, read from the Titanium and
# Mac-era programs (eq-p99-tools/eq-client ``crates/eq-client-assets/src/
# falls.rs``, TITANIUM and EQMAC): a landing costs nothing at a fall speed of
# 2.5 u a step (50 ms) or less, whatever the load; past it T = carried
# weight / 100 + speed - 4 and the damage is trunc(10 T²) (a Live drop of
# 30.2 u cost 2 HP unladen). Gravity 0.4 u a step², the air slowing each
# frame by 0.99: at 60 frames a second a body reaches 2.5 u a step after a
# 9.5 u fall (10-11 u at 20-40 frames, more when faster), the first hurt
# unladen near 30 u. The rule has no size term, so the bar is the same for
# every race: a corridor's race scales its well's drop, not the bar. An open
# well (lanes abutting, step 178) whose deepest drop is over it is walled or
# railed instead (``closed_well_pick``). RoF2's own program is not read: its
# rule is taken as Titanium's.
#: The deepest fall that costs nothing, whatever the player carries (u).
SAFE_FALL = 9.5


def well_gaps(lay: "StairLayout", hw: float, height: Optional[float]
              ) -> Dict[Tuple[float, float], List[List[float]]]:
    """Where a Switchback's or tower's well, were it open, lets the two lanes'
    spaces meet: for each pair of floors (lane 1's, lane 2's) across the plane
    between them, the runs (along it) with a player's 6 u of room over the
    higher floor (step 193's reading, kept per pair, step 225). Empty where its
    lanes don't abut (a dividing wall, a spiral, a straight stair)."""
    from ..geometry import MeshBuilder
    if (not height or lay.spiral or lay.pit or lay.cramped or not lay.plan.switchback
            or lay.divider > 1e-9):
        return {}
    mb = MeshBuilder()
    # Only the lanes' record is read: the well's own walls (``_well_walls``,
    # most of a build's cost) are left unbuilt.
    mb._well_measure = True
    mb._add_planned_stair(replace(lay, well="open"), hw, height, 0, 0, 0)
    last = getattr(mb, "_well_last", None)
    if last is None:
        return {}
    rec, um = last
    head = DEFAULT_RACE_HEIGHT
    gaps: Dict[Tuple[float, float], List[List[float]]] = {}
    for p, q, spans in _well_spans(rec, um):
        for a in spans[-1]:
            for b in spans[1]:
                fa, fb = a[0][0], b[0][0]
                if abs(fa - fb) < 1e-6:
                    continue
                top = max(fa, fb)
                # The room over the higher floor, linear over p..q: where it is
                # a player's height or more.
                r0 = min(a[1][0], b[1][0]) - top - head
                r1 = min(a[1][1], b[1][1]) - top - head
                if r0 < -1e-6 and r1 < -1e-6:
                    continue
                if r0 >= -1e-6 and r1 >= -1e-6:
                    w0, w1 = p, q
                else:
                    s = r0 / (r0 - r1)
                    w0, w1 = (p, p + (q - p) * s) if r0 > r1 else (p + (q - p) * s, q)
                key = (round(fa, 6), round(fb, 6))
                runs = gaps.setdefault(key, [])
                if runs and w0 <= runs[-1][1] + 1e-6:
                    runs[-1][1] = max(runs[-1][1], w1)
                else:
                    runs.append([w0, w1])
    return gaps


def well_opening(gaps, limit: float = math.inf) -> float:
    """How long a well's opening (``well_gaps``) is over its floor pairs that
    drop ``limit`` or less: every run a body's radius
    (``analyzer.traverse.BODY_RADIUS``) long or more, summed (step 225)."""
    from .measures import BODY_RADIUS
    return sum(w1 - w0 for (fa, fb), runs in gaps.items() if abs(fa - fb) <= limit + 1e-9
               for w0, w1 in runs if w1 - w0 >= BODY_RADIUS - 1e-6)


def well_drop(lay: "StairLayout", hw: float, height: Optional[float],
              gaps=None) -> float:
    """The deepest fall a Switchback's or tower's well would let the player take
    were it open: off one lane's floor onto the other's, wherever the two lanes'
    spaces meet over a gap a player can step through (the walk agent's 6 u tall
    and ``analyzer.traverse.BODY_RADIUS`` round). 0 where its lanes don't abut
    (a dividing wall, a spiral, a straight stair). A partly open well's railed
    pairs (``StairLayout.rail_over``, step 225) let no one fall. *gaps*: this
    layout's ``well_gaps`` where the caller has them (step 379)."""
    from .measures import BODY_RADIUS
    # A gap counts where it is a body's radius (``BODY_RADIUS``) long or more: a
    # sliver under a flight's sloped lid (half a tread) lets no player through.
    deepest = 0.0
    if gaps is None:
        gaps = well_gaps(lay, hw, height)
    for (fa, fb), runs in gaps.items():
        if abs(fa - fb) > lay.rail_over + 1e-9:
            continue
        if any(w1 - w0 >= BODY_RADIUS - 1e-6 for w0, w1 in runs):
            deepest = max(deepest, abs(fa - fb))
    return deepest


def _part_open(lay: "StairLayout", hw: float, height: Optional[float],
               gaps=None) -> Optional["StairLayout"]:
    """A partly open well (step 225, S-225-Req-1, P-2-88): an open well whose
    deepest fall is past ``SAFE_FALL`` kept open over the floor pairs that drop
    ``SAFE_FALL`` or less and railed over the rest (``rail_over``), where the
    open stretches are most of its opening (``well_opening``) and so read open
    as stock's wells are read; else None (the caller closes it). *gaps*: this
    layout's ``well_gaps`` where the caller has them (step 379)."""
    if gaps is None:
        gaps = well_gaps(lay, hw, height)
    safe = well_opening(gaps, SAFE_FALL)
    if safe <= 1e-9 or safe < well_opening(gaps) / 2:
        return None
    return replace(lay, rail_over=SAFE_FALL)


def _overlap_area(a, b) -> float:
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 1e-6 and h > 1e-6 else 0.0


def flight_levels(plan: StairPlan, z0: float, z1: float) -> List[float]:
    """The floor height before each flight and after the last: from ``z0``,
    each flight climbing its own risers (``plan.flight_counts``), to ``z1``."""
    out, done = [z0], 0
    for n in plan.flight_counts[:-1]:
        done += n
        out.append(z0 + (z1 - z0) * done / plan.risers)
    out.append(z1)
    return out


def _lane_runs(plan: StairPlan, out: int) -> Tuple[float, float]:
    """A Switchback's (not a tower's) two lanes' runs: lane 1's first ``out``
    flights and lane 2's rest, a landing between the flights in a lane."""
    gap = plan.landing if plan.flights > 2 else 0.0
    runs = [n * plan.tread for n in plan.flight_counts]
    return tuple(sum(r) + (len(r) - 1) * gap for r in (runs[:out], runs[out:]))


def _fold_walk(lay: StairLayout, hw: float):
    """A Switchback's or tower's ``path`` (the walk's centreline, out of the
    leg's first square up the lanes and back into its second) and its
    ``profile`` along it (``StairLayout``)."""
    along_x, side, lane, plan = lay.along_x, lay.side, lay.lane, lay.plan
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    c = sy if along_x else sx
    d = 1.0 if ue > us else -1.0
    a1, _a2, b2, _a3 = lane_edges(lay)
    ve = c + side * hw
    u1 = a1 + d * lane / 2           # lane 1's centre line
    u2 = b2 + d * lane / 2           # lane 2's, past the dividing wall
    z0, z1 = lay.from_z, lay.to_z
    zk = flight_levels(plan, z0, z1)
    counts, T, f = plan.flight_counts, plan.tread, plan.flights

    def at(u, t):
        return _uv_to_xy(along_x, u, ve + side * t)

    def arcs(pts):
        cum = [0.0]
        for p, q in zip(pts, pts[1:]):
            cum.append(cum[-1] + abs(q[0] - p[0]) + abs(q[1] - p[1]))
        return cum

    profile = [(0.0, z0)]
    if lay.tower:
        near, run = lay.near, plan.flight_run
        tf = near + run + lay.stagger + lay.far / 2     # across the landings
        tn = near / 2
        pts = [lay.start, _uv_to_xy(along_x, u1, c)]
        starts = []          # (the path point a flight's stretch starts at, its t)
        for i in range(f):
            if i % 2 == 0:
                starts.append((len(pts) - 1, -hw if i == 0 else tn))
                pts += [at(u1, tf), at(u2, tf)]
            else:
                starts.append((len(pts) - 1, tf))
                if i < f - 1:
                    pts += [at(u2, tn), at(u1, tn)]
                else:
                    pts += [_uv_to_xy(along_x, u2, c), lay.end]
        cum = arcs(pts)
        first = tower_starts(lay)
        for i, (k, t) in enumerate(starts):
            s = cum[k] + (first[i] - t if i % 2 == 0 else t - first[i])
            profile += [(s, zk[i]), (s + counts[i] * T, zk[i + 1])]
        profile.append((cum[-1], z1))
        return tuple(pts), tuple(profile)

    out, far = lay.out, lay.far
    gap = plan.landing if f > 2 else 0.0
    run1, run2 = _lane_runs(plan, out)
    depth = max(run1, run2)
    vl = depth + far / 2                 # across the far landing
    path = (lay.start, _uv_to_xy(along_x, u1, c), at(u1, vl), at(u2, vl),
            _uv_to_xy(along_x, u2, c), lay.end)
    cum = arcs(path)
    s = cum[1] + hw
    for i in range(out):                 # out in lane 1, from the leg's edge
        profile += [(s, zk[i]), (s + counts[i] * T, zk[i + 1])]
        s += counts[i] * T + gap
    s = cum[3] + far / 2 + (depth - run2)   # a shorter lane 2 starts level
    for i in range(out, f):              # back in lane 2, from the far landing
        profile += [(s, zk[i]), (s + counts[i] * T, zk[i + 1])]
        s += counts[i] * T + gap
    profile.append((cum[-1], z1))
    return path, tuple(profile)
