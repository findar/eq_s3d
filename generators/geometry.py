"""
generators/geometry.py
----------------------
Procedural mesh generation. Converts RoomSpec / CorridorSpec into vertices and
triangles, accumulating them into a MeshBuilder that can emit a TerFile.

Everything is built from axis-aligned boxes (rooms and corridors), with inward-
facing walls so the player sees textured surfaces from inside.

EQ coordinate convention: Z is up. Winding order is counter-clockwise when
viewed from the visible side.
"""

from __future__ import annotations

import bisect
import functools
import math
import struct
import random
from dataclasses import dataclass, field, replace
from functools import lru_cache
from typing import Dict, List, Optional, Sequence, Tuple

from core.ter import FLAG_PASSABLE, TerFile, Material, Vertex, Polygon, MAGIC_TERRAIN
from .zone_spec import ZoneSpec, RoomSpec, CorridorSpec, MaterialSpec
from .room_features import PIT, SUNKEN
from .routing import (JUNCTION_FLUSH, angled, built_line, corridor_route, junctions, line_run, path_zs,
                      split_path, strip_corners, tunnel_for, winding_legs)
# MeshBuilder's method families (phase 5): each moved method stays a name on the class, set to
# its family's function. The family modules import nothing of ours at load.
from .mesh import pits as _pits  # noqa: F401
from .mesh import bridges as _bridges  # noqa: F401
from .mesh import floors as _floors  # noqa: F401
from .mesh import liquids as _liquids  # noqa: F401
from .mesh import features as _features  # noqa: F401
from .mesh import stairs as _stairs  # noqa: F401
from .mesh import openings as _openings  # noqa: F401
from .mesh import corridors as _corridors  # noqa: F401
from .mesh import rooms as _rooms  # noqa: F401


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
#: A wall's base band (S-453, ``_band_walls``): the lower part of a room's wall painted in a
#: second texture (an ossuary's bones over a brick footing), on the same flat wall. It covers
#: this share of the wall's height, at least ``WALL_BASE_MIN`` u and at most ``WALL_BASE_MAX``
#: u over the room's floor; a trim course ``WALL_TRIM`` u deep caps it, one tile of the trim
#: texture down its depth, so a moulding shows whole.
WALL_BASE_SHARE, WALL_BASE_MIN, WALL_BASE_MAX, WALL_TRIM = 1 / 3, 5.0, 12.0, 2.0
#: How deep the cap trim along a wall's top under the ceiling runs (S-453, ``_cap_walls``).
WALL_CAP = 3.0
#: A door surround's width beside and over a doorway in a finished wall (``_surround_doors``):
#: about a fifth of the opening, between these, then evened so whole blocks span the head.
SURROUND_SHARE, SURROUND_MIN, SURROUND_MAX = 0.2, 2.0, 4.0
#: How near (in surround widths) a surround's edge may stop short of the wall's top or the
#: room's corner before it runs on to it.
SURROUND_SNAP = 0.35
#: A framed doorway's stone wraps into the passage one jamb's width deep, but no deeper than
#: this share of the passage's run (``_wrap_reveals``).
REVEAL_SHARE = 0.25
# A door frame's head is a lintel resting on its jambs (S-453): this many jamb widths deep,
# bearing this many jamb widths past each jamb's outer edge.
SURROUND_HEAD, SURROUND_EAR = 1.35, 0.3
# The narrowest lane a switchback flight is built at. A carry leg shorter
# than two lanes can't fold a switchback; it is built as a stretched straight
# stair (``steps`` = the planned risers), which the gate then names.
MIN_LANE = 6.0
# ``CorridorSpec.steps`` value asking for a planned stair.
AUTO_STAIRS = -1


def _vertical_block() -> dict:
    """``styles/dungeon.json``'s ``vertical`` block (step 38 task 1's stock
    survey, ``scripts/stair_survey.py``), or {} when it can't be read."""
    import json
    from pathlib import Path
    try:
        path = Path(__file__).resolve().parent.parent / "styles" / "dungeon.json"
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
from .semantics import CORRIDOR_HEIGHT_H, DEFAULT_RACE_HEIGHT   # noqa: E402


def _f32(x: float) -> float:
    """``x`` as the zone file keeps it, a 32-bit float."""
    return struct.unpack("<f", struct.pack("<f", x))[0]


@functools.lru_cache(maxsize=1 << 18)
def _f32_hundredths(x: float) -> Tuple[int, int]:
    """``x`` in hundredths as the walk gate rounds the zone file's float32 corners, read as
    float64 (times 100, then to even) and as float32 (times 100 in float32): both, since a
    reader may hold either."""
    return round(_f32(x) * 100.0), round(_f32(_f32(x) * 100.0))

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
        path = Path(__file__).resolve().parent.parent / "styles" / "dungeon.json"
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

# Real rails (step 322, S-322-Req-1; the user, 2026-12-06: "rail should have
# thickness, and it may be worth considering what it might take to make it look
# like a real rail with gaps"). Stock builds a rail two ways (the step's survey):
# posts under a top rail with open gaps (guardian's obj_leveltrd_rail: 6.7 u tall,
# posts 1.1-1.75 u square, a 0.5 u top rail; lopingplains' fence 0.7 u pickets 0.9
# u apart; feerrott2's river fence 1.9 u balusters 2.9 u apart), or one flat panel
# the player collides with, its gaps drawn in an alpha texture (the ships' rails,
# morellcastle, sarithcity, shipmvp: 56 faces of a clear "alpha" material, solid,
# over the whole run). A well's rail is both: the panel stays (the collision the
# client and the walk gate read) in a clear material (``RAIL_CLEAR``), and the rail
# the player sees is drawn on it (``MeshBuilder._well_rail``): a thick top rail on
# square balusters, gaps between them under a body's width, solid as stock's posts
# (the format gate lets only a liquid surface be passable). Rail and panel slope
# with the stair (``_rail_chains``): RAIL_H over the line through the treads' upper
# corners, so a riser more at a tread's far end than before, where the panel
# stepped and the gate could step round a step's corner between two of them.
#: The top rail's depth across the well, in H (0.75 u for a human).
RAIL_TOP_D_H = 0.75 / DEFAULT_RACE_HEIGHT
#: Its flat sides' height, in H; over them a ridge, too steep to stand on.
RAIL_TOP_SIDE_H = 0.15 / DEFAULT_RACE_HEIGHT
#: The ridge's rise over half the depth (tan 61°: past the walk agent's 40° and
#: steeper than 60°, so no check reads the cap as floor).
RAIL_RIDGE = 1.8
#: A baluster's side, in H (0.5 u for a human).
RAIL_POST_H = 0.5 / DEFAULT_RACE_HEIGHT
#: The widest gap between balusters, in H: 2.4 u for a human, under a body's
#: width (``ladders.BODY_H``, 3 u), so no one squeezes through.
RAIL_GAP_H = 0.4
#: The clear material of a rail's panel (``SHADER_ALPHA`` over a clear texture,
#: as a ladder's slab, step 242): collided with, never drawn.
RAIL_CLEAR = "rail_clear"
RAIL_CLEAR_TEXTURE = "rail_clear.dds"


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


def is_auto_stair(cor: CorridorSpec) -> bool:
    """True when ``cor`` asks for a planned stair and has a rise to climb."""
    return cor.steps < 0 and abs(cor.to_z - cor.from_z) > 0.01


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


def stair_layout(cor: CorridorSpec, rooms, bounds: bool = False) -> Optional[StairLayout]:
    """The planned stair of ``cor`` on its route, or None when ``cor`` isn't
    a planned stair (``steps`` >= 0, or no rise). ``rooms`` maps room id to
    RoomSpec, as for ``corridor_route``. A water column's (``cor.shaft``) stair
    is never a spiral: its column stands in a Switchback's stairwell (the layout
    keeps it only where that stairwell is clear, ``_choose_shafts``), two lanes
    with no dividing wall (``generators.shafts`` frames its shaft on them); where no
    Switchback's stairwell is clear of the rooms and its own legs and the layout
    planned a spiral, its stairwell is just the dry shaft it builds
    (``shafts.shaft_rect``, step 136). ``bounds`` (step 376): a pit ramp's layout is
    its square alone (``_layout_pit``), for a count that compares nothing else."""
    if not is_auto_stair(cor):
        return None
    route = corridor_route(cor, rooms)
    carry = None if route.carry < 0 else route.carry
    # A ladder (step 308, ``generators.ladders``) stands in a water column's dry shaft.
    shaft = bool(getattr(cor, "shaft", False)) or bool(getattr(cor, "ladder", ""))
    # Step 178: a Switchback's or tower's well, at stock's share (a water
    # column frames its shaft on bare lanes, walled).
    well = "walled" if shaft else well_pick(route.waypoints)
    # Step 218: a climb a digging race made is a pit ramp where one fits.
    return _layout_stair(list(route.waypoints), list(route.axes), carry,
                         cor.from_z, cor.to_z, cor.width / 2,
                         avoid=_room_rects(rooms.values()), height=cor.height,
                         spirals=not shaft, divider=not shaft, well=well,
                         pit=bool(getattr(cor, "pit", False)) and not shaft,
                         bounds=bounds)


def tower_stairwells(spec: ZoneSpec) -> List[Tuple[float, float, float, float]]:
    """The stairwell (x0, y0, x1, y1) of every stair tower ``spec`` builds (a
    water column takes its stair's place and stacks nothing): where its floors
    lie one over another, as the map's depth bands read them (step 118)."""
    from .shafts import shaft_fits
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for c in spec.corridors:
        lay = stair_layout(c, rooms)
        if lay is not None and lay.tower and not ((c.shaft or c.ladder) and shaft_fits(lay)):
            out.append(tuple(lay.stairwell))
    return out


def _room_rects(rooms):
    """Room footprints as (x0, y0, x1, y1): what a stairwell keeps off."""
    out = []
    for r in rooms:
        (x0, y0, _), (x1, y1, _) = r.bounds
        out.append((x0, y0, x1, y1))
    return out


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


def _span_less(spans, holes, eps: float = 1e-6):
    """A well's spans less the holes where its lanes meet (step 178,
    ``MeshBuilder._well_walls``), over one stretch of the well whose ends are
    0 and 1. Each span and hole is (lo, hi), each bound linear over the
    stretch as its (at 0, at 1) heights. The stretch is cut wherever two bounds
    cross, so in each piece the bounds keep their order; each result is (lo,
    hi, s0, s1): a piece of a span no hole covers, its bounds at s0 and s1."""
    bounds = [b for sp in list(spans) + list(holes) for b in sp]
    cuts = {0.0, 1.0}
    for i, (a0, a1) in enumerate(bounds):
        for b0, b1 in bounds[i + 1:]:
            d0, d1 = a0 - b0, a1 - b1
            if d0 * d1 < 0:
                cuts.add(d0 / (d0 - d1))
    cuts = sorted(cuts)
    out = []
    for s0, s1 in zip(cuts, cuts[1:]):
        if s1 - s0 < 1e-9:
            continue
        sm = (s0 + s1) / 2

        def at(b, s):
            return b[0] + (b[1] - b[0]) * s

        def mid(b):
            return at(b, sm)

        pieces = [sp for sp in spans if mid(sp[1]) - mid(sp[0]) > eps]
        for olo, ohi in holes:
            if mid(ohi) - mid(olo) <= eps:
                continue
            kept = []
            for lo, hi in pieces:
                if mid(ohi) <= mid(lo) + eps or mid(olo) >= mid(hi) - eps:
                    kept.append((lo, hi))
                    continue
                if mid(olo) - mid(lo) > eps:
                    kept.append((lo, olo))
                if mid(hi) - mid(ohi) > eps:
                    kept.append((ohi, hi))
            pieces = kept
        for lo, hi in pieces:
            lo2 = (at(lo, s0), at(lo, s1))
            hi2 = (at(hi, s0), at(hi, s1))
            out.append((lo2, (max(hi2[0], lo2[0]), max(hi2[1], lo2[1])), s0, s1))
    return out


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


def _shared_spans(rec, um, p, q, eps: float = 1e-6) -> set:
    """The spans (as ``_well_spans`` gives them) over ``p..q`` of the pieces across
    both lanes (a turning landing), rounded: what a lane meets of itself, which no
    rail parts (step 322)."""
    return {(round(fz, 6), round(cz(um, p), 6), round(cz(um, q), 6))
            for ua, ub, va, vb, fz, cz in rec
            if ua < um - eps and ub > um + eps and va <= p + eps and vb >= q - eps}


def _rail_split(lo, hi, s0, s1, bands, eps: float = 1e-6):
    """A piece of a well's plane (``_span_less``'s: bounds ``lo``, ``hi`` each its
    (at s0, at s1) heights, linear over the stretch's s0..s1) split by the rail
    ``bands``, each (z0, z1, sa, sb): its panel from z0 to z1 (each its (at 0, at 1)
    heights, linear over the stretch) over sa..sb of it (step 322). Yields (lo, hi,
    s0, s1, clear): ``clear`` the parts inside a band, the rest not."""
    def lin(b, t0, t1, s):
        return b[0] + (b[1] - b[0]) * (s - t0) / (t1 - t0)

    rest = [(lo, hi, s0, s1)]
    for z0, z1, sa, sb in bands:
        kept = []
        for plo, phi, t0, t1 in rest:
            cuts = {t0, t1}
            for s in (sa, sb):
                if t0 < s < t1:
                    cuts.add(s)
            for b in (plo, phi):
                for z in (z0, z1):
                    d0 = b[0] - lin(z, 0.0, 1.0, t0)
                    d1 = b[1] - lin(z, 0.0, 1.0, t1)
                    if d0 * d1 < 0:
                        cuts.add(t0 + (t1 - t0) * d0 / (d0 - d1))
            cuts = sorted(cuts)
            for c0, c1 in zip(cuts, cuts[1:]):
                if c1 - c0 < 1e-9:
                    continue
                lo2 = (lin(plo, t0, t1, c0), lin(plo, t0, t1, c1))
                hi2 = (lin(phi, t0, t1, c0), lin(phi, t0, t1, c1))
                b0 = (lin(z0, 0.0, 1.0, c0), lin(z0, 0.0, 1.0, c1))
                b1 = (lin(z1, 0.0, 1.0, c0), lin(z1, 0.0, 1.0, c1))
                cm = (c0 + c1) / 2
                mlo, mhi, m0, m1 = (sum(x) / 2 for x in (lo2, hi2, b0, b1))
                parts = []
                if sa - eps <= cm <= sb + eps and min(mhi, m1) - max(mlo, m0) > eps:
                    up = (lo2, b0)[m0 > mlo]
                    down = (hi2, b1)[m1 < mhi]
                    yield up, down, c0, c1, True
                    if m0 - mlo > eps:
                        parts.append((lo2, (hi2, b0)[m0 < mhi]))
                    if mhi - m1 > eps:
                        parts.append(((lo2, b1)[m1 > mlo], hi2))
                else:
                    parts.append((lo2, hi2))
                kept.extend((a, b, c0, c1) for a, b in parts)
        rest = kept
    for plo, phi, t0, t1 in rest:
        yield plo, phi, t0, t1, False


def _rail_chains(runs, rail: float):
    """A well's rails from its railed stretches (step 322): ``runs`` each (w0, w1,
    top, ceiling at w0, at w1) along the plane, ``top`` the higher floor. Runs end
    to end whose floors are within ``rail`` of each other are one rail (a flight's
    treads and its landing; a tower's storeys apart are not). Returns (chains,
    line_of): each chain (its runs, vs, zs), its top on the line through ``vs``
    and ``zs``: ``rail`` over the higher floor at each run's ends, the higher of
    the two runs meeting there (the line through the treads' upper corners, so
    the rail slopes with the stair and stands at least ``rail`` over every floor
    it parts), under the ceiling; ``line_of`` each run's chain."""
    order = sorted(range(len(runs)), key=lambda i: (runs[i][0], runs[i][2]))
    groups: List[List[int]] = []
    for i in order:
        r = runs[i]
        for g in groups:
            last = runs[g[-1]]
            if abs(last[1] - r[0]) < 1e-6 and abs(last[2] - r[2]) < rail:
                g.append(i)
                break
        else:
            groups.append([i])
    chains, line_of = [], {}
    for n, g in enumerate(groups):
        ch = [runs[i] for i in g]
        vs = [ch[0][0]] + [r[1] for r in ch]
        zs = []
        for k, v in enumerate(vs):
            near = ch[max(k - 1, 0):k + 1]
            line = max(r[2] for r in near) + rail
            ceil = min(r[3] if abs(r[0] - v) < 1e-6 else r[4] for r in near)
            zs.append(min(line, ceil))
        chains.append((ch, vs, zs))
        for i in g:
            line_of[i] = n
    return chains, line_of


def _rail_line_at(vs, zs, v: float) -> float:
    """The rail's line (``_rail_chains``) at ``v``, on past its ends as its end
    stretches run."""
    i = max(0, min(bisect.bisect_right(vs, v) - 1, len(vs) - 2))
    dv = vs[i + 1] - vs[i]
    t = (v - vs[i]) / dv if dv > 1e-12 else 0.0
    return zs[i] + (zs[i + 1] - zs[i]) * t


def _rail_run(hi, z1, eps: float = 1e-6):
    """Where over a stretch (0..1) the room over a rail's top ``z1`` is open: the
    ceiling ``hi`` (at 0, at 1) over it. (s0, s1), or None (step 322)."""
    h0, h1 = hi[0] - z1, hi[1] - z1
    if h0 > eps and h1 > eps:
        return 0.0, 1.0
    if h0 <= eps and h1 <= eps:
        return None
    s = h0 / (h0 - h1)
    return (0.0, s) if h0 > h1 else (s, 1.0)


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
    from analyzer.traverse import BODY_RADIUS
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
    from analyzer.traverse import BODY_RADIUS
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


def _layout_stair(waypoints, axes, carry, from_z, to_z, hw, avoid=(),
                  height: Optional[float] = None, spirals: bool = True,
                  divider: bool = True, well: str = "walled",
                  pit: bool = False, bounds: bool = False) -> Optional[StairLayout]:
    """``stair_layout`` on a route's waypoints (``carry`` None = longest).
    ``height`` is the corridor's: its H (``corridor_body_h``) sets the flight
    cap (FLIGHT_RISE_H) and the landing depth (LANDING_H); None plans with no
    cap. A Switchback's stairwell goes at the end and side of the leg that
    overlaps least of the route's other legs and the ``avoid`` rectangles
    (room footprints); the first of start/+, start/-, end/+, end/- on a tie.
    ``spirals`` False lays no spiral: a water column's stair, whose shaft
    stands in a Switchback's stairwell. ``divider`` False lays a Switchback's
    lanes with no dividing wall between them (``stair_walls``: a water column's
    stair, and where no ``height`` is given). ``well`` is the Switchback's
    or tower's well (``well_pick``, step 178): railed or open, its lanes abut.
    ``pit`` (step 218: a digging race's climb) lays a pit ramp (``_layout_pit``)
    in place of a turning stair where its square overlaps no more than the
    Switchback's stairwell would; with ``bounds``, its square alone (step 376)."""
    zs, carry = MeshBuilder._waypoint_zs(waypoints, carry, from_z, to_z)
    ends = MeshBuilder._leg_ends(waypoints, carry, hw, zs)
    if ends is None:
        return None
    (sx, sy), (ex, ey) = ends
    along_x = axes[carry]
    us, ue = (sx, ex) if along_x else (sy, ey)
    c = sy if along_x else sx
    length = abs(ue - us)
    if length < 1e-6:
        return None
    z0, z1 = zs[carry], zs[carry + 1]
    if height:
        h = corridor_body_h(height)
        plan = stair_plan(z1 - z0, length, flight_cap=FLIGHT_RISE_H * h,
                          landing=LANDING_H * h)
    else:
        plan = stair_plan(z1 - z0, length)
    base = dict(plan=plan, carry=carry, along_x=along_x, start=ends[0],
                end=ends[1], from_z=z0, to_z=z1)
    if not plan.switchback and pit and height:
        # Step 304: a digging race's climb that fits one flight is a dug ramp.
        dug = _layout_dug_ramp(base, length, hw, carry, len(waypoints) - 1)
        if dug is not None:
            return dug
    if not plan.switchback:
        k = plan.flights
        runs = [n * plan.tread for n in plan.flight_counts]
        gap = plan.landing if k > 1 else 0.0
        fa = (length - (sum(runs) + (k - 1) * gap)) / 2
        zk = flight_levels(plan, z0, z1)
        prof = [(0.0, z0)]
        s = fa
        for i in range(k):
            prof += [(s, zk[i]), (s + runs[i], zk[i + 1])]
            s += runs[i] + gap
        prof.append((length, z1))
        return StairLayout(lane=2 * hw, path=(ends[0], ends[1]),
                           profile=tuple(prof), **base)
    if not (height and divider):
        well = "walled"
    lane, wall = stair_walls(hw, length, height if divider else None, well)
    # Step 140: lanes under stock's p50 but no narrower than its narrowest fold,
    # with no wall (``narrow``): the layout takes such a stair only where no
    # route holds wider lanes (``_shape``), rather than drop it.
    narrow = lane < wide_lane(hw, height) - 1e-9
    if lane < least_lane(hw, height) - 1e-9:
        # No room for two lanes as wide as stock's narrowest: the hand-count
        # stair stretched over the leg, whatever its flights would have been
        # (no landing fits either). The layout keeps no such stair
        # (``_make_shape``).
        base["plan"] = stair_plan(z1 - z0, length)
        return StairLayout(lane=lane, path=(ends[0], ends[1]), cramped=True,
                           profile=((0.0, z0), (length, z1)), **base)

    d = 1.0 if ue > us else -1.0
    f = plan.flights
    # A tower (step 118) where its flights clear each other's headroom: one
    # flight's run deep between a near and a far turning landing, each as deep
    # as a landing and the lane. Else lane 1 takes the first half of the
    # flights out (the odd one), lane 2 the rest back, a landing between each
    # in a lane. Two flights: the far landing is a lane deep (as before step
    # 38); more: at least a landing.
    tower = bool(height) and tower_clears(plan, height)
    stagger = 0.0
    if bool(height) and not tower and tower_clears(plan, height, stagger=True):
        tower, stagger = True, (f // 2 - 1) * plan.tread      # a short tower
    # The route's other legs (bend squares included) and the rooms: the
    # stairwell keeps off them where it can.
    legs = []
    for k in range(len(waypoints) - 1):
        if k == carry:
            continue
        (ax, ay), (bx, by) = waypoints[k], waypoints[k + 1]
        legs.append((min(ax, bx) - hw, min(ay, by) - hw,
                     max(ax, bx) + hw, max(ay, by) + hw))
    others = list(avoid) + legs

    def place(lane, wall):
        """(out, near, far, depth, best) of the stairwell for lanes ``lane`` wide
        split by a ``wall``: ``best`` the (overlap, placement, side, a1, rect)
        overlapping ``others`` least."""
        if tower:
            out, near = 1, max(lane, plan.landing)
            far = near
            depth = near + plan.flight_run + stagger + far
        else:
            out, near = (f + 1) // 2, 0.0
            far = lane if f == 2 else max(lane, plan.landing)
            depth = max(_lane_runs(plan, out)) + far
        best = None
        span = 2 * lane + wall
        for placement in ("start", "end"):
            a1 = us if placement == "start" else ue - d * span
            for side in (1, -1):
                ve = c + side * hw
                rect = _uv_rect(along_x, a1, a1 + d * span, ve, ve + side * depth)
                cost = sum(_overlap_area(rect, o) for o in others)
                if best is None or cost < best[0] - 1e-9:
                    best = (cost, placement, side, a1, rect)
        return out, near, far, depth, best

    out, near, far, depth, best = place(lane, wall)
    if wall > 0 and best[0] > 1e-9:
        # Step 140: where the dividing wall's longer stairwell overlaps a room or
        # the route's other legs, a stairwell of lanes side by side with no wall
        # (the user's "go without") is laid where it overlaps less, lanes no
        # narrower than stock's still.
        bare = min(2 * hw, length / 2)
        if bare >= wide_lane(hw, height) - 1e-9:
            alt = place(bare, 0.0)
            if alt[4][0] < best[0] - 1e-9:
                lane, wall = bare, 0.0
                out, near, far, depth, best = alt
    if pit and height:
        dug = _layout_pit(plan, base, along_x, us, ue, c, hw, length,
                          corridor_body_h(height), others, best[0], legs, height, waypoints,
                          bounds=bounds)
        if dug is not None:
            return dug
    spiral = None
    if height and plan.flights >= 2 and (best[0] > 1e-9 or spiral_pick(waypoints)):
        spiral = _layout_spiral(plan, base, along_x, us, ue, c, hw, length,
                                corridor_body_h(height), others, best[0], legs,
                                height=height)
        if spirals and spiral is not None:
            return spiral
    if not spirals and spiral is not None and best[0] > 1e-9:
        # A water column where no Switchback's stairwell stands clear, so the layout planned
        # a spiral for the room it has (step 136): the column builds only its dry shaft, the
        # two lanes ``shafts.SHAFT_LANES`` deep (``shafts.shaft_rect``), so its stairwell is
        # that, at the end and side that overlap least (``_choose_shafts`` then asks it
        # clear). Where no spiral fitted, the layout planned this Switchback: it stays.
        from .shafts import SHAFT_LANES
        sdepth = min(depth, SHAFT_LANES * lane)
        best = None
        for placement in ("start", "end"):
            a1 = us if placement == "start" else ue - 2 * d * lane
            for side in (1, -1):
                ve = c + side * hw
                rect = _uv_rect(along_x, a1, a1 + 2 * d * lane, ve, ve + side * sdepth)
                cost = sum(_overlap_area(rect, o) for o in others)
                if best is None or cost < best[0] - 1e-9:
                    best = (cost, placement, side, a1, rect)
    _, placement, side, a1, rect = best
    lay = StairLayout(lane=lane, side=side, placement=placement,
                      stairwell=rect, out=out, far=far, tower=tower,
                      near=near, stagger=stagger, divider=wall, narrow=narrow,
                      well=well, **base)
    path, profile = _fold_walk(lay, hw)
    lay = replace(lay, path=path, profile=profile)
    # The well's gaps are drawn once, for its fall and its partly open well both
    # (step 379: the seat's counts drew them twice a stair).
    gaps = well_gaps(lay, hw, height) if well == "open" else None
    if well == "open" and well_drop(lay, hw, height, gaps) > SAFE_FALL + 1e-9:
        # Step 225: an open well whose fall would hurt opens only over the floor
        # pairs within ``SAFE_FALL`` and rails the rest, where that is most of
        # its opening (stock's class is the one most of a well's edge takes).
        part = _part_open(lay, hw, height, gaps)
        if part is not None:
            return part
        # Step 193: else it is closed, walled or railed at stock's share
        # between the two (``closed_well_pick``).
        return _layout_stair(waypoints, axes, carry, from_z, to_z, hw, avoid,
                             height=height, spirals=spirals, divider=divider,
                             well=closed_well_pick(waypoints), pit=pit, bounds=bounds)
    return lay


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


def tower_pieces(lay: StairLayout):
    """A tower's floors in walk order, in its leg's frame: ``t`` is the depth
    from the leg's edge into the stairwell; lane 1 is ``1``, lane 2 ``2``,
    both lanes ``3``. Each is ``("level", lanes, t0, t1, z, end)``, ``end``
    the stairwell's ``"near"`` or ``"far"`` wall it stands against (else
    None), or ``("flight", lane, t, way, z, n)``: ``n`` risers from ``z``,
    starting at depth ``t`` and walking ``way`` (+1 away from the leg). Lane
    1's near stretch is the way in at from_z, lane 2's the way out at to_z;
    a flight shorter than the longest runs on level to its landing, and a
    short tower's flight starting past its landing's edge (``tower_starts``)
    is reached level from it."""
    plan, T = lay.plan, lay.plan.tread
    near, far = lay.near, lay.far
    back = near + plan.flight_run + lay.stagger     # the far landing's edge
    zk = flight_levels(plan, lay.from_z, lay.to_z)
    f = plan.flights
    starts = tower_starts(lay)
    out = [("level", 1, 0.0, starts[0], zk[0], None)]
    for i, n in enumerate(plan.flight_counts):
        a = starts[i]
        if i % 2 == 0:                 # out in lane 1, from the near landing
            if i and a > near + 1e-9:
                out.append(("level", 1, near, a, zk[i], None))
            out.append(("flight", 1, a, 1, zk[i], n))
            if a + n * T < back - 1e-9:
                out.append(("level", 1, a + n * T, back, zk[i + 1], None))
            out.append(("level", 3, back, back + far, zk[i + 1], "far"))
        else:                          # back in lane 2, from the far landing
            if a < back - 1e-9:
                out.append(("level", 2, a, back, zk[i], None))
            out.append(("flight", 2, a, -1, zk[i], n))
            if a - n * T > near + 1e-9:
                out.append(("level", 2, near, a - n * T, zk[i + 1], None))
            if i < f - 1:
                out.append(("level", 3, 0.0, near, zk[i + 1], "near"))
    out.append(("level", 2, 0.0, near, zk[-1], None))
    return out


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


def spiral_outer(lay: StairLayout, phi: float):
    """World XY where the ray at ``phi`` meets the stairwell's square."""
    t = lay.half / max(abs(math.cos(phi)), abs(math.sin(phi)))
    return spiral_point(lay, phi, t)


def spiral_lid(lay: StairLayout, height: float):
    """A spiral's ceiling (step 117, S-117-Req-3): ``lid(phi)`` is its height
    at angle ``phi`` on the stair, ``lid(phi, exit_=True)`` on the level
    doorways (the entry before the first tread, the exit after the last).
    The lid is smooth over the stair, not stepped with its treads: at each
    change of floor height it is ``height`` over the higher of the two floors,
    and between those it slopes evenly, so it is never under ``height`` over
    any tread (a landing and the tread after it are one level stretch). The
    doorways' lids are level, ``height`` over their floors, and meet the
    stair's flush (walked down, the last tread is flush with the exit: step
    131); where one stands under the stair's, a lintel closes the gap."""
    raw, _ = spiral_steps(lay, raw_only=True)
    phis, cs = _lid_knots(lay, height, raw)
    z0, z1 = lay.from_z, lay.to_z
    first = _spiral_opening(lay.lane, lay.half)

    def lid(phi: float, exit_: bool = False) -> float:
        if exit_:
            return (z0 if phi <= first + 1e-9 else z1) + height
        if phi <= phis[0]:
            return cs[0]
        i = bisect.bisect_left(ends, phi, 1)
        if i >= len(phis):
            return cs[-1]
        span = phis[i] - phis[i - 1]
        t = (phi - phis[i - 1]) / span if span > 1e-12 else 1.0
        return cs[i - 1] + (cs[i] - cs[i - 1]) * min(1.0, max(0.0, t))

    ends = [p + 1e-12 for p in phis]
    return lid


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
#: The race home whose races dig (the ``[races]`` table's theme).
PIT_HOME = "warren"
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


def digging_races() -> frozenset:
    """The races that dig (step 218): those whose home theme is a warren
    (``PIT_HOME``) in the ``[races]`` table of ``rules/topology/themes.toml``."""
    return _digging_races()


@lru_cache(maxsize=1)
def _digging_races() -> frozenset:
    from .layout_engine import RULES_DIR
    from .topology.ruleset import load_theme_map
    races = load_theme_map(RULES_DIR / "themes.toml").races
    return frozenset(r for r, home in races.items() if home == PIT_HOME)


def digs(race: str) -> bool:
    """Does ``race`` dig its climbs as pit ramps (``digging_races``)?"""
    return (race or "").lower() in digging_races()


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
    from .routing import DOOR_INSET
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


# ---------------------------------------------------------------------------
# Bridges (verticality step 7 task 11, Requirement 3.4)
# ---------------------------------------------------------------------------
#
# A Bridge is a corridor between two rooms on one Level that crosses a lower
# room's footprint; ``CorridorSpec.bridge`` names that room. The deck runs at
# the corridor's own height, ABOVE the lower room's ceiling: a stacked layout
# keeps the Slab between every upper floor and every lower ceiling, so the
# deck always fits and the lower room keeps its height (nothing of it changes
# but its ceiling). The lower room's ceiling is cut open in a slot under the
# deck and ``margin`` either side of it, so the void reads from both levels:
# from below, a slot in the roof with the deck across it; from the deck, a
# drop past the rails into the room. The slot is a shaft up to the corridor's
# ceiling: side walls ``margin`` off the deck from the lower ceiling to the
# corridor's ceiling, the corridor's ceiling spanning the shaft, and each end
# closed down to the lower ceiling round the deck (where the corridor goes on
# past the room's wall, round the tube's opening; at a doorway, back to back
# with the room's wall). The deck is a slab DECK_THICKNESS thick with a low
# wall (rail) on each edge, RAIL_SHARE of the corridor's height (the corridor
# is 2.5 H tall, so 0.6 H) and never under RAIL_MIN (over the walk agent's
# 3 u step-up, so the walk can't step onto a rail). Falling past a rail lands
# in the room below, which the gate requires reachable on foot anyway.

#: The deck slab's thickness (its underside is the lower room's view of it).
DECK_THICKNESS = 2.0
#: A rail's height as a share of the corridor's height, and its least height.
RAIL_SHARE = 0.24
RAIL_MIN = 3.5
#: The lower room's ceiling kept either side of the slot, in corridor
#: half-widths; the slot's margin either side of the deck is one half-width,
#: never less than MIN_MARGIN of one (else no bridge).
LEDGE = 0.5
MIN_MARGIN = 0.5


@dataclass(frozen=True)
class BridgeLayout:
    """Where a Bridge's deck and slot sit (``bridge_layout``).

    The deck is leg ``leg`` of the corridor's route (along X when
    ``along_x``, on the cross line ``cross``) between ``s0`` and ``s1``
    along that axis (s0 < s1): the stretch over the bridged ``room``. Its
    floor is ``z0`` at s0 and ``z1`` at s1 (linear: a ramp's slope goes
    through). ``ends`` says what closes each end: ``"wall"`` (the room's
    wall, the corridor going on past it) or ``"door"`` (the doorway of the
    room the corridor ends in). ``ceiling`` is the bridged room's ceiling,
    ``margin`` the open slot either side of the deck, ``rail`` the rails'
    height and ``top`` the shaft's highest point (the corridor's ceiling).
    """
    room: str
    leg: int
    along_x: bool
    cross: float
    s0: float
    s1: float
    z0: float
    z1: float
    hw: float
    margin: float
    ceiling: float
    ends: Tuple[str, str]
    rail: float
    top: float
    #: The leg's floor (step 260): ``(pa, za, pb, zb)``, ``za`` up to ``pa`` along the leg's
    #: axis, ``zb`` from ``pb`` on, linear between. A door end's ``p`` is its room's wall
    #: plane, so the leg is flat from the door point to the plane, as a ramp's
    #: (``_add_straight_leg``, step 256); any other end's is the leg's end.
    slope: Tuple[float, float, float, float] = (0.0, 0.0, 1.0, 0.0)

    def leg_z(self, u: float) -> float:
        """The leg's floor height at ``u`` along its axis (``slope``)."""
        pa, za, pb, zb = self.slope
        if abs(pb - pa) <= 1e-9:
            return za
        return za + (zb - za) * min(max((u - pa) / (pb - pa), 0.0), 1.0)

    def share(self, ends) -> Tuple[float, float]:
        """``slope`` as shares of the leg from ``ends[0]`` to ``ends[1]`` (as
        ``slope_share``)."""
        (x0, y0), (x1, y1) = ends
        u0, u1 = (x0, x1) if self.along_x else (y0, y1)
        pa, _za, pb, _zb = self.slope
        if abs(u1 - u0) < 1e-9:
            return 0.0, 1.0
        fa, fb = sorted(((pa - u0) / (u1 - u0), (pb - u0) / (u1 - u0)))
        return (fa, fb) if fb - fa > 1e-6 else (0.0, 1.0)

    @property
    def slot(self) -> Tuple[float, float, float, float]:
        """The opening cut in the room's ceiling, (x0, y0, x1, y1)."""
        w = self.hw + self.margin
        return _uv_rect(self.along_x, self.s0, self.s1, self.cross - w, self.cross + w)

    def z_at(self, s: float) -> float:
        """The deck's floor height at ``s`` along the leg."""
        if self.s1 - self.s0 <= 1e-9:
            return self.z0
        return self.z0 + (self.z1 - self.z0) * (s - self.s0) / (self.s1 - self.s0)


def bridge_layout(cor: CorridorSpec, rooms) -> Optional[BridgeLayout]:
    """The Bridge ``cor`` makes over the room ``cor.bridge`` names, or None
    when it can't make one: not a bridge, a stair (``steps`` != 0), the room
    missing or one of its own, a route that doesn't cross the room on exactly
    one leg (or turns inside it), a slot that doesn't fit (``MIN_MARGIN``
    within the room's ``LEDGE``, and at a doorway within that room's wall), a
    deck shorter than it is wide, or a deck less than the Slab over the
    room's ceiling. ``rooms`` maps room id
    to RoomSpec, as for ``corridor_route``. The builder builds from it and
    the layout plans with it, so the two agree."""
    if not cor.bridge or cor.steps != 0 or cor.bridge in (cor.from_room, cor.to_room):
        return None
    room = rooms.get(cor.bridge)
    if room is None:
        return None
    from .topology.embed import SLAB
    route = corridor_route(cor, rooms)
    wps = list(route.waypoints)
    axes = list(route.axes)
    zs, _carry = MeshBuilder._waypoint_zs(wps, None if route.carry < 0 else route.carry,
                                          cor.from_z, cor.to_z)
    hw = cor.width / 2
    (rx0, ry0, _), (rx1, ry1, _) = room.bounds
    fp = (rx0, ry0, rx1, ry1)
    for i in range(1, len(wps) - 1):
        if _overlap_area(MeshBuilder._bend_square(wps, i, hw), fp) > 0:
            return None
    hits = []
    for k in range(len(wps) - 1):
        ends = MeshBuilder._leg_ends(wps, k, hw, zs)
        if ends is None:
            continue
        (ax, ay), (bx, by) = ends
        if axes[k]:
            rect = (min(ax, bx), ay - hw, max(ax, bx), ay + hw)
        else:
            rect = (ax - hw, min(ay, by), ax + hw, max(ay, by))
        if _overlap_area(rect, fp) > 0:
            hits.append((k, ends))
    if len(hits) != 1:
        return None
    k, ((ax, ay), (bx, by)) = hits[0]
    along_x = axes[k]
    ua, ub = (ax, bx) if along_x else (ay, by)
    c = ay if along_x else ax
    h_lo, h_hi = (rx0, rx1) if along_x else (ry0, ry1)
    c_lo, c_hi = (ry0, ry1) if along_x else (rx0, rx1)
    lo, hi = min(ua, ub), max(ua, ub)
    s0, s1 = max(lo, h_lo), min(hi, h_hi)

    # The leg's slope (step 260): from a door end's wall plane, not its door point
    # (``_wall_point``'s inset inside the room), as a ramp's (step 256), so the deck meets
    # the room's floor at a doorway; the grade caps (``layout.slope_run``) measure that run.
    pa, pb = ua, ub
    for wp, u, other in ((k, ua, ub), (k + 1, ub, ua)):
        if wp not in (0, len(wps) - 1):
            continue
        end = rooms.get(cor.from_room if wp == 0 else cor.to_room)
        if end is None:
            continue
        (ex0, ey0, _), (ex1, ey1, _) = end.bounds
        e_lo, e_hi = (ex0, ex1) if along_x else (ey0, ey1)
        plane = e_hi if other > u else e_lo
        if 0.0 < (plane - u) * (1.0 if other > u else -1.0) <= DOOR_TRIM_REACH:
            if wp == k:
                pa = plane
            else:
                pb = plane
    if (pb - pa) * (ub - ua) <= 1e-9:
        pa, pb = ua, ub
    slope = (pa, zs[k], pb, zs[k + 1])

    def z_leg(u):
        if abs(pb - pa) <= 1e-9:
            return zs[k]
        return zs[k] + (zs[k + 1] - zs[k]) * min(max((u - pa) / (pb - pa), 0.0), 1.0)

    margin = min(hw, (c - hw) - (c_lo + LEDGE * hw), (c_hi - LEDGE * hw) - (c + hw))
    end_kind = []
    for low, s, past in ((True, s0, h_lo > lo + 1e-6), (False, s1, h_hi < hi - 1e-6)):
        if past:
            end_kind.append("wall")
            continue
        # The deck ends at the leg's own end there: a doorway, or no bridge.
        wp = k if abs(s - ua) <= 1e-6 else k + 1
        if wp not in (0, len(wps) - 1):
            return None
        door = rooms.get(cor.from_room if wp == 0 else cor.to_room)
        if door is None:
            return None
        (dx0, dy0, _), (dx1, dy1, _) = door.bounds
        d_lo, d_hi = (dy0, dy1) if along_x else (dx0, dx1)
        margin = min(margin, (c - hw) - d_lo, d_hi - (c + hw))
        # The doorway sits a little inside its room's wall: the slot starts
        # at the wall, so the room's own floor stays whole.
        a_lo, a_hi = (dx0, dx1) if along_x else (dy0, dy1)
        if low:
            s0 = max(s0, a_hi)
        else:
            s1 = min(s1, a_lo)
        end_kind.append("door")
    if margin < MIN_MARGIN * hw - 1e-9 or s1 - s0 < 2 * hw - 1e-9:
        return None
    z0, z1 = z_leg(s0), z_leg(s1)
    ceiling = room.floor_z + room.height
    if min(z0, z1) - ceiling < SLAB - 1e-6:
        return None
    rail = min(max(RAIL_MIN, RAIL_SHARE * cor.height), cor.height / 2)
    return BridgeLayout(room=room.id, leg=k, along_x=along_x, cross=c, s0=s0, s1=s1,
                        z0=z0, z1=z1, hw=hw, margin=margin, ceiling=ceiling,
                        ends=(end_kind[0], end_kind[1]), rail=rail,
                        top=max(z0, z1) + cor.height, slope=slope)


def _bridge_slots(room: RoomSpec, spec: ZoneSpec):
    """The slots Bridges cut in ``room``'s ceiling (none for every room no
    corridor bridges, so those build exactly as before)."""
    bridging = [c for c in spec.corridors if c.bridge == room.id]
    if not bridging:
        return []
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for c in bridging:
        bl = bridge_layout(c, rooms)
        if bl is not None:
            out.append(bl.slot)
    return out


def _ceiling_cells(x0, y0, x1, y1, holes):
    """The rectangle (x0, y0, x1, y1) less the ``holes``, as grid cells."""
    xs = sorted({x0, x1, *(min(x1, max(x0, v)) for h in holes for v in (h[0], h[2]))})
    ys = sorted({y0, y1, *(min(y1, max(y0, v)) for h in holes for v in (h[1], h[3]))})
    out = []
    for xa, xb in zip(xs, xs[1:]):
        for ya, yb in zip(ys, ys[1:]):
            mx, my = (xa + xb) / 2, (ya + yb) / 2
            if any(h[0] < mx < h[2] and h[1] < my < h[3] for h in holes):
                continue
            out.append((xa, ya, xb, yb))
    return out


# ---------------------------------------------------------------------------
# Mesh builder
# ---------------------------------------------------------------------------

# UV units per world unit when a material has no texel_density: one texture
# repeat per 100 u (the box backend's scale before interesting textures).
#: How near a covered floor's cut line a face's corner counts as on it (S-327): the layout
#: rounds some wall and door corners to 0.001 u, so a cover's line a hair off one (a giant's
#: 74.5 u tile grid, raced graph 16 seed 2005 room_3) cut slivers that left an open seam.
COVER_CUT_EPS = 2e-3
#: A fade's blend material's shine (S-338), as every stock blend sets it (``e_fShininess0``;
#: ``wilderness.build.BLEND_SHININESS``).
BLEND_SHININESS = 12.0
#: A fade's grid is refined where its weight changes fast (S-343, the user at 338.2: "there
#: still seems to be some banding"): the blend is linear along each edge, so a fast change on
#: the 6 u grid shows as bands at its lines. An edge of a faded face whose two ends' weights
#: differ by more than ``FADE_STEP`` is halved (its two faces alike, so no T-junction), up to
#: ``FADE_ROUNDS`` times, no edge shorter than ``FADE_MIN`` u.
FADE_STEP = 0.1
FADE_ROUNDS = 3
FADE_MIN = 1.0
#: A laid tile floor's lip where it ends against a natural floor at a door (S-343, the user at
#: 338.2: "could we just add a slight lip to the floor to indicate where the tiled floor ends
#: and the dirt floor begins?"): the tiles' edge raised ``LIP_H`` u over ``LIP_TOP`` u across
#: the door, bevelled up and down over ``LIP_BEVEL`` u (a 27 degree slope, under the walk
#: agent's 40), running ``LIP_OVER`` u past the opening each side. It is the floor itself, cut
#: and lifted, so it stays closed and walkable; its top shows the bare tiles.
LIP_H = 0.35
LIP_BEVEL = 0.7
LIP_TOP = 1.5
LIP_OVER = 1.0
#: A ``.ter`` version 3 vertex's colour where the mesh carries a blend: stock terrain's
#: neutral grey (``wilderness.build.NEUTRAL_COLOR``).
NEUTRAL_COLOR = 0xFF808080
DEFAULT_UV_SCALE = 0.01
SEAM_END = 0.5      # a Seam stands at least this far from either end of its leg (u)
OPENING_INTO_WALL = 0.5     # a frame's or breach's pieces reach this far past the corridor's walls (u)
#: A breach's broken opening (S-314-Req-2): where its rim at the door it broke through stands
#: (u): its face toward the room a little short of the wall plane (a range: each piece its
#: own; never in the room, where it would stand across a throat or a prop's place), its back
#: in the passage, past each end of the door behind the wall, and over the door's head into
#: the wall above it.
BREACH_RIM_IN = (-0.6, -0.05)
BREACH_RIM_OUT = 2.0
BREACH_RIM_BEHIND = 2.0
BREACH_RIM_OVER = 6.0
#: A breach's broken hole (S-336-Req-1, the user at 314: "still a clean square cut"): the
#: host's wall is broken, not cut, so its brick ends on a ragged line round the hole, from
#: ``BREACH_RIM_BEHIND`` past each end of the door and ``BREACH_RIM_OVER`` over its head to
#: as far in as the gate's clear way allows, through a broken thickness of ``BREACH_BRICK``
#: (u); the intruder's rock stands behind it, ragged on its own line. A broken outline's
#: points stand ``BREACH_JAG`` apart (u) along it, and its back strays from its front by up
#: to ``BREACH_SLANT`` (u), so no face through it is square to the wall.
BREACH_BRICK = (0.8, 1.4)
BREACH_JAG = (1.2, 3.0)
BREACH_SLANT = 0.8
BREACH_WANDER = 0.35
#: How far behind the wall plane the rock stands where the brick broke back (u): a shallow
#: step, so the passage's ceiling and walls, which run to the plane, show no ledge in it.
BREACH_SET_BACK = 0.1
#: Where brick stands into the hole, how far short of the rock behind it it stops (u).
BREACH_BACKED = 0.4
#: Where brick may break back past the door's edge it stands at least this high over the
#: floor (u): below it the room's floor ends at the wall plane, so a break there would open
#: a slot under the wall.
BREACH_SILL = 1.5
BREACH_LEDGE = 0.5       # a broken side stands in no more than this per u of height under it
BREACH_SNAP = 1e-3       # a wall corner this near (u) a broken wall's cut line is on it
BREACH_BESIDE = 2.0      # a wall within this far (u) past a door's end stands beside it
#: The rubble spilled at a breach's foot (S-336-Req-1): how many lumps, how far back into the
#: passage they lie (u) and how far they keep off the wall plane and the passage's walls
#: (u), how wide each is, and how high the tallest stands (u): low, so the way through stays
#: walkable.
BREACH_SPILL_LUMPS = (8, 12)
BREACH_SPILL_OUT = 4.0
BREACH_SPILL_GAP = 0.2
BREACH_SPILL_SIZE = (2.4, 4.4)
BREACH_SPILL_HIGH = (0.5, 1.4)
BREACH_SPILL_SLOPE = 0.7     # a lump's rise over its run at most (35 degrees: under the walk gate's 40)
BREACH_HEAD_MARGIN = 0.5     # what hanging rock leaves over the gate's headroom (u)


def breach_outline(c0: float, c1: float, z_bot: float, top: float, ins, outs, rng: random.Random,
                   sill: Optional[float] = None) -> Tuple[List[Tuple[float, float]], int]:
    """A broken hole's outline (S-336-Req-1) round the cut ``c0..c1`` along the wall, ``top``
    its head, as ``(along, z)`` points, and how many stand on each side: from ``z_bot`` up
    the high end, its corner, across the head, the low corner, down the low end. Each point
    stands its own distance off the cut, in by up to ``ins`` and out by up to ``outs``
    (``(low end, head, high end)``, u), so the outline holds the clear way (``c0 + ins[0]``
    to ``c1 - ins[2]`` across, up to ``top - ins[1]``) and stays within ``outs`` of the cut.
    A corner is broken across (its point off both edges), never square. Each point's share of
    its edge's range wanders from the last one's (``BREACH_WANDER``), so the break runs on in
    lumps, not spikes, turning back off either end of its range. Below ``sill`` (a height) no
    point stands out past the cut's ends."""
    in_l, in_t, in_r = ins
    out_l, out_t, out_r = outs
    share = [rng.uniform(0.3, 1.0)]

    def off(inn: float, out: float) -> float:
        """How far in (out, below 0) the next point stands: its share of ``-out..inn``."""
        # Reflected, not clamped, at the range's ends: a clamped walk sticks at one end and
        # lays a level run of points there (a lintel at the full drop).
        s = share[0] + rng.uniform(-BREACH_WANDER, BREACH_WANDER)
        share[0] = -s if s < 0.0 else (2.0 - s if s > 1.0 else s)
        return -out + share[0] * (inn + out)

    def side(edge: float, sign: float, inn: float, out: float, z: float) -> float:
        return edge - sign * off(inn, out if sill is None or z >= sill else 0.0)

    zs, z = [], z_bot
    while z < top - in_t - 1e-3:
        zs.append(z)
        z += rng.uniform(*BREACH_JAG)
    # The low end's points at heights of their own, in the same order.
    low = zs[:1]
    for z, nxt in zip(zs[1:], zs[2:] + [top - in_t]):
        low.append(min(max(z + rng.uniform(-0.4, 0.4) * BREACH_JAG[0], low[-1] + 0.05),
                       max(nxt - 0.05, low[-1] + 0.05)))
    # The head's points stand a jag at least in from each end, so the break by a corner is
    # no narrower than a jag (a sliver there stood as a thin post of brick, S-336).
    vs, v = [], c1 - in_r - rng.uniform(1.0, 1.5) * BREACH_JAG[0]
    # A head with no room to break either way (no headroom to spare) stays the cut's.
    while v > c0 + in_l + BREACH_JAG[0] and max(in_t, out_t) >= 1.0:
        vs.append(v)
        v -= rng.uniform(*BREACH_JAG)
    pts = [(side(c1, 1.0, in_r, out_r, z), z) for z in zs]
    pts.append((c1 - max(off(in_r, out_r), 0.3 * (in_r - out_r)), top - max(off(in_t, out_t), 0.3 * (in_t - out_t))))
    pts += [(v, top - off(in_t, out_t)) for v in vs]
    pts.append((c0 + max(off(in_l, out_l), 0.3 * (in_l - out_l)), top - max(off(in_t, out_t), 0.3 * (in_t - out_t))))
    pts += [(side(c0, -1.0, in_l, out_l, z), z) for z in reversed(low)]
    return pts, len(zs)


def breach_slant(front: List[Tuple[float, float]], m: int, c0: float, c1: float, top: float,
                 ins, outs, rng: random.Random, sill: Optional[float] = None) -> List[Tuple[float, float]]:
    """*front*'s outline (:func:`breach_outline`, ``m`` points a side) as it stands at the
    back of its piece: each side's and the head's points moved off it by up to
    ``BREACH_SLANT`` (u) across their edge, kept within the same bounds, so the face through
    the piece slants; its corners stay."""
    in_l, in_t, in_r = ins
    out_l, out_t, out_r = outs
    n = len(front)
    out = []
    for k, (v, z) in enumerate(front):
        s = rng.uniform(-BREACH_SLANT, BREACH_SLANT)
        if k < m:
            hi = out_r if sill is None or z >= sill else 0.0
            v = min(max(v + s, c1 - in_r), c1 + hi)
        elif n - m <= k:
            hi = out_l if sill is None or z >= sill else 0.0
            v = min(max(v + s, c0 - hi), c0 + in_l)
        elif m < k < n - m - 1:
            z = min(max(z + s, top - in_t), top + out_t)
        out.append((v, z))
    return out


def breach_backed(pts: List[Tuple[float, float]], m: int, c0: float, c1: float, top: float, rocks,
                  margin: float = BREACH_BACKED) -> List[Tuple[float, float]]:
    """The broken brick's outline *pts* (:func:`breach_outline`, ``m`` points a side) where it
    stands into the door only as far as the rock behind it does, less ``margin`` (u): each
    side's point no farther in than the least the rock outlines in *rocks* (``(points, m)``
    each) stand in at its height, each head point no lower than they hang at its place
    along, each corner not in at all, and no point past the cut's ends. So no brick stands in
    the hole on its own."""
    def across(z: float, pts_r, m_r, high: bool) -> float:
        side = pts_r[:m_r + 1] if high else pts_r[len(pts_r) - m_r - 1:][::-1]
        zs, vs = [p[1] for p in side], [p[0] for p in side]
        if z <= zs[0]:
            return vs[0]
        for (za, va), (zb, vb) in zip(zip(zs, vs), zip(zs[1:], vs[1:])):
            if za <= z <= zb:
                return va + (vb - va) * (z - za) / max(zb - za, 1e-9)
        return vs[-1]

    def down(v: float, pts_r, m_r) -> float:
        head = pts_r[m_r:len(pts_r) - m_r][::-1]           # low corner first, by along
        if v <= head[0][0]:
            return head[0][1]
        for (va, za), (vb, zb) in zip(head, head[1:]):
            if va <= v <= vb:
                return za + (zb - za) * (v - va) / max(vb - va, 1e-9)
        return head[-1][1]

    n = len(pts)
    out = []
    for k, (v, z) in enumerate(pts):
        if k < m:
            # Never past the cut's end: brick backed off rock that stands barely in would
            # stand out over the wall beside the door, a sliver with open edges (S-336).
            v = min(max(v, max(across(z, p, mr, True) for p, mr in rocks) + margin), c1)
        elif n - m <= k:
            v = max(min(v, min(across(z, p, mr, False) for p, mr in rocks) - margin), c0)
        elif k == m:
            v, z = max(v, c1), max(z, top)
        elif k == n - m - 1:
            v, z = min(v, c0), max(z, top)
        else:
            z = max(z, max(down(v, p, mr) for p, mr in rocks) + margin)
        out.append((v, z))
    return out


def breach_no_ledge(pts: List[Tuple[float, float]], m: int, slope: float = BREACH_LEDGE) -> List[Tuple[float, float]]:
    """*pts* (:func:`breach_outline`, ``m`` points a side) with no side's point standing in
    past the one over it by more than ``slope`` times the height between them: each lower
    point moved out to that, so no face round the hole looks up as a ledge (a floor of the
    break's material beside a door's floor, S-301's sill check). An overhang stays."""
    out = list(pts)
    n = len(out)
    for k in range(m - 2, -1, -1):                       # the high side, top down
        (v, z), (v1, z1) = out[k], out[k + 1]
        out[k] = (max(v, v1 - slope * (z1 - z)), z)
    for k in range(n - m + 1, n):                        # the low side, top down
        (v, z), (v1, z1) = out[k], out[k - 1]
        out[k] = (min(v, v1 + slope * (z1 - z)), z)
    return out


def _ring_triangles(pts: List[Tuple[float, float]], m: int, box) -> List[Tuple[Tuple[float, float], ...]]:
    """The triangles (``(along, z)``) covering ``box`` (``(a0, a1, z0, z1)``) but for the hole
    inside the outline *pts* (:func:`breach_outline`, ``m`` points a side). Each point pairs
    with the box's edge straight out from the cut's edge it stands by (a side's point level
    with it, a head's point over it, a corner's the box's corner), so each pair of points and
    their partners bound a trapezoid; below the outline's ends the box runs to its foot."""
    a0, a1, z0, z1 = box
    n = len(pts)
    partners = []
    for k, (v, z) in enumerate(pts):
        if k < m:
            partners.append((a1, z))
        elif k == m:
            partners.append((a1, z1))
        elif k < n - m - 1:
            partners.append((v, z1))
        elif k == n - m - 1:
            partners.append((a0, z1))
        else:
            partners.append((a0, z))

    def area(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])

    tris = []
    for k in range(n - 1):
        q0, q1, p1, p0 = partners[k], partners[k + 1], pts[k + 1], pts[k]
        quad = [q0, q1, p1, p0]
        whole = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(quad, quad[1:] + quad[:1]))
        sign = 1.0 if whole >= 0 else -1.0
        for split in (((q0, q1, p1), (q0, p1, p0)), ((q0, q1, p0), (q1, p1, p0))):
            if all(sign * area(*t) >= -1e-9 for t in split):
                tris.extend(t for t in split if abs(area(*t)) > 1e-6)
                break
    for p, q in ((pts[0], partners[0]), (pts[-1], partners[-1])):
        if p[1] > z0 + 1e-6:
            for t in (((p[0], z0), (q[0], z0), q), ((p[0], z0), q, p)):
                if abs(area(*t)) > 1e-6:
                    tris.append(t)
    return tris


def _det3(m) -> float:
    (a, b, c), (d, e, f), (g, h, i) = m
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def _clip_keep(vs, f):
    """The part of the convex polygon *vs* (``Vertex`` corners, in order) where the linear
    function ``f(vertex)`` is at least 0, as its corners in order; a cut corner takes its
    edge's lerped position, normal and UVs (S-453, ``_band_walls``). Empty when none of it is."""
    # A corner within ``eps`` of the line counts as on it, so no cut lands a hair from a
    # corner (a sliver the walk gate's 0.01 u rounding folds into an edge with one face).
    eps = 2e-3
    out = []
    for k, a in enumerate(vs):
        b = vs[(k + 1) % len(vs)]
        fa, fb = f(a), f(b)
        fa = 0.0 if abs(fa) < eps else fa
        fb = 0.0 if abs(fb) < eps else fb
        if fa >= 0:
            out.append(a)
        if (fa > 0 and fb < 0) or (fa < 0 and fb > 0):
            t = fa / (fa - fb)
            lerp = lambda p, q: p + (q - p) * t     # noqa: E731
            out.append(replace(a, x=lerp(a.x, b.x), y=lerp(a.y, b.y), z=lerp(a.z, b.z),
                               u=lerp(a.u, b.u), v=lerp(a.v, b.v),
                               su=lerp(a.su, b.su), sv=lerp(a.sv, b.sv)))
    # Drop corners that repeat (a cut on a corner), so no sliver triangle is fanned.
    tidy = []
    for v in out:
        if not tidy or abs(v.x - tidy[-1].x) + abs(v.y - tidy[-1].y) + abs(v.z - tidy[-1].z) > 1e-3:
            tidy.append(v)
    if len(tidy) > 1 and abs(tidy[0].x - tidy[-1].x) + abs(tidy[0].y - tidy[-1].y) + abs(tidy[0].z - tidy[-1].z) <= 1e-3:
        tidy.pop()
    return tidy if len(tidy) >= 3 else []


def _clip_z(vs, lo: float, hi: float):
    """The part of the convex polygon *vs* between heights *lo* and *hi* (``_clip_keep``)."""
    out = list(vs)
    if not math.isinf(hi):
        out = _clip_keep(out, lambda v: hi - v.z) if out else out
    if not math.isinf(lo):
        out = _clip_keep(out, lambda v: v.z - lo) if out else out
    return out


def _courses_per_tile(name: str) -> int:
    """How many courses of blocks a block texture's tile holds (``brick``, ``dressed_stone``),
    the rows its joints run along; 0 for any other texture (S-453: a wall's base band stands
    on whole courses of the dungeon's brick)."""
    from generators.textures.painters import bond_layout
    from generators.textures.recipes import resolve
    rec = resolve(name)
    if rec is None or rec.family not in ("brick", "dressed_stone") or "block" not in rec.params:
        return 0
    bw, bh = rec.params["block"]
    bond = rec.params.get("bond") or "running"
    try:
        _, _, dy, _, _, _ = bond_layout(bond if isinstance(bond, str) else "running", bw, bh)
    except (KeyError, ValueError):
        return 0
    import numpy as np
    tops = np.unique(np.rint(np.arange(dy.shape[0]) - dy[:, 0] + 0.5).astype(int) % dy.shape[0])
    return int(len(tops))


def _clip_half(poly, k: int, at: float, sign: int):
    """*poly* (``(along, z)`` points) clipped to the side of ``coordinate k == at`` that
    ``sign`` points (1: at or above it, -1: at or below)."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        dp, dq = sign * (p[k] - at), sign * (q[k] - at)
        if dp >= 0:
            out.append(p)
        if (dp >= 0) != (dq >= 0):
            s = dp / (dp - dq)
            out.append((p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s))
    return out


def breach_rim_end(cor: CorridorSpec, spec: ZoneSpec) -> Optional[str]:
    """The end (``"from"`` or ``"to"``) of breach *cor* whose door it broke through, where its
    broken rim stands (S-314-Req-2): an intrusion's at its host (``transitions.breach_hosts``);
    another breach's at the door its line stands nearer (``transitions.draw_transition``
    stands it at the finer room's, or a drop's flush end)."""
    from .transitions import breach_hosts
    t = cor.transition
    if t is None:
        return None
    host = breach_hosts(spec).get(cor.id)
    if host is not None:
        end = "from" if cor.from_room == host else "to"
    else:
        (fx, fy), (tx, ty) = (cor.from_x, cor.from_y), (cor.to_x, cor.to_y)
        end = "from" if math.hypot(t.x - fx, t.y - fy) <= math.hypot(t.x - tx, t.y - ty) else "to"
    # A hidden wall in that door (step 329) keeps the host's hall whole: no broken rim.
    if end in hidden_ends(cor):
        return None
    return end


def breach_drop(cor: CorridorSpec, spec: ZoneSpec, sloped: bool = True) -> float:
    """How far rock may hang below a breach's head (u): the corridor's height less the
    headroom the walk gate asks of a Transition (``HEAD_H`` body heights of the race it was
    cut for, at least ``LEAST_HEAD``) and ``BREACH_HEAD_MARGIN``; on its line (*sloped*) less
    the rise a ramp's floor can make over the breach's depth too (half its depth at the
    steepest grade). Its rim at the host's door (not *sloped*) stands on the door's floor,
    which is flat but for a corridor that climbs: its ramp may start at the door, so the
    floor under the rim's rock rises as much as the steepest grade makes over the rim's
    reach into the passage (S-412: kobold seed 1's corr_13 left 9.96 u of 10)."""
    from .semantics import body_height, corridor_race
    from .transitions import HEAD_H, LEAST_HEAD, ROUTE_MAX_GRADE
    h = body_height(corridor_race(spec, cor))
    if sloped:
        rise = 0.5 * cor.transition.depth
    elif abs(cor.to_z - cor.from_z) > 0.01:
        rise = ROUTE_MAX_GRADE * (BREACH_SET_BACK + BREACH_RIM_OUT)
    else:
        rise = 0.0
    return max(cor.height - max(HEAD_H * h, LEAST_HEAD) - BREACH_HEAD_MARGIN - rise, 0.0)


# A corridor's end is cut at its door's wall plane (``_trim_door_ends``): the faces past it,
# within this reach (u; the end stands 2 u in, an angled run-out's corner deeper); a floor
# face only when it lies on the door's floor to this tolerance (u; step 252), a wall or
# ceiling face always (step 256).
DOOR_TRIM_REACH = 6.0
DOOR_TRIM_TOL = 0.01
DOOR_TRIM_EPS = 1e-6
DOOR_FIT_TOL = 0.01     # a route line's strip fits its door within this (u)
# A door sill (S-301): a strip of a built material this deep (u) on a corridor's floor at a
# door where its tile grid jumps, so the change sits on a laid edge. Stock trim strips across
# a built floor run 2-14 u (vexthal's vtrailtrim01 5-11 u, hohonora's hohtrim08 6.5-7 u).
DOOR_SILL_DEPTH = 8.0
SILL_GRADE = 0.5        # a sill face's corners lie within this grade of the door's floor (a ramp's)
SILL_SLACK = 0.5        # a sill face's middle lies this far past the opening's ends at most (u)
SILL_SNAP = 1.0         # a sill ends on a line of the floor's corners this near its depth (u)
SILL_MIN = 4.0          # a straight run out of the door shorter than this takes no sill (u)
ROUGH_SPACING = 16.0    # a rough corridor's walls bend about this often (u)
STEP_WIDTH = 14.0   # a dais's steps are this wide, or most of its side (u)
#: A wall's row band thinner than this (u) at a cut is no band (``MeshBuilder._edge_cut``):
#: its float32 UVs across it drift past 1e-6 a unit of the wall's scale (S-401).
WALL_BAND_MIN = 0.25
SOLID_CORNER = math.cos(math.radians(10.0))   # a Feature's side turning more starts its texture world-aligned
WALL_ROW = 14.0     # a shaped room's walls come in rows about this tall (the era's edge), to the nearest row


class MeshBuilder:
    """
    Accumulates geometry and resolves materials, then emits a TerFile.

    Vertices are deduplicated only implicitly (each quad adds its own 4 verts).
    This keeps the generator simple; the resulting mesh is still valid.
    """

    def __init__(self):
        self._reveals: Dict[tuple, Dict[str, object]] = {}   # (corridor, end): a framed door
        self.vertices: List[Vertex] = []
        self.polygons: List[Polygon] = []
        self._material_index: Dict[str, int] = {}
        self.materials: List[Material] = []
        self._uv_scale: Dict[int, float] = {}   # material index -> UV per world unit
        # Each breach's rock at the door it broke through (S-336), for the host's broken wall
        # (``add_breach_break``): corridor id -> (room, side, c0, c1, top, floor, reaches,
        # drop, the rock's outlines, points a side, its rng).
        self._breach_rims: Dict[str, tuple] = {}
        # Each room's rough passages' mouths (``room_mouths``), worked out once per build.
        self._mouth_cache: Dict[Tuple[int, str], Dict[Tuple[str, str], Tuple[float, ...]]] = {}
        # Each shaped room's straight wall edges on an axis plane, with its texture's run there
        # (``add_outline_room``), so a mouth closed on that plane (``_close_mouth``) carries the
        # room's run on: (axis, plane, inward) -> [(a, b, along, z lo, z hi)], ``a`` and ``b``
        # the edge's ends along the plane, ``along`` the run at ``a``.
        self._plane_runs: Dict[Tuple[int, float, float], List[Tuple[float, float, float, float, float]]] = {}

    # ------------------------------------------------------------------
    # Material resolution
    # ------------------------------------------------------------------

    def material_id(self, mat_spec: MaterialSpec) -> int:
        """Return the index for a material, registering it if new. A material
        with a ``texel_density`` (world units per repeat) maps its UVs at that
        scale; without one, at ``DEFAULT_UV_SCALE`` (100 u per repeat)."""
        if mat_spec.name in self._material_index:
            return self._material_index[mat_spec.name]
        idx = len(self.materials)
        mat = Material(index=idx, name=mat_spec.name, shader=mat_spec.shader)
        mat.add_diffuse(mat_spec.texture)
        self.materials.append(mat)
        self._material_index[mat_spec.name] = idx
        density = getattr(mat_spec, "texel_density", None)
        self._uv_scale[idx] = 1.0 / density if density else DEFAULT_UV_SCALE
        return idx

    # ------------------------------------------------------------------
    # Primitive: a textured quad (two triangles)
    # ------------------------------------------------------------------

    def add_quad(self,
                 p0: Tuple[float, float, float],
                 p1: Tuple[float, float, float],
                 p2: Tuple[float, float, float],
                 p3: Tuple[float, float, float],
                 normal: Tuple[float, float, float],
                 material: int,
                 uv_scale: Optional[float] = None,
                 flags: int = 0) -> None:
        """
        Add a quad defined by four corners in CCW order (viewed from the
        visible side, i.e. the side the normal points toward).

        UVs are planar-projected based on world position * uv_scale so textures
        tile consistently regardless of surface size. ``uv_scale`` defaults to
        the material's own (its ``texel_density``, see ``material_id``). A wall follows EQ's
        (Direct3D) convention as stock zones do: ``v`` grows down the wall, so
        the texture's top row is at the top, and ``u`` grows to the right of a
        viewer facing the visible side, so the texture isn't mirrored.
        """
        base = len(self.vertices)
        corners = [p0, p1, p2, p3]
        if uv_scale is None:
            uv_scale = self._uv_scale.get(material, DEFAULT_UV_SCALE)

        nx, ny, nz = (abs(normal[0]), abs(normal[1]), abs(normal[2]))
        if nz >= nx and nz >= ny and normal[2] > 0:
            # Floor, seen from above: u along +X, v down the screen (-Y), so
            # a texture reads unmirrored with +Y ahead.
            def uv(cx, cy, cz):
                return cx * uv_scale, -cy * uv_scale
        elif nz >= nx and nz >= ny:
            # Ceiling, seen from below: planar XY already reads unmirrored.
            def uv(cx, cy, cz):
                return cx * uv_scale, cy * uv_scale
        else:
            # Wall: the viewer faces -normal; their right is (-normal) × up.
            h = math.hypot(normal[0], normal[1])
            rx, ry = -normal[1] / h, normal[0] / h

            def uv(cx, cy, cz):
                return (cx * rx + cy * ry) * uv_scale, -cz * uv_scale

        for cx, cy, cz in corners:
            u, v = uv(cx, cy, cz)
            self.vertices.append(Vertex(
                x=cx, y=cy, z=cz,
                nx=normal[0], ny=normal[1], nz=normal[2],
                u=u, v=v,
            ))

        # Two triangles: (0,1,2) and (0,2,3)
        self.polygons.append(Polygon(base + 0, base + 1, base + 2, material, flags))
        self.polygons.append(Polygon(base + 0, base + 2, base + 3, material, flags))

    # ------------------------------------------------------------------
    # Primitive: a hollow box room
    # ------------------------------------------------------------------

    def add_room(self, room: RoomSpec, spec: ZoneSpec,
                 extra_doors: Optional[Dict[str, List[Tuple[float, float, float]]]] = None
                 ) -> None:
        """Build a hollow box with inward-facing walls, floor, and ceiling.

        ``extra_doors`` adds openings no corridor in the spec makes, as
        ``{side: [(c0, c1, top), ...]}`` like ``_door_openings`` (an outdoor
        dungeon's Tunnel); the side must be in ``room.open_walls``. A room with
        an Outline builds from that instead (``add_outline_room``). What stands in the room
        (its Features) is built either way."""
        first = len(self.polygons)
        self._add_features(room, spec)
        self._add_flood(room, spec)
        start = len(self.polygons)
        self._add_room_shell(room, spec, extra_doors)
        self._band_walls(room, spec, start)
        self._surround_doors(room, spec, start)
        # After the frames: they stand clear of the frieze and the panels, and their cuts then
        # read fewer faces.
        self._set_walls(room, spec, start)
        covers = self._covers_of(spec).get(room.id)
        floor_mat = self.material_id(spec.materials[room.floor_material]) if covers else None
        hard = [c for c in covers or () if not c.second]
        if hard:
            self._cover_floor(room, spec, start, floor_mat, hard)
        lips = self._lay_lips(room, spec, first, start, covers or ())
        fades = [c for c in covers or () if c.second]
        if fades:
            self._fade_faces(start, floor_mat, spec, fades, room)
            self._bare_lips(room, start, lips, floor_mat,
                            {self._material_index[c.material] for c in fades if c.material in self._material_index})
        self._lay_floor_grid(room, spec, first, covers or ())

    def _lay_floor_grid(self, room: RoomSpec, spec: ZoneSpec, first: int, covers) -> None:
        """A built floor's tile grid starts at its own wall corner (S-292,
        ``covered.floor_grids``): every up-facing face of the room's floor (and its covered
        floors, and a dais's top) from polygon ``first`` on maps its UVs from that corner, so a
        whole tile meets the walls there and a band's rows are whole tiles from its wall. A
        natural floor keeps the world's grid (its blends run across rooms on it)."""
        origin = self._floor_grids(spec).get(room.id)
        if origin is None:
            return
        self._grid_faces(first, {room.floor_material, *(c.material for c in covers)}, origin)

    def _floor_grids(self, spec: ZoneSpec):
        """``covered.floor_grids`` for *spec*, worked out once per spec this builder builds."""
        from .covered import floor_grids
        key = id(spec)
        if getattr(self, "_grids_key", None) != key:
            self._grids_key, self._grids = key, floor_grids(spec)
        return self._grids

    def _grid_faces(self, first: int, names, origin) -> None:
        """Map the UVs of every up-facing face of a material in *names* from polygon *first* on
        from the tile grid at *origin*: ``u = (x - ox) * scale``, ``v = -(y - oy) * scale``.
        A vertex such a face shares with any other face from *first* on is copied first, so the
        other keeps its own UVs."""
        mats = {self._material_index[n] for n in names if n in self._material_index}
        self._grid_polys(first, [p.material in mats and self._faces_up(p) for p in self.polygons[first:]],
                         origin)

    def _grid_polys(self, first: int, picked, origin) -> None:
        """``_grid_faces`` over the polygons from *first* on whose flag in *picked* is set."""
        ox, oy = origin
        polys = self.polygons[first:]
        if not any(picked):
            return
        others = {i for p, k in zip(polys, picked) if not k for i in (p.v1, p.v2, p.v3)}
        copies: Dict[int, int] = {}
        done = set()
        for p, k in zip(polys, picked):
            if not k:
                continue
            ids = []
            for i in (p.v1, p.v2, p.v3):
                if i in others:
                    j = copies.get(i)
                    if j is None:
                        j = copies[i] = len(self.vertices)
                        self.vertices.append(replace(self.vertices[i]))
                    i = j
                ids.append(i)
            p.v1, p.v2, p.v3 = ids
            scale = self._uv_scale[p.material]
            for i in ids:
                if i not in done:
                    done.add(i)
                    v = self.vertices[i]
                    v.u, v.v = (v.x - ox) * scale, -(v.y - oy) * scale

    def _lay_corridor_grid(self, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
        """A built corridor's floor runs on its room's tile grid (S-296): where the corridor's
        floor at a door is its room's floor material and that room's grid is its own
        (``covered.floor_grids``), every up-facing face of that material the corridor added
        (from polygon ``start``) maps its UVs from the room's grid, so the tiles meet across the
        door line. Where both ends could, the from-room's grid wins (one grid a corridor
        floor); a corridor's floor past a Seam takes the to-room's when it is that room's
        material. A natural floor keeps the world's grid."""
        for mat, (_rid, origin) in corridor_grids(cor, spec, self._floor_grids(spec)).items():
            self._grid_faces(start, {mat}, origin)

    def _lay_door_sills(self, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
        """A sill at each door where a built corridor's floor grid jumps (S-301): its floor
        there is its room's material on another room's grid (``sill_ends``), so the tiles
        would change on the bare door line. The corridor's floor faces it added (from polygon
        ``start``) within ``DOOR_SILL_DEPTH`` of the door's wall plane, across the opening,
        are cut on that depth's line and take the sill material (``sill_material``), laid on
        the room's grid; the change then sits on the sill's two laid edges. Only materials
        change: no vertex moves, so the floor stays flush."""
        grids = self._floor_grids(spec)
        ends = sill_ends(cor, spec, grids)
        if not ends:
            return
        rooms = {r.id: r for r in spec.rooms}
        for end, rid, mat in ends:
            room = rooms[rid]
            sill = sill_material(room, cor, spec)
            if sill is None:
                continue
            sill_idx = self.material_id(register_sill(sill, room, spec))
            floor_idx = self._material_index[mat]
            (x0, y0, _), (x1, y1, _) = room.bounds
            for _c, e, side, c0, c1, _top, _floor in _corridor_openings(room, spec, [cor]):
                if e != end:
                    continue
                axis = 0 if side in "EW" else 1
                plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
                outward = 1.0 if side in "EN" else -1.0
                picked = self._cut_sill(start, axis, plane, outward, c0, c1, room.floor_z,
                                        floor_idx, sill_idx)
                self._grid_polys(start, picked, grids[rid])

    def _cut_sill(self, start: int, axis: int, plane: float, outward: float, c0: float, c1: float,
                  floor: float, floor_idx: int, sill_idx: int) -> List[bool]:
        """Cut the up-facing ``floor_idx`` faces from polygon ``start`` on that lie within
        ``DOOR_SILL_DEPTH`` outward of the door's ``plane``, across ``c0..c1``, on the line at
        that depth, and give the pieces on the door's side ``sill_idx``. A face counts when
        its corners in the strip lie within a ramp's grade of the door's ``floor`` (a
        stair's tread past its first riser doesn't). Returns, per polygon from ``start`` on,
        whether it is a sill face.

        The sill stays in the straight run out of the door: a floor corner past the opening's
        ends (a bend square, a jog leg crossing in front of it) ends the run, and a run
        shorter than ``SILL_MIN`` takes none. Where a line of the floor's own corners (a
        Seam's, a bend's) lies within ``SILL_SNAP`` of its depth, the sill ends on it instead,
        so no sliver is left between. Every other face the corridor added that crosses the line beside the
        opening (its walls, their feet on the floor's edges; its ceiling) is cut on it too,
        so each edge the floor's cut splits is split in the face beside it as well: no
        T-junction, no edge with one face."""
        rise = DOOR_SILL_DEPTH * SILL_GRADE + DOOR_TRIM_TOL

        def dist(v):
            return outward * ((v.x if axis == 0 else v.y) - plane)

        def across(v):
            return v.y if axis == 0 else v.x

        def is_floor(poly, depth):
            if poly.material != floor_idx or not self._faces_up(poly):
                return False
            vs = [self.vertices[i] for i in (poly.v1, poly.v2, poly.v3)]
            d = [dist(v) for v in vs]
            mid = sum(across(v) for v in vs) / 3
            return not (min(d) < -DOOR_TRIM_EPS or min(d) >= depth - DOOR_TRIM_EPS
                        or mid < c0 - SILL_SLACK or mid > c1 + SILL_SLACK
                        or any(dk < depth and abs(v.z - floor) > rise for dk, v in zip(d, vs)))

        polys = self.polygons[start:]
        # The straight run out of the door: a floor corner past the opening's ends (a bend, a
        # jog leg crossing in front of the door) ends it, and the sill stays inside it.
        reach = DOOR_SILL_DEPTH + SILL_SNAP
        run = reach
        for p in polys:
            if not self._faces_up(p):
                continue
            for i in (p.v1, p.v2, p.v3):
                v = self.vertices[i]
                d = dist(v)
                if DOOR_TRIM_EPS < d < run and not c0 - SILL_SLACK <= across(v) <= c1 + SILL_SLACK:
                    run = d
        depth = min(DOOR_SILL_DEPTH, run)
        near = [dist(self.vertices[i]) for p in polys if is_floor(p, run + DOOR_TRIM_EPS)
                for i in (p.v1, p.v2, p.v3)]
        near = [d for d in near if abs(d - depth) <= SILL_SNAP and d <= run + DOOR_TRIM_EPS]
        if near:
            depth = min(near, key=lambda d: abs(d - depth))
        if depth < SILL_MIN:
            return [False] * len(polys)
        line = plane + outward * depth
        cache: Dict[Tuple[int, int, int, float], int] = {}
        kept: List[Polygon] = []
        picked: List[bool] = []
        for poly in polys:
            ids = (poly.v1, poly.v2, poly.v3)
            vs = [self.vertices[i] for i in ids]
            d = [dist(v) - depth for v in vs]
            sill = is_floor(poly, depth)
            crosses = (min(d) < -DOOR_TRIM_EPS < DOOR_TRIM_EPS < max(d)
                       and min(d) + depth >= -DOOR_TRIM_EPS
                       and all(c0 - DOOR_TRIM_REACH <= across(v) <= c1 + DOOR_TRIM_REACH for v in vs))
            if not sill and not crosses:
                kept.append(poly)
                picked.append(False)
                continue
            for low in (True, False):
                for piece in self._clip_poly(poly, ids, d, low, axis, line, cache):
                    if low and sill:
                        piece.material = sill_idx
                    kept.append(piece)
                    picked.append(low and sill)
        self.polygons[start:] = kept
        return picked

    def _clip_poly(self, poly: Polygon, ids, d, low: bool, axis: int, line: float, cache) -> List[Polygon]:
        """The part of triangle ``poly`` (vertices ``ids``, each ``d`` past ``line`` on
        ``axis``) on the low side (``d <= 0``) or the high side, fanned into triangles; an
        edge crossing the line is cut once (``_edge_cut``), so both sides stay welded."""
        out = []
        for k in range(3):
            i, j = ids[k], ids[(k + 1) % 3]
            di, dj = d[k], d[(k + 1) % 3]
            if (di <= DOOR_TRIM_EPS) if low else (di >= -DOOR_TRIM_EPS):
                out.append(i)
            if (di < -DOOR_TRIM_EPS and dj > DOOR_TRIM_EPS) or (di > DOOR_TRIM_EPS and dj < -DOOR_TRIM_EPS):
                out.append(self._edge_cut(cache, i, j, axis, line))
        return _fan_cut(out, poly)

    def _edge_cut(self, cache, i: int, j: int, axis: int, plane: float) -> int:
        """A vertex where the edge between vertices i and j crosses ``plane`` on ``axis``, made
        once per edge (``cache``), so two faces sharing the edge stay welded.

        A diagonal's cut that lands on a wall's vertical line within ``WALL_BAND_MIN`` of
        another diagonal's cut on the same plane takes that vertex (S-401): a planar wall's fan
        diagonals cross the plane a hair apart (a 23 u wall cut 2 u in from each end: 0.12 u),
        and a band that thin is a sliver whose float32 UVs drift off the wall's scale. Both
        points lie on the plane's line across the wall, so the cut region is the same; the
        sliver between them folds to nothing and its fan drops it (``_fan_cut``). A level
        edge's cut (a wall's foot or top) never folds: folding it lifts the wall off its floor
        (a ledge in the outline, seed 1516796975)."""
        key = (min(i, j), max(i, j), axis, plane)
        k = cache.get(key)
        if k is None:
            a, b = self.vertices[min(i, j)], self.vertices[max(i, j)]
            pa, pb = (a.x, b.x) if axis == 0 else (a.y, b.y)
            t = (plane - pa) / (pb - pa)
            lerp = lambda p, q: p + (q - p) * t     # noqa: E731
            x, y = (plane, lerp(a.y, b.y)) if axis == 0 else (lerp(a.x, b.x), plane)
            z, u, nx, ny = lerp(a.z, b.z), lerp(a.u, b.u), lerp(a.nx, b.nx), lerp(a.ny, b.ny)
            # The same wall: one column, one u (its material's mapping) and one facing.
            col = ("column", axis, plane, round(x, 4), round(y, 4))
            nz = lerp(a.nz, b.nz)
            # Only a diagonal's cut folds, onto another diagonal's: a level edge (a wall's foot
            # or top, a band's line) is the wall's real outline and keeps its own vertex.
            slant = abs(nz) < 1e-6 and abs(a.z - b.z) > 1e-6
            near = [m for m in cache.get(col, ())
                    if slant and abs(self.vertices[m].z - z) < WALL_BAND_MIN
                    and abs(self.vertices[m].u - u) < 1e-6 and abs(self.vertices[m].nx - nx) < 1e-6
                    and abs(self.vertices[m].ny - ny) < 1e-6]
            if near:
                k = cache[key] = min(near, key=lambda m: abs(self.vertices[m].z - z))
                return k
            k = cache[key] = len(self.vertices)
            if slant:
                cache.setdefault(col, []).append(k)
            self.vertices.append(Vertex(x=x, y=y, z=z, nx=nx, ny=ny, nz=nz,
                                        u=u, v=lerp(a.v, b.v)))
        return k

    def add_hidden_wall(self, cor: CorridorSpec, spec: ZoneSpec) -> None:
        """A hidden wall (step 329, ``CorridorSpec.hidden``): a panel filling the doorway of
        ``cor`` on its ``hidden.end`` room (``hidden_door``), in that room's wall texture
        (``register_hidden``), every face passable (``FLAG_PASSABLE``), so the client, the
        server's map and the walk gate all walk through it. Two planes ``HIDDEN_DEPTH`` apart, as
        Lower Guk's slabs are: one in the room's wall plane facing the room, its UVs the wall's,
        so the wall reads unbroken; one in the corridor facing down it, reaching
        ``HIDDEN_DEPTH * HIDDEN_GRADE`` past the doorway each way, under a ramp's floor and over
        its ceiling as they start to slope. A back door (``hidden_ends``, step 340) has one in
        each of its doorways.

        A one-way panel on a flat corridor (step 340, the user on step 329: "a one way wall
        usually looks like a solid wall once you pass through") is the same slab, the wall
        from both sides, walked one way only (``layout.panel_arc``: from the corridor's other
        room into its ``end`` room's): the plane facing the side the player comes from is
        passable, the plane facing the side they come out on is solid (``flags`` 0), so once
        through, the wall behind them is a wall. Both are the wall's texture, so neither side
        sees through. A panel over a drop is walked one way by the drop and stays passable."""
        h = cor.hidden
        one_way = h.way == "one_way" and not getattr(cor, "drop", 0)
        for end in hidden_ends(cor):
            door = hidden_door(cor, spec, end)
            if door is None:
                continue
            room, side, c0, c1, floor, top = door
            mat = self.material_id(register_hidden(room, spec))
            (x0, y0, _), (x1, y1, _) = room.bounds
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            out = 1.0 if side in ("E", "N") else -1.0
            along_x = side in ("E", "W")

            def pt(a: float, c: float, z: float, along_x=along_x) -> Tuple[float, float, float]:
                return (a, c, z) if along_x else (c, a, z)

            def plane_quad(a: float, n: float, lo: float, hi: float, flags: int,
                           along_x=along_x, c0=c0, c1=c1, pt=pt) -> None:
                normal = (n, 0.0, 0.0) if along_x else (0.0, n, 0.0)
                # CCW seen from the side the normal points to.
                right = (-normal[1], normal[0])            # the viewer's right, (-normal) x up
                r = right[1] if along_x else right[0]
                first, second = (c0, c1) if r > 0 else (c1, c0)
                self.add_quad(pt(a, first, lo), pt(a, second, lo), pt(a, second, hi),
                              pt(a, first, hi), normal=normal, material=mat, flags=flags)

            # One way: into the end room through its doorway (the room's plane is the far
            # one), out of the other room through its doorway (the corridor's plane is).
            room_flags = corridor_flags = FLAG_PASSABLE
            if one_way:
                if end == h.end:
                    room_flags = 0
                else:
                    corridor_flags = 0
            reach = HIDDEN_DEPTH * HIDDEN_GRADE
            plane_quad(plane, -out, floor, top, room_flags)
            plane_quad(plane + out * HIDDEN_DEPTH, out, floor - reach, top + reach, corridor_flags)

    def add_end_wall(self, cor: CorridorSpec, spec: ZoneSpec) -> None:
        """The entryway's dead end (step 346, ``CorridorSpec.entryway``): a wall across its last
        leg where it ends, corridor wide and floor to ceiling, in its wall material, facing back
        down it, so the passage behind the player is closed. A corridor's legs end open, into
        the room their door is cut in; this one ends in no room."""
        route = corridor_route(cor, {r.id: r for r in spec.rooms})
        (px, py), (qx, qy) = route.waypoints[-2], route.waypoints[-1]
        along_x = route.axes[-1]
        out = (1.0 if qx >= px else -1.0) if along_x else (1.0 if qy >= py else -1.0)
        hw, lo, hi = cor.width / 2, cor.to_z, cor.to_z + cor.height
        mat = self.material_id(spec.materials[cor.wall_material])
        if along_x:
            normal = (-out, 0.0, 0.0)
            a, b = (qx, qy - hw), (qx, qy + hw)
        else:
            normal = (0.0, -out, 0.0)
            a, b = (qx - hw, qy), (qx + hw, qy)
        # CCW seen from the corridor: the viewer's right is (-normal) x up.
        rx, ry = -normal[1], normal[0]
        if (b[0] - a[0]) * rx + (b[1] - a[1]) * ry < 0:
            a, b = b, a
        self.add_quad((a[0], a[1], lo), (b[0], b[1], lo), (b[0], b[1], hi), (a[0], a[1], hi),
                      normal=normal, material=mat)

    def _covers_of(self, spec: ZoneSpec):
        """The spec's covered floors (``generators.covered``), worked out once per spec this
        builder builds, their materials registered in ``spec.materials``."""
        key = id(spec)
        if getattr(self, "_covers_key", None) != key:
            from .covered import register_covers
            self._covers_key, self._covers = key, register_covers(spec)
        return self._covers

    def _cover_hall(self, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
        """A corridor or stair in a covered District's floor (S-316, ``covered.hall_covers``):
        every up-facing face of that floor material it added (from polygon ``start``) wears
        the District's drifts of dirt (S-338, ``_fade_faces``), on the grid it was laid on, the
        drifts running on from its rooms across the door."""
        key = id(spec)
        if getattr(self, "_halls_key", None) != key:
            from .covered import hall_covers
            self._covers_of(spec)                    # registers the covered materials
            self._halls_key, self._halls = key, hall_covers(spec)
        cover = self._halls.get(cor.id)
        if cover is None or cover.floor not in self._material_index:
            return
        self._fade_faces(start, self._material_index[cover.floor], spec, [cover])

    def _blend_id(self, cover, spec: ZoneSpec) -> int:
        """The index of fade *cover*'s blend material (S-338), registering it if new: stock's
        per-vertex blend (``SHADER_BLEND``) of its floor's picture and its ``second``'s, laid
        at its floor's texel density. It is no ``spec.materials`` entry: both its pictures
        are its two materials' own."""
        if cover.material in self._material_index:
            return self._material_index[cover.material]
        from core.ter import PROP_DIFFUSE1, PROP_FALLBACK, SHADER_BLEND, MaterialProperty
        floor = self.material_id(spec.materials[cover.floor])
        second = spec.materials[cover.second]
        idx = len(self.materials)
        mat = Material(index=idx, name=cover.material, shader=SHADER_BLEND)
        mat.add_diffuse(spec.materials[cover.floor].texture)
        mat.properties += [MaterialProperty.string(PROP_DIFFUSE1, second.texture),
                           MaterialProperty.string(PROP_FALLBACK, spec.materials[cover.floor].texture)]
        mat.add_shininess(BLEND_SHININESS)
        self.materials.append(mat)
        self._material_index[cover.material] = idx
        self._uv_scale[idx] = self._uv_scale[floor]
        return idx

    def _fade_faces(self, start: int, floor_mat: int, spec: ZoneSpec, fades, room: Optional[RoomSpec] = None
                    ) -> None:
        """Fade the up-facing ``floor_mat`` faces from polygon ``start`` on into *fades*' second
        pictures (S-338, ``covered.fade_amount``): each face is cut on the world's
        ``covered.FADE_CELL`` grid (but a face the fades leave all bare or all covered, at its
        corners and at the grid's points in it), every corner takes its weight (the second UV:
        1 the bare floor, 0 the second picture) from the fades of the blend whose door is
        nearest, and a face any corner of which shows a fade takes the blend nearest its
        middle, the rest stay bare; two blends meet on bare floor (``covered.FADE_PART``). A new corner keeps its face's plane, normal and texture
        grid, so the floor stays flush and its tiles run on; the faces beside a cut edge, a
        floor face left whole among them, take its new corners (``_close_cuts``), so no edge
        is left open. Where the weight changes fast the cut pieces are cut finer
        (``_refine_fade``, S-343), so the blend shows no bands. A ruin's fade reads its door on
        *room*, and an abandoned floor's drifts their room's causes (a hall's with none); its
        dirt falls with the walk from its source, read with each point's height (S-356)."""
        import numpy as np
        from .covered import FADE_CELL, FADE_PART, fade_amount, fade_distance

        polys = self.polygons[start:]
        picked = [p.material == floor_mat and self._faces_up(p) for p in polys]
        if not any(picked):
            return
        blends = sorted({self._blend_id(c, spec) for c in fades})

        def per_blend(xs, ys, zs=None):
            """Per blend, how much of its second picture shows (its fades' most) and how far
            its nearest door is; *zs*, the points' heights, read in a hall (S-356)."""
            xs, ys = np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)
            mine = [[c for c in fades if self._material_index[c.material] == b] for b in blends]
            return (np.array([np.max([fade_amount(spec, c, xs, ys, room, zs) for c in cs], axis=0) for cs in mine]),
                    np.array([np.min([fade_distance(c, xs, ys, room) for c in cs], axis=0) for cs in mine]))

        def nearest(xs, ys, zs=None):
            """Per point, the blend whose door is nearest, and the second picture showing: that
            blend's, thinned to none where another's door is as near (two spills of different
            grounds meet on bare floor, never on a line between them), whole where its door is
            ``FADE_PART`` nearer."""
            show, dist = per_blend(xs, ys, zs)
            k = np.argmin(dist, axis=0)
            top = np.take_along_axis(show, k[None], 0)[0]
            if len(blends) == 1:
                return k, top
            # Bare within a face's reach of the line where the doors are even (the difference
            # moves at most two units a unit, so 3 cells clears a cell's diagonal): a face there
            # has no corner showing either, and the two blends never share a showing corner.
            d = np.sort(dist, axis=0)
            return k, top * np.clip((d[1] - d[0] - 3 * FADE_CELL) / FADE_PART, 0.0, 1.0)

        def amount(xs, ys, zs=None):
            return nearest(xs, ys, zs)[1]
        scale = self._uv_scale[floor_mat]

        def grid(a: float, b: float) -> List[float]:
            return [k * FADE_CELL for k in range(int(math.floor(a / FADE_CELL)) + 1,
                                                 int(math.ceil(b / FADE_CELL)))]

        at: Dict[Tuple[float, float, float], int] = {}
        cut: List[Tuple[float, float, float]] = []
        out: List[Polygon] = []
        pieces_of: set = set()               # ids of the cut faces' pieces

        def vertex(q, face: Vertex) -> int:
            key = (round(q[0], 4), round(q[1], 4), round(q[2], 4))
            k = at.get(key)
            if k is None:
                k = at[key] = len(self.vertices)
                self.vertices.append(Vertex(x=q[0], y=q[1], z=q[2], nx=face.nx, ny=face.ny, nz=face.nz,
                                            u=face.u + (q[0] - face.x) * scale,
                                            v=face.v - (q[1] - face.y) * scale))
                cut.append(tuple(q))
            return k

        for p, k in zip(polys, picked):
            if not k:
                out.append(p)
                continue
            ids = (p.v1, p.v2, p.v3)
            tri = [(self.vertices[i].x, self.vertices[i].y, self.vertices[i].z) for i in ids]
            for i, q in zip(ids, tri):
                at.setdefault((round(q[0], 4), round(q[1], 4), round(q[2], 4)), i)
            xa, xb = min(q[0] for q in tri), max(q[0] for q in tri)
            ya, yb = min(q[1] for q in tri), max(q[1] for q in tri)
            gx, gy = grid(xa, xb), grid(ya, yb)
            sx = [q[0] for q in tri] + [x for x in gx for _y in [ya, *gy, yb]]
            sy = [q[1] for q in tri] + [y for _x in gx for y in [ya, *gy, yb]]
            sx += [x for _y in gy for x in (xa, xb)]
            sy += [y for y in gy for _x in (xa, xb)]
            show = amount(sx, sy, sum(q[2] for q in tri) / 3)
            if show.max() <= 1e-3 or show.min() >= 1 - 1e-3:
                out.append(p)                # left whole: all bare, or all covered
                continue
            if not (gx or gy):
                # No grid line through it, but faded: whole, yet a piece the refinement may cut
                # where its weight changes fast (S-355: seed 2005's temple room_3, a 3.25 u
                # edge by its spill door stepping 0.16, left uncut).
                pieces_of.add(id(p))
                out.append(p)
                continue
            pieces = [tri]
            for axis, lines in ((0, gx), (1, gy)):
                for c in lines:
                    pieces = [half for piece in pieces for half in _split_convex(piece, axis, c, eps=COVER_CUT_EPS)]
            face = self.vertices[p.v1]
            for piece in pieces:
                ring = [vertex(q, face) for q in piece]
                for a in range(1, len(ring) - 1):
                    if len({ring[0], ring[a], ring[a + 1]}) == 3:
                        q = Polygon(ring[0], ring[a], ring[a + 1], p.material, p.flags)
                        pieces_of.add(id(q))
                        out.append(q)
        out = self._refine_fade(out, pieces_of, amount, vertex)
        self.polygons[start:] = out
        if cut:
            self._close_cuts(start, floor_mat, cut, skip=pieces_of)
        # Each corner's weight (the fade showing most there), and each face's blend.
        faces = [q for q in self.polygons[start:] if q.material == floor_mat and self._faces_up(q)]
        used = sorted({i for q in faces for i in (q.v1, q.v2, q.v3)})
        cover = amount(*([getattr(self.vertices[i], a) for i in used] for a in "xyz"))
        show = dict(zip(used, cover.tolist()))
        for i in used:
            self.vertices[i].su, self.vertices[i].sv = 1.0 - show[i], show[i]
        faces = [q for q in faces if max(show[q.v1], show[q.v2], show[q.v3]) > 1e-3]
        if not faces:
            return
        mids = [[sum(getattr(self.vertices[i], a) for i in (q.v1, q.v2, q.v3)) / 3 for q in faces] for a in "xyz"]
        most = nearest(*mids)[0]
        for q, m in zip(faces, np.atleast_1d(most).tolist()):
            q.material = blends[m]

    def lip_doors(self, room: RoomSpec, spec: ZoneSpec) -> List[Tuple[str, float, float]]:
        """The doors of *room* where its laid floor ends against a natural one (S-343): a built
        floor, a corridor whose floor at this end is natural, and not a breach (a broken hole has
        no laid edge). Each as ``(side, c0, c1)``."""
        from .covered import _end_floor
        from .textures.library import kind as material_kind
        from .transitions import breach_hosts

        if material_kind(room.floor_material, "floor") != "built":
            return []
        hosts = breach_hosts(spec, {r.id: r for r in spec.rooms})
        cors = [c for c in spec.corridors if room.id in (c.from_room, c.to_room) and c.id not in hosts
                and material_kind(_end_floor(c, room.id), "floor") == "natural"]
        return [(side, c0, c1) for _c, _e, side, c0, c1, _top, _floor in _corridor_openings(room, spec, cors)]

    def _lay_lips(self, room: RoomSpec, spec: ZoneSpec, first: int, start: int, covers) -> list:
        """Lift a lip on *room*'s floor at each of its ``lip_doors`` (S-343, ``LIP_H``): the
        up-facing faces of its floor (and its covers') from polygon ``start`` on near the door
        are cut on the lip's lines, across (at ``LIP_BEVEL`` and ``LIP_BEVEL + LIP_TOP`` and
        their sum in from the wall) and along (``LIP_OVER`` and a bevel past each end of the
        opening, kept a bevel off the room's other walls); the corners on its top are lifted by
        ``LIP_H`` and show the bare tiles (weight 1), the faces between slope as its bevels. New
        corners take their face's texture grid; the faces beside a cut take its corners
        (``_close_cuts``). It is laid before the fades (``_fade_faces`` cuts and weighs the
        lifted floor as any other), and returns each lip's top, ``(axis, wall, inward, top0,
        top1)``, for ``_bare_lips``.

        On a floor the room's relief raises (``outline.add_relief``) the lip is a level course:
        a face whose corners the relief lifts is cut like a flat one, and each corner is drawn
        from its own height toward the lip's top (``LIP_H`` over the room's floor) by the
        profile, so the top stands ``LIP_H`` over the door's floor and the bevels run back down
        onto the relief (S-387: seed 2005's temple room_3, a face from the door's corner to a
        corner raised 2 u, left uncut, stood across the lip's top 0.2 u under it)."""
        tops: list = []
        # Only on a floor whose dirt fades (a ruin's spill, an abandoned floor's drifts): there
        # the tiles' end against the dirt is what the eye looks for; a plain room keeps its
        # door flush.
        if not any(c.second for c in covers):
            return tops
        doors = self.lip_doors(room, spec)
        if not doors:
            return tops
        floor_mat = self.material_id(spec.materials[room.floor_material])
        mats = {floor_mat} | {self._material_index[c.material] for c in covers
                              if c.material in self._material_index}
        (x0, y0, _), (x1, y1, _) = room.bounds
        eps = 1e-4
        # The heights this room's own floor takes: its floor, up to the most its relief lifts.
        rise_max = max(room.outline.lift, default=0.0) if room.outline is not None else 0.0

        def on_floor(z: float) -> bool:
            return room.floor_z - 0.5 <= z <= room.floor_z + rise_max + 0.5

        for side, c0, c1 in doors:
            axis = 0 if side in "EW" else 1                 # the axis the lip's depth runs along
            wall = {"W": x0, "E": x1, "S": y0, "N": y1}[side]
            inward = 1.0 if side in "WS" else -1.0
            lo_wall, hi_wall = (y0, y1) if axis == 0 else (x0, x1)
            top0 = max(c0 - LIP_OVER, lo_wall + LIP_BEVEL)
            top1 = min(c1 + LIP_OVER, hi_wall - LIP_BEVEL)
            if top1 - top0 < LIP_TOP:
                continue
            deep = 2 * LIP_BEVEL + LIP_TOP
            depth_lines = [wall + inward * d for d in (LIP_BEVEL, LIP_BEVEL + LIP_TOP, deep)]
            along_lines = [top0 - LIP_BEVEL, top0, top1, top1 + LIP_BEVEL]
            dlo, dhi = sorted((wall, wall + inward * deep))
            alo, ahi = along_lines[0], along_lines[-1]
            # Anything else with a corner where the floor rises (a Feature's foot, a flood's
            # edge, another storey's floor) would not rise with it and open a seam: no lip there.
            near = COVER_CUT_EPS          # the layout rounds wall and door corners to 0.001 u
            if any(dlo + near < (v.x, v.y)[axis] < dhi - near and alo + near < (v.y, v.x)[axis] < ahi - near
                   and abs(v.z - room.floor_z) < 1.0
                   for p in self.polygons[first:]
                   if not (p.material in mats and self._faces_up(p))
                   or not all(on_floor(self.vertices[i].z) for i in (p.v1, p.v2, p.v3))
                   for v in (self.vertices[i] for i in (p.v1, p.v2, p.v3))):
                continue
            at: Dict[Tuple[float, float, float], int] = {}
            cut: List[Tuple[float, float, float]] = []
            pieces_of: set = set()
            out: List[Polygon] = []
            for p in self.polygons[start:]:
                ids = (p.v1, p.v2, p.v3)
                vs = [self.vertices[i] for i in ids]
                ds = [(v.x, v.y)[axis] for v in vs]
                cs = [(v.y, v.x)[axis] for v in vs]
                if (p.material not in mats or not self._faces_up(p) or max(ds) <= dlo + eps
                        or min(ds) >= dhi - eps or max(cs) <= alo + eps or min(cs) >= ahi - eps
                        or not all(on_floor(v.z) for v in vs)):
                    out.append(p)
                    continue
                tri = [(v.x, v.y, v.z) for v in vs]
                for i, q in zip(ids, tri):
                    at.setdefault((round(q[0], 4), round(q[1], 4), round(q[2], 4)), i)
                pieces = [tri]
                for ax, lines in ((axis, depth_lines), (1 - axis, along_lines)):
                    for c in lines:
                        pieces = [h for piece in pieces for h in _split_convex(piece, ax, c, eps=COVER_CUT_EPS)]
                if len(pieces) == 1:
                    out.append(p)
                    pieces_of.add(id(p))
                    continue
                (ax_, ay_), (bx_, by_), (cx_, cy_) = [(q[0], q[1]) for q in tri]
                det = (by_ - cy_) * (ax_ - cx_) + (cx_ - bx_) * (ay_ - cy_)

                def corner(q, vs=vs, ax_=ax_, ay_=ay_, bx_=bx_, by_=by_, cx_=cx_, cy_=cy_, det=det) -> int:
                    key = (round(q[0], 4), round(q[1], 4), round(q[2], 4))
                    k = at.get(key)
                    if k is None:
                        la = ((by_ - cy_) * (q[0] - cx_) + (cx_ - bx_) * (q[1] - cy_)) / det
                        lb = ((cy_ - ay_) * (q[0] - cx_) + (ax_ - cx_) * (q[1] - cy_)) / det
                        w = (la, lb, 1.0 - la - lb)
                        mix = {f: sum(wk * getattr(v, f) for wk, v in zip(w, vs)) for f in ("u", "v", "su", "sv")}
                        k = at[key] = len(self.vertices)
                        self.vertices.append(Vertex(x=q[0], y=q[1], z=q[2], nx=vs[0].nx, ny=vs[0].ny, nz=vs[0].nz,
                                                    color=vs[0].color, **mix))
                        cut.append(tuple(q))
                    return k

                for piece in pieces:
                    ring = [corner(q) for q in piece]
                    for a in range(1, len(ring) - 1):
                        if len({ring[0], ring[a], ring[a + 1]}) == 3:
                            r = Polygon(ring[0], ring[a], ring[a + 1], p.material, p.flags)
                            pieces_of.add(id(r))
                            out.append(r)
            if not pieces_of:
                continue
            self.polygons[start:] = out
            if cut:
                self._close_cuts(start, floor_mat, cut, skip=pieces_of)
            # Every corner of the floor there rises by the lip's profile (whole on its top, sloping
            # to none over each bevel), a function of where it is, not of which face it is in: a
            # corner on another face's edge (a T-junction the floor already had) rises with that
            # edge, so no crack opens.
            lift = set()
            for p in self.polygons[start:]:
                if p.material in mats and self._faces_up(p):
                    lift.update((p.v1, p.v2, p.v3))
            lifted = False
            for i in lift:
                v = self.vertices[i]
                d, c = inward * ((v.x, v.y)[axis] - wall), (v.y, v.x)[axis]
                rise = min(d / LIP_BEVEL, 1.0, (deep - d) / LIP_BEVEL,
                           (c - along_lines[0]) / LIP_BEVEL, (along_lines[-1] - c) / LIP_BEVEL)
                if rise > eps and on_floor(v.z):
                    v.z += (room.floor_z + LIP_H - v.z) * rise
                    lifted = True
            if lifted:
                tops.append((axis, wall, inward, top0, top1))
        return tops

    def _bare_lips(self, room: RoomSpec, start: int, tops, floor_mat: int, blends) -> None:
        """A lip's top shows the bare tiles (S-343): every corner of an up-facing face from
        polygon ``start`` on that lies on one of *tops* (``_lay_lips``), lifted, takes weight 1
        (the floor's own picture), so the tiles' edge reads clean between the dirt each side;
        a face of one of the *blends* left showing none of its second picture there takes the
        bare floor's material ``floor_mat`` again."""
        eps = 1e-3
        touched = []
        for axis, wall, inward, top0, top1 in tops:
            for p in self.polygons[start:]:
                if not self._faces_up(p):
                    continue
                for i in (p.v1, p.v2, p.v3):
                    v = self.vertices[i]
                    d, c = inward * ((v.x, v.y)[axis] - wall), (v.y, v.x)[axis]
                    if (LIP_BEVEL - eps <= d <= LIP_BEVEL + LIP_TOP + eps and top0 - eps <= c <= top1 + eps
                            and v.z > room.floor_z + LIP_H / 2):
                        v.su, v.sv = 1.0, 0.0
                        touched.append(p)
        for p in touched:
            if p.material in blends and max(self.vertices[i].sv for i in (p.v1, p.v2, p.v3)) <= 1e-3:
                p.material = floor_mat

    def _refine_fade(self, out: List[Polygon], pieces_of: set, amount, vertex) -> List[Polygon]:
        """Halve the edges of a fade's cut pieces (ids in *pieces_of*, among *out*) whose two
        ends' weights (*amount*) differ by more than ``FADE_STEP`` (S-343), ``FADE_ROUNDS``
        times at most and none below ``FADE_MIN`` u: a split edge is split in both its faces,
        each face cut into two, three or four by its split edges (the corners' order kept), its
        new corners made by *vertex* (on the face's plane, the cut list ``_close_cuts`` closes
        the faces beside with). Returns *out* with the pieces replaced."""
        import numpy as np

        weight: Dict[int, float] = {}

        def weigh(ids) -> None:
            new = [i for i in ids if i not in weight]
            if new:
                w = amount(*([getattr(self.vertices[i], a) for i in new] for a in "xyz"))
                weight.update(zip(new, np.atleast_1d(w).tolist()))

        for _round in range(FADE_ROUNDS):
            pieces = [q for q in out if id(q) in pieces_of]
            weigh({i for q in pieces for i in (q.v1, q.v2, q.v3)})
            split: Dict[Tuple[int, int], int] = {}
            for q in pieces:
                for a, b in ((q.v1, q.v2), (q.v2, q.v3), (q.v3, q.v1)):
                    key = (a, b) if a < b else (b, a)
                    if key in split or abs(weight[a] - weight[b]) <= FADE_STEP:
                        continue
                    va, vb = self.vertices[a], self.vertices[b]
                    if math.dist((va.x, va.y, va.z), (vb.x, vb.y, vb.z)) < 2 * FADE_MIN:
                        continue
                    split[key] = -1
            if not split:
                break
            for key in split:
                va, vb = self.vertices[key[0]], self.vertices[key[1]]
                split[key] = vertex(((va.x + vb.x) / 2, (va.y + vb.y) / 2, (va.z + vb.z) / 2), va)
            nxt: List[Polygon] = []
            for q in out:
                if id(q) not in pieces_of:
                    nxt.append(q)
                    continue
                c = [q.v1, q.v2, q.v3]
                m = [split.get((c[k], c[(k + 1) % 3]) if c[k] < c[(k + 1) % 3] else (c[(k + 1) % 3], c[k]))
                     for k in range(3)]
                cut = [k for k in range(3) if m[k] is not None]
                if not cut:
                    nxt.append(q)
                    continue
                if len(cut) == 3:
                    tris = [(c[0], m[0], m[2]), (m[0], c[1], m[1]), (m[2], m[1], c[2]), (m[0], m[1], m[2])]
                elif len(cut) == 1:
                    k = cut[0]
                    tris = [(c[k], m[k], c[(k + 2) % 3]), (m[k], c[(k + 1) % 3], c[(k + 2) % 3])]
                else:
                    k = next(j for j in range(3) if m[j] is None)       # the whole edge, c[k]..c[k+1]
                    a, b, d = c[k], c[(k + 1) % 3], c[(k + 2) % 3]
                    mb_, md = m[(k + 1) % 3], m[(k + 2) % 3]              # on b..d and d..a
                    tris = [(a, b, mb_), (a, mb_, md), (mb_, d, md)]
                for t in tris:
                    r = Polygon(t[0], t[1], t[2], q.material, q.flags)
                    pieces_of.add(id(r))
                    nxt.append(r)
            out = nxt
        return out

    def _cover_floor(self, room: RoomSpec, spec: ZoneSpec, start: int, floor_mat: int, covers) -> None:
        """Lay a room's covered floor (S-281): every up-facing ``floor_mat`` face from polygon
        ``start`` on is cut along its covers' rectangle edges (on the tile grid), and each
        piece inside a rectangle takes that cover's material, so the line between them is a
        course of whole tiles and a hard seam. A cover with no rectangle takes the whole floor.
        Cuts are welded across neighbouring faces, and a face no line crosses stays as it was."""
        whole = next((c for c in covers if c.rect is None), None)
        if whole is not None:
            mat = self.material_id(spec.materials[whole.material])
            for p in self.polygons[start:]:
                if p.material == floor_mat and self._faces_up(p):
                    p.material = mat
            return
        rects = [(c.rect, self.material_id(spec.materials[c.material])) for c in covers]
        # A rectangle's edge on the room's own wall cuts nothing (and would only shave
        # slivers off faces a hair from it).
        (bx0, by0, _), (bx1, by1, _) = room.bounds
        cuts = [(0, x) for x in sorted({v for r, _ in rects for v in (r[0], r[2])})
                if min(abs(x - bx0), abs(x - bx1)) > 1e-3] + \
               [(1, y) for y in sorted({v for r, _ in rects for v in (r[1], r[3])})
                if min(abs(y - by0), abs(y - by1)) > 1e-3]
        uv = self._uv_scale[floor_mat]
        at: Dict[Tuple[float, float, float], int] = {}
        cut: List[Tuple[float, float, float]] = []      # new corners on a face's edge

        def vertex(p, on_edge: bool = True) -> int:
            key = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
            k = at.get(key)
            if k is None:
                k = at[key] = len(self.vertices)
                self.vertices.append(Vertex(x=p[0], y=p[1], z=p[2], nx=0, ny=0, nz=1,
                                            u=p[0] * uv, v=-p[1] * uv))
                if on_edge:
                    cut.append(tuple(p))
            return k

        def material_at(pts) -> int:
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            for (x0, y0, x1, y1), mat in rects:
                if x0 <= cx <= x1 and y0 <= cy <= y1:
                    return mat
            return floor_mat

        out: List[Polygon] = []
        for p in self.polygons[start:]:
            if p.material != floor_mat or not self._faces_up(p):
                out.append(p)
                continue
            ids = (p.v1, p.v2, p.v3)
            tri = [(self.vertices[i].x, self.vertices[i].y, self.vertices[i].z) for i in ids]
            for i, q in zip(ids, tri):
                at.setdefault((round(q[0], 4), round(q[1], 4), round(q[2], 4)), i)
            pieces = [tri]
            for axis, c in cuts:
                pieces = [half for piece in pieces for half in _split_convex(piece, axis, c, eps=COVER_CUT_EPS)]
            if len(pieces) == 1 and len(pieces[0]) == 3:
                p.material = material_at(pieces[0])
                out.append(p)
                continue
            for piece in pieces:
                mat = material_at(piece)
                if len(piece) == 3:
                    a, b, c = (vertex(q) for q in piece)
                    if len({a, b, c}) == 3:
                        out.append(Polygon(a, b, c, mat, p.flags))
                    continue
                # Fanned from its middle, so a corner on an edge stays a corner (no T).
                n = len(piece)
                mid = vertex(tuple(sum(q[k] for q in piece) / n for k in range(3)), on_edge=False)
                ring = [vertex(q) for q in piece]
                for k in range(n):
                    a, b = ring[k], ring[(k + 1) % n]
                    if a != b:
                        out.append(Polygon(mid, a, b, mat, p.flags))
        self.polygons[start:] = out
        if cut:
            self._close_cuts(start, floor_mat, cut)

    def _close_cuts(self, start: int, floor_mat: int, cut, skip=None, only=None) -> None:
        """A floor cut where it meets a wall leaves a new corner on the wall face's foot: each
        face from polygon ``start`` on that isn't the floor takes the corners ``cut`` that lie
        inside its edges, so it shares every edge with the floor again (no open seam). The
        floor is the up-facing ``floor_mat`` faces, or the faces in *skip* (ids: a fade's cut
        pieces, S-338, so a floor face it left whole takes their corners too)."""
        import numpy as np

        pts = np.asarray(cut, dtype=np.float64)
        lo, hi = pts.min(axis=0) - 1e-3, pts.max(axis=0) + 1e-3
        faces = self.polygons[start:]
        # Which faces have a corner of ``cut`` on one of their edges, read for all at once
        # (loosely: the face's own test below decides); a caller that knows which faces a cut
        # can touch (``_set_walls``) names them in *only*.
        V = self.vertices
        cand = [k for k, p in enumerate(faces) if only is None or id(p) in only]
        maybe = np.zeros(len(faces), dtype=bool)
        if cand:
            box = np.array([[(V[faces[k].v1].x, V[faces[k].v1].y, V[faces[k].v1].z),
                             (V[faces[k].v2].x, V[faces[k].v2].y, V[faces[k].v2].z),
                             (V[faces[k].v3].x, V[faces[k].v3].y, V[faces[k].v3].z)] for k in cand],
                           dtype=np.float64)
            f_lo, f_hi = box.min(axis=1) - 1e-3, box.max(axis=1) + 1e-3
            inb = ~((f_hi < lo).any(axis=1) | (f_lo > hi).any(axis=1))
            idx = np.nonzero(inb)[0]
            cand_a = np.asarray(cand)
            step = max(1, 1_000_000 // max(len(pts), 1))
            for k0 in range(0, len(idx), step):
                sel = idx[k0:k0 + step]
                # The (face, corner) pairs whose corner is in the face's box, then each pair's
                # corner on one of the face's edges, inside its ends.
                fi, ci = np.nonzero(((pts[None] >= f_lo[sel, None, :])
                                     & (pts[None] <= f_hi[sel, None, :])).all(axis=2))
                if not len(fi):
                    continue
                bx, q = box[sel][fi], pts[ci]
                on = np.zeros(len(fi), dtype=bool)
                for e in range(3):
                    a_, b_ = bx[:, e], bx[:, (e + 1) % 3]
                    ab = b_ - a_
                    ll = np.maximum((ab * ab).sum(axis=1), 1e-12)
                    d = q - a_
                    t = (d * ab).sum(axis=1) / ll
                    off = d - t[:, None] * ab
                    on |= (t > 1e-7) & (t < 1 - 1e-7) & ((off * off).sum(axis=1) < 4e-6)
                maybe[cand_a[sel[np.unique(fi[on])]]] = True
        out: List[Polygon] = []
        for k, p in enumerate(faces):
            if not maybe[k]:
                out.append(p)
                continue
            ids = (p.v1, p.v2, p.v3)
            vs = [self.vertices[i] for i in ids]
            if (id(p) in skip) if skip is not None else (p.material == floor_mat and self._faces_up(p)):
                out.append(p)
                continue
            xyz = np.array([(v.x, v.y, v.z) for v in vs])
            f_lo, f_hi = xyz.min(axis=0), xyz.max(axis=0)
            if (f_hi < lo).any() or (f_lo > hi).any():
                out.append(p)
                continue
            # Only the corners within the face's box (a hair over) can lie on its edges.
            near = pts[((pts >= f_lo - 1e-3) & (pts <= f_hi + 1e-3)).all(axis=1)]
            if not len(near):
                out.append(p)
                continue
            inserts: Dict[int, List[Tuple[float, int]]] = {}
            for e in range(3):
                a, b = xyz[e], xyz[(e + 1) % 3]
                ab = b - a
                ll = float(ab @ ab)
                if ll < 1e-12:
                    continue
                t = (near - a) @ ab / ll
                off = np.linalg.norm(near - (a + t[:, None] * ab), axis=1)
                for k in np.nonzero((t > 1e-6) & (t < 1 - 1e-6) & (off < 1e-3))[0]:
                    tk = float(t[k])
                    va, vb = vs[e], vs[(e + 1) % 3]
                    idx = len(self.vertices)
                    self.vertices.append(Vertex(
                        x=float(near[k][0]), y=float(near[k][1]), z=float(near[k][2]),
                        nx=va.nx, ny=va.ny, nz=va.nz,
                        u=va.u + (vb.u - va.u) * tk, v=va.v + (vb.v - va.v) * tk,
                        su=va.su + (vb.su - va.su) * tk, sv=va.sv + (vb.sv - va.sv) * tk))
                    inserts.setdefault(e, []).append((tk, idx))
            if not inserts:
                out.append(p)
                continue
            ring: List[int] = []
            for e in range(3):
                ring.append(ids[e])
                ring.extend(i for _t, i in sorted(inserts.get(e, [])))
            if len(inserts) == 1:
                # Fanned from the corner across from the split edge: no sliver, no new corner.
                (e,) = inserts
                apex = ring.index(ids[(e + 2) % 3])
                ring = ring[apex:] + ring[:apex]
                for k in range(1, len(ring) - 1):
                    out.append(Polygon(ring[0], ring[k], ring[k + 1], p.material, p.flags))
                continue
            n = len(ring)
            mid = len(self.vertices)
            rv = [self.vertices[i] for i in ring]
            self.vertices.append(Vertex(
                x=sum(v.x for v in rv) / n, y=sum(v.y for v in rv) / n, z=sum(v.z for v in rv) / n,
                nx=vs[0].nx, ny=vs[0].ny, nz=vs[0].nz,
                u=sum(v.u for v in rv) / n, v=sum(v.v for v in rv) / n,
                su=sum(v.su for v in rv) / n, sv=sum(v.sv for v in rv) / n))
            for k in range(n):
                out.append(Polygon(mid, ring[k], ring[(k + 1) % n], p.material, p.flags))
        self.polygons[start:] = out

    def _faces_up(self, p: Polygon) -> bool:
        """Whether triangle *p* faces up (a floor, not a pit's side or a lid)."""
        a, b, c = (self.vertices[i] for i in (p.v1, p.v2, p.v3))
        ux, uy, uz = b.x - a.x, b.y - a.y, b.z - a.z
        vx, vy, vz = c.x - a.x, c.y - a.y, c.z - a.z
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        return nz > 0.5 * math.sqrt(nx * nx + ny * ny + nz * nz) > 0

    def _add_room_shell(self, room: RoomSpec, spec: ZoneSpec,
                        extra_doors: Optional[Dict[str, List[Tuple[float, float, float]]]] = None
                        ) -> None:
        """``add_room``'s floor, ceiling and walls (an Outline room's or the box's)."""
        pools = _room_cuts(room, spec)
        if room.outline is not None:
            self.add_outline_room(room, spec, extra_doors, pools=pools)
            return
        (x0, y0, z0), (x1, y1, z1) = room.bounds

        floor_mat   = self.material_id(spec.materials[room.floor_material])
        wall_mat    = self.material_id(spec.materials[room.wall_material])
        ceiling_mat = self.material_id(spec.materials[room.ceiling_material])

        # Floor — normal points up (+Z), CCW from above
        if pools:
            # A lava room's floor less its pools (step 246), the quad's own two triangles.
            tris = [[(x0, y0, z0), (x1, y0, z0), (x1, y1, z0)],
                    [(x0, y0, z0), (x1, y1, z0), (x0, y1, z0)]]
            self._add_lava(room, spec, pools, tris, floor_mat)
        else:
            self.add_quad(
                (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                normal=(0, 0, 1), material=floor_mat,
            )
        # Ceiling — normal points down (-Z), CCW from below. A room a Bridge
        # crosses has the bridge's slot cut out of it (``bridge_layout``).
        slots = _bridge_slots(room, spec)
        for cx0, cy0, cx1, cy1 in (_ceiling_cells(x0, y0, x1, y1, slots) if slots
                                   else [(x0, y0, x1, y1)]):
            self.add_quad(
                (cx0, cy1, z1), (cx1, cy1, z1), (cx1, cy0, z1), (cx0, cy0, z1),
                normal=(0, 0, -1), material=ceiling_mat,
            )

        # Walls (inward-facing). A side in open_walls is cut only where a
        # corridor meets it: wall pieces either side of each doorway and a
        # lintel above it, so the floor never ends at a drop beside a door. An
        # open side no corridor reaches (hand-authored specs) stays fully open. A rough
        # passage's door stands splayed (``room_mouths``, S-392-Req-1).
        doors = _wall_openings(room, spec, self._room_mouths(room, spec))
        for side, cuts in (extra_doors or {}).items():
            doors.setdefault(side, []).extend(cuts)
        extents = {
            "S": (x0, x1), "N": (x0, x1),   # along X
            "W": (y0, y1), "E": (y0, y1),   # along Y
        }
        for side in ("S", "N", "W", "E"):
            lo, hi = extents[side]
            if side not in room.open_walls:
                self._add_room_wall(room, side, lo, hi, z0, z1, wall_mat)
                continue
            cuts = _merge_openings(doors.get(side, []), lo, hi)
            if not cuts:
                continue
            pos = lo
            for c0, c1, top in cuts:
                if c0 > pos:
                    self._add_room_wall(room, side, pos, c0, z0, z1, wall_mat)
                if top < z1:
                    self._add_room_wall(room, side, c0, c1, top, z1, wall_mat)
                pos = c1
            if pos < hi:
                self._add_room_wall(room, side, pos, hi, z0, z1, wall_mat)
        # A drop's door keeps its wall from the floor up to the corridor's floor (step 31).
        for side, sills in door_sills(room, spec).items():
            lo, hi = extents[side]
            for c0, c1, sill in sills:
                if min(c1, hi) > max(c0, lo):
                    self._add_room_wall(room, side, max(c0, lo), min(c1, hi), z0, sill, wall_mat)

    def _add_flood(self, room: RoomSpec, spec: ZoneSpec) -> None:
        """A flooded room's water: one flat surface at its water line over the whole floor
        (each Outline Cell, or the box's floor), so it meets every wall and the floor's
        relief rises through it as islands. It is non-collidable (``FLAG_PASSABLE``):
        the client wades through it and the walk gate and map never stand on it.

        The water line is read from the room's water region (realised content), never
        from its Room_Type, which is advisory: clearing advisory data must not change the
        mesh (M0 Property 14)."""
        level = room_water_line(room, spec)
        name = _flood_material(spec, [room])
        if level is None or name is None:
            return
        mat = self.material_id(spec.materials[name])
        uv = self._uv_scale[mat]
        if room.outline is None:
            (x0, y0, _), (x1, y1, _) = room.bounds
            self.add_quad((x0, y0, level), (x1, y0, level), (x1, y1, level), (x0, y1, level),
                          normal=(0, 0, 1), material=mat, flags=FLAG_PASSABLE)
            return
        at: Dict[Tuple[float, float], int] = {}

        def vertex(x, y):
            k = at.get((x, y))
            if k is None:
                k = at[(x, y)] = len(self.vertices)
                self.vertices.append(Vertex(x=x, y=y, z=level, nx=0, ny=0, nz=1, u=x * uv, v=-y * uv))
            return k

        outline = room.outline
        for cell in outline.cells:
            # Fanned from the Cell's centre like the floor: a Cell need not be convex.
            pts = [outline.verts[i] for i in cell]
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            for a, b in zip(pts, pts[1:] + pts[:1]):
                self.polygons.append(Polygon(vertex(cx, cy), vertex(*a), vertex(*b), mat, FLAG_PASSABLE))

    def _add_corridor_flood(self, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
        """A flooded room's water carried out into a corridor whose floor meets it under the
        water (step 318, S-318-Req-1): the room is entered by water. Every up-facing floor
        face the corridor added (from polygon ``start``) is cut at the water line
        (``corridor_water_line``) and the part under it gets a flat, non-collidable water
        surface, so the water runs up the corridor's slope to a shore where its floor rises
        out (``semantics.flood_level`` keeps that shore inside the corridor)."""
        level = corridor_water_line(cor, spec)
        rooms = [r for r in spec.rooms if r.id in (cor.from_room, cor.to_room)
                 and room_water_line(r, spec) == level]
        name = _flood_material(spec, rooms)
        if level is None or name is None:
            return
        mat = self.material_id(spec.materials[name])
        uv = self._uv_scale[mat]
        V = self.vertices
        pieces = []
        for p in self.polygons[start:]:
            if p.flags & FLAG_PASSABLE:
                continue
            tri = [(V[i].x, V[i].y, V[i].z) for i in (p.v1, p.v2, p.v3)]
            if min(t[2] for t in tri) >= level - 1e-6:
                continue
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri
            ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            n = math.sqrt(nx * nx + ny * ny + nz * nz)
            if n < 1e-12 or nz / n < 0.5:
                continue                    # walls, ceilings, slivers
            piece = _below_level(tri, level)
            if len(piece) >= 3:
                pieces.append(piece)
        at: Dict[Tuple[float, float], int] = {}

        def vertex(x, y):
            key = (_weld(x), _weld(y))
            k = at.get(key)
            if k is None:
                k = at[key] = len(self.vertices)
                self.vertices.append(Vertex(x=key[0], y=key[1], z=level, nx=0, ny=0, nz=1,
                                            u=key[0] * uv, v=-key[1] * uv))
            return k

        for piece in pieces:
            ids = [vertex(x, y) for x, y, _z in piece]
            for k in range(1, len(ids) - 1):
                if len({ids[0], ids[k], ids[k + 1]}) == 3:
                    self.polygons.append(Polygon(ids[0], ids[k], ids[k + 1], mat, FLAG_PASSABLE))

    # ------------------------------------------------------------------
    # Primitive: a lava pool sunk in a room's floor (step 246, S-246-Req-1)
    # ------------------------------------------------------------------

    def _add_lava(self, room: RoomSpec, spec: ZoneSpec, pools, tris, floor_mat: int) -> None:
        """The room's floor ``tris`` (each three (x, y, z) corners, counter-clockwise from
        above) less its lava ``pools`` (``semantics.LavaPool``), on welded vertices, then
        each pool's pit: rock sides from the floor's rim down to the bed, the bed, the
        passable lava sheet and its vent (``_add_vent``)."""
        from .semantics import FLOOD_MATERIAL, LAVA_MATERIAL, SLIME_MATERIAL, body_height, room_race
        uv = self._uv_scale[floor_mat]
        at: Dict[Tuple[float, float, float], int] = {}
        exact: List[Tuple[float, float, float]] = []

        def vertex(p):
            # Welded on the point's float32 rounded to 0.0001 u (``_weld``), but placed at the
            # corner's own position: the rounded one sat a hair off the walls' corner on the
            # same spot, which a 0.01 u key can split, an open seam to the gate (the f10
            # mine_delve case).
            key = (_weld(p[0]), _weld(p[1]), _weld(p[2]))
            k = at.get(key)
            if k is None:
                k = at[key] = len(self.vertices)
                x, y, z = (float(c) for c in p)
                exact.append((x, y, z))
                self.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1, u=x * uv, v=-y * uv))
            return k

        pieces = [list(t) for t in tris]
        for pool in pools:
            pieces = [q for p in pieces for q in _tri_less_rim(p, pool.rim)]
        for piece in pieces:
            ids = [vertex(p) for p in piece]
            for k in range(1, len(ids) - 1):
                if len({ids[0], ids[k], ids[k + 1]}) == 3:
                    self.polygons.append(Polygon(ids[0], ids[k], ids[k + 1], floor_mat, 0))

        lava = spec.materials.get(LAVA_MATERIAL)
        lava_mat = self.material_id(lava) if lava is not None else floor_mat
        water = spec.materials.get(FLOOD_MATERIAL)
        water_mat = self.material_id(water) if water is not None else floor_mat
        slime = spec.materials.get(SLIME_MATERIAL)
        slime_mat = self.material_id(slime) if slime is not None else water_mat
        h = body_height(room_race(spec, room))
        rim_pts = exact
        for pool in pools:
            rim = list(pool.rim)
            n = len(rim)
            bottom: List[Tuple[float, float]] = []      # the bed's ring: every side's foot
            # A crack's other pieces (step 339): its sides inside one are open to it.
            kin = [list(q.rim) for q in pools if q.stem == pool.stem and q is not pool]
            for i in range(n):
                a, b = rim[i], rim[(i + 1) % n]
                dx, dy = b[0] - a[0], b[1] - a[1]
                run = math.hypot(dx, dy)
                if run < 1e-9:
                    continue

                def along(t, a=a, b=b, dx=dx, dy=dy):
                    """The rim's point at ``t``: its own corners exactly at the ends, so
                    neighbouring sides and the bed meet on one point."""
                    return a if t == 0.0 else b if t == 1.0 else (a[0] + dx * t, a[1] + dy * t)
                on = {0.0: _floor_z_at(tris, *a), 1.0: _floor_z_at(tris, *b)}
                for x, y, z in rim_pts:
                    t = ((x - a[0]) * dx + (y - a[1]) * dy) / (run * run)
                    if 1e-6 < t < 1 - 1e-6 and abs((x - a[0]) * dy - (y - a[1]) * dx) / run < 1e-3:
                        on[t] = z
                ts = [0.0]
                for t in sorted(on)[1:-1]:
                    if (t - ts[-1]) * run >= 0.02 and (1.0 - t) * run >= 0.02:
                        ts.append(t)        # a crossing a hair from another is one corner
                ts.append(1.0)
                normal = (-dy / run, dx / run, 0.0)          # into the pit
                scale = self._uv_scale[floor_mat]
                for t0, t1 in zip(ts, ts[1:]):
                    if t1 - t0 < 1e-7:
                        continue
                    p, q = along(t0), along(t1)
                    bottom.append(p)
                    mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                    if any(_strictly_inside(mid, k) for k in kin):
                        continue
                    hp, hq = on[t0], on[t1]
                    s0, s1 = t0 * run, t1 * run
                    self._add_face([(p[0], p[1], pool.bed), (p[0], p[1], hp), (q[0], q[1], hq), (q[0], q[1], pool.bed)],
                                   [(-s0 * scale, -pool.bed * scale), (-s0 * scale, -hp * scale),
                                    (-s1 * scale, -hq * scale), (-s1 * scale, -pool.bed * scale)],
                                   normal, floor_mat)
            # The bed meets its sides edge to edge (step 252, S-252-Req-1): its ring is every
            # side's foot, split where the sides split, fanned from its middle (the ring is
            # convex, its extra points on the rim's edges) so no piece is a sliver.
            self._add_fan(bottom, pool.bed, floor_mat)
            if pool.kind == "dry":
                continue                    # a sunken floor or a pit (step 328): no sheet
            if pool.kind == "water":
                # A flooded room's pool (step 318), a basin or a slime pool (step 328): its
                # sheet, no vent.
                self._add_flat(rim, pool.surface, slime_mat if pool.form == "slime" else water_mat,
                               FLAG_PASSABLE)
                continue
            self._add_flat(rim, pool.surface, lava_mat, FLAG_PASSABLE)
            if pool.form != "lava":
                continue                    # a fissure glows in its crack, with no vent
            self._add_vent(pool, room.floor_z + min(VENT_OVER_H * h, VENT_OVER_MAX), h,
                           floor_mat, lava_mat)
            self._add_lavafall(room, spec, pool, tris, h, lava_mat)
        # A pool's island and its footbridge (step 328): closed solids, their tops floor.
        from .semantics import FOOTBRIDGE_DECK, lava_islands
        beds = {pool.stem: pool.bed for pool in pools}
        wall_mat = self.material_id(spec.materials[room.wall_material])
        for island, deck in lava_islands(spec, room):
            top = room.floor_z + island.height
            self._add_solid(island.plan, beds.get(island.steps_side, top - FOOTBRIDGE_DECK), top,
                            wall_mat, floor_mat, walkable=True)
            self._add_solid(deck.plan, top - FOOTBRIDGE_DECK, top, wall_mat, floor_mat, walkable=True)

    def _lava_quad(self, corners, normal, lava_mat: int) -> None:
        """A passable lava quad facing ``normal``, its corners turned to face it."""
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = corners[0], corners[1], corners[2]
        ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        if nx * normal[0] + ny * normal[1] + nz * normal[2] < 0:
            corners = corners[::-1]
        self._add_quad_flags(list(corners), normal, lava_mat, FLAG_PASSABLE)

    def _add_lavafall(self, room: RoomSpec, spec: ZoneSpec, pool, tris, h: float, lava_mat: int) -> None:
        """A forge pool's lavafall (step 328, S-328-Req-3): at ``LAVAFALL_CHANCE`` (drawn from
        the pool's stem), where a wall with no door stands within ``LAVAFALL_REACH_H`` of the
        rim, a passable lava strip ``LAVAFALL_WIDTH_H`` wide a hair proud of the wall from its
        top to the floor, across the floor to the rim and down the pit's side to the sheet.
        Mesh only: it changes no collision (``lavafall_path``)."""
        path = lavafall_path(room, spec, pool, h)
        if path is None:
            return
        wall, rim = path
        cx = sum(q[0] for q in pool.rim) / len(pool.rim)
        cy = sum(q[1] for q in pool.rim) / len(pool.rim)
        # Each wall edge's normal toward the pool, then each wall point moved off the wall once,
        # along its edges' mean, so the quads meeting there share it exactly.
        normals = []
        for (p, _lp, _hp), (q, _lq, _hq) in zip(wall, wall[1:]):
            ex, ey = q[0] - p[0], q[1] - p[1]
            run = math.hypot(ex, ey) or 1.0
            nx, ny = -ey / run, ex / run
            if nx * (cx - p[0]) + ny * (cy - p[1]) < 0:
                nx, ny = -nx, -ny
            normals.append((nx, ny))
        off = []
        for k, (p, _lo, _hi) in enumerate(wall):
            near = normals[max(0, k - 1):k + 1]
            mx, my = sum(n[0] for n in near), sum(n[1] for n in near)
            ml = math.hypot(mx, my) or 1.0
            off.append((p[0] + mx / ml * LAVAFALL_PROUD, p[1] + my / ml * LAVAFALL_PROUD))
        for k, ((p, lo_p, hi_p), (q, lo_q, hi_q)) in enumerate(zip(wall, wall[1:])):
            if math.dist(p, q) < 1e-6:
                continue
            (px, py), (qx, qy) = off[k], off[k + 1]
            self._lava_quad([(px, py, lo_p), (qx, qy, lo_q), (qx, qy, hi_q), (px, py, hi_p)],
                            (*normals[k], 0.0), lava_mat)
        # Across the floor: from the wall's foot to the rim, a hair over the floor.
        feet = off
        for k in range(len(feet) - 1):
            a0, a1, b0, b1 = feet[k], feet[k + 1], rim[k], rim[k + 1]
            n = max(1, math.ceil(max(math.dist(a0, b0), math.dist(a1, b1)) / LAVAFALL_STEP))
            row = []
            for t in range(n + 1):
                f = t / n
                row.append([(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for a, b in ((a0, b0), (a1, b1))])
            for (p0, p1), (q0, q1) in zip(row, row[1:]):
                quad = [(x, y, _floor_z_at(tris, x, y) + LAVAFALL_OVER) for x, y in (p0, p1, q1, q0)]
                if _poly_area_2d([c[:2] for c in quad]) > 1e-6:
                    self._lava_quad(quad, (0.0, 0.0, 1.0), lava_mat)
        # Down the pit's side to the sheet, a hair inside the rim.
        for a, b in zip(rim, rim[1:]):
            if math.dist(a, b) < 1e-6:
                continue
            pts = []
            for x, y in (a, b):
                dx, dy = cx - x, cy - y
                dl = math.hypot(dx, dy) or 1.0
                pts.append((x + dx / dl * LAVAFALL_PROUD, y + dy / dl * LAVAFALL_PROUD, _floor_z_at(tris, x, y)))
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dl = math.hypot(cx - mx, cy - my) or 1.0
            self._lava_quad([(pts[0][0], pts[0][1], pool.surface), (pts[1][0], pts[1][1], pool.surface),
                             pts[1], pts[0]], ((cx - mx) / dl, (cy - my) / dl, 0.0), lava_mat)

    def _add_flat(self, poly, z: float, mat: int, flags: int) -> None:
        """A flat, up-facing convex face over ``poly`` (counter-clockwise from above)."""
        uv = self._uv_scale[mat]
        base = len(self.vertices)
        for x, y in poly:
            self.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1, u=x * uv, v=-y * uv))
        for k in range(1, len(poly) - 1):
            self.polygons.append(Polygon(base, base + k, base + k + 1, mat, flags))

    def _add_fan(self, ring, z: float, mat: int) -> None:
        """A flat, up-facing face over the convex ``ring`` (counter-clockwise from above),
        fanned from its centroid on welded vertices: points on its edges stay corners."""
        if len(ring) < 3:
            return
        uv = self._uv_scale[mat]
        cx, cy = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
        base = len(self.vertices)
        for x, y in [(cx, cy)] + list(ring):
            self.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1, u=x * uv, v=-y * uv))
        m = len(ring)
        for k in range(m):
            self.polygons.append(Polygon(base, base + 1 + k, base + 1 + (k + 1) % m, mat, 0))

    def _add_quad_flags(self, corners, normal, mat: int, flags: int) -> None:
        """``add_quad`` for any four corners, with ``flags``."""
        self.add_quad(*corners, normal=normal, material=mat, flags=flags)

    def _add_vent(self, pool, top: float, h: float, rock_mat: int, lava_mat: int) -> None:
        """The pool's source: a rock cone from the bed to ``top`` toward the pool's far end
        (``vent_plan``), a lava sheet in its crater and a crack of lava down its side that
        faces the pool's middle into the sheet. Its sides are too steep to stand on."""
        plan = vent_plan(pool.rim, h)
        if plan is None:
            return
        (mx, my), rb, rt = plan
        cx = sum(p[0] for p in pool.rim) / len(pool.rim)
        cy = sum(p[1] for p in pool.rim) / len(pool.rim)
        n = VENT_SIDES
        ang = [2 * math.pi * k / n for k in range(n)]
        base = [(mx + rb * math.cos(t), my + rb * math.sin(t)) for t in ang]
        ring = [(mx + rt * math.cos(t), my + rt * math.sin(t)) for t in ang]
        best, best_dot = 0, -2.0
        for k in range(n):
            k2 = (k + 1) % n
            mid = (ang[k] + ang[k2] + (2 * math.pi if k2 == 0 else 0)) / 2
            nx, ny = math.cos(mid), math.sin(mid)
            slope = (rb - rt) / max(top - pool.bed, 1e-9)
            norm = math.sqrt(1 + slope * slope)
            normal = (nx / norm, ny / norm, slope / norm)
            self._add_quad_flags([(base[k][0], base[k][1], pool.bed), (base[k2][0], base[k2][1], pool.bed),
                                  (ring[k2][0], ring[k2][1], top), (ring[k][0], ring[k][1], top)],
                                 normal, rock_mat, 0)
            # The crater's lip, a hair deep, facing in.
            self._add_quad_flags([(ring[k2][0], ring[k2][1], top - VENT_CRATER),
                                  (ring[k][0], ring[k][1], top - VENT_CRATER),
                                  (ring[k][0], ring[k][1], top), (ring[k2][0], ring[k2][1], top)],
                                 (-nx, -ny, 0.0), rock_mat, 0)
            dot = nx * (cx - mx) + ny * (cy - my)
            if dot > best_dot:
                best, best_dot = k, dot
        self._add_flat(ring, top - VENT_CRATER, lava_mat, FLAG_PASSABLE)
        # The crack: the middle of the chosen side, from the lip down to the sheet.
        k, k2 = best, (best + 1) % n
        f = (top - pool.surface) / max(top - pool.bed, 1e-9)

        def on_side(s: float, depth: float):
            tx = ring[k][0] + (ring[k2][0] - ring[k][0]) * s
            ty = ring[k][1] + (ring[k2][1] - ring[k][1]) * s
            bx = base[k][0] + (base[k2][0] - base[k][0]) * s
            by = base[k][1] + (base[k2][1] - base[k][1]) * s
            return (tx + (bx - tx) * depth, ty + (by - ty) * depth, top + (pool.bed - top) * depth)

        mid = (ang[k] + ang[k2] + (2 * math.pi if k2 == 0 else 0)) / 2
        ox, oy = VENT_PROUD * math.cos(mid), VENT_PROUD * math.sin(mid)
        lo, hi = 0.5 - VENT_CRACK / 2, 0.5 + VENT_CRACK / 2
        quad = [on_side(lo, f), on_side(hi, f), on_side(hi, 0.0), on_side(lo, 0.0)]
        quad = [(x + ox, y + oy, z) for x, y, z in quad]
        self._add_quad_flags(quad, (math.cos(mid), math.sin(mid), 0.0), lava_mat, FLAG_PASSABLE)

    def _add_room_wall(self, room: RoomSpec, side: str, a: float, b: float,
                       lo: float, hi: float, wall_mat: int) -> None:
        """One inward-facing rectangle of a room wall, spanning a..b along the
        wall (a < b) and lo..hi in Z. Corner order matches the whole-wall quads
        so an uncut wall is byte-identical to the historic build."""
        (x0, y0, _), (x1, y1, _) = room.bounds
        if side == "S":     # y = y0, normal +Y
            self.add_quad((a, y0, lo), (a, y0, hi), (b, y0, hi), (b, y0, lo),
                          normal=(0, 1, 0), material=wall_mat)
        elif side == "N":   # y = y1, normal -Y
            self.add_quad((b, y1, lo), (b, y1, hi), (a, y1, hi), (a, y1, lo),
                          normal=(0, -1, 0), material=wall_mat)
        elif side == "W":   # x = x0, normal +X
            self.add_quad((x0, b, lo), (x0, b, hi), (x0, a, hi), (x0, a, lo),
                          normal=(1, 0, 0), material=wall_mat)
        else:               # "E": x = x1, normal -X
            self.add_quad((x1, a, lo), (x1, a, hi), (x1, b, hi), (x1, b, lo),
                          normal=(-1, 0, 0), material=wall_mat)

    # ------------------------------------------------------------------
    # Primitive: what stands in a room (step 9, generators/room_features.py)
    # ------------------------------------------------------------------

    def _add_features(self, room: RoomSpec, spec: ZoneSpec) -> None:
        if not room.features:
            return
        wall_mat = self.material_id(spec.materials[room.wall_material])
        floor_mat = self.material_id(spec.materials[room.floor_material])
        for feat in room.features:
            if feat.kind == SUNKEN:
                self._add_sunken_steps(feat, room, wall_mat, floor_mat)
                continue
            if feat.kind == PIT:
                self._add_cut_ramp(feat, room, spec, wall_mat, floor_mat)
                continue
            top = feat.height if feat.height > 0 else room.height
            self._add_solid(feat.plan, room.floor_z, room.floor_z + top, wall_mat,
                            floor_mat if feat.kind == "dais" else wall_mat,
                            walkable=feat.kind == "dais", shown_top=_shows_top(feat, room))
            if feat.kind == "dais":
                self._add_dais_steps(feat, room, wall_mat, floor_mat)

    def _band_walls(self, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
        """Paint the room's walls in bands on the one flat wall (S-453), as a wall rises from
        a plinth to a cornice: ``room.wall_base`` on the lower part, a ``room.wall_trim``
        course capping it (a brick shelf), the room's wall above, and a ``room.wall_cap``
        trim along the wall's top under the ceiling (``_cap_walls``). Every wall face of the
        room's own wall material from polygon ``start`` on is cut at the band's lines into
        pieces on the same plane; only their textures change.

        The base's top is ``WALL_BASE_SHARE`` of the wall's height over the room's floor
        (``WALL_BASE_MIN`` to ``WALL_BASE_MAX`` u). A base of block texture (the dungeon's
        own brick) keeps the world mapping of the walls round it and the band's lines snap to
        its joints, so the courses run on unbroken and the shelf stands on a joint. The wall
        above starts a whole tile at the shelf's top, so its rows stand whole on the shelf."""
        base = getattr(room, "wall_base", "") or ""
        if base not in spec.materials:
            self._cap_walls(room, spec, start)
            return
        trim = getattr(room, "wall_trim", "") or ""
        wall_mat = self.material_id(spec.materials[room.wall_material])
        base_mat = self.material_id(spec.materials[base])
        trim_mat = self.material_id(spec.materials[trim]) if trim in spec.materials else None
        (_, _, z0), (_, _, z1) = room.bounds
        top = z0 + min(max(WALL_BASE_SHARE * (z1 - z0), WALL_BASE_MIN), WALL_BASE_MAX, 0.5 * (z1 - z0))
        depth = WALL_TRIM if trim_mat is not None else 0.0
        cut = top - depth
        courses = _courses_per_tile(base)
        if courses:
            # The base ends on a joint of the dungeon's brick; the shelf stands on it.
            course = 1.0 / (courses * self._uv_scale[base_mat])
            cut = max(round(cut / course), math.ceil((z0 + 1.0) / course)) * course
            top = cut + depth
        s_wall = self._uv_scale[wall_mat]
        bands = [(-math.inf, cut, base_mat)]
        if trim_mat is not None:
            bands.append((cut, top, trim_mat))
        bands.append((top, math.inf, wall_mat))
        kept: List[Polygon] = []
        corners = set()
        for poly in self.polygons[start:]:
            vs = [self.vertices[i] for i in (poly.v1, poly.v2, poly.v3)]
            zs = [v.z for v in vs]
            own = poly.material == wall_mat
            steep = all(abs(v.nz) <= 0.7 for v in vs)
            if own and steep and min(zs) >= top - 1e-6:
                # Wholly above the shelf: the wall's own texture, a whole tile at the shelf.
                ids = []
                for v in vs:
                    ids.append(len(self.vertices))
                    self.vertices.append(replace(v, v=(top - v.z) * s_wall))
                kept.append(Polygon(ids[0], ids[1], ids[2], poly.material, poly.flags))
                continue
            # Any other wall face of the room crossing the lines (a mouth's, a jamb's) is cut on
            # them too, its own texture kept, so every edge it shares with the bands is split
            # alike: no T-junction, no edge with one face.
            crosses = any(min(zs) < line - 1e-6 and max(zs) > line + 1e-6 for line in (cut, top))
            if not steep or min(zs) >= top - 1e-6 or not (own or crosses):
                kept.append(poly)
                continue
            for lo, hi, mat in bands:
                if not own:
                    mat = poly.material
                piece = _clip_z(vs, lo, hi)
                if len(piece) < 3:
                    continue
                k = self._uv_scale[mat] / s_wall if own else 1.0
                ids = []
                for v in piece:
                    if own and mat == trim_mat:
                        u, w = v.u * k, (top - v.z) / depth
                    elif own and mat == wall_mat:
                        u, w = v.u, (top - v.z) * s_wall
                    else:
                        u, w = v.u * k, v.v * k
                    if min(abs(v.z - cut), abs(v.z - top)) < 1e-6:
                        corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                    ids.append(len(self.vertices))
                    self.vertices.append(replace(v, u=u, v=w))
                for j in range(1, len(ids) - 1):
                    kept.append(Polygon(ids[0], ids[j], ids[j + 1], mat, poly.flags))
        self.polygons[start:] = kept
        if corners:
            # A line's new corner on a wall's foot that runs up a ramp lies inside the edge the
            # wall shares with that floor: the floor takes it too, so no edge is left with one
            # face (an open seam the walk gate turns away).
            self._close_cuts(start, -1, sorted(corners), skip=set())
        self._cap_walls(room, spec, start)

    def _cap_walls(self, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
        """A ``room.wall_cap`` trim ``WALL_CAP`` u deep along the top of the room's walls, where
        they meet the ceiling (S-453), as a cornice: it follows the wall's top edge where the
        ceiling slopes or curves, and covers whatever part of the wall's pattern the ceiling
        cuts off. Each flat wall's top edge is found from its faces (the highest of them along
        the wall); its faces are cut at the line ``WALL_CAP`` under that edge, and at the
        edge's bends where the cut needs them. The trim's ``v`` runs down from the edge."""
        cap = getattr(room, "wall_cap", "") or ""
        if cap not in spec.materials:
            return
        import numpy as np
        wall_mat = self.material_id(spec.materials[room.wall_material])
        cap_mat = self.material_id(spec.materials[cap])
        # One cap tile is as wide as the cap is deep, so a patterned cornice (a course of
        # bone ends) keeps its shapes square whatever the room's texel density; a plain
        # profile reads the same at any width.
        k = 1.0 / (self._uv_scale[wall_mat] * WALL_CAP)
        # The room's own wall faces, grouped by the flat wall (plane) they lie on.
        # Only faces wholly in the room's Box: a wall face that runs on past it (up a shaft,
        # into the room beside) is left whole, as the walk gate reads the room by its Box.
        (bx0, by0, bz0), (bx1, by1, bz1) = room.bounds
        tol = 0.05
        groups: Dict[Tuple, List[int]] = {}
        for i in range(start, len(self.polygons)):
            p = self.polygons[i]
            if p.material != wall_mat:
                continue
            a, b, c = (self.vertices[j] for j in (p.v1, p.v2, p.v3))
            if not all(bx0 - tol <= v.x <= bx1 + tol and by0 - tol <= v.y <= by1 + tol
                       and bz0 - tol <= v.z <= bz1 + tol for v in (a, b, c)):
                continue
            n = np.cross(np.array([b.x - a.x, b.y - a.y, b.z - a.z]), np.array([c.x - a.x, c.y - a.y, c.z - a.z]))
            h = math.hypot(n[0], n[1])
            if h < 1e-9 or abs(n[2]) > 0.7 * float(np.linalg.norm(n)):
                continue
            nx, ny = n[0] / h, n[1] / h
            key = (round(nx, 2), round(ny, 2), round(nx * a.x + ny * a.y, 1))
            groups.setdefault(key, []).append(i)
        out: Dict[int, List[Polygon]] = {}
        corners = set()
        for (nx, ny, _d), idx in groups.items():
            along = lambda v: -ny * v.x + nx * v.y          # noqa: E731
            faces = [[self.vertices[j] for j in (self.polygons[i].v1, self.polygons[i].v2, self.polygons[i].v3)]
                     for i in idx]
            spans = [(min(along(v) for v in f), max(along(v) for v in f)) for f in faces]

            def top_at(f, s):
                """The highest point of face *f* over ``along == s``."""
                best = -math.inf
                for m in range(3):
                    p, q = f[m], f[(m + 1) % 3]
                    sp, sq = along(p), along(q)
                    if abs(sq - sp) < 1e-9:
                        if abs(s - sp) < 1e-6:
                            best = max(best, p.z, q.z)
                        continue
                    t = (s - sp) / (sq - sp)
                    if -1e-6 <= t <= 1 + 1e-6:
                        best = max(best, p.z + (q.z - p.z) * t)
                return best

            cuts = sorted({round(along(v), 4) for f in faces for v in f})
            lines = []                                       # (s0, s1, z at s0, slope)
            for s0, s1 in zip(cuts, cuts[1:]):
                if s1 - s0 < 1e-4:
                    continue
                over = [f for f, (lo, hi) in zip(faces, spans) if lo <= s0 + 1e-6 and hi >= s1 - 1e-6]
                if not over:
                    continue
                za = max(top_at(f, s0) for f in over)
                zb = max(top_at(f, s1) for f in over)
                slope = (zb - za) / (s1 - s0)
                if lines and abs(lines[-1][1] - s0) < 1e-6 and abs(lines[-1][3] - slope) < 1e-6 \
                        and abs(lines[-1][2] + lines[-1][3] * (s0 - lines[-1][0]) - za) < 1e-4:
                    lines[-1] = (lines[-1][0], s1, lines[-1][2], slope)
                else:
                    lines.append((s0, s1, za, slope))
            for i, f in zip(idx, faces):
                lo, hi = min(along(v) for v in f), max(along(v) for v in f)
                pieces: List[Tuple[List, int]] = []
                rest = []
                for s0, s1, za, slope in lines:
                    if s1 <= lo + 1e-6 or s0 >= hi - 1e-6:
                        continue
                    edge = lambda v, s0=s0, za=za, slope=slope: za + slope * (along(v) - s0)  # noqa: E731
                    if all(v.z < edge(v) - WALL_CAP + 1e-6 for v in f):
                        continue
                    part = f
                    if s0 > lo + 1e-6:
                        part = _clip_keep(part, lambda v, s0=s0: along(v) - s0)
                    if s1 < hi - 1e-6:
                        part = _clip_keep(part, lambda v, s1=s1: s1 - along(v))
                    if not part:
                        continue
                    upper = _clip_keep(part, lambda v, e=edge: v.z - (e(v) - WALL_CAP))
                    lower = _clip_keep(part, lambda v, e=edge: (e(v) - WALL_CAP) - v.z)
                    if upper:
                        pieces.append(([replace(v, u=v.u * k, v=max(0.0, edge(v) - v.z) / WALL_CAP)
                                        for v in upper], cap_mat))
                    if lower:
                        rest.append(lower)
                if not pieces:
                    continue
                # The part of the face outside every bend's span that the cap reaches keeps its
                # place too: cut the face at the spans' ends it crosses and keep what lies out.
                covered = [(max(s0, lo), min(s1, hi)) for s0, s1, za, slope in lines
                           if not (s1 <= lo + 1e-6 or s0 >= hi - 1e-6)]
                ends = sorted({e for c_ in covered for e in c_} | {lo, hi})
                for e0, e1 in zip(ends, ends[1:]):
                    if any(c0 <= e0 + 1e-6 and c1 >= e1 - 1e-6 for c0, c1 in covered):
                        continue
                    part = _clip_keep(_clip_keep(f, lambda v, e0=e0: along(v) - e0), lambda v, e1=e1: e1 - along(v))
                    if part:
                        rest.append(part)
                pieces += [(r, wall_mat) for r in rest]
                polys = []
                for vs_, mat in pieces:
                    ids = []
                    for v in vs_:
                        corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                        ids.append(len(self.vertices))
                        self.vertices.append(v)
                    for j in range(1, len(ids) - 1):
                        polys.append(Polygon(ids[0], ids[j], ids[j + 1], mat, self.polygons[i].flags))
                out[i] = polys
        if not out:
            return
        new: List[Polygon] = []
        for i in range(start, len(self.polygons)):
            new.extend(out.get(i, [self.polygons[i]]))
        self.polygons[start:] = new
        # The cut's new corners on edges the cap shares with the ceiling and the walls beside it.
        self._close_cuts(start, -1, sorted(corners), skip=set())
        self._drop_slivers(start)

    def _hole_edges(self, start, axis, at, along, c0, c1, top, floor, cap_mat, tol=0.05):
        """The edges ``(c0, c1, top)`` of the hole a doorway leaves in a flat wall: the
        corridor's own (*c0*, *c1*, *top*) widened to the nearest wall faces beside and over
        it, so a splayed mouth's wider hole is framed from its own edges. A side with no wall
        face near (within ``SURROUND_MAX * 2``) keeps the corridor's edge."""
        mid, reachd = (c0 + c1) / 2, SURROUND_MAX * 2
        left, right, over = [], [], []
        for p in self.polygons[start:]:
            if p.material == cap_mat:
                continue
            vs = [self.vertices[j] for j in (p.v1, p.v2, p.v3)]
            if not all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
                continue
            a0, a1 = min(along(v) for v in vs), max(along(v) for v in vs)
            z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
            if z0 < top - tol and z1 > floor + tol:
                if a1 <= mid + tol and a1 > c0 - reachd:
                    left.append(a1)
                elif a0 >= mid - tol and a0 < c1 + reachd:
                    right.append(a0)
            if a0 < mid < a1 and z0 > floor + tol and z0 < top + reachd:
                over.append(z0)
        return (min(c0, max(left)) if left else c0, max(c1, min(right)) if right else c1,
                max(top, min(over)) if over else top)

    def _wall_courses(self, start, axis, at, along, mid, skip, cols, sur_mat, tol=0.05):
        """The wall's courses at a doorway, for a frame laid in the wall's own masonry: a
        function ``q(z)`` giving the frame-texture course index (whole numbers on the wall's
        bed joints) at height *z*, and ``dq/dz``; ``None`` where no wall face on the plane
        near *mid* shows how its texture runs."""
        best = None
        for p in self.polygons[start:]:
            if p.material in skip:
                continue
            vs = [self.vertices[j] for j in (p.v1, p.v2, p.v3)]
            if not all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
                continue
            m = [[along(v), v.z, 1.0] for v in vs]
            det = (m[0][0] * (m[1][1] - m[2][1]) - m[0][1] * (m[1][0] - m[2][0])
                   + (m[1][0] * m[2][1] - m[2][0] * m[1][1]))
            if abs(det) < 1e-6:
                continue
            gap = min(abs(along(v) - mid) for v in vs)
            if best is None or gap < best[0]:
                best = (gap, vs, p.material)
        if best is None:
            return None
        _, vs, mat = best
        import numpy as np
        a, b_, c = np.linalg.solve(np.array([[along(v), v.z, 1.0] for v in vs]),
                                   np.array([v.v for v in vs]))
        k = cols * self._uv_scale[sur_mat] / self._uv_scale[mat]
        return None if abs(b_) < 1e-9 else (lambda z: k * (a * mid + b_ * z + c), k * b_)

    def _set_walls(self, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
        """Lay the room's wall's matched tiles (the user, Dec 19; ``textures/matched.py``):
        a frieze course round the room just over its door heads (``room.wall_frieze``) and a
        carved panel in each stretch of wall wide enough between its doors and corners
        (``room.wall_panel``). Each piece covers exactly the carved rows of its tile and its
        UVs are the wall's own shifted by whole courses (and, a panel, along the wall), so its
        edges fall on the wall's bed joints and the wall's texel density is kept; the wall's
        faces of the room's own material from polygon ``start`` on are cut round them."""
        frieze_n = getattr(room, "wall_frieze", "") or ""
        panel_n = getattr(room, "wall_panel", "") or ""
        if frieze_n not in spec.materials and panel_n not in spec.materials:
            return
        from generators.textures.factory import matched_layout
        wall = spec.materials[room.wall_material]
        lay = matched_layout(room.wall_material, wall.color)
        if lay is None:
            return
        import numpy as np
        wall_mat = self.material_id(wall)
        s = self._uv_scale[wall_mat]
        pitch, off = lay["pitch"][0] / 256.0, lay["offset"][0] / 256.0       # in v units
        course = pitch / s                                                  # world units
        (bx0, by0, bz0), (bx1, by1, bz1) = room.bounds
        tol = 0.05
        planes = {"N": (1, by1), "S": (1, by0), "E": (0, bx1), "W": (0, bx0)}
        # Each side's own faces, and how its texture runs on it (``u``, ``v`` of along, z).
        maps = {}
        for side, (axis, at) in planes.items():
            along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
            for p in self.polygons[start:]:
                if p.material != wall_mat:
                    continue
                vs = [self.vertices[j] for j in (p.v1, p.v2, p.v3)]
                if not all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
                    continue
                m = np.array([[along(v), v.z, 1.0] for v in vs])
                if abs(np.linalg.det(m)) < 1e-6:
                    continue
                cu = np.linalg.solve(m, np.array([v.u for v in vs]))
                cv = np.linalg.solve(m, np.array([v.v for v in vs]))
                if abs(cv[1]) < 1e-9:
                    continue
                maps[side] = (axis, at, along, cu, cv)
                break
        if not maps:
            return
        # Doors: the frieze runs over the highest head with its frame; panels keep clear of
        # every frame.
        openings = [(side, c0, c1, top) for _c, _e, side, c0, c1, top, _f in _corridor_openings(room, spec)]
        fw = SURROUND_MAX * SURROUND_HEAD
        sur = getattr(room, "door_surround", "") or ""
        if sur in spec.materials:
            from generators.textures.recipes import resolve
            rec = resolve(sur)
            laid = (rec.params.get("frame") or None) if rec is not None else None
            if laid:
                fw = laid["band"] / 256.0 / self._uv_scale[self.material_id(spec.materials[sur])]
        clear = max((top for *_x, top in openings), default=bz0) + 1.35 * fw + course
        wall_top = min(max(self.vertices[j].z for p in self.polygons[start:] if p.material == wall_mat
                           for j in (p.v1, p.v2, p.v3)
                           if abs((self.vertices[j].x if axis == 0 else self.vertices[j].y) - at) <= tol)
                       for axis, at, *_r in maps.values())
        # A joint's height on a side: v is a*along + b*z + c there; joints where v is on the
        # courses (``off`` + k ``pitch``, any tile).
        rects: Dict[str, List[Tuple]] = {}
        plane_faces: Dict[str, List] = {}
        f0, f1 = (y / 256.0 for y in lay["frieze"])
        p0, p1, x0, x1 = (y / 256.0 for y in lay["panel"])
        _ax, _at, along0, _cu, cv0 = next(iter(maps.values()))
        a_mid = ((bx0 + bx1) if _ax == 1 else (by0 + by1)) / 2
        up = -1.0 if cv0[1] < 0 else 1.0           # v's way as z rises

        def joint(z, way):
            """The wall's bed joint nearest *z* on its *way* (+1 at or over it, -1 at or
            under it), from v = ``off`` + k ``pitch``."""
            v = cv0[0] * a_mid + cv0[1] * z + cv0[2]
            k = (v - off) / pitch
            k = math.floor(k + 1e-6) if way * up < 0 else math.ceil(k - 1e-6)
            return (off + k * pitch - cv0[0] * a_mid - cv0[2]) / cv0[1]
        band = None
        if frieze_n in spec.materials:
            h = (f1 - f0) / s
            # Its lines keep clear of every height the wall's faces already have a corner at, so
            # no cut runs a hair beside one (a sliver the walk gate's 0.01 u rounding reads as a
            # seam): a course higher where one would.
            lines = {round(self.vertices[j].z, 3) for p in self.polygons[start:] if p.material == wall_mat
                     for j in (p.v1, p.v2, p.v3)}
            z_b = joint(clear, +1)
            for _ in range(4):
                if not any(0.0 < abs(z - l) < 0.03 for z in (z_b, z_b + h) for l in lines):
                    break
                z_b = joint(z_b + course * 0.5, +1)
            if z_b + h <= wall_top - 0.5 * course:
                band = (z_b, z_b + h)
        panel_top = (band[0] if band else wall_top) - course
        ph, pw = (p1 - p0) / s, (x1 - x0) / s
        if panel_n in spec.materials and panel_top - (bz0 + course) >= ph:
            # Centred between the floor and the frieze, on a joint.
            mid = (bz0 + course + panel_top) / 2
            pz0 = joint(mid - ph / 2, -1)
            if pz0 < bz0 + course - 1e-6:
                pz0 = joint(bz0 + course, +1)
            if pz0 + ph > panel_top + 1e-6:
                pz0 = None
        else:
            pz0 = None
        if pz0 is not None:
            for side, (axis, at, along, cu, cv) in maps.items():
                lo_e, hi_e = (bx0, bx1) if axis == 1 else (by0, by1)
                cuts = sorted((c0 - 1.6 * fw, c1 + 1.6 * fw) for sd, c0, c1, _t in openings if sd == side)
                spans, cur = [], lo_e + course
                for a, b in cuts:
                    if a > cur:
                        spans.append((cur, a))
                    cur = max(cur, b)
                if hi_e - course > cur:
                    spans.append((cur, hi_e - course))
                # Nothing standing near the wall in front of a panel (a pillar, a dais).
                near_f = []
                for f in getattr(room, "features", []) or []:
                    pts = [(x, y) for x, y in f.plan]
                    gap = min(abs((y if axis == 1 else x) - at) for x, y in pts)
                    if gap < 1.5 * pw:
                        alo = [x if axis == 1 else y for x, y in pts]
                        near_f.append((min(alo) - course, max(alo) + course))
                for a, b in spans:
                    n = int((b - a) // (pw * 2.5))
                    if b - a < pw * 1.4 or n < 1:
                        continue
                    step = (b - a) / n
                    for k in range(n):
                        c = a + step * (k + 0.5)
                        r_ = (c - pw / 2, c + pw / 2, pz0, pz0 + ph)
                        if any(lo_f < r_[1] and hi_f > r_[0] for lo_f, hi_f in near_f):
                            continue
                        if not self._wall_covers(plane_faces.setdefault(side, [
                                [self.vertices[j] for j in (p.v1, p.v2, p.v3)] for p in self.polygons[start:]
                                if p.material == wall_mat and all(abs(((self.vertices[j].x if axis == 0 else self.vertices[j].y)) - at) <= tol
                                                                  for j in (p.v1, p.v2, p.v3))]), along, r_):
                            continue
                        rects.setdefault(side, []).append(r_)
        if band is None and not rects:
            return
        fr_mat = self.material_id(spec.materials[frieze_n]) if band else None
        pa_mat = self.material_id(spec.materials[panel_n]) if rects else None
        new: List[Polygon] = []          # faces left whole
        cut: List[Polygon] = []          # the pieces of the faces cut
        cut_p: List[Polygon] = []        # ... on a wall that takes a panel
        corners = set()
        cut_planes = set()
        for p in self.polygons[start:]:
            vs = [self.vertices[j] for j in (p.v1, p.v2, p.v3)]
            side = None
            fit = None
            if p.material == wall_mat and all(bx0 - tol <= v.x <= bx1 + tol and by0 - tol <= v.y <= by1 + tol
                                              for v in vs):
                for sd, (axis, at, *_r) in maps.items():
                    if all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
                        side = sd
                        break
                if side is None:
                    # An angled wall (a cut corner): the frieze runs round it too.
                    fit = self._face_uv_fit(vs)
            if side is None and fit is None:
                new.append(p)
                continue
            if side is not None:
                axis, at, along, cu, cv = maps[side]
            else:
                axis, at = None, None
                along, cu, cv = fit
            pieces = []
            rest = [vs]
            zs_ = [v.z for v in vs]
            if band is not None and min(zs_) < band[1] - 1e-6 and max(zs_) > band[0] + 1e-6:
                z0_, z1_ = band
                nxt = []
                for part in rest:
                    lo_ = _clip_keep(part, lambda v: z0_ - v.z)
                    hi_ = _clip_keep(part, lambda v: v.z - z1_)
                    over = _clip_keep(part, lambda v: v.z - z0_)
                    mid_ = _clip_keep(over, lambda v: z1_ - v.z) if over else []
                    nxt += [x for x in (lo_, hi_) if x]
                    if mid_:
                        # The frieze's rows over the band: v shifted so its foot is row f1.
                        dv = f1 - (cv[0] * along(mid_[0]) + cv[1] * z0_ + cv[2])
                        pieces.append(([replace(v, v=v.v + dv) for v in mid_], fr_mat))
                rest = nxt
            for (a0, a1, z0_, z1_) in (rects.get(side, ()) if side is not None else ()):
                nxt = []
                for part in rest:
                    if max(along(v) for v in part) <= a0 or min(along(v) for v in part) >= a1 \
                            or max(v.z for v in part) <= z0_ or min(v.z for v in part) >= z1_:
                        nxt.append(part)
                        continue
                    inside = part
                    for f in (lambda v: along(v) - a0, lambda v: a1 - along(v),
                              lambda v: v.z - z0_, lambda v: z1_ - v.z):
                        inside = _clip_keep(inside, f) if inside else inside
                    if not inside:
                        nxt.append(part)
                        continue
                    # Peel the rows over and under it first, then beside it within its rows,
                    # so its sides are cut only as high as it is (never down to a sloping
                    # foot, where the cut's corner would sit a rounding off the floor's).
                    for f in (lambda v: z0_ - v.z, lambda v: v.z - z1_,
                              lambda v: a0 - along(v), lambda v: along(v) - a1):
                        out_ = _clip_keep(part, f)
                        if out_:
                            nxt.append(out_)
                        part = _clip_keep(part, lambda v, f=f: -f(v))
                        if not part:
                            break
                    # The panel's rows and columns: v so its foot is row p1, u so its side
                    # with the lower u is column x0.
                    dv = p1 - (cv[0] * (a0 + a1) / 2 + cv[1] * z0_ + cv[2])
                    u_lo = min(cu[0] * a0, cu[0] * a1) + cu[1] * (z0_ + z1_) / 2 + cu[2]
                    du = x0 - u_lo
                    pieces.append(([replace(v, u=v.u + du, v=v.v + dv) for v in inside], pa_mat))
                rest = nxt
            for part in rest:
                pieces.append((part, p.material))
            if len(pieces) == 1 and pieces[0][1] == p.material and len(pieces[0][0]) == 3:
                new.append(p)
                continue
            if axis is not None:
                # The cuts run beside the wall's own lines: the plane is welded.
                cut_planes.add((axis, at))
            # Only the corners the cuts made (on a band's or a panel's lines): the faces round
            # take those; the face's own corners they share already.
            zl = [z for z in (band or ())] + [z for r_ in (rects.get(side, ()) if side else ()) for z in r_[2:]]
            al = [a for r_ in (rects.get(side, ()) if side else ()) for a in r_[:2]]
            for vs_, mat in pieces:
                ids = []
                for v in vs_:
                    if any(abs(v.z - z) < 1e-4 for z in zl) or any(abs(along(v) - a) < 1e-4 for a in al):
                        corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                    ids.append(len(self.vertices))
                    self.vertices.append(v)
                for j in range(1, len(ids) - 1):
                    (cut_p if axis is not None and rects.get(side) else cut).append(
                        Polygon(ids[0], ids[j], ids[j + 1], mat, p.flags))
        # The faces left whole first, the cut pieces after them: the sliver pass reads only the
        # pieces, and the corner pass only the whole faces a cut line runs into.
        self.polygons[start:] = new + cut + cut_p
        if corners:
            zl = list(band or ()) + [z for rs in rects.values() for r_ in rs for z in r_[2:]]
            boxes = [r_ for rs in rects.values() for r_ in rs]
            touch = set()
            for p in new:
                zs = [self.vertices[j].z for j in (p.v1, p.v2, p.v3)]
                lo_z, hi_z = min(zs), max(zs)
                if any(lo_z + 1e-6 < z < hi_z - 1e-6 for z in zl) or \
                        any(lo_z < r_[3] + 1e-3 and hi_z > r_[2] - 1e-3 for r_ in boxes):
                    touch.add(id(p))
            touch.update(id(p) for p in cut + cut_p)
            self._close_cuts(start, -1, sorted(corners), skip=set(), only=touch)
        if cut_planes:
            self._drop_slivers(start, sorted(cut_planes))

    @staticmethod
    def _face_uv_fit(vs):
        """For a level-facing wall face *vs*: ``(along, cu, cv)``, how far a point lies along it
        and its ``u`` and ``v`` as ``c[0] * along + c[1] * z + c[2]``; ``None`` for a face
        that isn't upright or whose texture doesn't run up it."""
        import numpy as np
        a, b, c = vs
        n = np.cross([b.x - a.x, b.y - a.y, b.z - a.z], [c.x - a.x, c.y - a.y, c.z - a.z])
        ln = float(np.linalg.norm(n))
        if ln < 1e-9 or abs(n[2]) > 0.3 * ln:
            return None
        h = math.hypot(n[0], n[1])
        tx, ty = -n[1] / h, n[0] / h
        along = lambda v, tx=tx, ty=ty: tx * v.x + ty * v.y     # noqa: E731
        m = np.array([[along(v), v.z, 1.0] for v in vs])
        if abs(np.linalg.det(m)) < 1e-9:
            return None
        cu = np.linalg.solve(m, np.array([v.u for v in vs]))
        cv = np.linalg.solve(m, np.array([v.v for v in vs]))
        if abs(cv[1]) < 1e-9:
            return None
        return along, cu, cv

    @staticmethod
    def _wall_covers(faces, along, rect) -> bool:
        """Whether *faces* (a wall plane's own faces, as corner lists) cover all of *rect*
        (``(a0, a1, z0, z1)``, along and up): no opening, corner or other face cuts into it."""
        a0, a1, z0, z1 = rect
        got = 0.0
        for vs in faces:
            if max(along(v) for v in vs) <= a0 or min(along(v) for v in vs) >= a1 \
                    or max(v.z for v in vs) <= z0 or min(v.z for v in vs) >= z1:
                continue
            part = vs
            for f in (lambda v: along(v) - a0, lambda v: a1 - along(v), lambda v: v.z - z0, lambda v: z1 - v.z):
                part = _clip_keep(part, f) if part else part
            if len(part) >= 3:
                pts = [(along(v), v.z) for v in part]
                got += abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2
        return got >= (a1 - a0) * (z1 - z0) * 0.995

    @staticmethod
    def _on_course(q_at, dq, target, least):
        """The height of the wall's bed joint nearest *target* that is no lower than *least*."""
        qt = q_at(target)
        cands = [target + (n - qt) / dq for n in (math.floor(qt) - 1, math.floor(qt), math.ceil(qt), math.ceil(qt) + 1)]
        cands = [z for z in cands if z >= least - 1e-6]
        return min(cands, key=lambda z: abs(z - target)) if cands else target

    def _surround_doors(self, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
        """A dressed stone surround round each doorway in a finished wall (S-453), as an
        opening in laid brick or stone is framed: jambs beside it and a head over it, painted
        on the room's own flat wall (``room.door_surround``), nothing added to its geometry.
        Every face of the room's wall planes from polygon ``start`` on, but the cap's, is cut
        on the surround's outline; the part inside takes the surround, laid from the head's
        top and, where its recipe turns it, round the door, a repeat to every ``length``
        frame widths along it so its stones and bricks come out the size of the wall's."""
        sur = getattr(room, "door_surround", "") or ""
        if sur not in spec.materials:
            return
        sur_mat = self.material_id(spec.materials[sur])
        from generators.textures.recipes import resolve
        rec = resolve(sur)
        # A frame whose bands run along it (an architrave, a casing) is turned on the jambs, so
        # its outer edge stays outermost and its bands run round the door; a block surround
        # stacks the same whichever way it runs.
        turn = bool(rec is not None and rec.params.get("turn"))
        # A turned frame's repeat runs ``length`` frame widths along it, so its stones and
        # bricks come out the size of the wall's own (the painter draws them that much finer
        # along the tile).
        reach = max(1, int(rec.params.get("length", 1))) if rec is not None and turn else 1
        # A frame laid in the wall's own masonry (``recipes.frame_params``) takes one course
        # of its texture across each jamb and the head, at the wall's own texel density: its
        # width is that course's, not a share of the opening's.
        laid = (rec.params.get("frame") or None) if rec is not None else None
        if laid:
            tex_unit = 1.0 / self._uv_scale[sur_mat]          # world units per texture repeat
            course = laid["band"] / 256.0                       # one course, in texture units
        cap = getattr(room, "wall_cap", "") or ""
        cap_mat = self.material_id(spec.materials[cap]) if cap in spec.materials else None
        (bx0, by0, bz0), (bx1, by1, bz1) = room.bounds
        planes = {"N": (1, by1), "S": (1, by0), "E": (0, bx1), "W": (0, bx0)}
        tol = 0.05
        corners = set()
        cut_planes = set()
        changed = False
        for _cor, _end, side, c0, c1, top, floor in _corridor_openings(room, spec):
            if side not in planes or c1 - c0 < 1.0:
                continue
            # A breach broke its hole through the wall (S-314): its rim is broken brick or rock,
            # with no frame laid round it.
            if (_cor.transition is not None and _cor.transition.form == "breach"
                    and breach_rim_end(_cor, spec) == _end):
                continue
            axis, at = planes[side]
            along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
            # The frame stands round the hole the wall actually has, which a splayed corridor
            # mouth makes wider and taller than the corridor: its jambs and head start at the
            # hole's edges, not inside them where there is no wall to paint.
            c0, c1, top = self._hole_edges(start, axis, at, along, c0, c1, top, floor, cap_mat)
            width = c1 - c0
            w0 = min(SURROUND_MAX, max(SURROUND_MIN, width * SURROUND_SHARE))
            w = width / max(1, round(width / w0))
            if w > SURROUND_MAX * 1.5:
                w = width / math.ceil(width / w0)
            # The head is a lintel resting on the jambs: deeper than a jamb is wide, and
            # bearing a little past each jamb's outer edge, as a head beam or stone sits on its
            # posts; the jambs' courses start at its underside.
            if laid:
                w = course * tex_unit
            # Laid masonry's head sits flush over its jambs, as a flat arch springs from them;
            # a profiled lintel bears a little past each jamb.
            hw, ear = (w, 0.0) if laid else (w * SURROUND_HEAD, w * SURROUND_EAR)
            lo, hi, zlo, zhi = c0 - w, c1 + w, floor - tol, top + hw
            courses = self._wall_courses(start, axis, at, along, (c0 + c1) / 2,
                                         {cap_mat, sur_mat}, laid["cols"], sur_mat) if laid else None
            wall_courses = self._wall_courses(start, axis, at, along, (c0 + c1) / 2,
                                              {cap_mat, sur_mat}, laid.get("wall_cols", laid["cols"]),
                                              sur_mat) if courses else None
            if wall_courses:
                # The head's top lands on one of the wall's own bed joints (its stones are larger
                # than the frame's), so no thin course of wall is left over it.
                zhi = self._on_course(*wall_courses, top + w, top + 0.6 * w)
            elo, ehi = lo - ear, hi + ear
            along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
            # A cornice too low over the door to leave room for a whole lintel under it is
            # broken over the door, as a cornice is round a tall opening: the lintel rises
            # through it to the wall's head, and the jambs run up through it too.
            break_cap = False
            if laid and cap_mat is not None:
                capv = [v for p in self.polygons[start:] if p.material == cap_mat
                        for v in (self.vertices[p.v1], self.vertices[p.v2], self.vertices[p.v3])
                        if abs((v.x if axis == 0 else v.y) - at) <= tol and elo < along(v) < ehi]
                if capv and min(v.z for v in capv) < zhi - 1e-3:
                    zhi = max(v.z for v in capv)
                    break_cap = True
            # Where an edge would stop a hair short of a line the wall already has (its top, its
            # foot, the room's corner), it runs on to it: no thin strip of wall is left between
            # (its faces would be slivers).
            near = [[self.vertices[j] for j in (p.v1, p.v2, p.v3)] for p in self.polygons[start:]]
            near = [vs for vs in near if all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs)
                    and max(along(v) for v in vs) > elo and min(along(v) for v in vs) < ehi]
            if near:
                # A line just past the edge takes it out to that line; failing one, a line
                # just inside takes it in to that one, so the cut never runs a hair beside a line
                # already there (the faces past the head and jambs would be split into slivers).
                d = SURROUND_SNAP * w

                def snap(at_, lines, out, first=False):  # out: +1 past is higher, -1 lower
                    past = [x for x in lines if 0 < (x - at_) * out < d]
                    if past:
                        return max(past, key=lambda x: (x - at_) * out)
                    short = [x for x in lines if 0 < (at_ - x) * out < d]
                    if not short:
                        return at_
                    # ``first``: the first line it meets coming in, not the farthest.
                    return (min if first else max)(short, key=lambda x: (at_ - x) * out)
                zs = {v.z for vs in near for v in vs}
                # And the heights of the corners the walls beside it put on its line (a sloping
                # side wall's foot at the room's corner), which its own faces may not show.
                zs |= {v.z for p in self.polygons[start:]
                       for v in (self.vertices[p.v1], self.vertices[p.v2], self.vertices[p.v3])
                       if abs((v.x if axis == 0 else v.y) - at) <= tol
                       and elo - 1e-3 <= along(v) <= ehi + 1e-3}
                # And where a sloping edge crosses the frame's own sides (a stair's ceiling, a
                # sloping wall top): the cut there makes a corner at that height, which no
                # corner shows before it.
                for vs in near:
                    for a_, b_ in ((vs[0], vs[1]), (vs[1], vs[2]), (vs[2], vs[0])):
                        la, lb = along(a_), along(b_)
                        if abs(lb - la) < 1e-6 or abs(b_.z - a_.z) < 1e-6:
                            continue
                        for x in (elo, ehi, lo, hi):
                            t = (x - la) / (lb - la)
                            if 0.0 < t < 1.0:
                                zs.add(a_.z + (b_.z - a_.z) * t)
                # The foot starts under the floor, so the frame reaches it everywhere. It comes
                # up only to the wall's lowest foot: an undulating floor puts its corners on the
                # line a hair apart (-192.0, -191.996), and a cut at the highest of them would
                # run along the foot a hair over the lower ones, a strip of slivers whose welds
                # left a room open up its corner (S-459, a temple room's chamfer at its doorway).
                zhi, zlo = snap(zhi, zs, +1), snap(zlo, zs, -1, first=True)
                ss = {along(v) for vs in near for v in vs}
                elo, ehi = snap(elo, ss, -1), snap(ehi, ss, +1)
                lo, hi = snap(lo, ss, -1), snap(hi, ss, +1)
                lo, hi = max(lo, elo), min(hi, ehi)
            wall_lines = sorted(ss) if near else []
            new: List[Polygon] = []
            for p in self.polygons[start:]:
                vs = [self.vertices[j] for j in (p.v1, p.v2, p.v3)]
                on = all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs) \
                    and all(bx0 - tol <= v.x <= bx1 + tol and by0 - tol <= v.y <= by1 + tol
                            and bz0 - tol <= v.z <= bz1 + tol for v in vs)
                if not on or (p.material == cap_mat and not break_cap) or p.material == sur_mat \
                        or max(along(v) for v in vs) <= elo + 1e-6 or min(along(v) for v in vs) >= ehi - 1e-6 \
                        or max(v.z for v in vs) <= zlo + 1e-6 or min(v.z for v in vs) >= zhi - 1e-6:
                    new.append(p)
                    continue
                # Peel off what lies outside the outline's box, side by side, and keep it as it
                # was; then, under the head, what lies past the jambs.
                pieces = []
                rest = vs
                for f_out, f_in in ((lambda v: elo - along(v), lambda v: along(v) - elo),
                                    (lambda v: along(v) - ehi, lambda v: ehi - along(v)),
                                    (lambda v: zlo - v.z, lambda v: v.z - zlo),
                                    (lambda v: v.z - zhi, lambda v: zhi - v.z)):
                    if not rest:
                        break
                    out_part = _clip_keep(rest, f_out)
                    if out_part:
                        pieces.append((out_part, p.material))
                    rest = _clip_keep(rest, f_in)
                head = _clip_keep(rest, lambda v: v.z - top) if rest else []
                below = _clip_keep(rest, lambda v: top - v.z) if rest else []
                jamb = below
                for f_out, f_in in ((lambda v: lo - along(v), lambda v: along(v) - lo),
                                    (lambda v: along(v) - hi, lambda v: hi - along(v))):
                    if not jamb:
                        break
                    out_part = _clip_keep(jamb, f_out)
                    if out_part:
                        pieces.append((out_part, p.material))
                    jamb = _clip_keep(jamb, f_in)
                if laid:
                    # Over the opening a stone wall's flat arch of upright stones or a brick
                    # wall's soldier course, whole stones or bricks across it; up each jamb
                    # whole stones of one height from its foot to the head, long and short
                    # by turns where the wall is stone (quoins, toothed into it).
                    # Each kind of stone takes its own strip of the frame's texture.
                    strips = laid["strips"]
                    course_k = self._uv_scale[sur_mat] / self._uv_scale[p.material]

                    def strip(name, x):
                        y0, y1 = strips[name]
                        return (y0 + (y1 - y0) * min(max(x, 0.0), 1.0)) / 256.0
                    if head:
                        span_ = ehi - elo
                        if laid.get("lintel"):
                            run = span_ / max(1, round(span_ / tex_unit))
                        else:
                            cols = laid["cols"]
                            run = span_ / max(1, round(span_ * cols / tex_unit)) * cols
                        pieces.append(([replace(v, u=(along(v) - elo) / run,
                                                v=strip("head", (zhi - v.z) / (zhi - top))) for v in head],
                                       sur_mat))
                    mid = (c0 + c1) / 2
                    ws = ((strips["quoin"][1] - strips["quoin"][0]) / 256.0 * tex_unit
                          if "quoin" in strips and courses else 0.0)
                    u_course = None
                    joints: List[float] = []
                    if courses:
                        q_at, dq = courses
                        # Whole stones of one height from the jamb's foot to the head, as near the
                        # frame's own course as fits: the frame's stones are larger than the
                        # wall's, so its joints don't follow the wall's anyway, and evened out
                        # no thin stone is left at the foot or under the head.
                        zb = zlo
                        n_st = max(1, round((top - zb) * abs(dq)))
                        qb = math.floor(q_at(zb))
                        sgn = 1.0 if dq > 0 else -1.0
                        # Bound now: the reveals call it after the loop has moved to the next door.
                        u_course = (lambda z, zb=zb, qb=qb, sgn=sgn, n_st=n_st, top=top:
                                    (qb + sgn * n_st * (z - zb) / (top - zb)) / laid["cols"])
                        joints = [zb + k * (top - zb) / n_st for k in range(1, n_st)]
                    for name, side_, part in (
                            ("jamb", -1, _clip_keep(jamb, lambda v: mid - along(v)) if jamb else []),
                            ("jamb2", 1, _clip_keep(jamb, lambda v: along(v) - mid) if jamb else [])):
                        if not part:
                            continue
                        x0 = lo if side_ < 0 else hi - w
                        inner = c0 if side_ < 0 else c1
                        slabs = [part]
                        if courses:
                            zmin, zmax = min(v.z for v in part), max(v.z for v in part)
                            lines = [z for z in joints if zmin + 0.1 < z < zmax - 0.1]
                            slabs = []
                            rest_ = part
                            for z_ in lines:
                                below_ = _clip_keep(rest_, lambda v, z_=z_: z_ - v.z)
                                if below_:
                                    slabs.append(below_)
                                rest_ = _clip_keep(rest_, lambda v, z_=z_: v.z - z_)
                                if not rest_:
                                    break
                            if rest_:
                                slabs.append(rest_)
                        for slab in slabs:
                            zc = (min(v.z for v in slab) + max(v.z for v in slab)) / 2
                            if courses:
                                # Every slab up the jamb on the one course line, whichever
                                # band of the wall (its base, the shelf over it, the wall
                                # above) it was cut from: each band's own texture runs from
                                # its own origin, so its v would shift the stones. A closer
                                # stretches one course over its slab.
                                u_of = lambda v: u_course(v.z)        # noqa: E731
                                n_course = math.floor(u_course(zc) * laid["cols"])
                            else:
                                u_of = lambda v: v.v * course_k          # noqa: E731
                                n_course = math.floor(q_at(zc)) if courses else 0
                            if ws > 0 and n_course % 2:
                                edge = inner + side_ * ws
                                # A corner of the slab a hair from the quoin's end takes the end
                                # to it, so the wall left beside the quoin is no sliver.
                                # So does a line the wall already has (the room's corner, the
                                # jamb's outer edge) that a triangle's own corners may not show.
                                near_ = [x for x in [*(along(v) for v in slab), lo, hi, *wall_lines]
                                         if 1e-6 < abs(x - edge) < 0.1]
                                if near_:
                                    edge = min(near_, key=lambda x: abs(x - edge))
                                wall_ = _clip_keep(slab, lambda v: side_ * (along(v) - edge))
                                stone = _clip_keep(slab, lambda v: side_ * (edge - along(v)))
                                if wall_:
                                    pieces.append((wall_, p.material))
                                if stone:
                                    xs = edge if side_ < 0 else inner
                                    pieces.append(([replace(v, u=u_of(v), v=strip("quoin", (along(v) - xs) / ws))
                                                    for v in stone], sur_mat))
                            else:
                                pieces.append(([replace(v, u=u_of(v), v=strip(name, (along(v) - x0) / w))
                                                for v in slab], sur_mat))
                    head = jamb = None
                span = hw if turn else w
                if head:
                    pieces.append(([replace(v, u=(along(v) - elo) / (w * reach), v=(zhi - v.z) / span)
                                    for v in head], sur_mat))
                if jamb and turn:
                    mid = (c0 + c1) / 2
                    left = _clip_keep(jamb, lambda v: mid - along(v))
                    right = _clip_keep(jamb, lambda v: along(v) - mid)
                    if left:
                        pieces.append(([replace(v, u=(top - v.z) / (w * reach), v=(along(v) - lo) / w)
                                        for v in left], sur_mat))
                    if right:
                        pieces.append(([replace(v, u=(top - v.z) / (w * reach), v=(hi - along(v)) / w)
                                        for v in right], sur_mat))
                elif jamb:
                    pieces.append(([replace(v, u=(along(v) - lo) / w, v=(top - v.z) / w) for v in jamb],
                                   sur_mat))
                changed = True
                cut_planes.add((axis, at))
                if laid:
                    span_ = ehi - elo
                    self._reveals[(_cor.id, _end)] = {
                        "axis": axis, "at": at, "out": 1.0 if side in "EN" else -1.0,
                        "c0": c0, "c1": c1, "top": top, "w": w, "elo": elo,
                        "run": span_ / max(1, round(span_ * laid["cols"] / tex_unit)) * laid["cols"],
                        "mat": sur_mat, "strips": laid["strips"], "cols": laid["cols"],
                        "courses": courses, "u_course": u_course}
                for vs_, mat in pieces:
                    ids = []
                    for v in vs_:
                        corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                        ids.append(len(self.vertices))
                        self.vertices.append(v)
                    for j in range(1, len(ids) - 1):
                        new.append(Polygon(ids[0], ids[j], ids[j + 1], mat, p.flags))
            self.polygons[start:] = new
        if changed:
            # The outline's new corners on edges its faces share with the walls round them.
            self._close_cuts(start, -1, sorted(corners), skip=set())
            self._drop_slivers(start, sorted(cut_planes))

    def _wrap_reveals(self, cor: CorridorSpec, start: int, wall_mat: int, ceiling_mat: int) -> None:
        """A doorway's frame wraps round into the opening, as a door's dressed jambs and head run
        through the wall's thickness: from each framed door (``_surround_doors`` records them)
        the passage's sides and roof take the frame's stone one frame stone deep (its jamb's
        width), the sides in the jamb's courses, the roof in the head's upright stones, both
        running on from the face's own. Past that the passage keeps its own walls, whatever its
        rooms call for (a rock passage stays rock). The floor keeps its own; every face across
        the line the frame stops at is cut on it, so the faces either side share their edges."""
        for end in ("from", "to"):
            r = self._reveals.get((cor.id, end))
            if r is None:
                continue
            axis, at, out, w = r["axis"], r["at"], r["out"], r["w"]
            k_ax = 0 if axis == 0 else 1
            depth = lambda v, k_ax=k_ax: out * ((v.x, v.y)[k_ax] - at)       # noqa: E731
            along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
            lo, hi = r["c0"] - w, r["c1"] + w
            strips, sur_mat, cols, courses = r["strips"], r["mat"], r["cols"], r["courses"]
            # No deeper than a quarter of the passage, so a short one between two framed doors
            # still shows its own walls between its two mouths.
            run_len = math.hypot(cor.to_x - cor.from_x, cor.to_y - cor.from_y)
            if run_len > 0:
                w = min(w, REVEAL_SHARE * run_len)
            # The frame stops on a line the passage already has where one lies near its stone's
            # depth (a step's edge, the passage's own grid): a cut a hair beside it would leave a
            # strip of faces too thin to hold their texture's scale. Its stones stretch to suit.
            ds = sorted({depth(self.vertices[j]) for p in self.polygons[start:]
                         for j in (p.v1, p.v2, p.v3)
                         if lo <= along(self.vertices[j]) <= hi})
            ds = [d for d in ds if abs(d - w) < SURROUND_SNAP * w]
            if ds:
                w = min(ds, key=lambda d: abs(d - w))

            def strip(name, x, strips=strips):
                y0, y1 = strips[name]
                return (y0 + (y1 - y0) * min(max(x, 0.0), 1.0)) / 256.0
            new: List[Polygon] = []
            corners = set()
            did = False
            for p in self.polygons[start:]:
                vs = [self.vertices[j] for j in (p.v1, p.v2, p.v3)]
                d0, d1 = min(depth(v) for v in vs), max(depth(v) for v in vs)
                if d1 <= 1e-3 or d0 >= w - 1e-3 or max(along(v) for v in vs) < lo \
                        or min(along(v) for v in vs) > hi or p.material == sur_mat:
                    new.append(p)
                    continue
                near = _clip_keep(vs, lambda v: w - depth(v))
                far = _clip_keep(vs, lambda v: depth(v) - w)
                pieces = [(far, p.material)] if far else []
                if near:
                    ax = [vs[1].x - vs[0].x, vs[1].y - vs[0].y, vs[1].z - vs[0].z]
                    bx = [vs[2].x - vs[0].x, vs[2].y - vs[0].y, vs[2].z - vs[0].z]
                    n = (ax[1] * bx[2] - ax[2] * bx[1], ax[2] * bx[0] - ax[0] * bx[2],
                         ax[0] * bx[1] - ax[1] * bx[0])
                    ln = math.sqrt(sum(c * c for c in n)) or 1.0
                    nz, n_ax = n[2] / ln, abs((n[0], n[1])[k_ax]) / ln
                    if p.material == wall_mat and abs(nz) < 0.3 and n_ax < 0.9:
                        # A side, square to the door or splayed: the jamb's courses up it, its
                        # stone's length into the wall (a splay's a little drawn out along it).
                        if r.get("u_course"):
                            u_of = lambda v, f=r["u_course"]: f(v.z)              # noqa: E731
                        elif courses:
                            q_at, _dq = courses
                            u_of = lambda v, q_at=q_at: q_at(v.z) / cols          # noqa: E731
                        else:
                            u_of = lambda v: (r["top"] - v.z) / w                # noqa: E731
                        pieces.append(([replace(v, u=u_of(v), v=strip("jamb", depth(v) / w))
                                        for v in near], sur_mat))
                        did = True
                    elif p.material == ceiling_mat and nz < -0.7:
                        # The soffit: the head's upright stones, on from the face's.
                        near = [replace(v, u=(along(v) - r["elo"]) / r["run"],
                                        v=strip("head", depth(v) / w)) for v in near]
                        pieces.append((near, sur_mat))
                        did = True
                    else:
                        pieces.append((near, p.material))
                for vs_, mat in pieces:
                    ids = []
                    for v in vs_:
                        if abs(depth(v) - w) < 1e-4:
                            # Only the cut's own corners: the faces either side of it share
                            # them. (Every corner would re-fan the door plane's faces round
                            # corners they already met as before, leaving the room's faces
                            # a diagonal its own outline doesn't close.)
                            corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                        ids.append(len(self.vertices))
                        self.vertices.append(v)
                    for j in range(1, len(ids) - 1):
                        new.append(Polygon(ids[0], ids[j], ids[j + 1], mat, p.flags))
            self.polygons[start:] = new
            if did and corners:
                self._close_cuts(start, -1, sorted(corners), skip=set())
                self._drop_slivers(start)

    def _drop_slivers(self, start: int, planes: Sequence[Tuple[int, float]] = ()) -> None:
        """Drop the faces from polygon ``start`` on with two corners the walk gate's 0.01 u
        rounding makes one: a cut a hair from a corner leaves them, and the gate reads their
        short edge as used by one face. Their long edges pair with each other, so the faces
        round them still close.

        On each wall plane in ``planes`` (``(axis, at)``: the planes a doorway frame was cut
        in) the faces' coordinates the gate reads as one value are first made that one value,
        along the wall and up it: cut lines a hair apart (a quoin's end beside a jamb's edge,
        a frame's top beside a sloping wall's corner) become one line, so faces meet edge to
        edge where the gate sees them meet; a strip between the two becomes faces of no area,
        dropped as well, as their edges pair among themselves and with the faces beside."""
        tol = 0.05
        import numpy as np
        faces = self.polygons[start:]
        # Each face's plane (the first in ``planes`` its three corners lie on), read once.
        on_plane: Dict[int, Tuple[int, float]] = {}
        if planes and faces:
            V = self.vertices
            xy = np.array([[(V[p.v1].x, V[p.v1].y), (V[p.v2].x, V[p.v2].y), (V[p.v3].x, V[p.v3].y)]
                           for p in faces], dtype=np.float64)
            free = np.ones(len(faces), dtype=bool)
            for axis, at in planes:
                hit = free & (np.abs(xy[:, :, axis] - at) <= tol).all(axis=1)
                for k in np.nonzero(hit)[0]:
                    on_plane[id(faces[k])] = (axis, at)
                free &= ~hit

        def plane_of(p):
            return on_plane.get(id(p))
        canon: Dict[tuple, Dict[int, float]] = {}
        moved: Dict[Tuple[float, float, float], Tuple[float, float, float]] = {}
        late: Dict[int, tuple] = {}
        for p in faces:
            pl = plane_of(p)
            if pl is None:
                continue
            ids = (p.v1, p.v2, p.v3)
            along_k = 1 if pl[0] == 0 else 0
            vs = [self.vertices[j] for j in ids]
            # The face's own texture map, (along, up) to (u, v): a moved corner keeps its place
            # in the texture, so the face's texel scale stays the wall's.
            a0, z0 = (vs[0].x, vs[0].y)[along_k], vs[0].z
            a1, z1 = (vs[1].x, vs[1].y)[along_k] - a0, vs[1].z - z0
            a2, z2 = (vs[2].x, vs[2].y)[along_k] - a0, vs[2].z - z0
            det = a1 * z2 - a2 * z1
            for j, v in zip(ids, vs):
                coords = [v.x, v.y, v.z]
                for k in (along_k, 2):
                    d = canon.setdefault((pl, k), {})
                    key = _f32_hundredths(coords[k])[0]
                    if key not in d:
                        # Two corners a rounding apart can fall either side of a hundredth's
                        # midpoint, and the gate would read them as two: the nearer value
                        # already taken next door is theirs.
                        for nb in (key - 1, key + 1):
                            if nb in d and abs(d[nb] - coords[k]) < 1e-3:
                                d[key] = d[nb]
                                break
                    coords[k] = d.setdefault(key, coords[k])
                if (coords[0], coords[1], coords[2]) == (v.x, v.y, v.z):
                    continue
                if self.vertices[j] is not v:
                    continue  # moved already, by a face sharing it
                u, w = v.u, v.v
                if abs(det) <= 1e-6:
                    # A face of no area can't carry the corner's place in the texture: a face
                    # beside it that shares the corner moves it; failing one, it moves as it is.
                    late.setdefault(j, (v, tuple(coords)))
                    continue
                if True:
                    da, dz = coords[along_k] - (v.x, v.y)[along_k], coords[2] - v.z
                    # Solve (da, dz) in the face's edge basis, then carry it to (u, v).
                    s1 = (da * z2 - a2 * dz) / det
                    s2 = (a1 * dz - da * z1) / det
                    u += s1 * (vs[1].u - vs[0].u) + s2 * (vs[2].u - vs[0].u)
                    w += s1 * (vs[1].v - vs[0].v) + s2 * (vs[2].v - vs[0].v)
                moved.setdefault((v.x, v.y, v.z), (coords[0], coords[1], coords[2]))
                self.vertices[j] = replace(v, x=coords[0], y=coords[1], z=coords[2], u=u, v=w)
        for j, (v, coords) in late.items():
            if self.vertices[j] is v:
                moved.setdefault((v.x, v.y, v.z), coords)
                self.vertices[j] = replace(v, x=coords[0], y=coords[1], z=coords[2])
        if moved:
            # A face off every plane (a slanted wall meeting the plane's at a corner) has its
            # own copy of the corner: it moves with the plane's, or the two fall either side
            # of a hundredth and the gate reads an open seam up that corner (S-459, a shaped
            # temple room's chamfer beside its doorway wall).
            for p in faces:
                if plane_of(p) is not None:
                    continue
                ids = (p.v1, p.v2, p.v3)
                vs = [self.vertices[j] for j in ids]
                for j, v in zip(ids, vs):
                    to = moved.get((v.x, v.y, v.z))
                    if to is not None and self.vertices[j] is v:
                        self.vertices[j] = replace(v, x=to[0], y=to[1], z=to[2])
        keep, flats = [], []
        for p in faces:
            vs = [self.vertices[p.v1], self.vertices[p.v2], self.vertices[p.v3]]
            # The gate rounds the zone's float32 corners (read as float64) to 0.01 u, so that
            # reading alone decides: two corners a float64 rounding would merge but the gate
            # keeps apart make a real face, whose drop would leave its neighbours' edges open.
            g = [tuple(_f32_hundredths(q)[0] for q in (v.x, v.y, v.z)) for v in vs]
            if g[0] == g[1] or g[1] == g[2] or g[0] == g[2]:
                continue
            keep.append(p)
            if planes and plane_of(p) is not None:
                d1 = [g[1][k] - g[0][k] for k in range(3)]
                d2 = [g[2][k] - g[0][k] for k in range(3)]
                if (d1[1] * d2[2] - d1[2] * d2[1], d1[2] * d2[0] - d1[0] * d2[2],
                        d1[0] * d2[1] - d1[1] * d2[0]) == (0, 0, 0):
                    flats.append((p, (g[0], g[1]), (g[1], g[2]), (g[2], g[0])))
        if flats:
            # A face of no area to the gate (its corners on one line) is dropped where that
            # leaves fewer edges one face uses: a strip a weld closed leaves such faces in a fan
            # whose edges don't pair; elsewhere one may be what joins a long edge to the short
            # ones beside it, and stays.
            from collections import Counter
            use = Counter()
            for p in keep:
                g = [tuple(_f32_hundredths(q)[0] for q in (v.x, v.y, v.z))
                     for v in (self.vertices[p.v1], self.vertices[p.v2], self.vertices[p.v3])]
                for e in ((g[0], g[1]), (g[1], g[2]), (g[2], g[0])):
                    use[tuple(sorted(e))] += 1
            before = sum(1 for c in use.values() if c == 1)
            trial = Counter(use)
            dropped = set()
            for _ in range(len(flats)):
                moved = False
                for f in flats:
                    if id(f[0]) in dropped:
                        continue
                    es = [tuple(sorted(e)) for e in f[1:]]
                    delta = sum(-1 if trial[e] == 1 else (1 if trial[e] == 2 else 0) for e in es)
                    if delta <= 0:
                        for e in es:
                            trial[e] -= 1
                        dropped.add(id(f[0]))
                        moved = True
                if not moved:
                    break
            if dropped and sum(1 for c in trial.values() if c == 1) < before:
                keep = [p for p in keep if id(p) not in dropped]
        self.polygons[start:] = keep

    def _add_solid(self, plan, z0, z1, side_mat, top_mat, walkable=False, shown_top=False) -> None:
        """A closed solid over ``plan``, from z0 to z1. Its foot and head stand past a moving
        floor or ceiling, so those meet it with no gap. Its caps close it; only a walkable
        top faces up as floor. A ``shown_top`` (a short Feature's, step 43) adds a face up on
        the down-facing lid, so the top draws from above; it is collidable, as the lid is,
        and every reader of floor leaves it out by its Feature (:func:`feature_top_faces`)."""
        pts = _solid_ring(plan)
        rows = max(1, round((z1 - z0) / WALL_ROW))
        scale = self._uv_scale[side_mat]
        # The texture's run round the ring, at ``pts[k]``: a face's ``u`` grows to a viewer's
        # right, from ``pts[k]`` to ``pts[k + 1]``, so the run counts up the ring's way and
        # every face carries on from the one before. Before step 435 it counted up but each
        # face laid it from ``pts[k + 1]`` back, so the bricks of every piece of a long side
        # (``_solid_ring`` splits them at ``WALL_ROW``) started off its neighbour's. At a
        # corner (a turn over ``SOLID_CORNER``) it starts again where the world puts it, so a
        # side lines up with any wall on its plane (two Features side by side, step 435); round
        # a curve it runs on.
        # The run starts at the ring's sharpest turn (its first, on a tie), so where it closes
        # is a corner, never part way round a curve (step 439: a curved Feature whose ring
        # began mid-curve broke its texture there, between two near-coplanar faces).
        n = len(pts)
        turns = []
        for k in range(n):
            prev, b, a = pts[k - 1], pts[k], pts[(k + 1) % n]
            back_run, run = math.hypot(b[0] - prev[0], b[1] - prev[1]), math.hypot(a[0] - b[0], a[1] - b[1])
            turns.append(None if back_run < 1e-9 or run < 1e-9 else
                         1.0 - ((b[0] - prev[0]) * (a[0] - b[0]) + (b[1] - prev[1]) * (a[1] - b[1])) / (back_run * run))
        first = 0
        for k in range(n):
            if turns[k] is not None and turns[k] > (turns[first] if turns[first] is not None else -1.0) + 1e-9:
                first = k
        alongs: Dict[int, float] = {}
        along = 0.0
        for j in range(n):
            k = (first + j) % n
            b, a = pts[k], pts[(k + 1) % n]
            run = math.hypot(b[0] - a[0], b[1] - a[1])
            if run < 1e-9:
                continue
            if j == 0 or turns[k] is None or turns[k] > 1.0 - SOLID_CORNER:
                along = _start_run(b, a)
            alongs[k] = along
            along += run
        for k in range(n):
            b, a = pts[k], pts[(k + 1) % n]      # reversed, so the floor outside is on the left
            run = math.hypot(b[0] - a[0], b[1] - a[1])
            if run < 1e-9:
                continue
            along = alongs[k]
            normal = (-(b[1] - a[1]) / run, (b[0] - a[0]) / run, 0.0)
            for row in range(rows):
                lo, hi = z0 + (z1 - z0) * row / rows, z0 + (z1 - z0) * (row + 1) / rows
                self._add_face([(a[0], a[1], lo), (a[0], a[1], hi), (b[0], b[1], hi), (b[0], b[1], lo)],
                               [((along + run) * scale, -lo * scale), ((along + run) * scale, -hi * scale),
                                (along * scale, -hi * scale), (along * scale, -lo * scale)],
                               normal, side_mat)
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        top_uv = self._uv_scale[top_mat]
        top_at: Dict[Tuple[float, float], int] = {}

        def top_vertex(x, y):
            """A walkable or shown top shares its vertices: one surface, with no seams."""
            k = top_at.get((x, y))
            if k is None:
                k = top_at[(x, y)] = len(self.vertices)
                self.vertices.append(Vertex(x=x, y=y, z=z1, nx=0, ny=0, nz=1, u=x * top_uv, v=-y * top_uv))
            return k

        for a, b in zip(pts, pts[1:] + pts[:1]):
            if walkable:
                self.polygons.append(Polygon(top_vertex(cx, cy), top_vertex(*a), top_vertex(*b), top_mat, 0))
            else:
                tri = [(cx, cy), b, a]
                self._add_face([(x, y, z1) for x, y in tri], [(x * top_uv, -y * top_uv) for x, y in tri],
                               (0, 0, -1), top_mat)
            tri = [(cx, cy), b, a]
            self._add_face([(x, y, z0) for x, y in tri], [(x * top_uv, -y * top_uv) for x, y in tri],
                           (0, 0, -1), top_mat)
        if shown_top and not walkable:
            for a, b in zip(pts, pts[1:] + pts[:1]):
                self.polygons.append(Polygon(top_vertex(cx, cy), top_vertex(*a), top_vertex(*b), top_mat, 0))

    def _add_sunken_steps(self, feat, room: RoomSpec, wall_mat: int, floor_mat: int) -> None:
        """A sunken floor's steps (step 328): down its ``steps_side`` from the rim, each a
        closed block standing on its bed, the highest at the rim (``sunken_step_plans``). Its
        hole, sides and bed are the floor's (``_room_cuts``)."""
        depth = -feat.height
        n = dais_steps(depth)
        for k, plan in enumerate(sunken_step_plans(feat, n)):
            self._add_solid(plan, room.floor_z - depth, room.floor_z - depth * (k + 1) / (n + 1),
                            wall_mat, floor_mat, walkable=True)

    def _add_cut_ramp(self, feat, room: RoomSpec, spec: ZoneSpec, wall_mat: int, floor_mat: int) -> None:
        """A pit's ramp out (step 328): along its ``steps_side`` lane from the floor at the
        rim (the high end, ``steps_side[1]``) down to the bed, in pieces that each fall no more
        than ``MAX_SEG_RISE`` (LESSONS, "A ramp must be SUBDIVIDED"); its top is floor, its
        side toward the pit's middle a wall from the bed up. Its outer side and high end lie
        on the pit's own sides (``_room_cuts``)."""
        from .semantics import body_height, room_race
        lane = cut_ramp_lane(feat, body_height(room_race(spec, room)))
        if lane is None:
            return
        (ax, ay), (bx, by), width, (nx, ny) = lane
        z0, bed = room.floor_z, room.floor_z + feat.height
        depth = z0 - bed
        n = max(1, math.ceil(depth / MAX_SEG_RISE - 1e-9))
        run = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / run, (by - ay) / run
        top_uv, side_uv = self._uv_scale[floor_mat], self._uv_scale[wall_mat]
        at: Dict[Tuple[float, float, float], int] = {}

        def vertex(x, y, z):
            k = at.get((x, y, z))
            if k is None:
                k = at[(x, y, z)] = len(self.vertices)
                self.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1, u=x * top_uv, v=-y * top_uv))
            return k

        # The lane's outer edge (on the pit's side) and its inner edge, high end to low end.
        outer = [(ax + ux * run * k / n, ay + uy * run * k / n) for k in range(n + 1)]
        inner = [(x + nx * width, y + ny * width) for x, y in outer]
        zs = [z0 - depth * k / n for k in range(n + 1)]
        ccw = ux * ny - uy * nx > 0         # outer -> along -> inner turns left: counter-clockwise
        for k in range(n):
            q = [vertex(*outer[k], zs[k]), vertex(*outer[k + 1], zs[k + 1]),
                 vertex(*inner[k + 1], zs[k + 1]), vertex(*inner[k], zs[k])]
            if not ccw:
                q = q[::-1]
            self.polygons.append(Polygon(q[0], q[1], q[2], floor_mat, 0))
            self.polygons.append(Polygon(q[0], q[2], q[3], floor_mat, 0))
            # Its inner side: a wall from the bed up to the slope, facing the pit's middle.
            (px, py), (qx, qy) = inner[k], inner[k + 1]
            s0, s1 = run * k / n, run * (k + 1) / n
            self._add_face([(px, py, bed), (qx, qy, bed), (qx, qy, zs[k + 1]), (px, py, zs[k])],
                           [(s0 * side_uv, -bed * side_uv), (s1 * side_uv, -bed * side_uv),
                            (s1 * side_uv, -zs[k + 1] * side_uv), (s0 * side_uv, -zs[k] * side_uv)],
                           (nx, ny, 0.0), wall_mat)

    def _add_dais_steps(self, feat, room: RoomSpec, wall_mat: int, floor_mat: int) -> None:
        """Steps up the dais's ``steps_side``: each a closed block, the lowest furthest out. A
        dais within one step-up needs none."""
        n = dais_steps(feat.height)
        if n == 0 or not feat.steps_side:
            return
        for k, plan in enumerate(step_plans(feat, n, across=spans_walls(feat, room))):
            self._add_solid(plan, room.floor_z, room.floor_z + feat.height * (k + 1) / (n + 1),
                            wall_mat, floor_mat, walkable=True)

    # ------------------------------------------------------------------
    # Primitive: a shaped room (step 8, generators/outline.py)
    # ------------------------------------------------------------------

    def _add_face(self, corners, uvs, normal, material: int) -> None:
        """A convex face with its own texture coordinates, fanned from corner 0."""
        base = len(self.vertices)
        for (cx, cy, cz), (u, v) in zip(corners, uvs):
            self.vertices.append(Vertex(x=cx, y=cy, z=cz, nx=normal[0], ny=normal[1],
                                        nz=normal[2], u=u, v=v))
        for k in range(1, len(corners) - 1):
            self.polygons.append(Polygon(base, base + k, base + k + 1, material, 0))

    def add_outline_room(self, room: RoomSpec, spec: ZoneSpec,
                         extra_doors: Optional[Dict[str, List[Tuple[float, float, float]]]] = None,
                         pools=None) -> None:
        """Vertical walls over the room's Outline, a floor and a ceiling meeting
        them on shared vertices. Every Cell fans from its centre, so its edges
        stay whole. Wall texture runs on round a bend: its U is the distance
        along the wall, not each face's own projection."""
        (x0, y0, z0), (x1, y1, z1) = room.bounds
        outline = room.outline
        floor_mat = self.material_id(spec.materials[room.floor_material])
        wall_mat = self.material_id(spec.materials[room.wall_material])
        ceiling_mat = self.material_id(spec.materials[room.ceiling_material])
        slots = _bridge_slots(room, spec)

        def under_slot(cx, cy):
            return any(s[0] <= cx <= s[2] and s[1] <= cy <= s[3] for s in slots)

        floor_uv = self._uv_scale[floor_mat]
        ceiling_uv = self._uv_scale[ceiling_mat]
        floor_at: Dict[Tuple[float, float], int] = {}
        ceiling_at: Dict[Tuple[float, float], int] = {}

        def vertex(at, x, y, z, nz, uv):
            """One vertex per point, so the walk gate sees one welded floor."""
            k = at.get((x, y))
            if k is None:
                k = at[(x, y)] = len(self.vertices)
                u, v = uv
                self.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=nz, u=u, v=v))
            return k

        # A rough passage's door stands splayed (``room_mouths``, S-392-Req-1): the floor's,
        # the ceiling's and the wall's edges on the door's plane split where the splay ends,
        # so they still share their corners there.
        doors = _wall_openings(room, spec, self._room_mouths(room, spec))
        plain = _door_openings(room, spec)
        for side, cuts in (extra_doors or {}).items():
            doors.setdefault(side, []).extend(cuts)
        extents = {"S": (x0, x1), "N": (x0, x1), "W": (y0, y1), "E": (y0, y1)}
        merged = {side: _merge_openings(doors.get(side, []), *extents[side]) for side in doors}
        splays = {side: sorted({c for c0, c1, _t in doors.get(side, []) for c in (c0, c1)}
                               - {c for c0, c1, _t in plain.get(side, []) for c in (c0, c1)})
                  for side in doors}
        # A raced door is cut wider than its corridor (``door_flares``, S-406-Req-1): where its
        # mouth stands short of the cut on a side, the wall's edge on the plane splits at the
        # opening's end there too, and stands across the rest of the cut.
        for cor, end, side, c0, c1, _top, _floor in _corridor_openings(room, spec):
            if (cor.id, end) in self._room_flares(room, spec):
                splays[side] = sorted(set(splays.get(side, ())) | {c0, c1})
        planes = (("S", 1, y0), ("N", 1, y1), ("W", 0, x0), ("E", 0, x1))

        def plane_cuts(a, b) -> List[float]:
            """Where along the edge a..b (0 to 1) a splayed door's opening ends on it."""
            cuts = []
            for side, axis, plane in planes:
                if abs(a[axis] - plane) > 0.01 or abs(b[axis] - plane) > 0.01:
                    continue
                span = b[1 - axis] - a[1 - axis]
                if abs(span) > 1e-9:
                    cuts += [t for t in ((c - a[1 - axis]) / span for c in splays.get(side, ()))
                             if 1e-6 < t < 1 - 1e-6]
            return sorted(cuts)

        if pools is None:
            pools = _room_cuts(room, spec)
        lava_tris: List[List[Tuple[float, float, float]]] = []
        for cell in outline.cells:
            pts = [outline.verts[i] for i in cell]
            lifts = [outline.lift_at(i) for i in cell]
            drops = [outline.drop_at(i) for i in cell]
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            mid_lift, mid_drop = sum(lifts) / len(cell), sum(drops) / len(cell)
            open_above = under_slot(cx, cy)
            for k, ((ax0, ay0), (bx0, by0)) in enumerate(zip(pts, pts[1:] + pts[:1])):
                k2 = (k + 1) % len(cell)
                ts = [0.0] + plane_cuts((ax0, ay0), (bx0, by0)) + [1.0]
                for t0, t1 in zip(ts, ts[1:]):
                    ax, ay, lift_a, drop_a = ((ax0, ay0, lifts[k], drops[k]) if t0 == 0.0 else
                                              (ax0 + (bx0 - ax0) * t0, ay0 + (by0 - ay0) * t0,
                                               lifts[k] + (lifts[k2] - lifts[k]) * t0,
                                               drops[k] + (drops[k2] - drops[k]) * t0))
                    bx, by, lift_b, drop_b = ((bx0, by0, lifts[k2], drops[k2]) if t1 == 1.0 else
                                              (ax0 + (bx0 - ax0) * t1, ay0 + (by0 - ay0) * t1,
                                               lifts[k] + (lifts[k2] - lifts[k]) * t1,
                                               drops[k] + (drops[k2] - drops[k]) * t1))
                    if pools:
                        lava_tris.append([(cx, cy, z0 + mid_lift), (ax, ay, z0 + lift_a),
                                          (bx, by, z0 + lift_b)])
                    else:
                        f = [vertex(floor_at, x, y, z0 + rise, 1, (x * floor_uv, -y * floor_uv))
                             for x, y, rise in ((cx, cy, mid_lift), (ax, ay, lift_a), (bx, by, lift_b))]
                        self.polygons.append(Polygon(f[0], f[1], f[2], floor_mat, 0))
                    if not open_above:
                        c = [vertex(ceiling_at, x, y, z1 - fall, -1, (x * ceiling_uv, y * ceiling_uv))
                             for x, y, fall in ((bx, by, drop_b), (ax, ay, drop_a), (cx, cy, mid_drop))]
                        self.polygons.append(Polygon(c[0], c[1], c[2], ceiling_mat, 0))
        if pools:
            self._add_lava(room, spec, pools, lava_tris, floor_mat)


        def door_top(a, b) -> Optional[float]:
            """The lintel's underside if the wall edge a..b is in a doorway."""
            for side, axis, plane in planes:
                if abs(a[axis] - plane) > 0.01 or abs(b[axis] - plane) > 0.01:
                    continue
                lo, hi = sorted((a[1 - axis], b[1 - axis]))
                for c0, c1, top in merged.get(side, ()):
                    if lo >= c0 - 0.01 and hi <= c1 + 0.01:
                        return top
            return None

        sills = door_sills(room, spec)

        def door_sill(a, b) -> Optional[float]:
            """The corridor's floor if the wall edge a..b is in a drop's doorway (step 31)."""
            for side, axis, plane in planes:
                if abs(a[axis] - plane) > 0.01 or abs(b[axis] - plane) > 0.01:
                    continue
                lo, hi = sorted((a[1 - axis], b[1 - axis]))
                for c0, c1, sill in sills.get(side, ()):
                    if lo >= c0 - 0.01 and hi <= c1 + 0.01:
                        return sill
            return None

        scale = self._uv_scale[wall_mat]
        rows = max(1, round((z1 - z0) / WALL_ROW))

        def pieces(a, b, la, lb, ha, hb):
            """The wall edge a..b, split where a splayed door's opening ends on it."""
            ts = [0.0] + plane_cuts(a, b) + [1.0]

            def at(t):
                return ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t),
                        la + (lb - la) * t, ha + (hb - ha) * t)
            for t0, t1 in zip(ts, ts[1:]):
                (p, lp, hp), (q, lq, hq) = at(t0), at(t1)
                yield ((a if t0 == 0.0 else p), (b if t1 == 1.0 else q),
                       (la if t0 == 0.0 else lp), (lb if t1 == 1.0 else lq),
                       (ha if t0 == 0.0 else hp), (hb if t1 == 1.0 else hq))

        for loop in outline.wall_loops():
            # The texture runs on round the loop, so it breaks only where the loop closes:
            # start it at the sharpest corner, where the break can't show on one wall, and
            # world-aligned there (``add_quad``'s ``u``), so the first wall lines up with any
            # other on its plane (step 435: a loop that closed mid-wall left a seam on it).
            # The faces still go in in the loop's own order; only the run's start moves.
            runs_at = _loop_runs(outline.verts, loop)
            for k, (i, i2) in enumerate(zip(loop, loop[1:] + loop[:1])):
                along = runs_at[k]
                for a, b, la, lb, ha, hb in pieces(outline.verts[i], outline.verts[i2],
                                                   z0 + outline.lift_at(i), z0 + outline.lift_at(i2),
                                                   z1 - outline.drop_at(i), z1 - outline.drop_at(i2)):
                    run = math.hypot(b[0] - a[0], b[1] - a[1])
                    normal = (-(b[1] - a[1]) / run, (b[0] - a[0]) / run, 0.0)
                    for axis in (0, 1):
                        if abs(a[axis] - b[axis]) < 1e-6:
                            self._plane_runs.setdefault((axis, round(a[axis], 3), 1.0 if normal[axis] > 0 else -1.0),
                                                        []).append((a[1 - axis], b[1 - axis], along,
                                                                    min(la, lb), max(ha, hb)))
                    top = door_top(a, b)
                    if top is not None:
                        bands = [(top, ha, top, hb)]
                        sill = door_sill(a, b) if sills else None
                        if sill is not None:
                            bands.append((la, sill, lb, sill))
                    else:
                        # The top row ends exactly at the ceiling: a rounding hair here reads as an
                        # open seam to the gate (a hewn room, found drawing samples for step 9).
                        bands = [(la + (ha - la) * k / rows, ha if k == rows - 1 else la + (ha - la) * (k + 1) / rows,
                                  lb + (hb - lb) * k / rows, hb if k == rows - 1 else lb + (hb - lb) * (k + 1) / rows)
                                 for k in range(rows)]
                    for lo_a, hi_a, lo_b, hi_b in bands:
                        if hi_a <= lo_a or hi_b <= lo_b:
                            continue
                        self._add_face([(a[0], a[1], lo_a), (a[0], a[1], hi_a), (b[0], b[1], hi_b), (b[0], b[1], lo_b)],
                                       [(-along * scale, -lo_a * scale), (-along * scale, -hi_a * scale),
                                        (-(along + run) * scale, -hi_b * scale), (-(along + run) * scale, -lo_b * scale)],
                                       normal, wall_mat)
                    along += run

    # ------------------------------------------------------------------
    # Primitive: a corridor (floor + ceiling + two side walls)
    # ------------------------------------------------------------------

    def add_corridor(self, cor: CorridorSpec, spec: ZoneSpec) -> None:
        """
        Build a corridor between two wall openings, picking one of three routes
        so the corridor meets BOTH openings perpendicularly and at the right
        floor height:

        * **Straight** — the openings are (near) collinear on the run axis: a
          single axis-aligned leg.
        * **Z-corridor** (3 segments) — both rooms face each other on PARALLEL
          walls (both E/W, or both N/S). This is the common layout case. A
          single-corner L cannot serve it: one of its legs would run *along* a
          wall face instead of out through the opening, so it meets that opening
          at the wrong XY and (for elevation) the wrong floor height, leaving a
          gap (seed 1955208177). Instead we emit a perpendicular stub straight
          out of wall A, a middle cross-jog, and a perpendicular stub into wall
          B. Each end stub stays flat at its own room's floor; the middle jog
          carries the entire elevation change.
        * **L-bend** (2 segments) — the genuine cross-axis case (one opening on
          an E/W wall, the other on an N/S wall). A single corner serves it: a
          perpendicular leg out of A, then a perpendicular leg into B.

        For every route the whole height change (ramp or staircase) is confined
        to ONE segment via the shared `_emit_route` helper, so that segment
        lands flush with its room while the flat segments sit exactly at the
        other room's floor — no gap at either opening, and ramp/stair behave
        identically regardless of route.
        """
        floor_mat   = self.material_id(spec.materials[cor.floor_material])
        wall_mat    = self.material_id(spec.materials[cor.wall_material])
        ceiling_mat = self.material_id(spec.materials[cor.ceiling_material])

        hw = cor.width / 2

        # The straight / Z / L decision (and which leg carries the rise) lives
        # in generators.routing.corridor_route, shared with the layout's leg
        # measurement and the continuity/terrain consumers. A Route's
        # carry == -1 means "carry the longest leg", which _emit_route spells
        # as carry=None.
        rooms = {r.id: r for r in spec.rooms}
        route = corridor_route(cor, rooms)
        z_carry = None if route.carry < 0 else route.carry

        # A frame's or breach's jambs leave the clear width the gate asks for; a rough leg's
        # walls stay within them across the opening (``_add_rough_leg``; step 120).
        t = cor.transition
        start = len(self.polygons)
        self._opening = (t.along_x, t.x if t.along_x else t.y, t.y if t.along_x else t.x,
                         t.depth + OPENING_INTO_WALL, t.jamb)             if t is not None and t.form in ("frame", "breach") and t.jamb > 0 else None
        # The doors' wall planes: a rough leg ends its wobble there (step 256), and
        # ``_trim_door_ends`` cuts the corridor's end at them.
        doors = self._door_planes(cor, spec)
        self._doors = doors
        # A rough passage's mouths (S-392-Req-1): its square ends at those doors splay.
        self._mouths = self._corridor_mouths(cor, spec)
        self._mouths_done = set()
        self._shaft_wall = self._bridged_wall(cor, spec)
        # A junction's square (S-430-Req-2): the legs crossing there stop at its edges.
        self._cuts = self._junction_cuts(cor, spec)
        self._emit_route(
            list(route.waypoints), list(route.axes), carry=z_carry,
            from_z=cor.from_z, to_z=cor.to_z,
            hw=hw, height=cor.height, steps=cor.steps,
            floor_mat=floor_mat, wall_mat=wall_mat, ceiling_mat=ceiling_mat,
            avoid=_room_rects(spec.rooms) if cor.steps < 0 else (),
            bridge=bridge_layout(cor, rooms) if cor.bridge else None, rough=cor.rough,
            seam=self._seam(cor, spec), winds=winding_legs(cor, rooms, tunnel_for(cor, spec)),
            path=built_line(cor, rooms, tunnel_for(cor, spec)) or None, angled=angled(cor),
            shaft=self._shaft_water(cor, spec), pit=bool(getattr(cor, "pit", False)),
            ladder=self._ladder_leg(cor, spec, rooms))
        self._opening = None
        self._doors = ()
        self._shaft_wall = None
        self._cuts = ()
        # A mouth the passage couldn't splay (too short a run out of its door) is closed on
        # the room's wall plane, where the room's wall stood back for it.
        for key, mouth in self._mouths.items():
            if key not in self._mouths_done:
                self._close_mouth(*key, *mouth)
        # A raced door's splay (S-406-Req-1) reaches past the trim's reach off the corridor's
        # edges: its jambs' pieces inside the room are trimmed across the whole cut.
        flared = {key: mouth[:2] for key, mouth in self._mouths.items()
                  if key in self._mouths_done and self._flared_door(cor, spec, key)}
        self._mouths = {}
        self._trim_door_ends(doors, start, flared)
        self._wrap_reveals(cor, start, wall_mat, ceiling_mat)
        self._lay_corridor_grid(cor, spec, start)
        self._lay_door_sills(cor, spec, start)
        self._add_corridor_flood(cor, spec, start)
        self._cover_hall(cor, spec, start)
        if cor.transition is not None and cor.transition.material:
            self._trim_breach_head(cor, spec, start)
            self._add_opening(cor, spec)
        # The joint, once both its passages stand: with the later of the two.
        for j in self._junctions(spec):
            if j.ids[1] == cor.id:
                self.add_junction(j, spec)

    def _junctions(self, spec: ZoneSpec):
        """``routing.junctions`` of ``spec``, once per build."""
        key = (id(spec), "junctions")
        if key not in self._mouth_cache:
            self._mouth_cache[key] = junctions(spec)
        return self._mouth_cache[key]

    def _junction_cuts(self, cor: CorridorSpec, spec: ZoneSpec):
        """Where ``cor``'s legs stop for a junction's square (S-430-Req-2): ``(axis, cross, lo,
        hi, z)`` per junction it takes part in, ``axis`` its leg's, ``cross`` the leg's centre
        line, ``lo..hi`` the square along it and ``z`` its floor, which the leg's parts either
        side meet."""
        out = []
        for j in self._junctions(spec):
            for side in (0, 1):
                if j.ids[side] != cor.id:
                    continue
                x0, y0, x1, y1 = j.square
                along_x = j.axes[side]
                cross = (y0 + y1) / 2 if along_x else (x0 + x1) / 2
                lo, hi = (x0, x1) if along_x else (y0, y1)
                out.append((0 if along_x else 1, cross, lo, hi, j.z))
        return tuple(out)

    def add_junction(self, j, spec: ZoneSpec) -> None:
        """A junction's square (S-430-Req-2, ``routing.Junction``): one floor at its height,
        which each passage's legs either side meet flush (``_add_leg``), and one roof at the
        higher passage's. A lower passage's arms open under a lintel down to their own roof.
        No wall stands in the square; the arms' walls end at its corners."""
        by_id = {c.id: c for c in spec.corridors}
        a, b = by_id[j.ids[0]], by_id[j.ids[1]]
        floor_mat = self.material_id(spec.materials[a.floor_material])
        ceiling_mat = self.material_id(spec.materials[a.ceiling_material])
        x0, y0, x1, y1 = j.square
        z = j.z
        top = z + max(a.height, b.height)
        self.add_quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z),
                      normal=(0, 0, 1), material=floor_mat)
        self.add_quad((x0, y1, top), (x1, y1, top), (x1, y0, top), (x0, y0, top),
                      normal=(0, 0, -1), material=ceiling_mat)
        for cor, along_x in ((a, j.axes[0]), (b, j.axes[1])):
            if z + cor.height >= top - JUNCTION_FLUSH:
                continue
            wall_mat = self.material_id(spec.materials[cor.wall_material])
            if along_x:
                sides = ((((x0, y0), (x0, y1)), (1.0, 0.0)), (((x1, y0), (x1, y1)), (-1.0, 0.0)))
            else:
                sides = ((((x0, y0), (x1, y0)), (0.0, 1.0)), (((x0, y1), (x1, y1)), (0.0, -1.0)))
            for (p, q), inward in sides:
                self._vwall(p, q, z + cor.height, top, inward, wall_mat)

    def _trim_breach_head(self, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
        """End a breach's passage ceiling at its rim's face (S-392-Req-2). The rim's rock stands
        ``BREACH_SET_BACK`` behind the wall plane (``_add_breach_rim``), its head hanging down to
        the passage's top or under it, while the ceiling ran on to the plane: its front strip
        stood in front of the rock, under the broken wall's head, a thin dark line across the
        top of the hole (the user at 387: seed 2002 room_11's passage to room_10). The ceiling's
        faces this corridor added (from polygon ``start``) across the door are cut on the rim's
        face and keep the part in the passage; its edge then lies on the rock."""
        t = cor.transition
        if t is None or t.form != "breach":
            return
        end = breach_rim_end(cor, spec)
        room = next((r for r in spec.rooms if r.id == (cor.from_room if end == "from" else cor.to_room)), None)
        if room is None:
            return
        (x0, y0, _), (x1, y1, _) = room.bounds
        cut_at: Dict[Tuple[int, int, int, float], int] = {}
        for _c, e, side, c0, c1, _top, floor in _corridor_openings(room, spec, [cor]):
            if e != end or (side in "EW") != t.along_x:
                continue
            axis = 0 if side in "EW" else 1
            inward = -1.0 if side in "EN" else 1.0
            face = {"E": x1, "W": x0, "N": y1, "S": y0}[side] - inward * BREACH_SET_BACK
            kept: List[Polygon] = []
            for poly in self.polygons[start:]:
                vs = [self.vertices[i] for i in (poly.v1, poly.v2, poly.v3)]
                ux, uy, uz = vs[1].x - vs[0].x, vs[1].y - vs[0].y, vs[1].z - vs[0].z
                wx, wy, wz = vs[2].x - vs[0].x, vs[2].y - vs[0].y, vs[2].z - vs[0].z
                nz = ux * wy - uy * wx
                area = math.sqrt((uy * wz - uz * wy) ** 2 + (uz * wx - ux * wz) ** 2 + nz ** 2)
                if area < 1e-12 or nz / area > -0.5:
                    kept.append(poly)
                    continue
                kept.extend(self._trim_at_door(poly, axis, face, inward, c0, c1, floor,
                                               lambda i, j, a, p: self._edge_cut(cut_at, i, j, a, p)))
            self.polygons[start:] = kept

    def _close_mouth(self, axis: int, plane: float, lo: float, hi: float, _depth: float, head: float,
                     inward: float, c0: float, c1: float, floor: float, top: float, wall_mat: int) -> None:
        """The room's wall back across a mouth that didn't splay (``_corridor_mouths``): beside
        the door and over its head, on the wall plane, facing into the room."""
        normal = (inward, 0.0, 0.0) if axis == 0 else (0.0, inward, 0.0)
        scale = self._uv_scale[wall_mat]

        def pt(a, z):
            return (plane, a, z) if axis == 0 else (a, plane, z)

        # The texture carries on the room's wall run on this plane (``add_outline_room``): the
        # wall's edge holding the door's middle. Without one, world-aligned as ``add_quad``
        # lays a wall, ``u`` growing to the right of a viewer facing into the room (step 439:
        # it counted along the plane's axis whichever way the wall faced, so half the mouths
        # were mirrored against the wall round them, and a shaped room's run was ignored).
        mid = (c0 + c1) / 2
        edge = next((e for e in self._plane_runs.get((axis, round(plane, 3), inward), ())
                     if min(e[0], e[1]) - 1e-6 <= mid <= max(e[0], e[1]) + 1e-6
                     and e[3] < top + head and e[4] > floor), None)
        right = inward if axis == 0 else -inward

        def u_at(a):
            if edge is None:
                return right * a * scale
            ea, eb, along = edge[:3]
            return -(along + (a - ea) * (1.0 if eb >= ea else -1.0)) * scale

        for a0, a1, z0, z1 in ((c0 - lo, c0, floor, top + head), (c1, c1 + hi, floor, top + head),
                               (c0, c1, top, top + head)):
            if a1 - a0 < 1e-6 or z1 - z0 < 1e-6:
                continue
            corners = [pt(a0, z0), pt(a0, z1), pt(a1, z1), pt(a1, z0)]
            # Wound to face into the room.
            e1 = [corners[1][k] - corners[0][k] for k in range(3)]
            e2 = [corners[2][k] - corners[0][k] for k in range(3)]
            n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
            if n[0] * normal[0] + n[1] * normal[1] + n[2] * normal[2] < 0:
                corners = corners[::-1]
            self._add_face(corners, [(u_at(c[1 - axis]), -c[2] * scale) for c in corners], normal, wall_mat)

    @staticmethod
    def _door_planes(cor: CorridorSpec, spec: ZoneSpec):
        """Each of ``cor``'s doors on its rooms' open walls: ``(axis, plane, inward, c0, c1,
        room floor, fits)``, ``axis`` 0 for an E or W wall (the plane an x) else 1, ``inward``
        the sign into the room, ``c0..c1`` the opening along the wall, ``fits`` whether the
        corridor as built meets the plane inside the opening.

        A route line (``CorridorSpec.path``) is built as its own strip, and since step 263
        its door is cut where that strip crosses the plane (``_corridor_openings``), so it
        fits. Should a strip still cross the plane outside the opening (none does in the
        sweeps), the end doesn't fit, and only its floor on the room's is cut there (step
        252), its walls and ceiling running on into the room as before step 256."""
        rooms = {r.id: r for r in spec.rooms}
        line = cor.path if len(cor.path or ()) >= 2 and cor.steps == 0 and not cor.bridge else None
        doors = []
        for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
            room = rooms.get(rid)
            if room is None:
                continue
            (x0, y0, _), (x1, y1, _) = room.bounds
            # The room's floor, not the opening's: a path's strip is flat over its run-out
            # where the straight route's ramp would be (``_corridor_openings``).
            for _c, e, side, c0, c1, _top, _floor in _corridor_openings(room, spec, [cor]):
                if e != end:
                    continue
                axis = 0 if side in "EW" else 1
                plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
                inward = -1.0 if side in "EN" else 1.0
                fits = True
                if line is not None:
                    cuts = _strip_crossing(line, cor.width / 2, end == "from", axis, plane)
                    fits = cuts is None or (cuts[0] >= c0 - DOOR_FIT_TOL and cuts[1] <= c1 + DOOR_FIT_TOL)
                doors.append((axis, plane, inward, c0, c1, room.floor_z, fits))
        return doors

    def _room_mouths(self, room: RoomSpec, spec: ZoneSpec):
        """``room_mouths`` of ``room``, once per build."""
        key = (id(spec), room.id)
        if key not in self._mouth_cache:
            self._mouth_cache[key] = room_mouths(room, spec)
        return self._mouth_cache[key]

    def _flared_door(self, cor: CorridorSpec, spec: ZoneSpec, key) -> bool:
        """Whether ``cor``'s door on the plane ``key`` (``(axis, plane)``) is a raced one cut
        wider than the corridor (``door_flares``)."""
        for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
            room = next((r for r in spec.rooms if r.id == rid), None)
            if room is None or (cor.id, end) not in self._room_flares(room, spec):
                continue
            (x0, y0, _), (x1, y1, _) = room.bounds
            if key in ((0, x0), (0, x1), (1, y0), (1, y1)):
                return True
        return False

    def _room_flares(self, room: RoomSpec, spec: ZoneSpec):
        """``door_flares`` of ``room``, once per build."""
        key = (id(spec), room.id, "flares")
        if key not in self._mouth_cache:
            self._mouth_cache[key] = door_flares(room, spec)
        return self._mouth_cache[key]

    def _corridor_mouths(self, cor: CorridorSpec, spec: ZoneSpec):
        """``cor``'s splayed mouths (``room_mouths``, S-392-Req-1): ``(axis, plane)`` of each
        door -> ``(lo, hi, depth, head, inward, c0, c1, floor, top, the room's wall material)``."""
        out = {}
        rooms = {r.id: r for r in spec.rooms}
        for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
            room = rooms.get(rid)
            if room is None:
                continue
            m = self._room_mouths(room, spec).get((cor.id, end))
            if m is None:
                continue
            (x0, y0, _), (x1, y1, _) = room.bounds
            for _c, e, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
                if e != end:
                    continue
                axis = 0 if side in "EW" else 1
                plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
                out[(axis, plane)] = (*m, -1.0 if side in "EN" else 1.0, c0, c1, floor, top,
                                      self.material_id(spec.materials[room.wall_material]))
        return out

    def _door_runout(self, axis: int, cross: float, end: float, other: float) -> Optional[float]:
        """``door_runout`` over the doors of the corridor being built."""
        return door_runout(getattr(self, "_doors", ()), axis, cross, end, other)

    def _door_at(self, p, q):
        """``door_at`` over the doors of the corridor being built."""
        return door_at(getattr(self, "_doors", ()), p, q)

    def _trim_door_ends(self, doors, start: int, flared=None) -> None:
        """End the corridor's floor, walls and ceiling at each room's wall plane (step 252,
        S-252-Req-1; step 256, S-256-Req-1).

        A corridor's end stands ``_wall_point``'s inset (2 u) inside its room, so at a flush
        door its end floor lay on the room's floor, coplanar, over a strip that deep (where
        the two materials differ the seam z-fought there), and its walls and ceiling stood
        that far into the room past the door's jambs and lintel. Every face this corridor
        added (from polygon ``start``) whose corners past a door's plane lie within
        ``DOOR_TRIM_REACH`` of it is cut at the plane and keeps the part outside the room:
        a wall or ceiling face always, there meeting the room wall's jamb or lintel; an
        up-facing face only when those corners lie on the room's floor, which reaches the
        plane and holds the rest. A drop's ledge (not on the room's floor) keeps its floor.
        No route decision or draw moves. ``doors`` is ``_door_planes``'s list; ``flared``
        ``(axis, plane)`` -> ``(lo, hi)``, a raced door's splay (``door_flares``), whose jambs
        are trimmed across its whole cut."""
        if not doors:
            return
        cut_at: Dict[Tuple[int, int, int, float], int] = {}

        def cut(i, j, axis, plane):
            return self._edge_cut(cut_at, i, j, axis, plane)

        kept: List[Polygon] = []
        for poly in self.polygons[start:]:
            pieces = [poly]
            for axis, plane, inward, c0, c1, floor, fits in doors:
                lo, hi = (flared or {}).get((axis, plane), (0.0, 0.0))
                pieces = [q for p in pieces for q in self._trim_at_door(p, axis, plane, inward,
                                                                       c0 - lo, c1 + hi, floor, cut, fits)]
            kept.extend(pieces)
        self.polygons[start:] = kept

    def _trim_at_door(self, poly: Polygon, axis: int, plane: float, inward: float, c0: float,
                      c1: float, floor: float, cut, fits: bool = True) -> List[Polygon]:
        """``poly`` less its part past one door's plane (``_trim_door_ends``): its pieces
        outside when it is a wall or ceiling face there, or an up-facing face lying on the
        room's `floor` there; else itself."""
        ids = (poly.v1, poly.v2, poly.v3)
        vs = [self.vertices[i] for i in ids]
        d = [inward * ((v.x if axis == 0 else v.y) - plane) for v in vs]
        if max(d) <= DOOR_TRIM_EPS:
            return [poly]
        ax_, ay_ = vs[1].x - vs[0].x, vs[1].y - vs[0].y
        bx_, by_ = vs[2].x - vs[0].x, vs[2].y - vs[0].y
        up = ax_ * by_ - ay_ * bx_ > 0
        if not up and not fits:
            return [poly]
        # A wall stands on the strip's edge, c0 or c1 at the plane; an angled run-out's walls
        # lean off it by up to the inset times the angle's tangent, inside the reach.
        slack = DOOR_TRIM_EPS if up else DOOR_TRIM_REACH
        across = sum((v.y if axis == 0 else v.x) for v in vs) / 3
        if across < c0 - slack or across > c1 + slack:
            return [poly]
        if any(dk > DOOR_TRIM_EPS and (dk > DOOR_TRIM_REACH or (up and abs(v.z - floor) > DOOR_TRIM_TOL))
               for dk, v in zip(d, vs)):
            return [poly]
        out = []
        for k in range(3):
            i, j = ids[k], ids[(k + 1) % 3]
            di, dj = d[k], d[(k + 1) % 3]
            if di <= DOOR_TRIM_EPS:
                out.append(i)
            if (di < -DOOR_TRIM_EPS and dj > DOOR_TRIM_EPS) or (di > DOOR_TRIM_EPS and dj < -DOOR_TRIM_EPS):
                out.append(cut(i, j, axis, plane))
        return _fan_cut(out, poly)

    def _shaft_water(self, cor: CorridorSpec, spec: ZoneSpec):
        """For a water column (``cor.shaft``): ``(water material or None,)``; for a ladder
        (``cor.ladder``, step 308): ``(None, its end, its race)``, its dry shaft; else None."""
        if getattr(cor, "ladder", "") and cor.steps < 0:
            from .ladders import ladder_race
            return (None, cor.ladder, ladder_race(spec, cor))
        if not getattr(cor, "shaft", False):
            return None
        from .liquid_looks import fall_material
        from .semantics import FLOOD_MATERIAL
        water = spec.materials.get(FLOOD_MATERIAL)
        if water is None:
            return (None,)
        wid = self.material_id(water)
        # Step 420: the column's falling water is its liquid's falling form.
        fall = fall_material(spec)
        if fall is not None:
            self._fall_of = getattr(self, "_fall_of", {})
            self._fall_of[wid] = self.material_id(fall)
        return (wid,)

    @staticmethod
    def _ladder_leg(cor: CorridorSpec, spec: ZoneSpec, rooms):
        """For a ramp a ladder takes (``cor.ladder`` on a ``steps`` 0 corridor, step 308):
        ``(its ladders.LegSite, its race)``, the carry leg built as its climb; else None."""
        if not getattr(cor, "ladder", "") or cor.steps != 0:
            return None
        from . import ladders
        race = ladders.ladder_race(spec, cor, rooms)
        rec = ladders.ladder_of(spec, cor.id)
        lean = rec.lean if rec is not None else ladders._draws(spec.seed or 0, cor.id, race)[1]
        site = ladders.leg_site(cor, rooms, cor.ladder, lean, race)
        return None if site is None else (site, race)

    def _bridged_wall(self, cor: CorridorSpec, spec: ZoneSpec) -> Optional[int]:
        """The wall material of the room a Bridge crosses, or None (not a bridge). The shaft
        over its slot is that room's void carried up, so its walls wear that room's walls
        (step 290, S-290-Req-1): a shaft end over the room's wall stands in that wall's
        plane, and in the corridor's look its texture changed at the room's ceiling line."""
        room = next((r for r in spec.rooms if r.id == cor.bridge), None) if cor.bridge else None
        if room is None or room.wall_material not in spec.materials:
            return None
        return self.material_id(spec.materials[room.wall_material])

    def _seam(self, cor: CorridorSpec, spec: ZoneSpec):
        """Where a corridor's look changes: ((x, y), the materials past it, the break past it).
        A stair or bridge has no Seam: its change stands at a door."""
        t = cor.transition
        if t is None or not t.floor_material or cor.steps != 0 or cor.bridge:
            return None
        return ((t.x, t.y),
                tuple(self.material_id(spec.materials[m]) for m in (t.floor_material, t.wall_material,
                                                                    t.ceiling_material)),
                t.rough)

    def _add_opening(self, cor: CorridorSpec, spec: ZoneSpec) -> None:
        """A frame or breach: closed solids across the corridor at the Transition's line. Their
        feet and heads stand past the floor and ceiling, as a Feature's do, and the floor runs
        on under them, so it stays flush. A frame's jambs match and carry a lintel. A breach's
        are broken and uneven, with nothing over them."""
        t = cor.transition
        mat = self.material_id(spec.materials[t.material])
        line, middle = (t.x, t.y) if t.along_x else (t.y, t.x)
        lo, hi = line - t.depth, line + t.depth
        hw = cor.width / 2
        back = hw + OPENING_INTO_WALL       # into the wall, so no face lies on it

        def plan(points):
            """(along, across) to (x, y), the way round ``_add_solid`` expects."""
            pts = [(u, middle + v) if t.along_x else (middle + v, u) for u, v in points]
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
            return pts if area > 0 else pts[::-1]

        foot, head = t.z - t.depth - 1.0, t.z + cor.height + t.depth + 1.0
        if t.form == "frame":
            for sign in (-1, 1):
                inner = sign * (hw - t.jamb)
                self._add_solid(plan([(lo, inner), (hi, inner), (hi, sign * back), (lo, sign * back)]),
                                foot, head, mat, mat)
            self._add_solid(plan([(lo, -back), (hi, -back), (hi, back), (lo, back)]),
                            t.z + cor.height - t.lintel, head, mat, mat)
            return
        rng = random.Random(f"{t.x:.2f},{t.y:.2f}")
        reaches = ((-1, t.jamb), (1, t.jamb * rng.uniform(0.3, 0.8)))
        drop = breach_drop(cor, spec)
        # Broken, not cut (S-314-Req-2, S-336-Req-1): rock across the passage on a ragged
        # outline, each side's in from the passage's wall no farther than its reach and the
        # head's down no lower than the gate's headroom leaves, so the way through is as wide
        # and tall as before; its faces through the line slant (its back outline its own).
        top = t.z + cor.height
        ins = (reaches[0][1], drop, reaches[1][1])
        front, m = breach_outline(-hw, hw, foot, top, ins, (0.0, 0.0, 0.0), rng)
        rear = breach_slant(front, m, -hw, hw, top, ins, (0.0, 0.0, 0.0), rng)
        along = (1.0, 0.0, 0.0) if t.along_x else (0.0, 1.0, 0.0)

        def world(u, a, z):
            return (line + u, middle + a, z) if t.along_x else (middle + a, line + u, z)

        self._add_broken_piece(world, along, t.depth, -t.depth, (-back, back, foot, head), front, rear, m,
                               mat, (0.0, (foot + top) / 2))
        self._add_breach_rim(cor, spec, dict(reaches), breach_drop(cor, spec, sloped=False), mat, rng)

    def _add_breach_rim(self, cor: CorridorSpec, spec: ZoneSpec, reaches, drop: float, mat: int,
                        rng: random.Random) -> None:
        """The breach's hole in the wall it broke through (:func:`breach_rim_end`), broken
        (S-314-Req-2, S-336-Req-1): the intruder's rock stands in the door just behind the
        wall plane (``BREACH_SET_BACK``) on a ragged outline, its back ``BREACH_RIM_OUT``
        into the passage and its own (:func:`breach_slant`), so no face through the hole is
        square to the wall. It comes in from the door's edge no farther than that side's
        breach jamb reaches (``reaches``: -1 the low end, 1 the high) nor down from its head
        lower than ``drop``, so the door is as wide and tall as the breach behind it lets the
        player through. Rubble of the passage's floor lies at its foot (:meth:`_add_breach_spill`); the room's
        wall is broken round it once every corridor is built (:meth:`add_breach_break`)."""
        t = cor.transition
        end = breach_rim_end(cor, spec)
        room = next((r for r in spec.rooms if r.id == (cor.from_room if end == "from" else cor.to_room)), None)
        if room is None:
            return
        for _c, e, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
            if e != end or (side in "EW") != t.along_x:
                continue
            (x0, y0, _), (x1, y1, _) = room.bounds
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            inward = -1.0 if side in "EN" else 1.0
            axis = 0 if side in "EW" else 1
            n_in = (inward, 0.0, 0.0) if axis == 0 else (0.0, inward, 0.0)

            def world(u, a, z, plane=plane, inward=inward, axis=axis):
                return (plane + inward * u, a, z) if axis == 0 else (a, plane + inward * u, z)

            foot, head = floor - 1.0, top + BREACH_RIM_OVER
            ins = (reaches[-1], drop, reaches[1])
            centre = ((c0 + c1) / 2, (floor + top) / 2)
            rock, m_r = breach_outline(c0, c1, foot, top, ins, (0.0, 0.0, 0.0), rng)
            rock_rear = breach_slant(rock, m_r, c0, c1, top, ins, (0.0, 0.0, 0.0), rng)
            self._add_broken_piece(world, n_in, -BREACH_SET_BACK, -BREACH_RIM_OUT,
                                   (c0 - BREACH_RIM_BEHIND, c1 + BREACH_RIM_BEHIND, foot, head), rock, rock_rear,
                                   m_r, mat, centre)
            if abs(t.z - floor) <= 0.3:           # on a ramp the passage's floor leaves the door's
                # in the passage's own floor, so its ground runs on under the loose rock
                line = t.x if t.along_x else t.y
                self._add_breach_spill(world, c0, c1, floor, ins,
                                       self.material_id(spec.materials[cor.floor_material]), rng,
                                       line_u=(line - plane) * inward)
            self._breach_rims[cor.id] = (room, side, c0, c1, top, floor, ins, (rock, rock_rear), m_r,
                                         random.Random(f"{t.x:.2f},{t.y:.2f},wall"))

    def add_breach_break(self, cor: CorridorSpec, spec: ZoneSpec) -> None:
        """The host's wall broken round a breach's hole (S-336-Req-1), after every corridor
        is built (``build_mesh``): the room's wall over the door is taken out
        (:meth:`_break_wall`) and stands again on a ragged line, broken back over the door's
        head up to ``BREACH_RIM_OVER``, standing into the door only where the rock behind it
        (:meth:`_add_breach_rim`) stands ``BREACH_BACKED`` farther in, so no brick stands in
        the hole on its own (the user at 314: "a thin brick post standing alone"); through a
        broken thickness of ``BREACH_BRICK``, its faces through it slanting. It stays within
        the door's ends along the wall: there the room's wall and floor meet as they did, so
        every seam stays closed."""
        rim = self._breach_rims.get(cor.id)
        if rim is None:
            return
        room, side, c0, c1, top, floor, ins, rocks, m_r, rng = rim
        (x0, y0, _), (x1, y1, _) = room.bounds
        plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
        inward = -1.0 if side in "EN" else 1.0
        axis = 0 if side in "EW" else 1
        n_in = (inward, 0.0, 0.0) if axis == 0 else (0.0, inward, 0.0)

        def world(u, a, z):
            return (plane + inward * u, a, z) if axis == 0 else (a, plane + inward * u, z)

        head = top + BREACH_RIM_OVER
        wall = self._break_wall(room, spec, axis, plane, inward, (c0, c1, floor, head))
        if wall is None:
            return
        wall_mat, uv, slots = wall
        # A side with no wall of the room's beside it (the door fills the end of a strip of
        # floor as wide as it) breaks no brick in past the door's end: a lip of it there would
        # stand as a thin post on the strip's corner.
        beside = (self._wall_beside(axis, plane, inward, wall_mat, c0, -1.0, floor, top),
                  self._wall_beside(axis, plane, inward, wall_mat, c1, 1.0, floor, top))
        ins = (ins[0] if beside[0] else 0.0, ins[1], ins[2] if beside[1] else 0.0)
        outs, backing = (0.0, BREACH_RIM_OVER, 0.0), tuple((r, m_r) for r in rocks)
        front, m = breach_outline(c0, c1, floor, top, ins, outs, rng)
        rear = breach_slant(front, m, c0, c1, top, ins, outs, rng)
        front, rear = breach_backed(front, m, c0, c1, top, backing), breach_backed(rear, m, c0, c1, top, backing)
        self._add_broken_piece(world, n_in, 0.0, -rng.uniform(*BREACH_BRICK), (c0, c1, floor, head), front, rear,
                               m, wall_mat, ((c0 + c1) / 2, (floor + top) / 2), front_uv=uv, slots=slots)

    def _wall_beside(self, axis: int, plane: float, inward: float, mat: int, edge: float, sign: float,
                     z0: float, z1: float, reach: float = BREACH_BESIDE) -> bool:
        """Whether a face of material ``mat`` in the wall plane, facing into the room, stands
        beyond ``edge`` along it (``sign`` the way out) within ``reach`` (u), between ``z0``
        and ``z1``."""
        verts = self.vertices
        for p in self.polygons:
            if p.material != mat:
                continue
            vs = (verts[p.v1], verts[p.v2], verts[p.v3])
            if any(abs((v.x if axis == 0 else v.y) - plane) > 1e-3 for v in vs):
                continue
            al = [sign * ((v.y if axis == 0 else v.x) - edge) for v in vs]
            zs = [v.z for v in vs]
            if max(al) <= 0.05 or min(al) >= reach or max(zs) <= z0 + 1e-6 or min(zs) >= z1 - 1e-6:
                continue
            ux, uy, uz = vs[1].x - vs[0].x, vs[1].y - vs[0].y, vs[1].z - vs[0].z
            wx, wy, wz = vs[2].x - vs[0].x, vs[2].y - vs[0].y, vs[2].z - vs[0].z
            if (uy * wz - uz * wy, uz * wx - ux * wz)[axis] * inward > 1e-9:
                return True
        return False

    def _break_wall(self, room: RoomSpec, spec: ZoneSpec, axis: int, plane: float, inward: float, box):
        """Take the room's wall out of ``box`` (``(a0, a1, z0, z1)`` along it, in the plane
        ``plane`` on ``axis``) for a breach to break it (S-336-Req-1): each face of the room's
        wall material there facing into the room keeps the part of it outside the box. Returns
        ``(wall material, its (along, z) -> uv map, the indexes of the faces it freed)``, the
        map read off the wall so the break's brick lines up with it; None if no wall stands
        there."""
        wall_mat = self.material_id(spec.materials[room.wall_material])
        a0, a1, z0, z1 = box
        verts = self.vertices
        hits = []
        for i, p in enumerate(self.polygons):
            if p.material != wall_mat:
                continue
            vs = (verts[p.v1], verts[p.v2], verts[p.v3])
            if any(abs((v.x if axis == 0 else v.y) - plane) > 1e-3 for v in vs):
                continue
            al = [v.y if axis == 0 else v.x for v in vs]
            zs = [v.z for v in vs]
            # A face that only meets the box (its corner on the door's end, as the room's
            # wall is cut there to within a rounding) is not in it: clipped, it left slivers
            # the walk surface reads as an open seam (S-336).
            if (max(al) <= a0 + BREACH_SNAP or min(al) >= a1 - BREACH_SNAP or max(zs) <= z0 + BREACH_SNAP
                    or min(zs) >= z1 - BREACH_SNAP):
                continue
            ux, uy, uz = vs[1].x - vs[0].x, vs[1].y - vs[0].y, vs[1].z - vs[0].z
            wx, wy, wz = vs[2].x - vs[0].x, vs[2].y - vs[0].y, vs[2].z - vs[0].z
            n = (uy * wz - uz * wy, uz * wx - ux * wz)[axis]
            if n * inward <= 1e-9:
                continue
            hits.append(i)
        if not hits:
            return None
        p = self.polygons[hits[0]]
        vs = [verts[p.v1], verts[p.v2], verts[p.v3]]
        rows = [((v.y if axis == 0 else v.x), v.z, 1.0) for v in vs]

        def solve(col):
            det = _det3(rows)
            return [_det3([r[:k] + (c,) + r[k + 1:] for r, c in zip(rows, col)]) / det for k in range(3)]

        cu, cv = solve([v.u for v in vs]), solve([v.v for v in vs])

        def uv(a, z):
            return (cu[0] * a + cu[1] * z + cu[2], cv[0] * a + cv[1] * z + cv[2])

        normal = (vs[0].nx, vs[0].ny, vs[0].nz)
        # The wall outside the box: beyond each end of it, over it and under it.
        outside = (((0, a0, -1),), ((0, a1, 1),), ((0, a0, 1), (0, a1, -1), (1, z1, 1)),
                   ((0, a0, 1), (0, a1, -1), (1, z0, -1)))
        pieces = []
        for i in hits:
            p = self.polygons[i]
            poly = [((v.y if axis == 0 else v.x), v.z) for v in (verts[p.v1], verts[p.v2], verts[p.v3])]
            # A corner a rounding off a cut line is on it, so no clip leaves a sliver.
            poly = [(next((c for c in (a0, a1) if abs(a - c) <= BREACH_SNAP), a),
                     next((c for c in (z0, z1) if abs(z - c) <= BREACH_SNAP), z)) for a, z in poly]
            for planes in outside:
                part = poly
                for k, at, sign in planes:
                    part = _clip_half(part, k, at, sign)
                    if len(part) < 3:
                        break
                if len(part) >= 3:
                    pieces.extend((part[0], part[j], part[j + 1], p.flags) for j in range(1, len(part) - 1))
        slots = list(hits)
        for a, b, c, flags in pieces:
            self._put_tri([self._wall_point(axis, plane, q) for q in (a, b, c)], [uv(*q) for q in (a, b, c)],
                          normal, wall_mat, slots, flags)
        return wall_mat, uv, slots

    @staticmethod
    def _wall_point(axis: int, plane: float, q):
        return (plane, q[0], q[1]) if axis == 0 else (q[0], plane, q[1])

    def _put_tri(self, pts, uvs, normal, mat: int, slots=None, flags: int = 0) -> None:
        """One triangle facing ``normal`` (its corners turned to face it), in a freed slot
        (``slots``, :meth:`_break_wall`) while one is left, else appended. A triangle of no
        area (an outline's point on its box's edge pairs with itself) is left out: the walk
        surface reads one as an open seam at the wall's foot."""
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = pts
        n = ((by - ay) * (cz - az) - (bz - az) * (cy - ay), (bz - az) * (cx - ax) - (bx - ax) * (cz - az),
             (bx - ax) * (cy - ay) - (by - ay) * (cx - ax))
        if n[0] * n[0] + n[1] * n[1] + n[2] * n[2] < 1e-12:
            return
        if n[0] * normal[0] + n[1] * normal[1] + n[2] * normal[2] < 0:
            pts, uvs = [pts[0], pts[2], pts[1]], [uvs[0], uvs[2], uvs[1]]
        base = len(self.vertices)
        for (x, y, z), (u, v) in zip(pts, uvs):
            self.vertices.append(Vertex(x=x, y=y, z=z, nx=normal[0], ny=normal[1], nz=normal[2], u=u, v=v))
        poly = Polygon(base, base + 1, base + 2, mat, flags)
        if slots:
            self.polygons[slots.pop()] = poly
        else:
            self.polygons.append(poly)

    def _add_broken_piece(self, world, n_in, u_front: float, u_back: float, box, front, rear, m: int, mat: int,
                          centre, front_uv=None, slots=None) -> None:
        """A broken piece across an opening (S-336-Req-1): ``box`` (``(a0, a1, z0, z1)``
        along it) but for a hole inside the outline ``front`` at ``u_front`` and ``rear`` at
        ``u_back`` (:func:`breach_outline`, ``m`` points a side), so its faces through the
        hole slant. ``world(u, a, z)`` places a point; ``n_in`` is the way ``u`` grows. Its
        front faces that way (UVs from ``front_uv(a, z)`` where given, as a broken wall's
        line up with the wall), its back the other, the faces round the hole into it
        (toward ``centre``, ``(a, z)``)."""
        scale = self._uv_scale[mat]
        back_n = (-n_in[0], -n_in[1], -n_in[2])
        flat = front_uv or (lambda a, z: (a * scale, -z * scale))
        front, rear = breach_no_ledge(front, m), breach_no_ledge(rear, m)
        for tri in _ring_triangles(front, m, box):
            self._put_tri([world(u_front, a, z) for a, z in tri], [flat(a, z) for a, z in tri], n_in, mat, slots)
        for tri in _ring_triangles(rear, m, box):
            self._put_tri([world(u_back, a, z) for a, z in tri], [(-a * scale, -z * scale) for a, z in tri],
                          back_n, mat, slots)
        wa, wb = world(0.0, 1.0, 0.0), world(0.0, 0.0, 0.0)
        ax_a = (wa[0] - wb[0], wa[1] - wb[1], wa[2] - wb[2])
        strip = _RimStrip()
        for k in range(len(front) - 1):
            f0, f1, r0, r1 = front[k], front[k + 1], rear[k], rear[k + 1]
            mid_a, mid_z = (f0[0] + f1[0] + r0[0] + r1[0]) / 4, (f0[1] + f1[1] + r0[1] + r1[1]) / 4
            # Across the hole, toward its middle: the face's normal in the wall's plane.
            na, nz = f1[1] - f0[1], -(f1[0] - f0[0])
            if na * (centre[0] - mid_a) + nz * (centre[1] - mid_z) < 0:
                na, nz = -na, -nz
            length = math.hypot(na, nz) or 1.0
            normal = (ax_a[0] * na / length, ax_a[1] * na / length, nz / length)
            quad = [world(u_front, *f0), world(u_front, *f1), world(u_back, *r1), world(u_back, *r0)]
            uv_a, uv_b = strip.add(quad)
            self._put_tri([quad[0], quad[1], quad[2]], [(u * scale, v * scale) for u, v in uv_a],
                          normal, mat, slots)
            self._put_tri([quad[0], quad[2], quad[3]], [(u * scale, v * scale) for u, v in uv_b],
                          normal, mat, slots)

    def _add_breach_spill(self, world, c0: float, c1: float, floor: float, ins, mat: int,
                          rng: random.Random, line_u: Optional[float] = None) -> None:
        """Rubble at a breach's foot (S-336-Req-1): low lumps of its rock on the passage's
        floor from just behind the wall plane to ``BREACH_SPILL_OUT`` back, heaped at the
        door's ends with a smaller one or two across its middle, each a faceted cone no
        taller than ``BREACH_SPILL_HIGH`` and no steeper than ``BREACH_SPILL_SLOPE``, so the
        way over it stays walkable. None stands in the room (where a throat, a prop's place
        or a floor's seams are judged) or past the passage's walls. No lump's foot lies on the
        breach's own line (``line_u``, its ``u``), where the walk gate holds every edge to two
        faces (a lump's foot has one)."""
        scale = self._uv_scale[mat]
        n = rng.randint(*BREACH_SPILL_LUMPS)

        def off_line(u: float) -> float:
            if line_u is None or abs(u - line_u) >= BREACH_SPILL_GAP / 2:
                return u
            deeper = line_u - BREACH_SPILL_GAP / 2
            return deeper if deeper >= -BREACH_SPILL_OUT else line_u + BREACH_SPILL_GAP / 2

        for k in range(n):
            # Most heap against the foot of each side of the hole, the biggest at the wall,
            # smaller ones spread across the door's middle.
            u = -rng.triangular(BREACH_SPILL_GAP, BREACH_SPILL_OUT, BREACH_SPILL_GAP)
            near = 1.0 - 0.5 * abs(u) / BREACH_SPILL_OUT
            if k < n - 2:
                a = c0 + ins[0] * rng.uniform(0.0, 1.3) if k % 2 == 0 else c1 - ins[2] * rng.uniform(0.0, 1.3)
                r = rng.uniform(*BREACH_SPILL_SIZE) / 2 * near
            else:
                a, r = rng.uniform(c0 + ins[0], c1 - ins[2]), BREACH_SPILL_SIZE[0] / 2 * rng.uniform(0.6, 1.0)
            sides = rng.randint(5, 7)
            turn = rng.uniform(0.0, 2 * math.pi)
            rim = []
            for j in range(sides):
                ang = turn + 2 * math.pi * (j + rng.uniform(-0.25, 0.25)) / sides
                rr = r * rng.uniform(0.7, 1.15)
                rim.append((off_line(min(max(u + rr * math.cos(ang), -BREACH_SPILL_OUT), -BREACH_SPILL_GAP)),
                            min(max(a + rr * math.sin(ang), c0 + BREACH_SPILL_GAP), c1 - BREACH_SPILL_GAP)))
            top_u, top_a = u + rng.uniform(-0.3, 0.3) * r, a + rng.uniform(-0.3, 0.3) * r
            # No face steeper than a walkable slope: the peak no higher than BREACH_SPILL_SLOPE
            # times its least reach to the lump's edge (the foot is sunk 0.05 u in the floor).
            reach = min(((q[0] - p[0]) * (top_a - p[1]) - (q[1] - p[1]) * (top_u - p[0]))
                        / (math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0) for p, q in zip(rim, rim[1:] + rim[:1]))
            turned = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(rim, rim[1:] + rim[:1])) < 0
            reach = -reach if turned else reach
            high = min(rng.uniform(*BREACH_SPILL_HIGH) * near, BREACH_SPILL_SLOPE * reach - 0.05)
            if high < 0.2:
                continue
            peak = world(top_u, top_a, floor + high)
            for j in range(sides):
                p, q = rim[j], rim[(j + 1) % sides]
                pts = [world(p[0], p[1], floor - 0.05), world(q[0], q[1], floor - 0.05), peak]
                ux, uy, uz = (pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], pts[1][2] - pts[0][2])
                wx, wy, wz = (pts[2][0] - pts[0][0], pts[2][1] - pts[0][1], pts[2][2] - pts[0][2])
                nx, ny, nz = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx
                if nz < 0:
                    nx, ny, nz = -nx, -ny, -nz
                ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                self._put_tri(pts, [(x * scale, -y * scale) for x, y, _z in pts], (nx / ln, ny / ln, nz / ln), mat)

    @staticmethod
    def _seg_len(waypoints, k):
        (x0, y0), (x1, y1) = waypoints[k], waypoints[k + 1]
        return abs(x1 - x0) + abs(y1 - y0)   # axis-aligned → one term is 0

    @classmethod
    def _waypoint_zs(cls, waypoints, carry, from_z, to_z):
        """Floor height at each waypoint, and the resolved carry leg: from_z up
        to (and including) the start of the carry leg, to_z from the end of the
        carry leg onward. `carry` None means the longest leg."""
        n_legs = len(waypoints) - 1
        if carry is None:
            carry = max(range(n_legs), key=lambda k: cls._seg_len(waypoints, k))
        zs = [from_z if i <= carry else to_z for i in range(len(waypoints))]
        return zs, carry

    def _emit_route(self, waypoints, axes, carry, from_z, to_z, hw, height,
                    steps, floor_mat, wall_mat, ceiling_mat, avoid=(), bridge=None, rough=0.0, seam=None,
                    winds=None, path=None, angled=False, shaft=None, pit=False, ladder=None):
        """
        Shared multi-segment corridor builder. `waypoints` is an ordered list of
        (x, y) points (>= 2); each consecutive pair is one axis-aligned leg, and
        `axes[k]` is True when leg k runs along X.

        The ENTIRE elevation change (and the staircase, if any) is confined to
        leg `carry`: every leg before it stays flat at `from_z`, every leg after
        stays flat at `to_z`. This single rule keeps ramps and stairs behaving
        identically across the straight / Z / L routes — the carry leg lands
        flush with its room, the flat legs sit exactly at the other room's
        floor, so there is no gap at either opening — regardless of WHICH leg
        carries. We therefore default `carry` to the LONGEST leg, which gives
        the gentlest ramp grade / most room for stair treads without disturbing
        the flush landings (seed 481893615 verified both openings stay flush).
        Each bend is a flat corridor-wide square at the waypoint's height, and
        the legs stop at its edge (`_leg_ends`), so no ramp overlaps a flat
        bend floor and the carry leg's slope runs only between the squares.
        The square is walled on the two sides no leg leaves through: without
        those walls the outer corner of every bend was a hole (task 14).

        ``seam`` is ((x, y), materials, rough): the leg holding that point splits there, and
        the route takes that look past it. Both parts end square, so their sections meet. A
        point on no leg (too short a leg, say) leaves the corridor in one look.

        ``winds`` is ``routing.winding_legs``'s list: a plain rough leg with a polyline there
        is built along it (``_add_winding_leg``), its square ends where the straight leg's are.

        ``path`` is ``CorridorSpec.path`` (winding-routes task 2): a plain rough corridor with one
        is built as ONE winding strip from opening to opening, flat over both run-outs, the rise
        spread over the rest by span (``routing.path_zs``), with no legs and no bend squares; ``winds`` is then
        unused. Its ends are the straight legs' square doorway ends. A strip that would fold
        builds the legs instead. With a ``seam`` (winding-control Requirement 8) the path holds
        the seam's point on a straight run (``routing.hold_route``): it is cut there
        (``routing.split_path``) and each part built in its own look, at the path's heights
        (``routing.path_zs``), the two meeting square on one section.
        """
        if path and steps == 0 and bridge is None and seam is None and (rough > 0 or angled) and \
                self._add_winding_leg(path, from_z, to_z, hw, height, rough, floor_mat, wall_mat,
                                      ceiling_mat, flat_ends=True):
            return
        if path and steps == 0 and bridge is None and seam is not None:
            cut = split_path(path, path_zs(path, from_z, to_z, hw), seam[0])
            if cut is not None and strip_corners(path, hw) is not None:
                _, past, past_rough = seam
                self._add_winding_leg(cut[0], from_z, to_z, hw, height, rough, floor_mat, wall_mat,
                                      ceiling_mat, zs=cut[1])
                self._add_winding_leg(cut[2], from_z, to_z, hw, height, past_rough, *past, zs=cut[3])
                return
            # An angled corridor's line (``angled``, random placement task 10) with its seam
            # on an angled run: one look, as its doors were cut for the angle.
            if angled and self._add_winding_leg(path, from_z, to_z, hw, height, rough, floor_mat,
                                                wall_mat, ceiling_mat, flat_ends=True):
                return
        zs, carry = self._waypoint_zs(waypoints, carry, from_z, to_z)
        seam_leg = self._seam_leg(waypoints, seam, hw, zs) if seam else None

        def look(k):
            """(floor, wall, ceiling, rough) of leg k, or of the bend starting it."""
            if seam_leg is not None and k > seam_leg:
                return (*seam[1], seam[2])
            return (floor_mat, wall_mat, ceiling_mat, rough)

        for k in range(len(waypoints) - 1):
            if ladder is not None and k == carry:
                # A ramp a ladder takes (step 308): a ledge or a hatch, no climb in the mesh.
                from .ladders import build_leg
                build_leg(self, ladder[0], ladder[1], *look(k)[:3])
                continue
            if (steps < 0 and k == carry
                    and abs(zs[k + 1] - zs[k]) > 0.01):
                # A planned stair (steps == AUTO_STAIRS) on the carry leg.
                lay = _layout_stair(waypoints, axes, carry, from_z, to_z, hw,
                                    avoid, height=height, spirals=shaft is None,
                                    # A water column's lanes have no dividing wall, as
                                    # ``stair_layout`` lays them (step 391).
                                    divider=shaft is None,
                                    well="walled" if shaft is not None
                                    else well_pick(waypoints),
                                    pit=pit and shaft is None)
                if lay is not None:
                    self._add_planned_stair(lay, hw, height, floor_mat,
                                            wall_mat, ceiling_mat, shaft=shaft)
                    continue
            ends = self._leg_ends(waypoints, k, hw, zs)
            if ends is None:
                continue   # the bend squares already cover this short leg
            (x0, y0), (x1, y1) = ends
            if bridge is not None and k == bridge.leg:
                self._add_bridge_leg(ends, zs[k], zs[k + 1], bridge, height,
                                     floor_mat, wall_mat, ceiling_mat)
                continue
            leg_steps = steps if k == carry else 0
            if k == seam_leg:
                (sx, sy), past, past_rough = seam
                # A near-straight route's ends can differ across it. One line for both parts,
                # or their sections wouldn't meet.
                sx, sy = (sx, y0) if axes[k] else (x0, sy)
                ex, ey = (x1, y0) if axes[k] else (x0, y1)
                # On the leg's slope as built: flat to a door's wall plane (step 256).
                share = slope_share(getattr(self, "_doors", ()), axes[k], ((x0, y0), (ex, ey)))                     if leg_steps >= 0 else (0.0, 1.0)
                sz = slope_z(zs[k], zs[k + 1], share,
                             (abs(sx - x0) + abs(sy - y0)) / (abs(ex - x0) + abs(ey - y0)))
                self._add_leg(x0, y0, zs[k], sx, sy, sz, axes[k], hw, height, leg_steps, rough,
                              floor_mat, wall_mat, ceiling_mat)
                self._add_leg(sx, sy, sz, ex, ey, zs[k + 1], axes[k], hw, height, leg_steps, past_rough, *past)
                continue
            leg_floor, leg_wall, leg_ceiling, leg_rough = look(k)
            line = winds[k] if winds and k < len(winds) else None
            if line is not None and leg_steps == 0 and leg_rough > 0 and \
                    self._add_winding_leg(line, zs[k], zs[k + 1], hw, height, leg_rough,
                                          leg_floor, leg_wall, leg_ceiling):
                continue
            self._add_leg(x0, y0, zs[k], x1, y1, zs[k + 1], axes[k], hw, height, leg_steps, leg_rough,
                          leg_floor, leg_wall, leg_ceiling)

        # Fill each interior corner flush with the shared floor height there.
        for i in range(1, len(waypoints) - 1):
            bend_floor, bend_wall, bend_ceiling, _ = look(i)
            self._add_corner_fill(self._bend_square(waypoints, i, hw), zs[i],
                                  height, bend_floor, bend_ceiling)
            self._add_corner_walls(waypoints, axes, i, zs[i], hw, height,
                                   bend_wall)

    def _add_leg(self, x0, y0, z0, x1, y1, z1, along_x, hw, height, steps, rough,
                 floor_mat, wall_mat, ceiling_mat):
        """One leg, or one part of a leg split at a Seam: broken if it has a break. A leg
        through a junction's square (``_junction_cuts``) is built either side of it, each part
        ending square at its edge."""
        axis = 0 if along_x else 1
        a, b = (x0, y0)[axis], (x1, y1)[axis]
        cross = y0 if along_x else x0
        for c_axis, c_cross, lo, hi, z in getattr(self, "_cuts", ()):
            if c_axis != axis or abs(c_cross - cross) > 1e-6 or not min(a, b) < lo < hi < max(a, b):
                continue
            near, far = ((lo, z), (hi, z)) if a < b else ((hi, z), (lo, z))

            def at(u):
                return (u, y0) if along_x else (x0, u)
            self._add_leg(x0, y0, z0, *at(near[0]), near[1], along_x, hw, height, steps, rough,
                          floor_mat, wall_mat, ceiling_mat)
            self._add_leg(*at(far[0]), far[1], x1, y1, z1, along_x, hw, height, steps, rough,
                          floor_mat, wall_mat, ceiling_mat)
            return
        if rough > 0 or (steps == 0 and self._leg_mouthed(x0, y0, x1, y1, along_x)):
            # A raced passage's square leg splays at its mouth too (S-406-Req-1), built as a
            # rough leg that comes in nowhere.
            self._add_rough_leg(x0, y0, z0, x1, y1, z1, along_x, hw, height, rough,
                                floor_mat, wall_mat, ceiling_mat, flat_runout=steps >= 0)
        else:
            self._add_straight_leg(x0, y0, z0, x1, y1, z1, along_x, hw, height, steps,
                                   floor_mat, wall_mat, ceiling_mat)

    def _leg_mouthed(self, x0, y0, x1, y1, along_x) -> bool:
        """Whether a door at either end of the leg (x0, y0)..(x1, y1) has a mouth to splay
        (``_corridor_mouths``)."""
        mouths = getattr(self, "_mouths", None)
        if not mouths:
            return False
        axis = 0 if along_x else 1
        a, b = (x0, y0)[axis], (x1, y1)[axis]
        cross = y0 if along_x else x0
        return any(p is not None and (axis, p) in mouths
                   for p in (self._door_runout(axis, cross, a, b), self._door_runout(axis, cross, b, a)))

    @classmethod
    def _seam_leg(cls, waypoints, seam, hw, zs):
        """The leg a Seam's point lies inside, past its ends by more than a sliver; else None."""
        (sx, sy), _, _ = seam
        for k in range(len(waypoints) - 1):
            ends = cls._leg_ends(waypoints, k, hw, zs)
            if ends is None:
                continue
            (x0, y0), (x1, y1) = ends
            if (min(x0, x1) + SEAM_END <= sx <= max(x0, x1) - SEAM_END and abs(sy - y0) <= hw) or \
               (min(y0, y1) + SEAM_END <= sy <= max(y0, y1) - SEAM_END and abs(sx - x0) <= hw):
                return k
        return None

    @staticmethod
    def _leg_ends(waypoints, k, hw, zs):
        """The built span of leg k: its waypoints, each end that is a bend
        pulled back by `hw` to the bend square's edge (a doorway end is kept).
        None when nothing is left between the squares.

        A leg that rises (`zs[k] != zs[k + 1]`) but is shorter than the two
        squares is built at full length instead, so the rise isn't lost. The
        layout never makes one (its grade cap gives such a jog no rise); a
        hand-authored spec can."""
        n_legs = len(waypoints) - 1
        (x0, y0), (x1, y1) = waypoints[k], waypoints[k + 1]
        length = abs(x1 - x0) + abs(y1 - y0)   # axis-aligned → one term is 0
        t0 = hw if k > 0 else 0.0
        t1 = hw if k < n_legs - 1 else 0.0
        if length - t0 - t1 <= 1e-6:
            if length > 1e-6 and abs(zs[k + 1] - zs[k]) > 0.01:
                return (waypoints[k], waypoints[k + 1])
            return None
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        return ((x0 + ux * t0, y0 + uy * t0), (x1 - ux * t1, y1 - uy * t1))

    @staticmethod
    def _bend_square(waypoints, i, hw):
        """The floor square of the bend at waypoint i, (x0, y0, x1, y1): a
        corridor width across, centred on the waypoint, but cut back to a
        doorway it would overhang (a doorway leg shorter than `hw`), so the
        corridor floor never reaches past its opening into the room."""
        cx, cy = waypoints[i]
        x0, y0, x1, y1 = cx - hw, cy - hw, cx + hw, cy + hw
        last = len(waypoints) - 1
        for j in (i - 1, i + 1):
            if j not in (0, last):
                continue
            px, py = waypoints[j]
            if abs(px - cx) >= abs(py - cy):
                if px > cx:
                    x1 = min(x1, max(px, cx))
                else:
                    x0 = max(x0, min(px, cx))
            elif py > cy:
                y1 = min(y1, max(py, cy))
            else:
                y0 = max(y0, min(py, cy))
        return (x0, y0, x1, y1)

    def _add_corner_walls(self, waypoints, axes, i, cz, hw, height, wall_mat):
        """Wall the bend square at waypoint i on its closed sides.

        The two sides facing the previous and next waypoints are where the
        legs join, so they stay open. The other two are walled, except where
        another part of the corridor's floor lies right past them (a second
        bend square sharing an edge when the jog is shorter than a corridor
        width, and the leg leaving it).
        """
        cx, cy = waypoints[i]
        sq = self._bend_square(waypoints, i, hw)
        # Floor rectangles of the rest of the route: every leg at full length,
        # every other bend square.
        others = []
        for k in range(len(waypoints) - 1):
            (ax, ay), (bx, by) = waypoints[k], waypoints[k + 1]
            if axes[k]:
                others.append((min(ax, bx), ay - hw, max(ax, bx), ay + hw))
            else:
                others.append((ax - hw, min(ay, by), ax + hw, max(ay, by)))
        for j in range(1, len(waypoints) - 1):
            if j != i:
                others.append(self._bend_square(waypoints, j, hw))

        def toward(p):
            """The side of the square facing waypoint p."""
            dx, dy = p[0] - cx, p[1] - cy
            if abs(dx) >= abs(dy):
                return "E" if dx > 0 else "W"
            return "N" if dy > 0 else "S"

        open_sides = {toward(waypoints[i - 1]), toward(waypoints[i + 1])}
        eps = 1e-6
        for side in ("S", "N", "W", "E"):
            if side in open_sides:
                continue
            along_x = side in "SN"
            plane = {"S": sq[1], "N": sq[3], "W": sq[0], "E": sq[2]}[side]
            out = -1.0 if side in "SW" else 1.0
            lo, hi = (sq[0], sq[2]) if along_x else (sq[1], sq[3])
            covered = []
            for (rx0, ry0, rx1, ry1) in others:
                # Does this rectangle hold the floor just outside the side?
                n0, n1 = (ry0, ry1) if along_x else (rx0, rx1)
                inside = (n0 <= plane + eps and n1 > plane + eps) if out > 0 \
                    else (n0 < plane - eps and n1 >= plane - eps)
                if inside:
                    c0, c1 = (rx0, rx1) if along_x else (ry0, ry1)
                    c0, c1 = max(lo, c0), min(hi, c1)
                    if c1 > c0:
                        covered.append((c0, c1))
            pos = lo
            for c0, c1 in sorted(covered) + [(hi, hi)]:
                if c0 > pos + eps:
                    self._add_bend_wall(side, plane, pos, c0, cz, cz + height,
                                        wall_mat)
                pos = max(pos, c1)

    def _add_bend_wall(self, side, plane, a, b, lo, hi, wall_mat):
        """One wall rectangle on side `side` of a bend square, a..b along the
        side, lo..hi in Z, facing into the square."""
        if side == "S":     # y = plane, normal +Y
            self.add_quad((a, plane, lo), (a, plane, hi), (b, plane, hi),
                          (b, plane, lo), normal=(0, 1, 0), material=wall_mat)
        elif side == "N":   # y = plane, normal -Y
            self.add_quad((b, plane, lo), (b, plane, hi), (a, plane, hi),
                          (a, plane, lo), normal=(0, -1, 0), material=wall_mat)
        elif side == "W":   # x = plane, normal +X
            self.add_quad((plane, b, lo), (plane, b, hi), (plane, a, hi),
                          (plane, a, lo), normal=(1, 0, 0), material=wall_mat)
        else:               # "E": x = plane, normal -X
            self.add_quad((plane, a, lo), (plane, a, hi), (plane, b, hi),
                          (plane, b, lo), normal=(-1, 0, 0), material=wall_mat)

    def _add_straight_leg(self, fx, fy, fz, tx, ty, tz, along_x, hw, height,
                          steps, floor_mat, wall_mat, ceiling_mat, runout=True):
        """
        Build one straight axis-aligned leg between two points that share the
        cross coordinate (collinear along the run axis). Ramps or steps between
        fz and tz. This is the single-segment primitive both straight and
        L-shaped corridors are built from.
        """
        if along_x:
            if fx <= tx:
                a_pos, a_z, b_pos, b_z = fx, fz, tx, tz
            else:
                a_pos, a_z, b_pos, b_z = tx, tz, fx, fz
            cross = fy
        else:
            if fy <= ty:
                a_pos, a_z, b_pos, b_z = fy, fz, ty, tz
            else:
                a_pos, a_z, b_pos, b_z = ty, tz, fy, fz
            cross = fx
        c0, c1 = cross - hw, cross + hw

        # Degenerate leg (zero length) — nothing to build.
        if abs(b_pos - a_pos) < 1e-6:
            return

        # A rising leg's end inside a room's door (``_wall_point``'s inset) stays flat to the
        # wall plane, so the slope starts there, level with the room's floor (step 256). A
        # planned stair's leg built as a ramp (steps < 0) or a Bridge's (``runout`` False)
        # keeps its rise, as ``_corridor_openings`` reads its door.
        if abs(b_z - a_z) > 0.01 and steps >= 0 and runout:
            axis = 0 if along_x else 1
            pa = self._door_runout(axis, cross, a_pos, b_pos)
            pb = self._door_runout(axis, cross, b_pos, a_pos)
            if pa is not None and pa < (b_pos if pb is None else pb):
                self._add_ramp_corridor(a_pos, a_z, pa, a_z, c0, c1, height, along_x,
                                        floor_mat, wall_mat, ceiling_mat)
                a_pos = pa
            if pb is not None and pb > a_pos:
                self._add_ramp_corridor(pb, b_z, b_pos, b_z, c0, c1, height, along_x,
                                        floor_mat, wall_mat, ceiling_mat)
                b_pos = pb

        if steps > 0 and abs(b_z - a_z) > 0.01:
            self._add_stepped_corridor(a_pos, a_z, b_pos, b_z, c0, c1,
                                       height, steps, along_x,
                                       floor_mat, wall_mat, ceiling_mat)
        else:
            self._add_ramp_corridor(a_pos, a_z, b_pos, b_z, c0, c1,
                                    height, along_x,
                                    floor_mat, wall_mat, ceiling_mat)

    def _add_rough_leg(self, fx, fy, fz, tx, ty, tz, along_x, hw, height, rough,
                       floor_mat, wall_mat, ceiling_mat, flat_runout=True):
        """A leg with broken walls and a moving ceiling, square where it meets a room or
        a bend. The floor is the same floor at the same heights, its full width, so every
        route and continuity check holds; only what stands on it moves in, by up to
        ``rough`` of the width each side and of the height above. ``flat_runout`` False (a
        planned stair's leg built as a ramp) keeps the rise over the whole leg, as
        ``_corridor_openings`` reads its door."""
        axis = 0 if along_x else 1
        a, b = ((fx, fy), (tx, ty)) if (fx, fy)[axis] <= (tx, ty)[axis] else ((tx, ty), (fx, fy))
        a_z, b_z = (fz, tz) if a == (fx, fy) else (tz, fz)
        a_pos, b_pos = a[axis], b[axis]
        run = b_pos - a_pos
        if run < 1e-6:
            return
        cross = fy if along_x else fx       # the from end's line, as a straight leg runs
        c0, c1 = cross - hw, cross + hw
        # An end inside a room's door (``_wall_point``'s inset) keeps its walls square, its
        # ceiling level and its floor flat to the wall plane, so they meet the door's jambs,
        # lintel and the room's floor there (step 256): the walls bend and the floor rises
        # only between the planes. ``knots`` are the sections.
        pa = self._door_runout(axis, cross, a_pos, b_pos)
        pb = self._door_runout(axis, cross, b_pos, a_pos)
        pa = a_pos if pa is None else pa
        pb = b_pos if pb is None else pb
        share = 1.0 if flat_runout else (pb - pa) / run
        n = max(int(math.ceil(abs(b_z - a_z) * share / MAX_SEG_RISE)),
                int(math.ceil((pb - pa) / ROUGH_SPACING)), 1)
        knots = [pa + (pb - pa) * i / n for i in range(n)] + [pb]
        if pa > a_pos:
            knots.insert(0, a_pos)
        if pb < b_pos:
            knots.append(b_pos)
        rng = random.Random(f"{a_pos:.2f},{c0:.2f},{b_pos:.2f}")
        s0, s1, fall = [0.0] * len(knots), [0.0] * len(knots), [0.0] * len(knots)
        first = 2 if pa > a_pos else 1
        for i in range(first, first + n - 1):
            s0[i] = rng.uniform(0.0, rough * 2 * hw)
            s1[i] = rng.uniform(0.0, rough * 2 * hw)
            fall[i] = rng.uniform(0.0, rough * height)
        opening = getattr(self, "_opening", None)
        if opening is not None and opening[0] == along_x and abs(opening[2] - cross) < 0.01:
            # Across a frame or breach the walls come in no further than its jambs, at each
            # bend whose wall pieces reach the opening (the walls run straight between), or
            # the two narrow it past the width the jambs leave (step 120: 11.9 u for 12 u).
            line, _, reach, jamb = opening[1:]
            for i in range(len(knots)):
                p_lo, p_hi = knots[max(i - 1, 0)], knots[min(i + 1, len(knots) - 1)]
                if p_lo <= line + reach and p_hi >= line - reach:
                    s0[i], s1[i] = min(s0[i], jamb), min(s1[i], jamb)

        def z_at(i):
            if len(knots) == n + 1:
                return a_z + (b_z - a_z) * i / n
            if not flat_runout:
                return a_z + (b_z - a_z) * (knots[i] - a_pos) / run
            return a_z + (b_z - a_z) * min(max((knots[i] - pa) / (pb - pa), 0.0), 1.0)

        # The floor's heights at the knots, as before any mouth's knot goes in.
        zk = [z_at(i) for i in range(len(knots))]
        # A mouth (S-392-Req-1): at a door's plane the walls stand out along it by its splay
        # (``e0`` on the c0 side, ``e1`` on the c1) and its head higher, back to the passage's
        # own at a knot ``depth`` in.
        e0, e1 = [0.0] * len(knots), [0.0] * len(knots)
        for plane, toward in ((pa, 1), (pb, -1)):
            mouth = getattr(self, "_mouths", {}).get((axis, plane))
            if mouth is None or plane in (a_pos, b_pos):
                continue
            lo, hi, depth, head = mouth[:4]
            i = knots.index(plane)
            nxt = knots[i + toward]
            if abs(nxt - plane) < MOUTH_LEAST:
                continue
            cut = i
            if abs(nxt - plane) < depth + MOUTH_CLEAR:
                # Too short a run for its own knot: the next one, square, ends the splay.
                s0[i + toward] = s1[i + toward] = fall[i + toward] = 0.0
            else:
                at = i + 1 if toward > 0 else i
                z = zk[i] + (zk[i + toward] - zk[i]) * depth / abs(nxt - plane)
                knots.insert(at, plane + toward * depth)
                for arr, v in ((s0, 0.0), (s1, 0.0), (fall, 0.0), (e0, 0.0), (e1, 0.0), (zk, z)):
                    arr.insert(at, v)
                cut = i if toward > 0 else i + 1
            e0[cut], e1[cut], fall[cut] = lo, hi, -head
            self._mouths_done.add((axis, plane))
        scale = self._uv_scale[wall_mat]

        def point(pos, cross, z):
            return (pos, cross, z) if along_x else (cross, pos, z)

        def wall(p0, q0, p1, q1, z0, z1, h0, h1, along0, back=False):
            """One wall piece from (p0, q0) to (p1, q1), floor on its left going that way.
            ``along0`` is the texture's run (world units) at (p0, q0); ``back`` gives it at
            (p1, q1) instead, for a wall whose pieces are laid against the knots' order.
            Returns the run at the piece's other end, so the next piece carries on from it
            (step 435: one wall's pieces counted the run the other way and every piece's
            bricks started off its neighbour's, a strip at each knot)."""
            pa, pb = point(p0, q0, 0.0), point(p1, q1, 0.0)
            dx, dy = pb[0] - pa[0], pb[1] - pa[1]
            length = math.hypot(dx, dy)
            if back:
                along0 -= length
            corners = [point(p0, q0, z0), point(p0, q0, h0), point(p1, q1, h1), point(p1, q1, z1)]
            uvs = [(-along0 * scale, -z0 * scale), (-along0 * scale, -h0 * scale),
                   (-(along0 + length) * scale, -h1 * scale), (-(along0 + length) * scale, -z1 * scale)]
            self._add_face(corners, uvs, (-dy / length, dx / length, 0.0), wall_mat)
            return along0 if back else along0 + length

        # One floor, on shared vertices: the walk gate then sees it joined without
        # working out a seam between every two pieces.
        floor_scale = self._uv_scale[floor_mat]
        floor_at: Dict[Tuple[float, float, float], int] = {}

        def floor_vertex(x, y, z):
            k = floor_at.get((x, y, z))
            if k is None:
                k = floor_at[(x, y, z)] = len(self.vertices)
                self.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1,
                                            u=x * floor_scale, v=-y * floor_scale))
            return k

        def floor_quad(*corners):
            a_, b_, c_, d_ = (floor_vertex(*c) for c in corners)
            self.polygons.append(Polygon(a_, b_, c_, floor_mat, 0))
            self.polygons.append(Polygon(a_, c_, d_, floor_mat, 0))

        # Each wall's run is where the world puts it (``add_quad``'s ``u``, the right of a
        # viewer facing the wall) at both ends of the leg, so its walls line up with the walls
        # they meet there (a room's jamb, a bend's, the next leg's): the wall laid with the
        # knots counts up from ``a_pos`` to ``b_pos``, the one laid against them down from
        # ``-a_pos`` to ``-b_pos``. A rough wall's pieces are longer than the leg, so the two
        # counts meet at the wall's sharpest fold (``_two_anchor_runs``), not on a flat.
        def side(off):
            return [(knots[i], off(i)) for i in range(len(knots))]

        a_side = side(lambda i: c0 - e0[i] + s0[i])
        b_side = side(lambda i: c1 + e1[i] - s1[i])
        fore_runs = _two_anchor_runs(a_side if along_x else b_side, a_pos, b_pos)
        back_runs = [-r for r in _two_anchor_runs(b_side if along_x else a_side, a_pos, b_pos)]
        for i in range(len(knots) - 1):
            fore, back = fore_runs[i], back_runs[i]
            # The far end exactly (the last knot is ``b_pos``, not a + (b - a), which can miss
            # b by an ulp): where the next piece starts at b (a leg split at a Seam) the two
            # sections then fell either side of a 0.01 u key, an open seam to the gate (step
            # 228: P-2-93, a frame at x 99.605 met at 99.60500000000002).
            p0, p1 = knots[i], knots[i + 1]
            z0, z1 = zk[i], (b_z if i == len(knots) - 2 else zk[i + 1])
            h0, h1 = z0 + height - fall[i], z1 + height - fall[i + 1]
            # The strip's sides at each knot: the passage's, or a mouth's splayed (``e0``, ``e1``).
            a0, a1, b0, b1 = c0 - e0[i], c0 - e0[i + 1], c1 + e1[i], c1 + e1[i + 1]
            # The floor and ceiling as _seg_quad lays them, full width, walls of no length.
            if along_x:
                floor_quad((p0, a0, z0), (p1, a1, z1), (p1, b1, z1), (p0, b0, z0))
                self.add_quad((p0, b0, h0), (p1, b1, h1), (p1, a1, h1), (p0, a0, h0),
                              normal=(0, 0, -1), material=ceiling_mat)
                wall(p0, a0 + s0[i], p1, a1 + s0[i + 1], z0, z1, h0, h1, fore)
                wall(p1, b1 - s1[i + 1], p0, b0 - s1[i], z1, z0, h1, h0, back, back=True)
            else:
                floor_quad((a0, p0, z0), (b0, p0, z0), (b1, p1, z1), (a1, p1, z1))
                self.add_quad((a0, p1, h1), (b1, p1, h1), (b0, p0, h0), (a0, p0, h0),
                              normal=(0, 0, -1), material=ceiling_mat)
                wall(p1, a1 + s0[i + 1], p0, a0 + s0[i], z1, z0, h1, h0, back, back=True)
                wall(p0, b0 - s1[i], p1, b1 - s1[i + 1], z0, z1, h0, h1, fore)

    def _add_winding_leg(self, line, fz, tz, hw, height, rough, floor_mat, wall_mat, ceiling_mat,
                         flat_ends=False, zs=None) -> bool:
        """A rough leg built along a winding centreline (``routing.winding_legs``), winding-tunnels
        task 3. The floor is a strip ``hw`` either side of ``line``, mitred at each turn, its
        height running from ``fz`` to ``tz`` along the path and level across it. Each run between
        turns is cut so no piece rises more than MAX_SEG_RISE (docs/LESSONS.md "A ramp must be
        SUBDIVIDED") or runs past ROUGH_SPACING. The walls stand on the strip's edges with the
        rough leg's wobble (in by up to ``rough`` × the width), the ceiling follows the strip and
        falls by up to ``rough`` × the height. ``line`` starts and ends on axis-aligned runs, so
        both ends are the straight leg's square ends: the same corners at the same heights,
        which weld to the bend square or the room's opening as ``_add_rough_leg``'s do.

        False, building nothing, when a mitre would fold the strip's inner edge back on itself
        (a turn too sharp for the width): the caller builds the straight leg instead.

        ``flat_ends`` (a whole route's ``path``, winding-routes task 2): the floor stays at ``fz``
        over the line's first run and at ``tz`` over its last (the run-outs), the rise spread over
        the runs between by their spans across the strip (``routing.path_zs``, step 265), as
        ``transitions.path_pieces`` lays it. False, building
        nothing, when there is a rise but no run between to carry it.

        ``zs`` (one height per vertex of ``line``: part of a path cut at a Seam,
        ``routing.split_path``) sets the floor there instead, rising evenly along each run;
        ``fz`` and ``tz`` are then unused."""
        pts = [(float(x), float(y)) for x, y in line]
        m = len(pts) - 1
        # The strip's corners at each vertex of the line: (left, right), mitred where it turns;
        # None when an edge would run backward along a run (the strip folds over).
        corners = strip_corners(pts, hw)
        if corners is None:
            return False
        seg = [math.hypot(pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1]) for j in range(m)]

        total = sum(seg)
        if flat_ends:
            if abs(tz - fz) > 0.01 and line_run(pts, hw) <= 1e-6:
                return False
            # Spread by each run's span across the strip (step 265): a bend's inner edge
            # climbs at the line's grade, no steeper.
            zs = path_zs(pts, fz, tz, hw)
        # Sections across the strip: (left, right, floor z), level across.
        sections = []
        where = []          # each section's (run, t along it)
        run_z = []          # each run's floor heights at its ends
        done = 0.0
        if zs is not None:
            fz, tz = zs[0], zs[-1]
        for j in range(m):
            if zs is not None:
                za, zb = zs[j], zs[j + 1]
            else:
                za = fz + (tz - fz) * done / total
                done += seg[j]
                zb = tz if j == m - 1 else fz + (tz - fz) * done / total
            n = max(int(math.ceil(abs(zb - za) / MAX_SEG_RISE)), int(math.ceil(seg[j] / ROUGH_SPACING)), 1)
            (la, ra), (lb, rb) = corners[j], corners[j + 1]
            run_z.append((za, zb))
            for k in range(n):
                t = k / n
                sections.append(((la[0] + (lb[0] - la[0]) * t, la[1] + (lb[1] - la[1]) * t),
                                 (ra[0] + (rb[0] - ra[0]) * t, ra[1] + (rb[1] - ra[1]) * t),
                                 za + (zb - za) * t))
                where.append((j, t))
        sections.append((corners[m][0], corners[m][1], tz))
        where.append((m - 1, 1.0))

        # An end inside a room's door (``_wall_point``'s inset) gets a section on the wall
        # plane, where each edge of the strip crosses it, square (no wobble, no fall): the
        # walls run straight along the strip's edges to it and meet the door's jambs and
        # lintel there (step 256), and the strip's sections between it and the end go.
        square = []
        planes_at = {}      # each square end's door, (axis, plane)
        for first in (True, False):
            j = 0 if first else m - 1
            end, nxt = (pts[0], pts[1]) if first else (pts[m], pts[m - 1])
            door = self._door_at(end, nxt)
            if door is None:
                # A route line's end already on a door's plane: its end section is the plane's.
                on = [(axis, plane) for axis, plane, inward, c0, c1, _f, fits in getattr(self, "_doors", ())
                      if fits and abs(end[axis] - plane) <= DOOR_TRIM_EPS
                      and c0 - DOOR_TRIM_EPS <= end[1 - axis] <= c1 + DOOR_TRIM_EPS
                      and inward * (nxt[axis] - plane) < -DOOR_TRIM_EPS]
                if on and on[0] in getattr(self, "_mouths", {}):
                    planes_at[first] = on[0]
                continue
            axis, plane = door
            (l0, r0), (l1, r1) = corners[j], corners[j + 1]
            ts = []
            for a, b in ((l0, l1), (r0, r1)):
                t = (plane - a[axis]) / (b[axis] - a[axis]) if abs(b[axis] - a[axis]) > 1e-9 else -1.0
                ts.append(t)
            if not all(1e-6 < t < 1 - 1e-6 for t in ts):
                continue
            za, zb = run_z[j]
            tm = (ts[0] + ts[1]) / 2
            cut = ((l0[0] + (l1[0] - l0[0]) * ts[0], l0[1] + (l1[1] - l0[1]) * ts[0]),
                   (r0[0] + (r1[0] - r0[0]) * ts[1], r0[1] + (r1[1] - r0[1]) * ts[1]),
                   za + (zb - za) * tm)
            keep = [i for i in range(len(sections))
                    if where[i][0] != j or (where[i][1] > max(ts) if first else where[i][1] < min(ts))
                    or i == (0 if first else len(sections) - 1)]
            sections = [sections[i] for i in keep]
            where = [where[i] for i in keep]
            at = 1 if first else len(sections) - 1
            sections.insert(at, cut)
            where.insert(at, (j, tm))
            square.append(first)
            planes_at[first] = door
        if square and zs is None and not flat_ends:
            # The rise starts and ends at the planes (step 256), flat past them, spread by
            # length between; a piece left rising more than MAX_SEG_RISE is split evenly.
            cum = [0.0]
            for j in range(m):
                cum.append(cum[-1] + seg[j])
            arc = [cum[j] + t * seg[j] for j, t in where]
            sa = arc[1] if True in square else 0.0
            sb = arc[-2] if False in square else total
            sections = [(lft, rgt, fz + (tz - fz) * min(max((a - sa) / (sb - sa), 0.0), 1.0))
                        for (lft, rgt, _z), a in zip(sections, arc)]
            sections[-1] = (sections[-1][0], sections[-1][1], tz)
            finer = [sections[0]]
            for (la, ra, za), (lb, rb, zb) in zip(sections, sections[1:]):
                k = int(math.ceil(abs(zb - za) / MAX_SEG_RISE))
                for q in range(1, k):
                    t = q / k
                    finer.append(((la[0] + (lb[0] - la[0]) * t, la[1] + (lb[1] - la[1]) * t),
                                  (ra[0] + (rb[0] - ra[0]) * t, ra[1] + (rb[1] - ra[1]) * t),
                                  za + (zb - za) * t))
                finer.append((lb, rb, zb))
            sections = finer

        count = len(sections)
        rng = random.Random(f"wind:{pts[0][0]:.2f},{pts[0][1]:.2f},{pts[-1][0]:.2f},{pts[-1][1]:.2f}")
        s_left, s_right, fall = [0.0], [0.0], [0.0]
        for _ in range(count - 2):
            s_left.append(rng.uniform(0.0, rough * 2 * hw))
            s_right.append(rng.uniform(0.0, rough * 2 * hw))
            fall.append(rng.uniform(0.0, rough * height))
        s_left.append(0.0)
        s_right.append(0.0)
        fall.append(0.0)
        for i in ([1] if True in square else []) + ([count - 2] if False in square else []):
            s_left[i] = s_right[i] = fall[i] = 0.0
        # A mouth (S-392-Req-1): the square section on the wall plane splays out along it and
        # up, and a square section ``depth`` in brings the passage back to its width.
        for first in (True, False):
            mouth = getattr(self, "_mouths", {}).get(planes_at.get(first))
            if mouth is None:
                continue
            axis, plane = planes_at[first]
            lo, hi, depth, head = mouth[:4]
            i = (1 if first else len(sections) - 2) if first in square else (0 if first else len(sections) - 1)
            j = i + 1 if first else i - 1
            (lc, rc, zc), (ln, rn, zn) = sections[i], sections[j]
            runs = [abs(q[axis] - c[axis]) for c, q in ((lc, ln), (rc, rn))]
            if min(runs) < MOUTH_LEAST:
                continue
            k = 1 - axis
            out_l, out_r = (-lo, hi) if lc[k] < rc[k] else (hi, -lo)
            lw, rw = list(lc), list(rc)
            lw[k] += out_l
            rw[k] += out_r
            sections[i] = (tuple(lw), tuple(rw), zc)
            if min(runs) < depth + MOUTH_CLEAR:
                # Too short a run for its own section: the next one, square, ends the splay.
                s_left[j] = s_right[j] = fall[j] = 0.0
                cut = i
            else:
                tl, tr = depth / runs[0], depth / runs[1]
                deep = ((lc[0] + (ln[0] - lc[0]) * tl, lc[1] + (ln[1] - lc[1]) * tl),
                        (rc[0] + (rn[0] - rc[0]) * tr, rc[1] + (rn[1] - rc[1]) * tr),
                        zc + (zn - zc) * (tl + tr) / 2)
                at = i + 1 if first else i
                sections.insert(at, deep)
                for arr in (s_left, s_right, fall):
                    arr.insert(at, 0.0)
                cut = i if first else i + 1
            fall[cut] = -head
            self._mouths_done.add((axis, plane))
        count = len(sections)

        def inward(p, q, s):
            """``p`` moved ``s`` toward ``q`` (across the section)."""
            if s == 0.0:
                return p
            d = math.hypot(q[0] - p[0], q[1] - p[1])
            return (p[0] + (q[0] - p[0]) * s / d, p[1] + (q[1] - p[1]) * s / d)

        wall_scale = self._uv_scale[wall_mat]

        def wall(p, q, z0, z1, h0, h1, along0, back=False):
            """One wall piece from p to q (plan), floor on its left going that way. ``along0``
            is the texture's run at p (at q, ``back``: a wall laid against the sections'
            order); returns it at the other end (``_add_rough_leg``'s ``wall``, step 435)."""
            dx, dy = q[0] - p[0], q[1] - p[1]
            length = math.hypot(dx, dy)
            if length < 1e-9:
                return along0
            if back:
                along0 -= length
            pts4 = [(p[0], p[1], z0), (p[0], p[1], h0), (q[0], q[1], h1), (q[0], q[1], z1)]
            uvs = [(-along0 * wall_scale, -z0 * wall_scale), (-along0 * wall_scale, -h0 * wall_scale),
                   (-(along0 + length) * wall_scale, -h1 * wall_scale),
                   (-(along0 + length) * wall_scale, -z1 * wall_scale)]
            self._add_face(pts4, uvs, (-dy / length, dx / length, 0.0), wall_mat)
            return along0 if back else along0 + length

        # One floor on shared vertices, as the rough leg's: the walk gate sees it joined.
        floor_scale = self._uv_scale[floor_mat]
        floor_at: Dict[Tuple[float, float, float], int] = {}

        def floor_vertex(x, y, z):
            k = floor_at.get((x, y, z))
            if k is None:
                k = floor_at[(x, y, z)] = len(self.vertices)
                self.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1,
                                            u=x * floor_scale, v=-y * floor_scale))
            return k

        walls_l = [inward(l, r, s) for (l, r, _), s in zip(sections, s_left)]
        walls_r = [inward(r, l, s) for (l, r, _), s in zip(sections, s_right)]
        # Each wall's run starts world-aligned at the leg's start, as the rough leg's: the
        # right wall, laid with the sections, at its first point's distance along its first
        # piece; the left, laid against them, at its first point's distance the other way.
        along_r, along_l = _start_run(walls_r[0], walls_r[1]), -_start_run(walls_l[0], walls_l[1])
        for i in range(count - 1):
            (la, ra, za), (lb, rb, zb) = sections[i], sections[i + 1]
            ha, hb = za + height - fall[i], zb + height - fall[i + 1]
            # Floor, counter-clockwise from above: the right edge forward, then the left back.
            a_, b_, c_, d_ = (floor_vertex(*p) for p in ((ra[0], ra[1], za), (rb[0], rb[1], zb),
                                                         (lb[0], lb[1], zb), (la[0], la[1], za)))
            self.polygons.append(Polygon(a_, b_, c_, floor_mat, 0))
            self.polygons.append(Polygon(a_, c_, d_, floor_mat, 0))
            self.add_quad((la[0], la[1], ha), (lb[0], lb[1], hb), (rb[0], rb[1], hb), (ra[0], ra[1], ha),
                          normal=(0, 0, -1), material=ceiling_mat)
            along_r = wall(walls_r[i], walls_r[i + 1], za, zb, ha, hb, along_r)
            along_l = wall(walls_l[i + 1], walls_l[i], zb, za, hb, ha, along_l, back=True)
        return True

    def _add_corner_fill(self, square, cz, height, floor_mat, ceiling_mat):
        """
        Fill the square where two perpendicular legs meet, so the floor and
        ceiling are continuous through the bend (no hole at the corner).
        `square` is the bend's (x0, y0, x1, y1) from `_bend_square`.
        """
        x0, y0, x1, y1 = square
        # Floor
        self.add_quad((x0, y0, cz), (x1, y0, cz), (x1, y1, cz), (x0, y1, cz),
                      normal=(0, 0, 1), material=floor_mat)
        # Ceiling
        zc = cz + height
        self.add_quad((x0, y1, zc), (x1, y1, zc), (x1, y0, zc), (x0, y0, zc),
                      normal=(0, 0, -1), material=ceiling_mat)

    # ------------------------------------------------------------------
    # Bridges (step 7 task 11): the deck over a lower room's slot
    # ------------------------------------------------------------------

    def _facing_quad(self, pts, normal, material) -> None:
        """A planar quad from four corners in any order, wound CCW seen from
        the side ``normal`` points to (the winding is the floor/ceiling test)."""
        cx = sum(p[0] for p in pts) / 4
        cy = sum(p[1] for p in pts) / 4
        cz = sum(p[2] for p in pts) / 4
        n = normal
        e1 = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
        d = sum(a * b for a, b in zip(e1, n))
        e1 = tuple(a - d * b for a, b in zip(e1, n))
        e2 = (n[1] * e1[2] - n[2] * e1[1], n[2] * e1[0] - n[0] * e1[2],
              n[0] * e1[1] - n[1] * e1[0])

        def ang(p):
            q = (p[0] - cx, p[1] - cy, p[2] - cz)
            return math.atan2(sum(a * b for a, b in zip(q, e2)),
                              sum(a * b for a, b in zip(q, e1)))

        a, b, c, e = sorted(pts, key=ang)
        self.add_quad(a, b, c, e, normal=normal, material=material)

    def _add_bridge_leg(self, ends, fz, tz, bl: "BridgeLayout", height,
                        floor_mat, wall_mat, ceiling_mat) -> None:
        """Leg ``bl.leg`` of a Bridge: the plain corridor up to the slot, the
        deck and its shaft over it (``_add_bridge_span``), the plain corridor
        after it. The leg's slope (``bl.slope``: flat from a door point to its wall plane,
        step 260) runs straight through all three."""
        (x0, y0), (x1, y1) = ends
        ua, ub = (x0, x1) if bl.along_x else (y0, y1)

        def xy(u):
            return _uv_to_xy(bl.along_x, u, bl.cross)

        lo, hi = min(ua, ub), max(ua, ub)
        for p, q in ((lo, bl.s0), (bl.s1, hi)):
            if q - p > 1e-6:
                # Each piece linear: cut where the slope starts or ends inside it.
                cuts = sorted({p, q, *(c for c in (bl.slope[0], bl.slope[2]) if p + 1e-6 < c < q - 1e-6)})
                for a, b in zip(cuts, cuts[1:]):
                    (ax, ay), (bx, by) = xy(a), xy(b)
                    self._add_straight_leg(ax, ay, bl.leg_z(a), bx, by, bl.leg_z(b), bl.along_x,
                                           bl.hw, height, 0, floor_mat, wall_mat,
                                           ceiling_mat, runout=False)
        self._add_bridge_span(bl, height, floor_mat, wall_mat, ceiling_mat)

    def _add_bridge_span(self, bl: "BridgeLayout", height, floor_mat, wall_mat,
                         ceiling_mat) -> None:
        """The deck (floor, underside, edges and rails) and the shaft round
        it (side walls down to the lower room's ceiling, the corridor's
        ceiling across it, the two end walls), from ``bl.s0`` to ``bl.s1``.
        Subdivided like a ramp so each deck face rises at most MAX_SEG_RISE.
        The deck and its rails are the corridor's; the shaft's walls are the
        bridged room's (``_bridged_wall``, step 290), so its texture changes at
        the tube's mouths and the doorways, not at the room's ceiling line."""
        shaft_mat = getattr(self, "_shaft_wall", None)
        shaft_mat = wall_mat if shaft_mat is None else shaft_mat
        ax = bl.along_x
        A = (1.0, 0.0, 0.0) if ax else (0.0, 1.0, 0.0)
        V = (0.0, 1.0, 0.0) if ax else (1.0, 0.0, 0.0)
        neg = lambda v: (-v[0], -v[1], -v[2])  # noqa: E731
        up, down = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)

        def P(u, v, z):
            x, y = _uv_to_xy(ax, u, v)
            return (x, y, z)

        t = DECK_THICKNESS
        hc = bl.ceiling
        c, hw, m = bl.cross, bl.hw, bl.margin
        d0, d1, w0, w1 = c - hw, c + hw, c - hw - m, c + hw + m
        n = max(1, int(math.ceil(abs(bl.z1 - bl.z0) / MAX_SEG_RISE)))
        for i in range(n):
            p0 = bl.s0 + (bl.s1 - bl.s0) * i / n
            p1 = bl.s0 + (bl.s1 - bl.s0) * (i + 1) / n
            za, zb = bl.z_at(p0), bl.z_at(p1)
            quad = self._facing_quad
            # Deck: floor, underside, its two edges and a rail on each edge
            # (both faces of a thin wall).
            quad([P(p0, d0, za), P(p1, d0, zb), P(p1, d1, zb), P(p0, d1, za)], up, floor_mat)
            quad([P(p0, d0, za - t), P(p1, d0, zb - t), P(p1, d1, zb - t), P(p0, d1, za - t)],
                 down, wall_mat)
            for v, out in ((d0, neg(V)), (d1, V)):
                quad([P(p0, v, za - t), P(p1, v, zb - t), P(p1, v, zb), P(p0, v, za)],
                     out, wall_mat)
                for face in (out, neg(out)):
                    quad([P(p0, v, za), P(p1, v, zb), P(p1, v, zb + bl.rail),
                          P(p0, v, za + bl.rail)], face, wall_mat)
            # Shaft: side walls from the lower ceiling to the corridor's
            # ceiling, and that ceiling across the whole slot.
            for v, inward in ((w0, V), (w1, neg(V))):
                quad([P(p0, v, hc), P(p1, v, hc), P(p1, v, zb + height), P(p0, v, za + height)],
                     inward, shaft_mat)
            quad([P(p0, w0, za + height), P(p1, w0, zb + height), P(p1, w1, zb + height),
                  P(p0, w1, za + height)], down, ceiling_mat)
        # Ends: closed from the lower ceiling up round the deck (the tube
        # going on, or the room's doorway, fills the deck's own width).
        for s, inward in ((bl.s0, A), (bl.s1, neg(A))):
            z = bl.z_at(s)
            for v0, v1 in ((w0, d0), (d1, w1)):
                quad([P(s, v0, hc), P(s, v1, hc), P(s, v1, z + height), P(s, v0, z + height)],
                     inward, shaft_mat)
            if z - t - hc > 1e-6:
                quad([P(s, d0, hc), P(s, d1, hc), P(s, d1, z - t), P(s, d0, z - t)],
                     inward, shaft_mat)

    def _seg_quad(self, along_x, pos0, pos1, c0, c1, z_lo0, z_lo1, zc0, zc1,
                  floor_mat, wall_mat, ceiling_mat):
        """
        Build one segment of a corridor between pos0..pos1 (along the run axis),
        with floor heights z_lo0/z_lo1 and ceiling heights zc0/zc1 at each end.
        """
        if along_x:
            # Run axis = X, cross axis = Y
            # Floor (slopes from z_lo0 to z_lo1), normal roughly +Z
            self.add_quad((pos0, c0, z_lo0), (pos1, c0, z_lo1),
                          (pos1, c1, z_lo1), (pos0, c1, z_lo0),
                          normal=(0, 0, 1), material=floor_mat)
            # Ceiling
            self.add_quad((pos0, c1, zc0), (pos1, c1, zc1),
                          (pos1, c0, zc1), (pos0, c0, zc0),
                          normal=(0, 0, -1), material=ceiling_mat)
            # South wall (c0), normal +Y
            self.add_quad((pos0, c0, z_lo0), (pos0, c0, zc0),
                          (pos1, c0, zc1), (pos1, c0, z_lo1),
                          normal=(0, 1, 0), material=wall_mat)
            # North wall (c1), normal -Y
            self.add_quad((pos1, c1, z_lo1), (pos1, c1, zc1),
                          (pos0, c1, zc0), (pos0, c1, z_lo0),
                          normal=(0, -1, 0), material=wall_mat)
        else:
            # Run axis = Y, cross axis = X
            self.add_quad((c0, pos0, z_lo0), (c1, pos0, z_lo0),
                          (c1, pos1, z_lo1), (c0, pos1, z_lo1),
                          normal=(0, 0, 1), material=floor_mat)
            self.add_quad((c0, pos1, zc1), (c1, pos1, zc1),
                          (c1, pos0, zc0), (c0, pos0, zc0),
                          normal=(0, 0, -1), material=ceiling_mat)
            # West wall (c0), normal +X
            self.add_quad((c0, pos1, z_lo1), (c0, pos1, zc1),
                          (c0, pos0, zc0), (c0, pos0, z_lo0),
                          normal=(1, 0, 0), material=wall_mat)
            # East wall (c1), normal -X
            self.add_quad((c1, pos0, z_lo0), (c1, pos0, zc0),
                          (c1, pos1, zc1), (c1, pos1, z_lo1),
                          normal=(-1, 0, 0), material=wall_mat)

    def _add_ramp_corridor(self, a_pos, a_z, b_pos, b_z, c0, c1, height,
                           along_x, floor_mat, wall_mat, ceiling_mat):
        """
        Sloped floor from (a_pos, a_z) to (b_pos, b_z), subdivided along the run
        into segments that each rise at most MAX_SEG_RISE. The subdivision is
        what makes a ramp walkable to the per-triangle traversability agent: a
        single quad would present a dz/3 step between its two triangles, read as
        an unclimbable gap. Visually it is still a smooth ramp.
        """
        dz = abs(b_z - a_z)
        n = max(1, int(math.ceil(dz / MAX_SEG_RISE)))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            p0 = a_pos + (b_pos - a_pos) * t0
            z0 = a_z + (b_z - a_z) * t0
            # The far end exactly, as ``_add_rough_leg``'s: the next piece starts there.
            p1, z1 = (b_pos, b_z) if i == n - 1 else (a_pos + (b_pos - a_pos) * t1, a_z + (b_z - a_z) * t1)
            self._seg_quad(along_x, p0, p1, c0, c1,
                           z0, z1, z0 + height, z1 + height,
                           floor_mat, wall_mat, ceiling_mat)

    def _add_stepped_corridor(self, a_pos, a_z, b_pos, b_z, c0, c1, height,
                              steps, along_x, floor_mat, wall_mat, ceiling_mat):
        """
        Staircase from (a_pos, a_z) up/down to (b_pos, b_z): `steps` flat treads
        connected by vertical risers.

        The FIRST tread is flush with the lower floor and each riser stands at
        a tread's far end walking up, the last climbing to the upper floor (no
        gap at either landing). The ceiling follows the pitch line through
        each tread's start walking up, the corridor's ``height`` over a tread's
        upper end and a riser more over its lower end. A stair that descends
        along its axis (``b_z`` < ``a_z``) is the same stair walked up from its
        foot (step 137, as step 131's ``_stair_flight``): its first riser
        stands at ``a_pos``, its last tread flush with ``b_z``. Before step
        137 its first tread was flush with ``a_z`` under the same ceiling, a
        riser less headroom over each tread's far end (P-2-57). A riser faces
        the lower tread, so it is seen walking up.
        """
        total_run = b_pos - a_pos
        total_rise = b_z - a_z
        run_per_step = total_run / steps
        rise_per_step = total_rise / steps
        down = total_rise < 0
        # Walked up from the foot: a descending stair's tread i is a riser
        # lower, and its riser stands at the tread's near end.
        lead = 1 if down else 0

        for i in range(steps):
            p0 = a_pos + i * run_per_step
            p1 = a_pos + (i + 1) * run_per_step
            z_tread = a_z + (i + lead) * rise_per_step    # this tread's height
            # The pitch line: the corridor's height over each tread's upper end.
            zc0 = a_z + i * rise_per_step + height
            zc1 = a_z + (i + 1) * rise_per_step + height

            # Flat tread (floor + ceiling + side walls) at constant z_tread.
            self._seg_quad(along_x, p0, p1, c0, c1,
                           z_tread, z_tread, zc0, zc1,
                           floor_mat, wall_mat, ceiling_mat)

            # The riser up to this tread's upper neighbour: at its far end
            # walking up (the last lands flush with b_z), at its near end on a
            # descending stair (the first climbs to a_z).
            if abs(rise_per_step) > 1e-6:
                p = p0 if down else p1
                lo, hi = z_tread, z_tread + abs(rise_per_step)
                if along_x:
                    if down:   # plane x = p0, facing +X (the lower tread)
                        self.add_quad((p, c1, lo), (p, c1, hi),
                                      (p, c0, hi), (p, c0, lo),
                                      normal=(1, 0, 0), material=wall_mat)
                    else:      # plane x = p1, facing -X (the lower tread)
                        self.add_quad((p, c0, lo), (p, c0, hi),
                                      (p, c1, hi), (p, c1, lo),
                                      normal=(-1, 0, 0), material=wall_mat)
                else:
                    if down:   # plane y = p0, facing +Y
                        self.add_quad((c1, p, lo), (c0, p, lo),
                                      (c0, p, hi), (c1, p, hi),
                                      normal=(0, 1, 0), material=wall_mat)
                    else:      # plane y = p1, facing -Y
                        self.add_quad((c0, p, lo), (c1, p, lo),
                                      (c1, p, hi), (c0, p, hi),
                                      normal=(0, -1, 0), material=wall_mat)

    # ------------------------------------------------------------------
    # Planned staircases (steps == AUTO_STAIRS)
    # ------------------------------------------------------------------
    #
    # Built in the carry leg's own (u, v) frame: u along the leg, v across.
    # Every piece is a flat-floored box rectangle; its ceiling is level or
    # slopes along one axis (following the flight's pitch line), and it is
    # walled on the edges listed. Risers are wall quads facing the lower tread.

    # The world side a (u, v) edge maps to: "u0" is the edge at the lower u.
    _EDGE_SIDE = {True: {"u0": "W", "u1": "E", "v0": "S", "v1": "N"},
                  False: {"u0": "S", "u1": "N", "v0": "W", "v1": "E"}}

    def _stair_piece(self, along_x, u0, u1, v0, v1, fz, cz, edges,
                     floor_mat, wall_mat, ceiling_mat):
        """One flat-floored piece over u0..u1 × v0..v1 at floor height ``fz``.
        ``cz(u, v)`` is the ceiling height (linear in u or v); ``edges`` the
        (u, v) edges ("u0", "u1", "v0", "v1") to wall."""
        ua, ub = min(u0, u1), max(u0, u1)
        va, vb = min(v0, v1), max(v0, v1)
        if ub - ua < 1e-6 or vb - va < 1e-6:
            return
        x0, y0, x1, y1 = _uv_rect(along_x, ua, ub, va, vb)
        rec = getattr(self, "_well_rec", None)
        if rec is not None:             # a railed or open well's pieces (step 178)
            rec.append((ua, ub, va, vb, fz, cz))

        def ceil_at(x, y):
            return cz(x, y) if along_x else cz(y, x)

        self.add_quad((x0, y0, fz), (x1, y0, fz), (x1, y1, fz), (x0, y1, fz),
                      normal=(0, 0, 1), material=floor_mat)
        self.add_quad((x0, y1, ceil_at(x0, y1)), (x1, y1, ceil_at(x1, y1)),
                      (x1, y0, ceil_at(x1, y0)), (x0, y0, ceil_at(x0, y0)),
                      normal=(0, 0, -1), material=ceiling_mat)
        sides = self._EDGE_SIDE[along_x]
        for edge in edges:
            side = sides[edge]
            if side in "SN":
                y = y0 if side == "S" else y1
                self._stair_wall(side, y, x0, x1, fz,
                                 ceil_at(x0, y), ceil_at(x1, y), wall_mat)
            else:
                x = x0 if side == "W" else x1
                self._stair_wall(side, x, y0, y1, fz,
                                 ceil_at(x, y0), ceil_at(x, y1), wall_mat)

    def _stair_wall(self, side, plane, a, b, lo, hi_a, hi_b, wall_mat):
        """A wall on side ``side`` of a piece (facing into it), a..b along the
        side, from ``lo`` up to ``hi_a`` at a and ``hi_b`` at b. Corner order
        as ``_add_bend_wall``."""
        if side == "S":
            self.add_quad((a, plane, lo), (a, plane, hi_a), (b, plane, hi_b),
                          (b, plane, lo), normal=(0, 1, 0), material=wall_mat)
        elif side == "N":
            self.add_quad((b, plane, lo), (b, plane, hi_b), (a, plane, hi_a),
                          (a, plane, lo), normal=(0, -1, 0), material=wall_mat)
        elif side == "W":
            self.add_quad((plane, b, lo), (plane, b, hi_b), (plane, a, hi_a),
                          (plane, a, lo), normal=(1, 0, 0), material=wall_mat)
        else:
            self.add_quad((plane, a, lo), (plane, a, hi_a), (plane, b, hi_b),
                          (plane, b, lo), normal=(-1, 0, 0), material=wall_mat)

    def _stair_riser(self, along_x, axis, p, a, b, lo, hi, lower_below,
                     wall_mat):
        """A riser on the plane ``axis`` = p ("u" or "v"), a..b along the other
        axis, lo..hi in Z, facing the lower tread: on the low-coordinate side
        when ``lower_below``."""
        edge = axis + ("1" if lower_below else "0")
        side = self._EDGE_SIDE[along_x][edge]
        self._add_bend_wall(side, p, min(a, b), max(a, b), lo, hi, wall_mat)

    def _stair_flight(self, along_x, axis, s0, d, z0, n, r, height, l0, l1,
                      floor_mat, wall_mat, ceiling_mat, walls=None):
        """A flight of ``n`` treads of TREAD_DEPTH and ``n`` risers of ``r``
        (signed), starting at position ``s0`` on ``axis`` ("u" runs the flight
        along the leg, "v" across it) and walking in direction ``d`` (+1/-1).
        It leaves the floor at ``z0`` and reaches z0 + n·r at s0 +
        d·n·TREAD_DEPTH. Walked up, the first tread is at ``z0`` and each
        riser stands at a tread's far end. The other axis spans l0..l1, walled
        both sides.

        The ceiling slopes with the stair, ``height`` over the upper floor at
        every riser (step 126, S-126-Req-2): the pitch line through each
        tread's start, z0 + height at s0 to z0 + n·r + height at the flight's
        end, so each tread has ``height`` clear at its upper end and a riser
        more at its lower end. ``walls`` (default both) names the side edges
        walled ("v0"/"v1" along u, "u0"/"u1" across): a railed or open well's
        lane leaves its well edge open (step 178). A flight walked down (``r`` < 0) is the same
        stair as the flight walked up from its foot (step 131, S-131-Req-2):
        a riser at each tread's start, the last tread flush with the floor
        below, so its lid meets both floors' ceilings with no step and every
        tread, its edges too, has ``height`` clear. Step 126 kept the first
        tread flush with the floor above instead, and a lintel at the foot
        closed the lid down to the floor below's ceiling right over the last
        riser: a riser less headroom at the last tread's edge (P-2-53)."""
        if r < 0:
            self._stair_flight(along_x, axis, s0 + d * n * TREAD_DEPTH, -d,
                               z0 + n * r, n, -r, height, l0, l1, floor_mat,
                               wall_mat, ceiling_mat, walls)
            return
        T = TREAD_DEPTH

        def cz(u, v):
            s = d * ((u if axis == "u" else v) - s0)
            return z0 + height + r * min(float(n), max(0.0, s / T))

        lower_below = d > 0
        for j in range(n):
            a, b = s0 + d * j * T, s0 + d * (j + 1) * T
            if axis == "u":
                self._stair_piece(along_x, a, b, l0, l1, z0 + j * r, cz,
                                  walls or ("v0", "v1"), floor_mat, wall_mat,
                                  ceiling_mat)
            else:
                self._stair_piece(along_x, l0, l1, a, b, z0 + j * r, cz,
                                  walls or ("u0", "u1"), floor_mat, wall_mat,
                                  ceiling_mat)
            self._stair_riser(along_x, axis, b, l0, l1, z0 + j * r,
                              z0 + (j + 1) * r, lower_below, wall_mat)

    def _add_planned_stair(self, lay: StairLayout, hw, height, floor_mat,
                           wall_mat, ceiling_mat, shaft=None):
        """Build a planned stair (``stair_layout``) on its carry leg. ``shaft``
        (``(water material or None,)``) builds it as a water column instead
        (``generators.shafts``, step 38 task 5), where its layout can hold one."""
        from . import shafts
        if shaft is not None and len(shaft) > 1 and shafts.shaft_fits(lay):
            from .ladders import build_well           # a ladder's dry shaft (step 308)
            build_well(self, lay, hw, height, floor_mat, wall_mat, ceiling_mat, shaft[1],
                       shaft[2])
            return
        if shaft is not None and shafts.shaft_fits(lay):
            shafts.build_shaft(self, lay, hw, height, floor_mat, wall_mat,
                               ceiling_mat, shaft[0])
            return
        plan = lay.plan
        along_x = lay.along_x
        (sx, sy), (ex, ey) = lay.start, lay.end
        us, ue = (sx, ex) if along_x else (sy, ey)
        c = sy if along_x else sx
        z0, z1 = lay.from_z, lay.to_z
        mats = (floor_mat, wall_mat, ceiling_mat)
        length = abs(ue - us)
        d = 1.0 if ue > us else -1.0

        if lay.dug_ramp:
            # Step 304: a dug straight ramp, flat to each door's wall plane and
            # subdivided (``_add_straight_leg``'s ramp).
            self._add_straight_leg(sx, sy, z0, ex, ey, z1, along_x, hw, height, 0, *mats)
            return
        if lay.cramped:
            # No room for two lanes: the hand-count stair stretched over the
            # leg (its treads come out short; the gate names it).
            self._add_straight_leg(sx, sy, z0, ex, ey, z1, along_x, hw,
                                   height, plan.risers, *mats)
            return

        def level(z):
            return lambda u, v: z + height

        r = (z1 - z0) / plan.risers
        zk = flight_levels(plan, z0, z1)
        counts, T = plan.flight_counts, plan.tread
        if not plan.switchback:
            # The flights in a line centred on the leg, a landing between
            # each, level approaches either side.
            k = plan.flights
            gap = plan.landing if k > 1 else 0.0
            total = plan.risers * T + (k - 1) * gap
            fa = us + d * (length - total) / 2
            fb = fa + d * total
            self._stair_piece(along_x, us, fa, c - hw, c + hw, z0, level(z0),
                              ("v0", "v1"), *mats)
            s = fa
            for i, n in enumerate(counts):
                self._stair_flight(along_x, "u", s, d, zk[i], n, r, height,
                                   c - hw, c + hw, *mats)
                s += d * n * T
                if i < k - 1:
                    self._stair_piece(along_x, s, s + d * gap, c - hw, c + hw,
                                      zk[i + 1], level(zk[i + 1]),
                                      ("v0", "v1"), *mats)
                    s += d * gap
            self._stair_piece(along_x, fb, ue, c - hw, c + hw, z1, level(z1),
                              ("v0", "v1"), *mats)
            return

        if lay.pit:
            self._add_pit_ramp(lay, hw, height, *mats)
            return
        if lay.spiral:
            self._add_spiral_stair(lay, hw, height, *mats)
            return

        # Switchback: lanes 1 and 2 side by side along the leg, flights out
        # across it into the stairwell and back, a landing at the far end;
        # with more than two, a tower turning at every landing, or each lane
        # holding its flights in a line, a landing between each.
        f = plan.flights
        side = lay.side
        # Lane 1 over a1..a2, the dividing wall over a2..b2 (step 140: as
        # thick as stock's, ``DIVIDER_H``), lane 2 over b2..a3.
        a1, a2, b2, a3 = lane_edges(lay)
        ve = c + side * hw                  # the leg's edge on the stairwell side
        vfar = c - side * hw                # its other edge

        # Lane 1's dividing-wall edge: its high-u edge when lane 1 is the
        # low-u lane (the walk runs toward +u).
        mid_u = "u1" if d > 0 else "u0"
        far_v = "v0" if vfar < ve else "v1"
        far_end = "v1" if side > 0 else "v0"
        near_end = "v0" if side > 0 else "v1"

        # The leg: a level approach, the two lane squares, a level approach.
        if lay.placement == "end":
            self._stair_piece(along_x, us, a1, c - hw, c + hw, z0, level(z0),
                              ("v0", "v1"), *mats)
        self._stair_piece(along_x, a1, a2, c - hw, c + hw, z0, level(z0),
                          (far_v, mid_u), *mats)
        self._stair_piece(along_x, b2, a3, c - hw, c + hw, z1, level(z1),
                          (far_v, "u0" if mid_u == "u1" else "u1"), *mats)
        if lay.placement == "start":
            self._stair_piece(along_x, a3, ue, c - hw, c + hw, z1, level(z1),
                              ("v0", "v1"), *mats)

        def v_at(t):                        # depth t into the stairwell
            return ve + side * t

        def cap(t, edge, z):
            """The dividing wall's end, at depth ``t``, facing the landing
            across both lanes whose ``edge`` it stands on (floor ``z``)."""
            if lay.divider <= 1e-9:
                return
            ua, ub = min(a2, b2), max(a2, b2)
            wside = self._EDGE_SIDE[along_x][edge]
            self._stair_wall(wside, v_at(t), ua, ub, z, z + height, z + height,
                             wall_mat)

        # Step 178: a railed or open well (``StairLayout.well``) leaves each
        # lane's well edge unwalled; its pieces are recorded, and the plane
        # between the lanes is closed after (``_well_walls``) wherever the two
        # lanes' spaces don't meet, a rail high over the higher floor where railed.
        bare = lay.well != "walled" and lay.divider <= 1e-9
        lane_out = {1: mid_u, 2: "u0" if mid_u == "u1" else "u1"}

        def walls(ln, extra=()):
            """Lane ``ln``'s walled edges: both sides, but a bare well's."""
            keep = tuple(e for e in ("u0", "u1")
                         if not (bare and ln in lane_out and e == lane_out[ln]))
            return keep + tuple(extra)

        if bare:
            self._well_rec = []
        try:
            if lay.tower:
                self._tower_lanes(lay, a1, a2, b2, a3, v_at, r, height, level,
                                  walls, cap, far_end, near_end, mats)
            else:
                self._switchback_lanes(lay, a1, a2, b2, a3, v_at, r, height,
                                       level, walls, cap, far_end, near_end,
                                       mats)
        finally:
            rec, self._well_rec = getattr(self, "_well_rec", None), None
        if bare:
            self._well_last = (rec, a2)     # what ``well_drop`` reads (step 193)
            if getattr(self, "_well_measure", False):
                return
            rail = RAIL_H * corridor_body_h(height)
            # Railed: every floor pair; open: those past ``rail_over`` (step 225).
            over = -math.inf if lay.well == "railed" else lay.rail_over
            self._well_walls(rec, a2, along_x, rail, wall_mat, over)

    def _tower_lanes(self, lay, a1, a2, b2, a3, v_at, r, height, level, walls,
                     cap, far_end, near_end, mats):
        """A tower's lanes (``_add_planned_stair``)."""
        along_x = lay.along_x
        side = lay.side
        # Every floor of ``tower_pieces``: each a corridor height tall,
        # walled on its lanes' outer edges (and the dividing wall where it
        # holds one lane), on the stairwell's near or far wall at a
        # turning landing. Two flights in a row clear each other
        # (``tower_clears``), so each storey's lid is under the next. A
        # turning landing across both lanes meets the dividing wall's end.
        lanes = {1: (a1, a2), 2: (b2, a3), 3: (a1, a3)}
        for piece in tower_pieces(lay):
            if piece[0] == "flight":
                _, ln, t, way, z, n = piece
                u0, u1 = lanes[ln]
                self._stair_flight(along_x, "v", v_at(t), side * way, z, n,
                                   r, height, u0, u1, *mats, walls=walls(ln))
                continue
            _, ln, t0, t1, z, end = piece
            u0, u1 = lanes[ln]
            edges = walls(ln, (far_end,) if end == "far" else
                          (near_end,) if end == "near" else ())
            self._stair_piece(along_x, u0, u1, v_at(t0), v_at(t1), z,
                              level(z), edges, *mats)
            if end == "far":
                cap(t0, near_end, z)
            elif end == "near":
                cap(t1, far_end, z)

    def _switchback_lanes(self, lay, a1, a2, b2, a3, v_at, r, height, level,
                          walls, cap, far_end, near_end, mats):
        """A Switchback's (not a tower's) lanes (``_add_planned_stair``)."""
        along_x, side, plan = lay.along_x, lay.side, lay.plan
        f, counts, T = plan.flights, plan.flight_counts, plan.tread
        zk = flight_levels(plan, lay.from_z, lay.to_z)
        # Lane 1: flights out across the leg, a landing between each (a
        # shorter lane runs on level to the far landing); the far landing
        # across both lanes; lane 2: (a level start when it is shorter)
        # flights back, a landing between each, the last riser at the leg's
        # edge onto lane 2's square.
        out = lay.out
        gap = plan.landing if f > 2 else 0.0
        run1, run2 = _lane_runs(plan, out)
        depth = max(run1, run2)
        t = 0.0
        for i in range(out):
            self._stair_flight(along_x, "v", v_at(t), side, zk[i], counts[i],
                               r, height, a1, a2, *mats, walls=walls(1))
            t += counts[i] * T
            if i < out - 1:
                self._stair_piece(along_x, a1, a2, v_at(t), v_at(t + gap),
                                  zk[i + 1], level(zk[i + 1]), walls(1),
                                  *mats)
                t += gap
        if depth - run1 > 1e-9:
            self._stair_piece(along_x, a1, a2, v_at(run1), v_at(depth),
                              zk[out], level(zk[out]), walls(1), *mats)
        self._stair_piece(along_x, a1, a3, v_at(depth), v_at(depth + lay.far),
                          zk[out], level(zk[out]), ("u0", "u1", far_end), *mats)
        cap(depth, near_end, zk[out])
        if depth - run2 > 1e-9:
            self._stair_piece(along_x, b2, a3, v_at(depth), v_at(run2),
                              zk[out], level(zk[out]), walls(2), *mats)
        t = run2
        for i in range(out, f):
            self._stair_flight(along_x, "v", v_at(t), -side, zk[i], counts[i],
                               r, height, b2, a3, *mats, walls=walls(2))
            t -= counts[i] * T
            if i < f - 1:
                self._stair_piece(along_x, b2, a3, v_at(t), v_at(t - gap),
                                  zk[i + 1], level(zk[i + 1]), walls(2),
                                  *mats)
                t -= gap

    def _well_walls(self, rec, um, along_x, rail, wall_mat, over=-math.inf):
        """Close a railed or open well (step 178): the plane ``u = um`` between
        a Switchback's or tower's two lanes, which their pieces (``rec``, as
        ``_stair_piece`` records them) leave unwalled. At each depth, each
        lane's spaces are its floors' spans up to their ceilings; the two lanes
        meet where a span of one overlaps a span of the other, from over the
        higher of the two floors up to the lower ceiling: ``rail`` over it where
        the two floors are more than ``over`` apart (all of a railed well's, a
        partly open well's past ``SAFE_FALL``, step 225), else from the floor.
        Elsewhere a lane's span faces a wall: the other lane's slab, its floor's
        edge or a rail (zero thick, a face to each lane). A piece across both
        lanes (a turning landing) is open on the plane, so it counts on both,
        and is never railed (step 322: a railed well railed its own landing
        across the middle, a 4.25 u wall the client can't step over between the
        lanes; the walk gate, reading one floor face, didn't see it).

        Step 322 (S-322-Req-1): the rail's panel (from the higher floor to
        ``rail`` over it, where the lanes' spaces meet over it) is drawn clear
        (``RAIL_CLEAR``), still collided with, and the rail the player sees is
        built on it (``_well_rail``)."""
        def lift(a, b, both):
            fa, fb = a[0][0], b[0][0]
            if a == b and (round(fa, 6), round(a[1][0], 6), round(a[1][1], 6)) in both:
                return 0.0
            return rail if abs(fa - fb) > over + 1e-9 else 0.0

        stretches, runs = [], []
        for p, q, spans in _well_spans(rec, um):
            both = _shared_spans(rec, um, p, q)
            pairs = []
            for a in spans[-1]:
                for b in spans[1]:
                    top, up = max(a[0][0], b[0][0]), lift(a, b, both)
                    hi = (min(a[1][0], b[1][0]), min(a[1][1], b[1][1]))
                    run = _rail_run(hi, top + up) if up > 0 else None
                    key = None
                    if run is not None:
                        key = len(runs)
                        runs.append((p + (q - p) * run[0], p + (q - p) * run[1], top,
                                     hi[0] + (hi[1] - hi[0]) * run[0],
                                     hi[0] + (hi[1] - hi[0]) * run[1]))
                    pairs.append((top, up, hi, run, key))
            stretches.append((p, q, spans, pairs))
        chains, line_of = _rail_chains(runs, rail)
        clear = None
        if runs:
            from core.ter import SHADER_ALPHA
            clear = self.material_id(MaterialSpec(RAIL_CLEAR, RAIL_CLEAR_TEXTURE,
                                                  shader=SHADER_ALPHA))
        for p, q, spans, pairs in stretches:
            meet, bands = [], []
            for top, up, hi, run, key in pairs:
                if key is None:
                    meet.append(((top + up,) * 2, hi))
                    continue
                vs, zs = chains[line_of[key]][1:]
                z1 = (_rail_line_at(vs, zs, p), _rail_line_at(vs, zs, q))
                meet.append((z1, hi))
                bands.append(((top, top), z1) + run)
            for k in (-1, 1):
                for lo, hi, s0, s1 in _span_less(spans[k], meet):
                    for lo2, hi2, t0, t1, in_band in _rail_split(lo, hi, s0, s1, bands):
                        w0, w1 = p + (q - p) * t0, p + (q - p) * t1
                        self._well_face(along_x, um, w0, w1, lo2, hi2, k,
                                        clear if in_band else wall_mat)
        h = rail / RAIL_H
        for ch, vs, zs in chains:
            self._well_rail(um, along_x, ch, vs, zs, h, wall_mat)

    def _well_rail(self, um, along_x, ch, vs, zs, h, wall_mat):
        """The rail a player sees on a well's clear panel (step 322, S-322-Req-1):
        one of ``_rail_chains``' rails, its stretches ``ch`` along the plane ``u =
        um``, its ridge on the line ``vs``, ``zs``, at the race's H ``h``. Its top
        rail is ``RAIL_TOP_D_H`` deep, with flat sides ``RAIL_TOP_SIDE_H`` high under
        a ``RAIL_RIDGE`` ridge; square balusters (``RAIL_POST_H``) stand under it from
        end to end, no gap wider than ``RAIL_GAP_H``. All of it is wall material and
        solid; the clear panel in it stops a body at the gaps."""
        d, side, post = RAIL_TOP_D_H * h, RAIL_TOP_SIDE_H * h, RAIL_POST_H * h
        rise = RAIL_RIDGE * d / 2
        tall = side + rise
        self._rail_bar(um, along_x, vs, zs, d, tall, rise, wall_mat)
        self._rail_posts(um, along_x, ch, vs, zs, post, RAIL_GAP_H * h, tall, side, wall_mat)

    def _rail_quad(self, along_x, corners, out, mat):
        """A solid face of a rail through ``corners`` ((u, v, z), three or four,
        planar), wound to face ``out`` ((u, v, z), roughly)."""
        pts = [(*_uv_to_xy(along_x, u, v), z) for u, v, z in corners]
        o = (*_uv_to_xy(along_x, out[0], out[1]), out[2])
        a, b, c = pts[:3]
        e, f = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]
        if sum(n[i] * o[i] for i in range(3)) < 0:
            pts, n = pts[::-1], [-x for x in n]
        ln = math.sqrt(sum(x * x for x in n))
        if ln < 1e-12:
            return
        n = tuple(x / ln for x in n)
        base = len(self.polygons)
        tri = len(pts) == 3
        self.add_quad(*(pts + [pts[-1]] if tri else pts), normal=n, material=mat)
        if tri:
            del self.polygons[base + 1]

    def _rail_bar(self, um, along_x, vs, zs, d, tall, rise, mat):
        """A rail's top rail along ``vs`` (v), its ridge at ``zs``: per stretch its
        two flat sides, two ridge slopes and underside, and a cap at each end."""
        a, b = um - d / 2, um + d / 2
        for v0, v1, z0, z1 in zip(vs, vs[1:], zs, zs[1:]):
            if v1 - v0 < 1e-6:
                continue
            for u, s in ((a, -1.0), (b, 1.0)):
                self._rail_quad(along_x, [(u, v0, z0 - tall), (u, v1, z1 - tall),
                                          (u, v1, z1 - rise), (u, v0, z0 - rise)],
                                (s, 0.0, 0.0), mat)
                self._rail_quad(along_x, [(u, v0, z0 - rise), (u, v1, z1 - rise),
                                          (um, v1, z1), (um, v0, z0)],
                                (s, 0.0, 1.0), mat)
            self._rail_quad(along_x, [(a, v0, z0 - tall), (b, v0, z0 - tall),
                                      (b, v1, z1 - tall), (a, v1, z1 - tall)],
                            (0.0, 0.0, -1.0), mat)
        for v, z, s in ((vs[0], zs[0], -1.0), (vs[-1], zs[-1], 1.0)):
            self._rail_quad(along_x, [(a, v, z - tall), (b, v, z - tall),
                                      (b, v, z - rise), (a, v, z - rise)], (0.0, s, 0.0), mat)
            self._rail_quad(along_x, [(a, v, z - rise), (b, v, z - rise), (um, v, z)],
                            (0.0, s, 0.0), mat)

    def _rail_posts(self, um, along_x, ch, vs, zs, post, gap, tall, side, mat):
        """A rail's square balusters, ``post`` a side, from end to end of its
        stretches ``ch`` with no gap over ``gap``: each from the floor it stands
        on (the lower, where it straddles a riser) up into the top rail."""
        v0, v1 = vs[0], vs[-1]
        span = v1 - v0
        if span <= post:
            centres = [(v0 + v1) / 2]
        else:
            n = int(math.ceil((span - post) / (post + gap) - 1e-9)) + 1
            centres = [v0 + post / 2 + (span - post) * i / (n - 1) for i in range(n)]
        half = min(post, span) / 2
        a, b = um - half, um + half
        for c in centres:
            p0, p1 = max(c - half, v0), min(c + half, v1)
            base = min(r[2] for r in ch if r[0] < p1 - 1e-9 and r[1] > p0 + 1e-9)
            top = max(_rail_line_at(vs, zs, p0), _rail_line_at(vs, zs, p1)) - tall + side / 2
            if top - base < 1e-6:
                continue
            for u, out in ((a, (-1.0, 0.0, 0.0)), (b, (1.0, 0.0, 0.0))):
                self._rail_quad(along_x, [(u, p0, base), (u, p1, base), (u, p1, top),
                                          (u, p0, top)], out, mat)
            for v, out in ((p0, (0.0, -1.0, 0.0)), (p1, (0.0, 1.0, 0.0))):
                self._rail_quad(along_x, [(a, v, base), (b, v, base), (b, v, top),
                                          (a, v, top)], out, mat)

    def _well_face(self, along_x, um, w0, w1, lo, hi, k, wall_mat):
        """A wall on the plane ``u = um`` over ``w0..w1`` (v), from ``lo`` to
        ``hi`` (each its (at w0, at w1) heights), facing the lane on the ``k``
        side of it (-1: low u)."""
        p, q = _uv_to_xy(along_x, um, w0), _uv_to_xy(along_x, um, w1)
        n = _uv_to_xy(along_x, float(k), 0.0)
        (lp, lq), (hp, hq) = lo, hi
        if (q[0] - p[0]) * n[1] - (q[1] - p[1]) * n[0] < 0:
            p, q, lp, lq, hp, hq = q, p, lq, lp, hq, hp
        base = len(self.polygons)
        self.add_quad((p[0], p[1], lp), (p[0], p[1], hp), (q[0], q[1], hq),
                      (q[0], q[1], lq), normal=(n[0], n[1], 0.0), material=wall_mat)
        # A face pinched to a point at one end is one triangle, not two.
        if hq - lq < 1e-6:
            del self.polygons[base + 1]
        elif hp - lp < 1e-6:
            del self.polygons[base]

    def _vwall(self, p, q, lo, hi, n, wall_mat):
        """A vertical wall from XY ``p`` to ``q``, ``lo`` to ``hi`` in Z,
        facing the horizontal direction ``n``."""
        if hi - lo < 1e-9:
            return
        if (q[0] - p[0]) * n[1] - (q[1] - p[1]) * n[0] < 0:
            p, q = q, p
        self.add_quad((p[0], p[1], lo), (p[0], p[1], hi), (q[0], q[1], hi),
                      (q[0], q[1], lo), normal=(n[0], n[1], 0.0),
                      material=wall_mat)

    def _vwall_sloped(self, p, q, lo, hi_p, hi_q, n, wall_mat, run=None):
        """A vertical wall from XY ``p`` to ``q``, ``lo`` up to ``hi_p`` at p and
        ``hi_q`` at q, facing the horizontal direction ``n``. ``run`` (the distance along a
        curved wall at p and at q) gives its texture's ``u`` from that, so the facets of a
        curve read on as one wall (step 435), not each projected its own way."""
        if max(hi_p, hi_q) - lo < 1e-9:
            return
        if (q[0] - p[0]) * n[1] - (q[1] - p[1]) * n[0] < 0:
            p, q, hi_p, hi_q = q, p, hi_q, hi_p
            run = run and (run[1], run[0])
        corners = [(p[0], p[1], lo), (p[0], p[1], hi_p), (q[0], q[1], hi_q), (q[0], q[1], lo)]
        if run is None:
            self.add_quad(*corners, normal=(n[0], n[1], 0.0), material=wall_mat)
            return
        scale = self._uv_scale.get(wall_mat, DEFAULT_UV_SCALE)
        u_p, u_q = _run_u(p, q, n, *run)
        self._add_face(corners, [(u_p * scale, -lo * scale), (u_p * scale, -hi_p * scale),
                                 (u_q * scale, -hi_q * scale), (u_q * scale, -lo * scale)],
                       (n[0], n[1], 0.0), wall_mat)

    def _add_spiral_stair(self, lay: StairLayout, hw, height, floor_mat,
                          wall_mat, ceiling_mat):
        """Build a spiral (``_layout_spiral``): the leg's two squares (a
        level approach either side, where the leg is longer), then each of ``spiral_steps``' wedges
        from the newel to the stairwell's square, its ceiling a corridor
        height over it, walled at the square (but where the entry and exit
        wedges open onto the leg) and at the newel; a riser and a ceiling
        step between wedges at two heights, and the dividing wall."""
        along_x = lay.along_x
        (sx, sy), (ex, ey) = lay.start, lay.end
        us, ue = (sx, ex) if along_x else (sy, ey)
        c = sy if along_x else sx
        z0, z1 = lay.from_z, lay.to_z
        mats = (floor_mat, wall_mat, ceiling_mat)
        d = 1.0 if ue > us else -1.0
        side, lane = lay.side, lay.lane
        a2 = _spiral_axis(us, ue, lane, lay.half, lay.placement)
        a1, a3 = a2 - d * lane, a2 + d * lane
        ve, vfar = c + side * hw, c - side * hw
        mid_u = "u1" if d > 0 else "u0"
        far_v = "v0" if vfar < ve else "v1"

        def level(z):
            return lambda u, v: z + height

        # The leg: a level approach, the two squares, a level approach.
        self._stair_piece(along_x, us, a1, c - hw, c + hw, z0, level(z0),
                          ("v0", "v1"), *mats)
        self._stair_piece(along_x, a1, a2, c - hw, c + hw, z0, level(z0),
                          (far_v, mid_u), *mats)
        self._stair_piece(along_x, a2, a3, c - hw, c + hw, z1, level(z1),
                          (far_v, "u0" if mid_u == "u1" else "u1"), *mats)
        self._stair_piece(along_x, a3, ue, c - hw, c + hw, z1, level(z1),
                          ("v0", "v1"), *mats)

        centre = spiral_point(lay, 0.0, 0.0)

        def tangent(phi):           # +phi's horizontal direction, world XY
            return _uv_to_xy(along_x, -d * math.cos(phi), side * math.sin(phi))

        def facing(p, q, toward):   # the normal of p-q pointing at ``toward``
            nx, ny = q[1] - p[1], p[0] - q[0]
            k = math.hypot(nx, ny)
            nx, ny = nx / k, ny / k
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            if (toward[0] - mx) * nx + (toward[1] - my) * ny < 0:
                nx, ny = -nx, -ny
            return nx, ny

        wedges, _ = spiral_steps(lay)
        first = _spiral_opening(lane, lay.half)
        end = 2 * math.pi * lay.turns - first
        lid = spiral_lid(lay, height)
        # The distance round the newel and round the well at each wedge's start (step 435):
        # each wall's texture runs on from wedge to wedge.
        n_run, o_run = [0.0], [0.0]
        for a, b, _z in wedges:
            n_run.append(n_run[-1] + math.dist(spiral_point(lay, a, lay.newel),
                                               spiral_point(lay, b, lay.newel)))
            o_run.append(o_run[-1] + math.dist(spiral_outer(lay, a), spiral_outer(lay, b)))
        for k, (a, b, z) in enumerate(wedges):
            na, nb = spiral_point(lay, a, lay.newel), spiral_point(lay, b, lay.newel)
            oa, ob = spiral_outer(lay, a), spiral_outer(lay, b)
            ring = [(na, a), (oa, a), (ob, b), (nb, b)]
            area = sum(p[0][0] * q[0][1] - q[0][0] * p[0][1]
                       for p, q in zip(ring, ring[1:] + ring[:1]))
            if area < 0:
                ring.reverse()
            stair = first - 1e-9 <= a and b <= end + 1e-9
            ca, cb = (lid(a), lid(b)) if stair else (lid(a, exit_=True), lid(b, exit_=True))
            ceil = {a: ca, b: cb}
            self.add_quad(*[(x, y, z) for (x, y), _ in ring], normal=(0, 0, 1),
                          material=floor_mat)
            self.add_quad(*[(x, y, ceil[p]) for (x, y), p in reversed(ring)],
                          normal=(0, 0, -1), material=ceiling_mat)
            if stair:
                self._vwall_sloped(oa, ob, z, ca, cb, facing(oa, ob, centre), wall_mat,
                                   run=(o_run[k], o_run[k + 1]))
            mid = spiral_point(lay, (a + b) / 2, lay.half)
            self._vwall_sloped(na, nb, z, ca, cb, facing(na, nb, mid), wall_mat,
                               run=(n_run[k], n_run[k + 1]))
            if k + 1 < len(wedges):
                zn = wedges[k + 1][2]
                t = tangent(b)
                p, q = spiral_point(lay, b, lay.newel), spiral_outer(lay, b)
                if abs(zn - z) > 1e-9:          # a riser, facing the lower tread
                    lo, hi = min(z, zn), max(z, zn)
                    down = t if zn < z else (-t[0], -t[1])
                    self._vwall(p, q, lo, hi, down, wall_mat)
                # The lid is smooth (``spiral_lid``) but where it meets a level
                # doorway: a lintel down to the doorway's ceiling.
                nxt = wedges[k + 1]
                n_stair = first - 1e-9 <= nxt[0] and nxt[1] <= end + 1e-9
                cn = lid(b) if n_stair else lid(b, exit_=True)
                if abs(cn - cb) > 1e-9:
                    lo, hi = min(cb, cn), max(cb, cn)
                    away = t if cn > cb else (-t[0], -t[1])   # toward the lower lid
                    self._vwall(p, q, lo, hi, away, wall_mat)
        # The dividing wall, newel to leg: the entry's face and the exit's.
        p, q = spiral_point(lay, 0.0, lay.newel), spiral_outer(lay, 0.0)
        t = tangent(0.0)
        self._vwall(p, q, z0, z0 + height, t, wall_mat)
        self._vwall(p, q, z1, z1 + height, (-t[0], -t[1]), wall_mat)

    def _pit_poly(self, pts, toward, material: int, run=None, chain=None) -> None:
        """A planar face over ``pts`` (3D, in order round it, one repeat at most
        dropped), its visible side toward the direction ``toward``. ``run`` (a wall's: the
        distance along the curved wall at each point) gives the texture's ``u`` from that,
        so the shaft's facets read on as one wall (step 435). ``chain`` is ``(state, a, b)``
        for a run of faces each leaning a little off the last: a wall-like face, fanned from
        ``a``, projects its texture on each triangle's own plane, shifted so its ``u`` at ``a``
        is the one the last face left in ``state`` there, and leaves its own ``u`` at ``b``
        for the next."""
        out, runs = [], []
        for k, p in enumerate(pts):
            if not out or sum((a - b) ** 2 for a, b in zip(p, out[-1])) > 1e-14:
                out.append(tuple(p))
                runs.append(run[k] if run else 0.0)
        if len(out) > 1 and sum((a - b) ** 2 for a, b in zip(out[0], out[-1])) <= 1e-14:
            out.pop()
            runs.pop()
        if len(out) < 3:
            return
        nx = ny = nz = 0.0
        for (x1, y1, z1), (x2, y2, z2) in zip(out, out[1:] + out[:1]):
            nx += (y1 - y2) * (z1 + z2)
            ny += (z1 - z2) * (x1 + x2)
            nz += (x1 - x2) * (y1 + y2)
        if nx * toward[0] + ny * toward[1] + nz * toward[2] < 0:
            out.reverse()
            runs.reverse()
            nx, ny, nz = -nx, -ny, -nz
        k = math.sqrt(nx * nx + ny * ny + nz * nz)
        if k < 1e-12:
            return
        n = (nx / k, ny / k, nz / k)
        scale = self._uv_scale.get(material, DEFAULT_UV_SCALE)
        if run and abs(n[2]) < max(abs(n[0]), abs(n[1])):
            far = max(range(len(out)), key=lambda j: abs(runs[j] - runs[0]))
            sign = _run_sign(out[0], out[far], n, runs[0], runs[far])
            self._add_face(out, [(sign * r * scale, -z * scale) for r, (_x, _y, z) in zip(runs, out)],
                           n, material)
            return
        if chain is not None:
            state, a, b = chain
            if abs(n[2]) >= max(abs(n[0]), abs(n[1])):
                state.clear()
            else:
                # A section's four corners needn't lie in one plane (its foot and its top
                # climb at their own rates), so each triangle of its fan from ``a`` projects on
                # its own plane, all of them taking up the same ``u`` at ``a``. Two triangles
                # that meet in one plane, across a joint or inside a section, then share one
                # projection and agree all along their edge; one projection for the whole
                # section broke near-coplanar neighbours at their top corner (S-459 task 7:
                # wall_texel seed 27, 0.01 of a repeat).
                a, b = tuple(a), tuple(b)
                if a in out:
                    j = out.index(a)
                    out = out[j:] + out[:j]
                joined = state.get("at") == a and out[0] == a
                o = out[0]
                hn = math.hypot(n[0], n[1])
                tris = []
                for p, q in zip(out[1:], out[2:]):
                    e1 = (p[0] - o[0], p[1] - o[1], p[2] - o[2])
                    e2 = (q[0] - o[0], q[1] - o[1], q[2] - o[2])
                    tx = e1[1] * e2[2] - e1[2] * e2[1]
                    ty = e1[2] * e2[0] - e1[0] * e2[2]
                    tz = e1[0] * e2[1] - e1[1] * e2[0]
                    if tx * n[0] + ty * n[1] + tz * n[2] < 0:
                        tx, ty, tz = -tx, -ty, -tz
                    tk = math.sqrt(tx * tx + ty * ty + tz * tz)
                    th = math.hypot(tx, ty)
                    if tk < 1e-12 or th < 1e-9 * tk:
                        tn, r = n, (-n[1] / hn, n[0] / hn)
                    else:
                        tn, r = (tx / tk, ty / tk, tz / tk), (-ty / th, tx / th)
                    tris.append(((o, p, q), tn, r))
                r0 = tris[0][2]
                u0 = state["u"] if joined else (o[0] * r0[0] + o[1] * r0[1]) * scale
                state.pop("at", None)
                for corners, tn, (rx, ry) in tris:
                    uvs = [(u0 + ((p[0] - o[0]) * rx + (p[1] - o[1]) * ry) * scale, -p[2] * scale)
                           for p in corners]
                    if b in corners:
                        state["at"], state["u"] = b, uvs[corners.index(b)][0]
                    self._add_face(list(corners), uvs, tn, material)
                return
        if len(out) == 4:
            self.add_quad(*out, normal=n, material=material)
            return
        if abs(n[2]) >= max(abs(n[0]), abs(n[1])):
            uvs = [(x * scale, (-y if n[2] > 0 else y) * scale) for x, y, _ in out]
        else:
            h = math.hypot(n[0], n[1])
            rx, ry = -n[1] / h, n[0] / h
            uvs = [((x * rx + y * ry) * scale, -z * scale) for x, y, z in out]
        self._add_face(out, uvs, n, material)

    def _add_pit_ramp(self, lay: StairLayout, hw, height, floor_mat, wall_mat,
                      ceiling_mat):
        """Build a pit ramp (``_layout_pit``, step 218): the leg's two squares as a
        spiral's, then section by section in climbing order the ledge's floor
        (from the lip's foot to the wall), its lip (a heap leaning in over the
        ledge) and its face down the shaft (to the pit's floor under the first
        lap, else its own underside a slab down), its underside, the wall up to
        the underside of the lap over it (the roof over the last lap; over a
        doorway, from the leg's ceiling); the shaft's floor and the roof; at the
        dividing wall the first lap's end, and the high doorway's edge with its
        lip over the lap under it."""
        along_x = lay.along_x
        (sx, sy), (ex, ey) = lay.start, lay.end
        us, ue = (sx, ex) if along_x else (sy, ey)
        c = sy if along_x else sx
        z0, z1 = lay.from_z, lay.to_z
        mats = (floor_mat, wall_mat, ceiling_mat)
        d = 1.0 if ue > us else -1.0
        side, lane = lay.side, lay.lane
        a2 = _spiral_axis(us, ue, lane, lay.half, lay.placement)
        a1, a3 = a2 - d * lane, a2 + d * lane
        vfar, ve = c - side * hw, c + side * hw
        mid_u = "u1" if d > 0 else "u0"
        far_v = "v0" if vfar < ve else "v1"

        def level(z):
            return lambda u, v: z + height

        self._stair_piece(along_x, us, a1, c - hw, c + hw, z0, level(z0),
                          ("v0", "v1"), *mats)
        self._stair_piece(along_x, a1, a2, c - hw, c + hw, z0, level(z0),
                          (far_v, mid_u), *mats)
        self._stair_piece(along_x, a2, a3, c - hw, c + hw, z1, level(z1),
                          (far_v, "u0" if mid_u == "u1" else "u1"), *mats)
        self._stair_piece(along_x, a3, ue, c - hw, c + hw, z1, level(z1),
                          ("v0", "v1"), *mats)

        knots = lay.pit_knots
        T = lay.turns
        lap = 2 * math.pi
        top_t = lap * T
        first = _spiral_opening(lane, lay.half)
        end = top_t - first
        lo, hi = min(z0, z1), max(z0, z1)
        roof = hi + height
        h = corridor_body_h(height)
        slab = TOWER_SLAB_H * h
        n_lap = next(i for i, k in enumerate(knots) if k[0] >= lap - 1e-9)
        lip_base = 0.5 * PIT_LIP_H * h * (1.0 + PIT_LIP_VARY)
        cx, cy = pit_point(lay, 0.0, 0.0)

        def P(t, r, z):
            x, y = pit_point(lay, t, r)
            return (x, y, z)

        def inward(t, r):
            x, y = pit_point(lay, t, r)
            return (cx - x, cy - y, 0.0)

        def ahead(t, r, way=1.0):
            p, q = pit_point(lay, t, r), pit_point(lay, t + way * 1e-3, r)
            return (q[0] - p[0], q[1] - p[1], 0.0)

        def ceiling(i):
            j = i + n_lap
            return knots[j][1] - slab if j < len(knots) else roof

        # The distance round the ledge's edge and round the wall at each knot (step 435):
        # each one's texture runs on from section to section.
        edge_run, wall_run = [0.0], [0.0]
        for A, B in zip(knots, knots[1:]):
            edge_run.append(edge_run[-1] + math.dist(pit_point(lay, A[0], A[2]), pit_point(lay, B[0], B[2])))
            wall_run.append(wall_run[-1] + math.dist(pit_point(lay, A[0], A[3]), pit_point(lay, B[0], B[3])))
        lipped_from = None
        lip_chain: dict = {}
        for i in range(len(knots) - 1):
            A, B = knots[i], knots[i + 1]
            ta, tb = A[0], B[0]
            entry, exit_ = tb <= first + 1e-9, ta >= end - 1e-9
            lipped = A[5] > 0 and B[5] > 0
            ea, eb = (A[2] + lip_base, B[2] + lip_base) if lipped else (A[2], B[2])
            # The ledge's floor.
            self._pit_poly([P(ta, ea, A[1]), P(ta, A[3], A[1]), P(tb, B[3], B[1]),
                            P(tb, eb, B[1])], (0, 0, 1), floor_mat)
            if lipped:
                if lipped_from is None:
                    lipped_from = i
                    self._pit_poly([P(ta, A[2], A[1]), P(ta, A[2], A[1] + A[5]),
                                    P(ta, ea, A[1])], ahead(ta, A[2], -1.0), wall_mat)
                # Each section's lip leans a little differently from the last, so its texture,
                # projected on its own plane, takes up the ``u`` the last one left at their
                # shared foot (``chain``); else it broke at every joint (S-432 task 7:
                # wall_texel seed 30, 0.134 of a repeat).
                self._pit_poly([P(ta, ea, A[1]), P(tb, eb, B[1]), P(tb, B[2], B[1] + B[5]),
                                P(ta, A[2], A[1] + A[5])], (0, 0, 1), wall_mat,
                               chain=(lip_chain, P(ta, ea, A[1]), P(tb, eb, B[1])))
            else:
                lip_chain.clear()
            # Its face down the shaft: to the pit's floor under the first lap.
            if not entry:
                below = ta >= lap - 1e-9
                ba, bb = (A[1] - slab, B[1] - slab) if below else (lo, lo)
                ha = A[1] + (A[5] if lipped else 0.0)
                hb = B[1] + (B[5] if lipped else 0.0)
                self._pit_poly([P(ta, A[2], ba), P(ta, A[2], ha), P(tb, B[2], hb),
                                P(tb, B[2], bb)], inward((ta + tb) / 2, 0.5 * (A[2] + B[2])),
                               wall_mat, run=[edge_run[i]] * 2 + [edge_run[i + 1]] * 2)
                if below:
                    self._pit_poly([P(ta, A[2], ba), P(ta, A[3], ba), P(tb, B[3], bb),
                                    P(tb, B[2], bb)], (0, 0, -1), ceiling_mat)
            # The wall, up to the lap over it (a doorway's from the leg's ceiling).
            fa, fb = A[1], B[1]
            if entry:
                fa = fb = lo + height
            elif exit_:
                fa = fb = hi + height
            ca, cb = ceiling(i), ceiling(i + 1)
            if max(ca - fa, cb - fb) > 1e-9:
                self._pit_poly([P(ta, A[3], fa), P(ta, A[3], max(ca, fa)),
                                P(tb, B[3], max(cb, fb)), P(tb, B[3], fb)],
                               inward((ta + tb) / 2, 0.5 * (A[3] + B[3])), wall_mat,
                               run=[wall_run[i]] * 2 + [wall_run[i + 1]] * 2)
        # The shaft's floor and the roof, round one lap.
        for i in range(n_lap):
            A, B = knots[i], knots[i + 1]
            self._pit_poly([(cx, cy, lo), P(A[0], A[2], lo), P(B[0], B[2], lo)],
                           (0, 0, 1), floor_mat)
            self._pit_poly([(cx, cy, roof), P(A[0], A[3], roof), P(B[0], B[3], roof)],
                           (0, 0, -1), ceiling_mat)
        # The dividing wall: the first lap's end, under the ledge over the low doorway.
        K = knots[n_lap]
        if T > 1:
            self._pit_poly([P(lap, K[2], lo), P(lap, K[2], K[1] - slab),
                            P(lap, K[3], K[1] - slab), P(lap, K[3], lo)],
                           ahead(lap, K[2]), wall_mat)
        # The high doorway's edge, over the lap under it, and its lip.
        E = knots[-1]
        under = knots[-1 - n_lap][1] if T > 1 else lo
        foot = hi - slab if T > 1 else lo
        lip = E[5] if hi - under > RISER_CAP else 0.0
        self._pit_poly([P(top_t, E[2], foot), P(top_t, E[2], hi + lip),
                        P(top_t, E[3], hi + lip), P(top_t, E[3], foot)],
                       ahead(top_t, E[2]), wall_mat)
        if lip > 0:
            back = ahead(top_t, 0.5 * (E[2] + E[3]), -1.0)
            k = math.hypot(back[0], back[1])
            bx, by = back[0] / k * lip_base, back[1] / k * lip_base
            pi_, po = pit_point(lay, top_t, E[2]), pit_point(lay, top_t, E[3])
            self._pit_poly([(pi_[0] + bx, pi_[1] + by, hi), (po[0] + bx, po[1] + by, hi),
                            (po[0], po[1], hi + lip), (pi_[0], pi_[1], hi + lip)],
                           (0, 0, 1), wall_mat)

    # ------------------------------------------------------------------
    # Emit
    # ------------------------------------------------------------------

    def to_ter(self, name: str, version: int = 2) -> TerFile:
        """Emit a TerFile from the accumulated geometry. A mesh with a fade's blend (S-338)
        is version 3 at least, whose vertices carry the blend's weight (the second UV) and
        stock terrain's neutral colour."""
        from core.ter import SHADER_BLEND
        blend = any(m.shader == SHADER_BLEND for m in self.materials)
        ter = TerFile(name=name, magic=MAGIC_TERRAIN, version=max(version, 3) if blend else version)
        ter.materials = list(self.materials)
        ter.vertices  = list(self.vertices)
        if blend:
            for v in ter.vertices:
                v.color = NEUTRAL_COLOR
        ter.polygons  = list(self.polygons)
        return ter


# ---------------------------------------------------------------------------
# High-level entry point
# ---------------------------------------------------------------------------

def room_water_line(room: RoomSpec, spec: ZoneSpec) -> Optional[float]:
    """The top of the water region that fills ``room`` (centred on it and as wide and
    deep as it, as ``semantics`` floods a room), else None. A pool region in a room's
    middle (lava) fills nothing."""
    for rg in spec.regions:
        if (rg.kind == "water" and abs(rg.center_x - room.center_x) < 1e-3
                and abs(rg.center_y - room.center_y) < 1e-3
                and abs(rg.extent_x - room.width / 2) < 1e-3 and abs(rg.extent_y - room.depth / 2) < 1e-3):
            return rg.center_z + rg.extent_z
    return None


def _flood_material(spec: ZoneSpec, rooms) -> Optional[str]:
    """The material a flood in ``rooms`` is drawn with: slime where the water is a sump's
    slime (``semantics.MIRE_PREFIX``, step 328), else water; None when the spec lacks it."""
    from .semantics import FLOOD_MATERIAL, MIRE_PREFIX, SLIME_MATERIAL
    for room in rooms:
        for rg in spec.regions:
            if (rg.id.startswith(MIRE_PREFIX) and abs(rg.center_x - room.center_x) < 1e-3
                    and abs(rg.center_y - room.center_y) < 1e-3 and SLIME_MATERIAL in spec.materials):
                return SLIME_MATERIAL
    return FLOOD_MATERIAL if FLOOD_MATERIAL in spec.materials else None


def corridor_water_line(cor: CorridorSpec, spec: ZoneSpec) -> Optional[float]:
    """The water line a corridor is flooded to (step 318, S-318-Req-1): the highest water
    line (``room_water_line``) of a room it opens into whose water stands over the
    corridor's floor at that door, else None. The room is then entered by water."""
    rooms = {r.id: r for r in spec.rooms}
    best = None
    for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
        room = rooms.get(rid)
        if room is None:
            continue
        level = room_water_line(room, spec)
        if level is None or (best is not None and level <= best):
            continue
        if any(e == end and floor < level for _c, e, *_rest, floor in _corridor_openings(room, spec, [cor])):
            best = level
    return best


def _below_level(tri, level: float):
    """The part of triangle ``tri`` ((x, y, z) corners) at or under ``level``: a polygon,
    its corners in order, cut on each edge from its lesser end so two faces sharing an edge
    get the same point; [] when none of it is under."""
    out = []
    n = len(tri)
    for i in range(n):
        p, q = tri[i], tri[(i + 1) % n]
        pin, qin = p[2] <= level, q[2] <= level
        if pin:
            out.append(p)
        if pin != qin:
            a, b = (p, q) if (p[0], p[1], p[2]) < (q[0], q[1], q[2]) else (q, p)
            t = (level - a[2]) / (b[2] - a[2])
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, level))
    return out


#: A lava pool's vent (step 246): its top this far over the room's floor, in H, so it shows
#: over the rim, but no more than ``VENT_OVER_MAX`` (u): under a player's waist, so it is no
#: wall where the pool reaches into a doorway's Throat; its base this share of the way from
#: the pool's middle to its far end.
VENT_OVER_H = 0.5
VENT_OVER_MAX = 2.5
VENT_OUT = 0.45
VENT_SIDES = 8
VENT_TOP_SHARE = 0.3        # the crater's radius over the base's
VENT_CRATER = 0.3           # the crater's sheet under the lip (u)
VENT_CRACK = 0.3            # the crack's share of its side's width
VENT_PROUD = 0.05           # the crack stands this far off the rock (u)


def _weld(c: float) -> float:
    """A coordinate's weld key, to 4 places: of its float32 (what the TER stores), so the
    last-place noise a saved spec's rounding takes off (an Outline's live vertex
    188.36825000000002, saved 188.36825) can't tip it across a rounding boundary and change
    the mesh a partial rebuild compares (step 318: a water pool welds its room's floor)."""
    return round(struct.unpack("<f", struct.pack("<f", c))[0], 4)


def _room_cuts(room: RoomSpec, spec: ZoneSpec) -> list:
    """``room``'s pools (``_room_lava``) and its floor cuts (step 328: a sunken floor, a pit),
    each a hole in its floor with sides down to a bed: a cut as a ``semantics.LavaPool`` of
    kind ``dry`` (no sheet), its rim its plan, its bed its depth under the floor."""
    from .room_features import CUT_KINDS
    from .semantics import LavaPool
    out = _room_lava(room, spec)
    for k, feat in enumerate(room.features):
        if feat.kind in CUT_KINDS and feat.height < 0:
            bed = room.floor_z + feat.height
            out.append(LavaPool(f"{feat.kind}_{k}", tuple(tuple(p) for p in feat.plan), bed, bed,
                                room.id, "dry", feat.kind))
    return out


def sunken_step_plans(feat, n: int) -> List[List[Tuple[float, float]]]:
    """The footprints of a sunken floor's ``n`` steps, highest first: inside its plan along
    its ``steps_side``, the first against the rim (step 328)."""
    xs, ys = [p[0] for p in feat.plan], [p[1] for p in feat.plan]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    side = feat.steps_side[:1]
    along_x = side in ("N", "S")
    mid = ((x0 + x1) if along_x else (y0 + y1)) / 2
    width = min(STEP_WIDTH, (x1 - x0 if along_x else y1 - y0) * 0.8)
    c0, c1 = mid - width / 2, mid + width / 2
    out = []
    for k in range(n):
        near, far = k * TREAD_DEPTH, (k + 1) * TREAD_DEPTH
        if side == "N":
            a0, a1 = y1 - far, y1 - near
        elif side == "S":
            a0, a1 = y0 + near, y0 + far
        elif side == "E":
            a0, a1 = x1 - far, x1 - near
        else:
            a0, a1 = x0 + near, x0 + far
        out.append([(c0, a0), (c1, a0), (c1, a1), (c0, a1)] if along_x
                   else [(a0, c0), (a1, c0), (a1, c1), (a0, c1)])
    return out


def cut_ramp_lane(feat, h: float):
    """A pit's ramp lane (step 328): ((its high end on the rim), (its low end), its width,
    the unit plan normal from its outer edge into the pit), along the pit's ``steps_side``
    (``"SW"``: the south side, high at the west end), the length of that side, ``RAMP_WIDTH_H``
    wide for a body ``h`` tall; None for a pit without one."""
    from .room_layouts import RAMP_WIDTH_H
    if len(feat.steps_side) != 2:
        return None
    xs, ys = [p[0] for p in feat.plan], [p[1] for p in feat.plan]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    lane, high = feat.steps_side
    if lane in ("N", "S"):
        y = y0 if lane == "S" else y1
        ends = ((x0, y), (x1, y)) if high == "W" else ((x1, y), (x0, y))
        normal = (0.0, 1.0) if lane == "S" else (0.0, -1.0)
        across = y1 - y0
    else:
        x = x0 if lane == "W" else x1
        ends = ((x, y0), (x, y1)) if high == "S" else ((x, y1), (x, y0))
        normal = (1.0, 0.0) if lane == "W" else (-1.0, 0.0)
        across = x1 - x0
    width = min(RAMP_WIDTH_H * h, across * 0.45)
    return ends[0], ends[1], width, normal


def _room_lava(room: RoomSpec, spec: ZoneSpec) -> list:
    """``room``'s pools (``semantics.lava_pools``), read from its regions: lava, and a flooded
    room's water pool (step 318)."""
    from .semantics import has_pools, lava_pools
    if not has_pools(spec):
        return []
    return [p for p in lava_pools(spec) if p.room == room.id]


#: A lavafall stands this far off the wall and the pit's side (u), this far over the floor,
#: and crosses the floor in pieces at most this long (u).
LAVAFALL_PROUD = 0.05
LAVAFALL_OVER = 0.1
LAVAFALL_STEP = 4.0


def _poly_area_2d(poly) -> float:
    return 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, list(poly[1:]) + [poly[0]])))


def _wall_runs(room: RoomSpec, spec: ZoneSpec) -> List[List[Tuple[Tuple[float, float], float, float]]]:
    """``room``'s walls with no door in them, each a run of (plan point, foot z, top z) along
    the wall: an Outline's wall loops cut at their doorways, else the Box's sides less their
    doors, in pieces at most ``LAVAFALL_STEP`` long."""
    (x0, y0, z0), (x1, y1, z1) = room.bounds
    extra = list(room.outline.extra_doors) if room.outline is not None else []
    doors = room_doors(room, spec) + extra
    planes = {"S": (1, y0), "N": (1, y1), "W": (0, x0), "E": (0, x1)}

    def in_door(a, b) -> bool:
        for side, c0, c1 in doors:
            axis, plane = planes[side]
            if abs(a[axis] - plane) > 0.01 or abs(b[axis] - plane) > 0.01:
                continue
            lo, hi = sorted((a[1 - axis], b[1 - axis]))
            if hi > c0 + 0.01 and lo < c1 - 0.01:
                return True
        return False

    runs = []
    o = room.outline
    if o is not None:
        for loop in o.wall_loops():
            n = len(loop)
            edges = [(loop[k], loop[(k + 1) % n]) for k in range(n)]
            doored = [in_door(o.verts[i], o.verts[j]) for i, j in edges]
            start = doored.index(True) + 1 if any(doored) else 0
            run = []
            for k in range(n):
                i, j = edges[(start + k) % n]
                if doored[(start + k) % n]:
                    if len(run) > 1:
                        runs.append(run)
                    run = []
                    continue
                if not run:
                    run.append((tuple(o.verts[i]), z0 + o.lift_at(i), z1 - o.drop_at(i)))
                run.append((tuple(o.verts[j]), z0 + o.lift_at(j), z1 - o.drop_at(j)))
            if len(run) > 1:
                runs.append(run)
        return runs
    corners = {"S": ((x0, y0), (x1, y0)), "E": ((x1, y0), (x1, y1)), "N": ((x1, y1), (x0, y1)),
               "W": ((x0, y1), (x0, y0))}
    for side, (a, b) in corners.items():
        length = math.dist(a, b)
        n = max(1, math.ceil(length / LAVAFALL_STEP))
        pts = [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
        run = []
        for p0, p1 in zip(pts, pts[1:]):
            if in_door(p0, p1):
                if len(run) > 1:
                    runs.append(run)
                run = []
                continue
            if not run:
                run.append((p0, z0, z1))
            run.append((p1, z0, z1))
        if len(run) > 1:
            runs.append(run)
    return runs


def _nearest_on_rim(rim, x: float, y: float) -> Tuple[float, float]:
    best, gap = None, None
    n = len(rim)
    for i in range(n):
        a, b = rim[i], rim[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ll = dx * dx + dy * dy
        t = 0.0 if ll < 1e-18 else max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / ll))
        q = (a[0] + t * dx, a[1] + t * dy)
        d = math.hypot(x - q[0], y - q[1])
        if gap is None or d < gap:
            best, gap = q, d
    return best


def lavafall_path(room: RoomSpec, spec: ZoneSpec, pool, h: float):
    """A forge pool's lavafall (``MeshBuilder._add_lavafall``): (its run along the wall, each
    (plan point, foot z, top z); the rim point each falls to), or None for a pool with none:
    not drawn at ``LAVAFALL_CHANCE``, or no doorless wall within ``LAVAFALL_REACH_H`` of
    its rim. Drawn from the pool's stem, so every reader agrees."""
    from .semantics import LAVAFALL_CHANCE, LAVAFALL_REACH_H, LAVAFALL_WIDTH_H
    if room.semantic_type != "forge":
        return None
    rng = random.Random(f"lavafall:{pool.stem}:{room.id}")
    if rng.random() >= LAVAFALL_CHANCE:
        return None
    width = rng.uniform(*LAVAFALL_WIDTH_H) * h
    rim = list(pool.rim)
    best = None
    for r, run in enumerate(_wall_runs(room, spec)):
        for k, (pt, _lo, _hi) in enumerate(run):
            q = _nearest_on_rim(rim, *pt)
            d = math.hypot(pt[0] - q[0], pt[1] - q[1])
            if d <= LAVAFALL_REACH_H * h and (best is None or d < best[0]):
                best = (d, r, k)
    if best is None:
        return None
    run = _wall_runs(room, spec)[best[1]]
    lo = hi = best[2]
    length = 0.0
    while length < width and (lo > 0 or hi < len(run) - 1):
        # Grow toward the nearer neighbour of the two ends, so the strip centres on the spot.
        step_lo = math.dist(run[lo - 1][0], run[lo][0]) if lo > 0 else math.inf
        step_hi = math.dist(run[hi][0], run[hi + 1][0]) if hi < len(run) - 1 else math.inf
        if step_lo <= step_hi:
            lo, length = lo - 1, length + step_lo
        else:
            hi, length = hi + 1, length + step_hi
    if length < LAVAFALL_WIDTH_H[0] * h:
        return None
    wall = run[lo:hi + 1]
    return wall, [_nearest_on_rim(rim, *w[0]) for w in wall]


def vent_plan(rim, h: float):
    """A pool's vent in plan: ``((x, y), base radius, crater radius)``, or None for a pool
    too small to hold one. It stands ``VENT_OUT`` of the way from the rim's middle to its
    farthest point, its base half the way to the rim and at most 0.8 H."""
    n = len(rim)
    cx = sum(p[0] for p in rim) / n
    cy = sum(p[1] for p in rim) / n
    far = max(rim, key=lambda p: (p[0] - cx) ** 2 + (p[1] - cy) ** 2)
    mx, my = cx + VENT_OUT * (far[0] - cx), cy + VENT_OUT * (far[1] - cy)
    d = min(_seg_dist(mx, my, rim[i], rim[(i + 1) % n]) for i in range(n))
    rb = min(0.5 * d, 0.8 * h)
    if rb < 1.0:
        return None
    return (mx, my), rb, VENT_TOP_SHARE * rb


def _seg_dist(px: float, py: float, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    ll = dx * dx + dy * dy
    t = 0.0 if ll < 1e-18 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / ll))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def _cut(p, q, a, b):
    """Where segment p-q crosses the line a-b, worked from the lesser end so the two faces
    sharing an edge get the same point."""
    if (q[0], q[1], q[2]) < (p[0], p[1], p[2]):
        p, q = q, p
    sp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    sq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
    t = sp / (sp - sq)
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


_CLIP_EPS = 1e-9


def _clip(poly, a, b, left: bool):
    """The convex ``poly`` ((x, y, z) corners) on one side of the line a-b: its left (the
    inside of a counter-clockwise rim) or its right."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        sp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        sq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
        if not left:
            sp, sq = -sp, -sq
        if sp >= -_CLIP_EPS:
            out.append(p)
        if (sp > _CLIP_EPS and sq < -_CLIP_EPS) or (sp < -_CLIP_EPS and sq > _CLIP_EPS):
            out.append(_cut(p, q, a, b))
    return out


def _plan_area(poly) -> float:
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                     for i in range(len(poly)))


def _less_convex(poly, rim) -> list:
    """The convex ``poly`` less the convex counter-clockwise ``rim``: convex pieces, each
    outside one rim edge and inside the ones before it."""
    out = []
    rest = list(poly)
    n = len(rim)
    for i in range(n):
        a, b = rim[i], rim[(i + 1) % n]
        piece = _clip(rest, a, b, left=False)
        if len(piece) >= 3 and _plan_area(piece) > 1e-6:
            out.append(piece)
        rest = _clip(rest, a, b, left=True)
        if len(rest) < 3 or _plan_area(rest) <= 1e-9:
            break
    return out


def _xing(p, q, a, b):
    """Where T's edge p-q crosses the rim edge a-b, as (point, t along p->q, s along a->b),
    worked from the edge's lesser end so the two triangles sharing it get the same point;
    None when they don't cross."""
    flip = (q[0], q[1], q[2]) < (p[0], p[1], p[2])
    u, v = (q, p) if flip else (p, q)
    dx, dy = v[0] - u[0], v[1] - u[1]
    ex, ey = b[0] - a[0], b[1] - a[1]
    den = dx * ey - dy * ex
    if abs(den) < 1e-12:
        return None
    t = ((a[0] - u[0]) * ey - (a[1] - u[1]) * ex) / den
    s = ((a[0] - u[0]) * dy - (a[1] - u[1]) * dx) / den
    if not (0.0 < t < 1.0 and 0.0 <= s < 1.0):
        return None
    pt = (u[0] + dx * t, u[1] + dy * t, u[2] + (v[2] - u[2]) * t)
    return pt, (1.0 - t if flip else t), s


def _fan_cut(out: Sequence[int], poly: Polygon) -> List[Polygon]:
    """Vertices ``out`` (a clipped face of ``poly``, in order) fanned into triangles, none with
    a corner twice (a band ``_edge_cut`` folded to nothing)."""
    pts = [v for k, v in enumerate(out) if v != out[k - 1]] if len(out) > 1 else list(out)
    return [Polygon(pts[0], pts[k], pts[k + 1], poly.material, poly.flags)
            for k in range(1, len(pts) - 1) if len({pts[0], pts[k], pts[k + 1]}) == 3]


def _side(a, b, p) -> float:
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def _plane_z(tri, x: float, y: float) -> float:
    (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = tri
    det = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
    if abs(det) < 1e-12:
        return z1
    w1 = ((y2 - y3) * (x - x3) + (x3 - x2) * (y - y3)) / det
    w2 = ((y3 - y1) * (x - x3) + (x1 - x3) * (y - y3)) / det
    return w1 * z1 + w2 * z2 + (1.0 - w1 - w2) * z3


def _ear_clip(loop) -> Optional[list]:
    """Triangles of the simple counter-clockwise polygon ``loop`` ((x, y, z) corners), every
    corner kept (a corner on a straight run is shared with a neighbour); None if it can't."""
    idx = list(range(len(loop)))
    out = []
    guard = 0
    while len(idx) > 3 and guard < 10 * len(loop) ** 2:
        guard += 1
        n = len(idx)
        for k in range(n):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % n]
            a, b, c = loop[i0], loop[i1], loop[i2]
            if _side(a, b, c) <= 1e-9:
                continue
            ok = True
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                p = loop[j]
                if _side(a, b, p) >= -1e-9 and _side(b, c, p) >= -1e-9 and _side(c, a, p) >= -1e-9:
                    ok = False
                    break
            if ok:
                out.append([a, b, c])
                idx.pop(k)
                break
        else:
            return None
    if len(idx) == 3:
        a, b, c = (loop[i] for i in idx)
        if _side(a, b, c) > 1e-9:
            out.append([a, b, c])
        elif abs(_side(a, b, c)) > 1e-9:
            return None
    return out


def _strictly_inside(pt, rim, eps: float = 1e-4) -> bool:
    """Whether plan point ``pt`` lies inside the convex counter-clockwise ``rim``, at least
    ``eps`` from each of its edges."""
    n = len(rim)
    for i in range(n):
        (ax, ay), (bx, by) = rim[i], rim[(i + 1) % n]
        run = math.hypot(bx - ax, by - ay)
        if run < 1e-12:
            continue
        if ((bx - ax) * (pt[1] - ay) - (by - ay) * (pt[0] - ax)) / run < eps:
            return False
    return True


def _tri_less_rim(tri, rim, shrunk: bool = False) -> list:
    """The floor triangle ``tri`` less the convex rim: triangles whose corners on ``tri``'s
    edges are only where the rim crosses them, so a neighbour sharing an edge (or a wall
    standing on it) meets them corner to corner. Falls back to ``_less_convex``."""
    n = len(rim)
    xs = [p[0] for p in tri]
    ys = [p[1] for p in tri]
    rx = [p[0] for p in rim]
    ry = [p[1] for p in rim]
    if max(xs) <= min(rx) or min(xs) >= max(rx) or max(ys) <= min(ry) or min(ys) >= max(ry):
        return [tri]
    inside = [all(_side(rim[i], rim[(i + 1) % n], v) > 1e-9 for i in range(n)) for v in tri]
    if all(inside):
        return []
    events = []         # around the triangle: ("v", k, point) or ("x", point, entering, u)
    crossings = 0
    for k in range(3):
        p, q = tri[k], tri[(k + 1) % 3]
        events.append(("v", k, p))
        hits = []
        for i in range(n):
            got = _xing(p, q, rim[i], rim[(i + 1) % n])
            if got is not None:
                pt, t, s = got
                entering = _side(rim[i], rim[(i + 1) % n], p) < 0
                hits.append((t, pt, entering, i + s))
        for t, pt, entering, u in sorted(hits):
            events.append(("x", pt, entering, u))
            crossings += 1
    if crossings == 0:
        cx, cy = sum(rx) / n, sum(ry) / n
        if all(_side(tri[k], tri[(k + 1) % 3], (cx, cy)) > 1e-9 for k in range(3)):
            # The pool inside the triangle: fanned from its middle, each part crossed.
            c = (cx, cy, _plane_z(tri, cx, cy))
            out = []
            for k in range(3):
                out += _tri_less_rim([c, tri[k], tri[(k + 1) % 3]], rim)
            return out
        return [tri]
    if crossings % 2:
        # An edge through a rim corner (a touch counted once): the rim a hair smaller.
        if shrunk:
            return _fan(_less_convex(tri, rim))
        cx, cy = sum(rx) / n, sum(ry) / n
        return _tri_less_rim(tri, [(cx + (x - cx) * (1 - 1e-7), cy + (y - cy) * (1 - 1e-7))
                                   for x, y in rim], shrunk=True)
    loops = []
    used = set()
    m = len(events)
    for start in range(m):
        if events[start][0] != "v" or events[start][1] in used or inside[events[start][1]]:
            continue
        loop = []
        e = start
        steps = 0
        while True:
            steps += 1
            if steps > 4 * m + 4 * n:
                return _fan(_less_convex(tri, rim))
            ev = events[e]
            if ev[0] == "v":
                used.add(ev[1])
                loop.append(ev[2])
                e = (e + 1) % m
            elif not ev[2]:                     # an exit met first: walk on
                loop.append(ev[1])
                e = (e + 1) % m
            else:
                # Entering: round the rim clockwise to the first exit met along the rim.
                loop.append(ev[1])
                ue = ev[3]
                exits = [j for j in range(m) if events[j][0] == "x" and not events[j][2]]
                if not exits:
                    return _fan(_less_convex(tri, rim))
                x = min(exits, key=lambda j: (ue - events[j][3]) % n)
                d = (ue - events[x][3]) % n
                ke = int(ue) % n
                for j in range(n):
                    kk = (ke - j) % n
                    if (ue - kk) % n >= d:
                        break
                    vx, vy = rim[kk]
                    loop.append((vx, vy, _plane_z(tri, vx, vy)))
                loop.append(events[x][1])
                e = (x + 1) % m
            if e == start:
                break
        loops.append(loop)
    out = []
    for loop in loops:
        # Drop repeats (a crossing at a rim corner).
        clean = []
        for p in loop:
            if not clean or abs(p[0] - clean[-1][0]) > 1e-9 or abs(p[1] - clean[-1][1]) > 1e-9:
                clean.append(p)
        if len(clean) > 1 and abs(clean[0][0] - clean[-1][0]) < 1e-9 and abs(clean[0][1] - clean[-1][1]) < 1e-9:
            clean.pop()
        if len(clean) < 3:
            continue
        tris = _ear_clip(clean)
        if tris is None:
            return _fan(_less_convex(tri, rim))
        out += tris
    return out


def _fan(polys) -> list:
    """Convex polygons as triangles fanned from their first corner."""
    return [[p[0], p[k], p[k + 1]] for p in polys for k in range(1, len(p) - 1)]


def _floor_z_at(tris, x: float, y: float) -> float:
    """The floor's height at a plan point, from the floor triangles it lies on."""
    best, gap = None, None
    for t in tris:
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = t
        det = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        if abs(det) < 1e-12:
            continue
        w1 = ((y2 - y3) * (x - x3) + (x3 - x2) * (y - y3)) / det
        w2 = ((y3 - y1) * (x - x3) + (x1 - x3) * (y - y3)) / det
        w3 = 1.0 - w1 - w2
        out = -min(w1, w2, w3)
        if gap is None or out < gap:
            best, gap = w1 * z1 + w2 * z2 + w3 * z3, out
            if out <= 1e-9:
                break
    return best if best is not None else 0.0


def build_mesh(spec: ZoneSpec) -> MeshBuilder:
    """Build a complete MeshBuilder from a ZoneSpec."""
    mb = MeshBuilder()

    # Ensure every referenced material exists (fallback to a default grey)
    _ensure_materials(spec)

    for room in spec.rooms:
        mb.add_room(room, spec)
    for cor in spec.corridors:
        mb.add_corridor(cor, spec)
    # A breach's host wall is broken once every corridor stands (S-336).
    for cor in spec.corridors:
        mb.add_breach_break(cor, spec)
    # Hidden walls last (step 329), so a build with none keeps its bytes.
    for cor in spec.corridors:
        if cor.hidden is not None:
            mb.add_hidden_wall(cor, spec)
    # The entryway's dead end (step 346), after them: a build without one keeps its bytes.
    for cor in spec.corridors:
        if getattr(cor, "entryway", ""):
            mb.add_end_wall(cor, spec)

    return mb


def dais_steps(height: float) -> int:
    """How many steps a dais this high needs: none within a riser, else enough that no riser
    passes ``RISER_CAP``."""
    return 0 if height <= RISER_CAP else int(math.ceil(height / RISER_CAP)) - 1


#: How far past a dais's ends its room's floor is read, to tell a stage that meets the walls
#: (``spans_walls``): a dais stands a wall margin (a cell at least) in from them.
STAGE_PROBE = 0.25


def spans_walls(feat, room: RoomSpec) -> bool:
    """Does the dais ``feat`` run wall to wall across its room, a stage (S-426-Req-2)? Read
    just past both ends of its steps side's run, at its middle: no floor there on either."""
    if feat.kind != "dais" or feat.steps_side not in ("N", "S", "E", "W"):
        return False
    xs, ys = [p[0] for p in feat.plan], [p[1] for p in feat.plan]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    e = STAGE_PROBE
    pts = ([(x0 - e, (y0 + y1) / 2), (x1 + e, (y0 + y1) / 2)] if feat.steps_side in ("N", "S")
           else [((x0 + x1) / 2, y0 - e), ((x0 + x1) / 2, y1 + e)])
    if room.outline is not None:
        import numpy as np
        return not bool(room.outline.contains(np.array(pts)).any())
    (bx0, by0, _), (bx1, by1, _) = room.bounds
    return not any(bx0 <= x <= bx1 and by0 <= y <= by1 for x, y in pts)


def step_plans(feat, n: int, across: bool = False) -> List[List[Tuple[float, float]]]:
    """The footprints of a dais's ``n`` steps, lowest first, outside its ``steps_side``: in its
    middle, ``STEP_WIDTH`` wide or most of its side; ``across``, a stage's, its whole front."""
    xs, ys = [p[0] for p in feat.plan], [p[1] for p in feat.plan]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    along_x = feat.steps_side in ("N", "S")
    mid = ((x0 + x1) if along_x else (y0 + y1)) / 2
    side = x1 - x0 if along_x else y1 - y0
    width = min(STEP_WIDTH, side * 0.8)
    if across:
        # A stage's front, where its plan meets the line on its steps side, wall to wall.
        front = {"N": y1, "S": y0, "E": x1, "W": x0}[feat.steps_side]
        on = [(p[0] if along_x else p[1]) for p in feat.plan
              if abs((p[1] if along_x else p[0]) - front) < 1e-6]
        if len(on) >= 2:
            mid, width = (min(on) + max(on)) / 2, max(on) - min(on)
    out = []
    for k in range(n):
        near, far = (n - 1 - k) * TREAD_DEPTH, (n - k) * TREAD_DEPTH
        if feat.steps_side == "N":
            a0, a1 = y1 + near, y1 + far
        elif feat.steps_side == "S":
            a0, a1 = y0 - far, y0 - near
        elif feat.steps_side == "E":
            a0, a1 = x1 + near, x1 + far
        else:
            a0, a1 = x0 - far, x0 - near
        c0, c1 = mid - width / 2, mid + width / 2
        out.append([(a0, c0), (a1, c0), (a1, c1), (a0, c1)] if not along_x
                   else [(c0, a0), (c1, a0), (c1, a1), (c0, a1)])
    return out


def _tri_normal(a, b, c):
    e1 = [b[k] - a[k] for k in range(3)]
    e2 = [c[k] - a[k] for k in range(3)]
    return (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])


class _RimStrip:
    """UVs (in world units) for a broken piece's face round its hole (``_add_broken_piece``):
    the strip of quads, corners front ``f0``, ``f1`` then rear ``r1``, ``r0``, laid flat as
    one unfolded sheet. The first triangle takes ``u`` along its front edge and ``v`` in from
    it; every later triangle is unfolded about the edge it shares with the one before, so
    each keeps the rock's true scale in its own plane and every shared edge lines up. Before
    step 435 ``u`` was the run along the front outline and ``v`` the wall's whole depth at
    both rear corners, stretched or squeezed as the face slanted between the front and rear
    outlines (up to 22% in seeds 1-40)."""

    def __init__(self):
        self.uv = {}
        self.last = ()

    def _unfold(self, p, q, x):
        """``x``'s UV, unfolded about edge p-q of triangle (p, q, x) in its winding order, so
        ``x`` lands on the far side of that edge from the triangle before."""
        n = _unit(_tri_normal(p, q, x))
        e = _unit([q[k] - p[k] for k in range(3)])
        w = _cross(n, e)
        (up, vp), (uq, vq) = self.uv[p], self.uv[q]
        d = math.hypot(uq - up, vq - vp)
        dx, dy = ((uq - up) / d, (vq - vp) / d) if d > 1e-9 else (1.0, 0.0)
        rel = [x[k] - p[k] for k in range(3)]
        a, b = _dot(rel, e), _dot(rel, w)
        return (up + a * dx - b * dy, vp + a * dy + b * dx)

    def _tri(self, tri):
        known = [p for p in tri if p in self.last]
        if len(known) < 2:   # the strip's first triangle (or one after a gap): front edge on v = 0
            self.uv = {tri[0]: (0.0, 0.0),
                       tri[1]: (math.sqrt(sum((tri[1][k] - tri[0][k]) ** 2 for k in range(3))), 0.0)}
            known = tri[:2]
        for i in range(3):
            if tri[i] not in known:
                self.uv[tri[i]] = self._unfold(tri[(i + 1) % 3], tri[(i + 2) % 3], tri[i])
        self.last = tuple(tri)
        return [self.uv[p] for p in tri]

    def add(self, quad):
        """UVs of ``quad``'s triangles (f0, f1, r1) and (f0, r1, r0), in that order. The
        second shares its f0-r0 edge with the quad before, so it is unfolded first."""
        f0, f1, r1, r0 = (tuple(p) for p in quad)
        if f0 in self.last and r0 in self.last:
            tri_b = self._tri([f0, r1, r0])
            tri_a = self._tri([f0, f1, r1])
        else:
            tri_a = self._tri([f0, f1, r1])
            tri_b = self._tri([f0, r1, r0])
            self.last = (f0, f1, r1)   # the next quad unfolds from this one's f1-r1 edge
        return tri_a, tri_b


def _unit(v):
    length = math.sqrt(sum(c * c for c in v))
    return [c / length for c in v] if length > 1e-12 else [0.0, 0.0, 0.0]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _dot(a, b) -> float:
    return sum(a[k] * b[k] for k in range(3))


def _two_anchor_runs(pts, start: float, end: float) -> List[float]:
    """A wall's texture run at each piece's first point, ``pts`` its plan points in order:
    counted on from ``start`` at the first point and back from ``end`` at the last, the two
    meeting at the sharpest fold between pieces (where a break can't show on a flat), so
    the wall starts and ends where the world puts it whatever its pieces' wobble (step 435).
    A wall with no fold (all its pieces in line) runs from ``start`` throughout."""
    n = len(pts) - 1
    lens = [math.dist(pts[i], pts[i + 1]) for i in range(n)]
    fold, best = n, 1e-6
    for i in range(1, n):
        if lens[i - 1] < 1e-9 or lens[i] < 1e-9:
            continue
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[i + 1]
        turn = 1.0 - ((bx - ax) * (cx - bx) + (by - ay) * (cy - by)) / (lens[i - 1] * lens[i])
        if turn > best:
            fold, best = i, turn
    out, run = [], start
    for i in range(fold):
        out.append(run)
        run += lens[i]
    back = [0.0] * (n - fold)
    run = end
    for i in range(n - 1, fold - 1, -1):
        run -= lens[i]
        back[i - fold] = run
    return out + back


def _start_run(p, q) -> float:
    """A wall's texture run at XY ``p`` that puts it world-aligned there (``add_quad``'s
    ``u``, ``-run * scale``) on a piece running from ``p`` toward ``q``: ``p``'s distance
    along that way (step 435)."""
    length = math.hypot(q[0] - p[0], q[1] - p[1])
    return (p[0] * (q[0] - p[0]) + p[1] * (q[1] - p[1])) / length if length > 1e-9 else 0.0


def _run_sign(p, q, n, run_p: float, run_q: float) -> float:
    """The sign that turns a curved wall's run (the distance along it) into its texture's
    ``u``, so ``u`` grows to the right of a viewer facing the face (normal ``n``), as
    ``add_quad``'s does: +1 when the run grows from XY ``p`` to ``q`` the way that viewer's
    right goes (step 435)."""
    right = (q[0] - p[0]) * -n[1] + (q[1] - p[1]) * n[0]
    return 1.0 if (right >= 0) == (run_q >= run_p) else -1.0


def _run_u(p, q, n, run_p: float, run_q: float) -> Tuple[float, float]:
    """A curved wall's ``u`` (world units) at XY ``p`` and ``q`` from its run there
    (:func:`_run_sign`)."""
    sign = _run_sign(p, q, n, run_p, run_q)
    return sign * run_p, sign * run_q


def _loop_runs(verts, loop: List[int]) -> List[float]:
    """The texture's run (world units) at the start of each edge of a wall loop (edge ``k``
    from ``loop[k]`` to ``loop[k + 1]``), counted on round the loop from its sharpest corner
    (the first, on a tie), so the one break, where the run closes, stands in a corner and
    not on a wall; it starts there world-aligned (``add_quad``'s ``u``: ``-u / scale`` is
    the corner's distance along its wall's way), so that wall lines up with any other on
    its plane (step 435: a loop that closed mid-wall left a seam on it)."""
    n = len(loop)
    pts = [verts[i] for i in loop]
    lengths = [math.hypot(pts[(k + 1) % n][0] - pts[k][0], pts[(k + 1) % n][1] - pts[k][1])
               for k in range(n)]
    best, at = -1.0, 0
    for k in range(n):
        l1, l2 = lengths[k - 1], lengths[k]
        if l1 < 1e-9 or l2 < 1e-9:
            continue
        (px, py), (qx, qy), (rx, ry) = pts[k - 1], pts[k], pts[(k + 1) % n]
        turn = 1.0 - ((qx - px) * (rx - qx) + (qy - py) * (ry - qy)) / (l1 * l2)
        if turn > best + 1e-9:
            best, at = turn, k
    (ax, ay), (bx, by) = pts[at], pts[(at + 1) % n]
    run = (ax * (bx - ax) + ay * (by - ay)) / (lengths[at] or 1.0)
    out = [0.0] * n
    for j in range(n):
        k = (at + j) % n
        out[k] = run
        run += lengths[k]
    return out


def _solid_ring(plan) -> List[Tuple[float, float]]:
    """A solid's outline as ``_add_solid`` builds it: long sides split to the era's edge, in
    the caps too, so there's no T-junction."""
    pts = []
    for a, b in zip(plan, list(plan[1:]) + list(plan[:1])):
        pieces = max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / WALL_ROW))
        pts += [(a[0] + (b[0] - a[0]) * k / pieces, a[1] + (b[1] - a[1]) * k / pieces) for k in range(pieces)]
    return pts


def _shows_top(feat, room: RoomSpec) -> bool:
    """A Feature whose top stands in the room, under its ceiling, and isn't floor (a dais's
    is): a plinth, a boulder, a short pillar. Its top draws from above (step 43)."""
    return feat.kind != "dais" and 0.0 < feat.height < room.height


def feature_tops(spec: ZoneSpec) -> List[Tuple[float, List[Tuple[float, float]]]]:
    """Each shown Feature top in ``spec``: its height and its corners (the centre first),
    as ``_add_solid`` places them."""
    out = []
    for room in spec.rooms:
        for feat in room.features:
            if _shows_top(feat, room):
                pts = _solid_ring(feat.plan)
                cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
                out.append((room.floor_z + feat.height, [(cx, cy)] + pts))
    return out


def feature_top_faces(tri, up, spec: ZoneSpec):
    """(M,) bool: which of the triangles ``tri`` ((M, 3, 3), ``up`` (M,) bool where one faces
    up) are a shown Feature top of ``spec`` (step 43). Such a top draws, but it isn't floor:
    the walk gate, the room context and decor read it as they read the down-facing lid
    under it, so they leave it out. A face is one when it faces up and all three of its
    corners are that top's corners, compared as the TER stores them (float32), so a parsed
    ``.eqg`` and the builder's own mesh read alike."""
    import numpy as np
    tri = np.asarray(tri, dtype=np.float64).reshape(-1, 3, 3)
    out = np.zeros(len(tri), bool)
    tops = feature_tops(spec)
    if not tops or not len(tri):
        return out
    f32 = np.float32
    keys = {(float(f32(x)), float(f32(y)), float(f32(z))) for z, pts in tops for x, y in pts}
    zs = np.array(sorted({k[2] for k in keys}), dtype=np.float32)
    t32 = tri.astype(np.float32)
    cand = np.asarray(up, bool) & np.isin(t32[:, :, 2], zs).all(axis=1)
    for i in np.nonzero(cand)[0]:
        out[i] = all((float(x), float(y), float(z)) in keys for x, y, z in t32[i])
    return out


def room_doors(room: RoomSpec, spec: ZoneSpec,
               extra_doors: Optional[Dict[str, List[Tuple[float, float, float]]]] = None):
    """Each door on ``room``'s walls as (side, c0, c1), merged where they overlap,
    the form ``outline.draw_outline`` takes. A raced door is cut its race's width
    (``door_flares``, S-406-Req-1), so the room's Outline is drawn round the doorway."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    extents = {"S": (x0, x1), "N": (x0, x1), "W": (y0, y1), "E": (y0, y1)}
    openings = _corridor_openings(room, spec)
    flares = door_flares(room, spec, openings)
    doors: Dict[str, List[Tuple[float, float, float]]] = {}
    for cor, end, side, c0, c1, top, _floor in openings:
        lo, hi = flares.get((cor.id, end), (0.0, 0.0))
        doors.setdefault(side, []).append((c0 - lo, c1 + hi, top))
    for side, cuts in (extra_doors or {}).items():
        doors.setdefault(side, []).extend(cuts)
    return [(side, c0, c1) for side in sorted(doors)
            for c0, c1, _top in _merge_openings(doors[side], *extents[side])]


def _door_openings(room: RoomSpec, spec: ZoneSpec
                   ) -> Dict[str, List[Tuple[float, float, float]]]:
    """Where each corridor attached to *room* passes through its walls.

    Returns {side: [(c0, c1, top), ...]}: the corridor's end leg spans c0..c1
    along that wall (its own width, centred on the leg's cross coordinate as
    `_add_straight_leg` builds it) and its ceiling meets the wall plane at
    `top`. The ceiling of a ramp or staircase is linear along the leg, so it is
    interpolated at the wall plane; a lintel from there up stays clear of it.
    Only sides listed in room.open_walls are reported.
    """
    out: Dict[str, List[Tuple[float, float, float]]] = {}
    for _cor, _end, side, c0, c1, top, _floor in _corridor_openings(room, spec):
        out.setdefault(side, []).append((c0, c1, top))
    return out


def drop_end(cor: CorridorSpec, rooms) -> Optional[str]:
    """The end (``"from"`` or ``"to"``) at which a drop corridor (``CorridorSpec.drop``,
    district races step 31) enters its LOWER room partway up the wall: the room with the lower
    ``floor_z``, the ``to`` end on equal floors (``layout.drop_arc``'s rule). None for a
    corridor with no drop, or one whose rooms aren't in ``rooms`` (id -> room)."""
    if not getattr(cor, "drop", 0) or cor.from_room not in rooms or cor.to_room not in rooms:
        return None
    return "to" if rooms[cor.from_room].floor_z >= rooms[cor.to_room].floor_z else "from"


def _corridor_ends(cor: CorridorSpec):
    """``cor``'s two doors as ``(end, room id, its floor material there)``: past a Seam the
    to-end's floor is the Seam's (a stair or bridge has none: ``MeshBuilder._seam``)."""
    t = cor.transition
    seam = t is not None and bool(t.floor_material) and cor.steps == 0 and not cor.bridge
    return (("from", cor.from_room, cor.floor_material),
            ("to", cor.to_room, t.floor_material if seam else cor.floor_material))


def corridor_grids(cor: CorridorSpec, spec: ZoneSpec, grids) -> Dict[str, Tuple[str, Tuple[float, float]]]:
    """The tile grid a built corridor's floor runs on, per floor material (S-296):
    ``{material: (room id, origin)}``, the room at its door whose floor is that material
    and whose grid is in *grids* (``covered.floor_grids``); the from-room's wins where both
    are. A material no such room has keeps the world's grid (not listed)."""
    if not grids:
        return {}
    rooms = {r.id: r for r in spec.rooms}
    chosen: Dict[str, Tuple[str, Tuple[float, float]]] = {}
    for _end, rid, mat in _corridor_ends(cor):
        room = rooms.get(rid)
        if room is not None and room.floor_material == mat and rid in grids:
            chosen.setdefault(mat, (rid, grids[rid]))
    return chosen


def sill_ends(cor: CorridorSpec, spec: ZoneSpec, grids) -> List[Tuple[str, str, str]]:
    """The doors of ``cor`` where its floor's tile grid jumps (S-301): ``(end, room id,
    material)`` where the corridor's floor there is its built room's floor material, but runs
    on another room's grid (``corridor_grids``) whose lines don't meet the room's own across
    the door line (to a hundredth of a unit). Step 296 left these on a corridor whose two
    rooms share its floor material: one grid a corridor meets its from-door only."""
    from .covered import tile_of
    chosen = corridor_grids(cor, spec, grids)
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for end, rid, mat in _corridor_ends(cor):
        room = rooms.get(rid)
        if room is None or room.floor_material != mat or rid not in grids or mat not in chosen:
            continue
        other, origin = chosen[mat]
        if other == rid:
            continue
        tile = tile_of(spec, mat)
        off = [abs(a - b) % tile for a, b in zip(origin, grids[rid])]
        if any(min(o, tile - o) > 0.01 for o in off):
            out.append((end, rid, mat))
    return out


def sill_material(room: RoomSpec, cor: CorridorSpec, spec: ZoneSpec) -> Optional[str]:
    """What a door sill into ``room`` is laid in (S-301): the room's wall stone carried across
    its doorway (the stone its wall stands on, where it has one), else the corridor's, else the dressed wall of the floor's own set
    (``<set>_floor`` to ``<set>_wall``: a laid floor in a room dug from rock), the first of
    them that is a built material other than the floor's; None if none is. The first two are
    in the spec; the set's wall may not be (no room of the set has dressed walls), and
    ``register_sill`` adds it. A built sill on a built floor cuts hard on both edges (LESSONS,
    blend by material) and is no floor seam (``analyzer.floor_seams`` judges built against
    natural only)."""
    from .textures.library import kind
    floor = room.floor_material or ""
    dressed = floor[:-len("_floor")] + "_wall" if floor.endswith("_floor") else ""
    # A wall dressed over a base (an ossuary's bones over the tomb's stone) has its sill in the
    # base's stone, as its door frame is: bones or skulls are no floor to walk on.
    for name in (getattr(room, "wall_base", "") or "", room.wall_material, cor.wall_material, dressed):
        if (name and name != floor and (name in spec.materials or name == dressed)
                and kind(name, "wall") == "built"):
            return name
    return None


#: A hidden wall's material is its room's wall material under this prefix (step 329): the
#: format gate lets a passable face carry it (``rof2check.collision_policy``), and the builder
#: packs it as the wall's own picture.
HIDDEN_PREFIX = "hidden_"
#: A hidden wall's two planes stand this far apart (u): Lower Guk's slabs (S-325 survey).
HIDDEN_DEPTH = 2.0
#: Its corridor-side plane reaches this share of HIDDEN_DEPTH past the doorway up and down: a
#: ramp's floor and ceiling slope from the wall plane at most this steeply (``max_grade``).
HIDDEN_GRADE = 0.5


def hidden_material(room: RoomSpec) -> str:
    """The material a hidden wall in ``room``'s wall takes: ``hidden_<its wall material>``."""
    return HIDDEN_PREFIX + room.wall_material


def register_hidden(room: RoomSpec, spec: ZoneSpec) -> MaterialSpec:
    """``spec.materials[hidden_material(room)]``, added when it isn't there at the shader,
    colour, description and texel density of ``room``'s wall, as ``register_sill`` adds a sill;
    the builder draws it as the wall's own texture (``ZoneBuilder.build``)."""
    name = hidden_material(room)
    m = spec.materials.get(name)
    if m is None:
        wall = spec.materials[room.wall_material]
        m = spec.add_material(name, f"{name}.dds", shader=wall.shader, color=wall.color,
                              description=wall.description)
        m.texel_density = wall.texel_density
    return m


#: Hidden-wall places that are a back door into a room (step 340): a loop shortcut, a second
#: way to the climax. The user, on step 329: "if it's a backdoor into the room it should be
#: disguised on both ends of the corridor". A secret room's, a District link's and a drop's
#: panel stays at its one end.
HIDDEN_BACK_DOORS = ("shortcut", "climax")


def hidden_ends(cor) -> Tuple[str, ...]:
    """The doorways of ``cor`` its hidden wall fills (step 340): both (``"from"``, ``"to"``)
    for a back door (``HIDDEN_BACK_DOORS``), else its ``end`` alone; none without one."""
    h = getattr(cor, "hidden", None)
    if h is None:
        return ()
    if h.place in HIDDEN_BACK_DOORS:
        return ("from", "to")
    return (h.end,)


def hidden_door(cor: CorridorSpec, spec: ZoneSpec, end: Optional[str] = None):
    """A hidden wall's doorway (``CorridorSpec.hidden``): ``(room, side, c0, c1, floor, top)``,
    the doorway of ``cor`` at ``end`` (default its ``hidden.end``) in that room's wall as
    ``_corridor_openings`` reads it, or None (no panel, a room the spec lacks, or a doorway on
    no open wall)."""
    h = cor.hidden
    if h is None:
        return None
    end = end or h.end
    rid = cor.from_room if end == "from" else cor.to_room
    room = next((r for r in spec.rooms if r.id == rid), None)
    if room is None:
        return None
    for c, e, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
        if c is cor and e == end:
            return room, side, c0, c1, floor, top
    return None


def hidden_line(cor: CorridorSpec, spec: ZoneSpec, end: Optional[str] = None):
    """A hidden wall's line across its doorway at ``end`` (default its ``hidden.end``), in
    plan, on its room's wall plane: ``((x0, y0), (x1, y1), floor, top)``, or None
    (``hidden_door``)."""
    door = hidden_door(cor, spec, end)
    if door is None:
        return None
    room, side, c0, c1, floor, top = door
    (x0, y0, _), (x1, y1, _) = room.bounds
    plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
    if side in ("E", "W"):
        return (plane, c0), (plane, c1), floor, top
    return (c0, plane), (c1, plane), floor, top


def hidden_records(spec: ZoneSpec) -> List[dict]:
    """The sidecar's ``hidden_walls`` (step 329): one advisory record per panel, in corridor
    order then ``hidden_ends`` order (a back door's two, step 340): its corridor, the room whose
    wall it stands in and its ``end`` there, the wall's ``way`` and ``place``, its doorway
    ``rect`` (``[x0, y0, z0, x1, y1, z1]``, flat in its wall plane) and, for a one-way one,
    ``from``/``to``: the way the corridor is walked (a drop's, down; else from the corridor's
    other room into its ``hidden.end`` room's, ``layout.panel_arc``), the same on both of a
    back door's panels. A secret room's panel is also an advisory gate of kind ``hidden`` (the
    S-325 design section 3): ``gate`` and ``behind``, the room it hides, which holds no key,
    climax or zone line."""
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for cor in spec.corridors:
        h = cor.hidden
        for end in hidden_ends(cor):
            line = hidden_line(cor, spec, end)
            if line is None:
                continue
            (ax, ay), (bx, by), floor, top = line
            rid = cor.from_room if end == "from" else cor.to_room
            mine = cor.from_room if h.end == "from" else cor.to_room
            other = cor.to_room if h.end == "from" else cor.from_room
            rec = {"corridor": cor.id, "room": rid, "end": end, "way": h.way, "place": h.place,
                   "rect": [round(min(ax, bx), 3), round(min(ay, by), 3), round(floor, 3),
                            round(max(ax, bx), 3), round(max(ay, by), 3), round(top, 3)]}
            if h.way == "one_way":
                if getattr(cor, "drop", 0):
                    lower = drop_end(cor, rooms)
                    down = cor.to_room if lower == "to" else cor.from_room
                    rec["from"], rec["to"] = (other if down == mine else mine), down
                else:
                    rec["from"], rec["to"] = other, mine
            if h.place == "secret":
                rec["gate"], rec["behind"] = "hidden", [other]
            out.append(rec)
    return out


def register_sill(name: str, room: RoomSpec, spec: ZoneSpec) -> MaterialSpec:
    """``spec.materials[name]``, a sill material (``sill_material``), added when it isn't
    there at the shader, colour and texel density of ``room``'s wall (a set's rock wall and
    its dressed wall share them), as ``covered.register_covers`` adds a covered floor."""
    m = spec.materials.get(name)
    if m is None:
        wall = spec.materials[room.wall_material]
        m = spec.add_material(name, f"{name}.dds", shader=wall.shader, color=wall.color,
                              description=f"dressed stone of {wall.description or room.wall_material}")
        m.texel_density = wall.texel_density
    return m


def door_sills(room: RoomSpec, spec: ZoneSpec) -> Dict[str, List[Tuple[float, float, float]]]:
    """The doors on ``room``'s walls that a drop corridor enters it by (``drop_end``):
    ``{side: [(c0, c1, sill)]}``, ``sill`` the corridor's floor at the wall plane. The wall
    from the room's floor up to the sill stays (``add_room``, ``add_outline_room``), so the
    opening is a ledge the player drops from and can't climb back to. Empty for every room no
    drop enters."""
    if not any(getattr(c, "drop", 0) for c in spec.corridors):
        return {}
    rooms = {r.id: r for r in spec.rooms}
    out: Dict[str, List[Tuple[float, float, float]]] = {}
    for cor, end, side, c0, c1, _top, floor in _corridor_openings(room, spec):
        if drop_end(cor, rooms) == end and floor > room.floor_z:
            out.setdefault(side, []).append((c0, c1, floor))
    return out


def _strip_crossing(line, hw: float, first: bool, axis: int, plane: float):
    """Where the strip ``hw`` either side of ``line`` (``routing.strip_corners``) crosses a
    wall plane on its first run (``first``) or its last: (lesser, greater) along the wall, or
    None when it doesn't (or folds)."""
    corners = strip_corners(line, hw)
    if corners is None:
        return None
    j = 0 if first else len(corners) - 2
    cuts = []
    for a, b in ((corners[j][0], corners[j + 1][0]), (corners[j][1], corners[j + 1][1])):
        if abs(b[axis] - a[axis]) < 1e-9:
            return None
        t = (plane - a[axis]) / (b[axis] - a[axis])
        if not 0.0 <= t <= 1.0:
            return None
        cuts.append(a[1 - axis] + (b[1 - axis] - a[1 - axis]) * t)
    return min(cuts), max(cuts)


def door_at(doors, p, q):
    """``(axis, plane)`` of the door in ``doors`` (``MeshBuilder._door_planes``) whose room
    ``p`` (a line's end, (x, y)) stands inside, past the wall plane by at most
    ``DOOR_TRIM_REACH`` and within the opening, while ``q`` (the line's next point) lies
    outside; else None."""
    for axis, plane, inward, c0, c1, _floor, fits in doors:
        if not fits or not c0 - DOOR_TRIM_EPS <= p[1 - axis] <= c1 + DOOR_TRIM_EPS:
            continue
        if DOOR_TRIM_EPS < inward * (p[axis] - plane) <= DOOR_TRIM_REACH and                 inward * (q[axis] - plane) < -DOOR_TRIM_EPS:
            return axis, plane
    return None


def door_runout(doors, axis: int, cross: float, end: float, other: float) -> Optional[float]:
    """The wall plane a leg's end at ``end`` (along ``axis``; the leg runs on to ``other``,
    its centre line at ``cross``) stands inside a door of ``doors`` past (``door_at``); None
    when it ends at no door."""
    p, q = ((end, cross), (other, cross)) if axis == 0 else ((cross, end), (cross, other))
    door = door_at(doors, p, q)
    return None if door is None or door[0] != axis else door[1]


def slope_share(doors, along_x: bool, ends) -> Tuple[float, float]:
    """Where a rising leg's slope runs, as shares of the leg from ``ends[0]`` to ``ends[1]``
    (a leg runs on its first end's line): from the wall plane of a door its first end
    stands inside to the plane of one its second end does (step 256), else the ends (0, 1).
    The floor is flat outside."""
    axis = 0 if along_x else 1
    (x0, y0), (x1, y1) = ends
    u0, u1 = (x0, x1) if along_x else (y0, y1)
    cross = y0 if along_x else x0
    if abs(u1 - u0) < 1e-9:
        return 0.0, 1.0
    pa = door_runout(doors, axis, cross, u0, u1)
    pb = door_runout(doors, axis, cross, u1, u0)
    fa = 0.0 if pa is None else (pa - u0) / (u1 - u0)
    fb = 1.0 if pb is None else (pb - u0) / (u1 - u0)
    return (fa, fb) if fb - fa > 1e-6 else (0.0, 1.0)


def slope_z(z0: float, z1: float, share: Tuple[float, float], t: float) -> float:
    """A leg's floor ``t`` of the way along it, rising from ``z0`` to ``z1`` over ``share``
    (``slope_share``) and flat outside it."""
    fa, fb = share
    return z0 + (z1 - z0) * min(max((t - fa) / (fb - fa), 0.0), 1.0)


def _corridor_openings(room: RoomSpec, spec: ZoneSpec, corridors=None):
    """Each corridor end on ``room``'s open walls, as ``_door_openings`` reads it:
    ``(corridor, "from" or "to", side, c0, c1, top, floor)``, ``floor`` the corridor's floor
    height at the wall plane. ``corridors`` limits it to those (all of the spec's by default)."""
    rooms = {r.id: r for r in spec.rooms}
    (x0, y0, _), (x1, y1, _) = room.bounds
    out = []
    for cor in (spec.corridors if corridors is None else corridors):
        ends = []
        if cor.from_room == room.id:
            ends.append("from")
        if cor.to_room == room.id:
            ends.append("to")
        if not ends:
            continue
        route = corridor_route(cor, rooms)
        wps = list(route.waypoints)
        zs, _ = MeshBuilder._waypoint_zs(
            wps, None if route.carry < 0 else route.carry,
            cor.from_z, cor.to_z)
        hw = cor.width / 2
        # The line the mesh builds a plain corridor along (``add_corridor``'s ``path``).
        line = built_line(cor, rooms, tunnel_for(cor, spec)) \
            if cor.steps == 0 and not cor.bridge else []
        line = line if len(line) >= 2 else None
        for end in ends:
            k = 0 if end == "from" else len(wps) - 2
            along_x = route.axes[k]
            # The leg as built: its bend end stops at the bend square. When the
            # squares swallow the whole leg, the floor there is the bend's.
            built = MeshBuilder._leg_ends(wps, k, hw, zs)
            if built is None:
                zb_end = zs[k + 1] if end == "from" else zs[k]
                built, zs_k = (wps[k], wps[k + 1]), (zb_end, zb_end)
            else:
                zs_k = (zs[k], zs[k + 1])
            (ax, ay), (bx, by) = built
            ex, ey = wps[0] if end == "from" else wps[-1]
            if along_x:
                side = "E" if ex >= room.center_x else "W"
                plane, pa, pb, cross = (x1 if side == "E" else x0), ax, bx, ay
            else:
                side = "N" if ey >= room.center_y else "S"
                plane, pa, pb, cross = (y1 if side == "N" else y0), ay, by, ax
            if side not in room.open_walls:
                continue
            za, zb = zs_k
            if abs(pb - pa) > 1e-9:
                t = min(1.0, max(0.0, (plane - pa) / (pb - pa)))
            else:
                t = 0.0
            floor = za + (zb - za) * t
            if cor.steps >= 0:
                # A ramp, rough or winding leg, or a Bridge's (step 260), is flat from its door
                # point to the wall plane and starts its slope there (step 256): the door's
                # floor is the end's.
                floor = cor.from_z if end == "from" else cor.to_z
            top = floor + cor.height
            half = hw
            heading = route.heading[0 if end == "from" else 1]
            cuts = None
            if line is not None:
                # A plain corridor built along one line (a route line, an angled one's entry
                # line) is cut where its strip crosses the wall plane, as built (step 263):
                # the line needn't end on the route leg's line, nor at its planned heading.
                cuts = _strip_crossing(line, hw, end == "from", 0 if along_x else 1, plane)
            if cuts is not None:
                out.append((cor, end, side, cuts[0], cuts[1], top, floor))
                continue
            if heading:
                # An angled run-out (``CorridorSpec.entry``, random placement task 10): the
                # strip meets the wall plane wider, 2 hw / cos, and shifted along the wall by
                # the inset times the tangent, as the run-out leans.
                px, py = wps[0] if end == "from" else wps[-1]
                qx, qy = wps[1] if end == "from" else wps[-2]
                (nx, ny), c, s_ = _unit_xy(qx - px, qy - py), math.cos(heading), math.sin(heading)
                ux, uy = nx * c - ny * s_, nx * s_ + ny * c
                if along_x:
                    cross = py + uy * (plane - px) / ux
                else:
                    cross = px + ux * (plane - py) / uy
                half = hw / c
            out.append((cor, end, side, cross - half, cross + half, top, floor))
    return out


#: A rough passage's mouth, dug out of its room's wall (S-392-Req-1; the user at 387: "looks
#: like an incursion and not a a wall that was dug out"): at a door the passage's walls stand
#: ``MOUTH_SPLAY`` (u) farther out along the wall each side and its head ``MOUTH_HEAD`` higher,
#: and come back to the passage's own over ``MOUTH_DEPTH`` (u) into it, so the room's wall
#: turns into the passage's through a slant (about 32 to 58 degrees, each jamb its own draw)
#: instead of a square cut. A splay stays ``MOUTH_CLEAR`` (u) inside the door's collar, off the
#: wall's ends, off the room's ceiling, and half the way to another door on the wall.
MOUTH_SPLAY = (2.5, 4.0)
MOUTH_DEPTH = (2.5, 4.0)
MOUTH_HEAD = (1.5, 3.0)
MOUTH_CLEAR = 1.0
MOUTH_LEAST = 0.5       # a splay narrower than this (u) is left square


def _plain_door(cor: CorridorSpec, end: str) -> bool:
    """Whether ``cor``'s door at its ``end`` is a plain passage's: not a frame's or breach's, a
    stair's (a ladder's in its well too), a Bridge's, a drop's, a shaft's, a pit's, a hidden
    door's or an entryway's. A ladder up a ramp's leg (``ladders.leg_site``) keeps a plain passage's door:
    the room's Outline is drawn before the ladders are chosen, round the door as a plain
    passage's (``room_doors``), so its wall must be cut the same (S-411: froglok seeds 65 and
    72, a raced door's flare in the Outline and not in the wall, which stood across it)."""
    t = cor.transition
    if t is not None and t.form in ("frame", "breach"):
        return False
    return not (cor.steps != 0 or cor.bridge or getattr(cor, "shaft", False) or getattr(cor, "pit", False)
                or getattr(cor, "drop", 0) or cor.hidden is not None
                or getattr(cor, "entryway", ""))


def mouth_rough(cor: CorridorSpec, end: str) -> float:
    """How broken ``cor``'s look is at its ``end``'s door, for a mouth (``room_mouths``): its
    ``rough``, past a Seam the Seam's; 0 for a corridor whose door is anything but a plain
    passage's (``_plain_door``)."""
    if not _plain_door(cor, end):
        return 0.0
    t = cor.transition
    if end == "to" and t is not None and t.floor_material:
        return t.rough
    return cor.rough


#: A raced door's splay (``door_flare``) is drawn this share either way of its race's, each
#: jamb its own draw, so a race's doorways vary a little about its width.
FLARE_JITTER = 0.15


def door_flare(room: RoomSpec, spec: ZoneSpec, cor: CorridorSpec) -> Optional[float]:
    """How far (u) each jamb of ``cor``'s door on ``room``'s wall stands out past the corridor's
    own edge, for the doorway to be its race's width (S-406-Req-1, ``semantics.DOOR_WIDTH_H``):
    half the race's width less the corridor's. None for a room whose race has no row."""
    from .semantics import body_height, door_width_h, room_race
    race = room_race(spec, room)
    w = door_width_h(race)
    if w is None:
        return None
    return max(0.0, (w * body_height(race) - cor.width) / 2)


def _mouth_draws(room: RoomSpec, spec: ZoneSpec, openings=None):
    """Each passage's mouth on ``room``'s walls as drawn before the room's Outline is read:
    (corridor, end, side, c0, c1, top, floor, lo, hi, depth, head, flared). A rough passage's
    door in a room whose race has no doorway width splays by ``MOUTH_SPLAY`` (S-392-Req-1),
    capped by the door's collar later (``room_mouths``); any plain passage's door in a room
    whose race has one splays to that width (``door_flare``, S-406-Req-1, ``flared``), capped
    here by the wall's ends and its other doors only, since the room's door is cut that wide
    (``room_doors``) and its Outline drawn round it."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    if openings is None:
        openings = _corridor_openings(room, spec)
    out = []
    for cor, end, side, c0, c1, top, floor in openings:
        flare = door_flare(room, spec, cor) if _plain_door(cor, end) else None
        if flare is None and mouth_rough(cor, end) <= 0:
            continue
        if abs(floor - room.floor_z) > 0.01:
            continue
        # Only a passage whose end stands in the door (``_wall_point``'s inset) ends square there
        # to splay; one ending on the wall plane (a hand-built spec's) stays as it is.
        px, py = (cor.from_x, cor.from_y) if end == "from" else (cor.to_x, cor.to_y)
        plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
        inward = -1.0 if side in "EN" else 1.0
        if inward * ((px, py)[0 if side in "EW" else 1] - plane) <= DOOR_TRIM_EPS:
            continue
        others = [(o[3], o[4]) for o in openings if o[2] == side and not (o[0] is cor and o[1] == end)]
        if any(b > c0 - 1e-6 and a < c1 + 1e-6 for a, b in others):
            continue
        lo_wall, hi_wall = (x0, x1) if side in "NS" else (y0, y1)
        rng = random.Random(f"mouth:{cor.id}:{end}:{c0:.2f}")
        if flare is None:
            lo, hi = rng.uniform(*MOUTH_SPLAY), rng.uniform(*MOUTH_SPLAY)
            depth, head = rng.uniform(*MOUTH_DEPTH), rng.uniform(*MOUTH_HEAD)
        else:
            lo = flare * rng.uniform(1 - FLARE_JITTER, 1 + FLARE_JITTER)
            hi = flare * rng.uniform(1 - FLARE_JITTER, 1 + FLARE_JITTER)
            # Deeper for a wider splay, so its jambs keep today's slant (about 32 to 58 degrees).
            depth = rng.uniform(*MOUTH_DEPTH) * max(1.0, (lo + hi) / sum(MOUTH_SPLAY))
            head = rng.uniform(*MOUTH_HEAD)
        # A transition (a seam, a frame) standing in the splay's run would meet a square
        # section there; that door keeps its square mouth.
        t = cor.transition
        if t is not None and inward * ((t.x, t.y)[0 if side in "EW" else 1] - plane) < depth + 2 * MOUTH_CLEAR:
            continue
        below = max([b for a, b in others if b <= c0] + [lo_wall - 2 * MOUTH_CLEAR])
        above = min([a for a, b in others if a >= c1] + [hi_wall + 2 * MOUTH_CLEAR])
        # A raced door's cut keeps step 391's share of its wall to the corner.
        margin = MOUTH_CLEAR if flare is None else max(MOUTH_CLEAR, _corner_margin(hi_wall - lo_wall))
        lo = min(lo, (c0 - below) / 2 - MOUTH_CLEAR / 2, c0 - lo_wall - margin)
        hi = min(hi, (above - c1) / 2 - MOUTH_CLEAR / 2, hi_wall - c1 - margin)
        if flare is not None:
            # The cut's ends on the Outline's vertex grid (``outline.PLACES``), so the room's
            # wall and floor edges meet the splay's at one point.
            lo, hi = c0 - _on_grid(c0 - lo), _on_grid(c1 + hi) - c1
            lo, hi = (v if v >= MOUTH_LEAST else 0.0 for v in (lo, hi))
        out.append((cor, end, side, c0, c1, top, floor, lo, hi, depth, head, flare is not None))
    return out


def door_flares(room: RoomSpec, spec: ZoneSpec, openings=None) -> Dict[Tuple[str, str], Tuple[float, float]]:
    """Each raced door's splay on ``room``'s walls (``_mouth_draws``' flared ones): (corridor id,
    end) -> (lo, hi), how far past the corridor's edges the room's door is cut. Empty in a
    room whose race has no doorway width (``semantics.DOOR_WIDTH_H``)."""
    return {(cor.id, end): (lo, hi)
            for cor, end, _s, _c0, _c1, _t, _f, lo, hi, _d, _h, flared in _mouth_draws(room, spec, openings)
            if flared and (lo > 0 or hi > 0)}


def room_mouths(room: RoomSpec, spec: ZoneSpec) -> Dict[Tuple[str, str], Tuple[float, ...]]:
    """Each passage's mouth on ``room``'s walls (S-392-Req-1, ``MOUTH_SPLAY``; S-406-Req-1,
    ``door_flare``): (corridor id, end) -> ``(lo, hi, depth, head)``, how far its walls stand
    out along the wall past the door's low and high ends, how deep they come back, and how far
    its head stands over the door's top. Drawn per door from its own seed (``_mouth_draws``),
    so the room's walls and the passage agree. A door shared with another, raised off the
    room's floor, or on a wall with no room to splay has none."""
    (x0, y0, _), (x1, y1, z1) = room.bounds
    outline = room.outline
    ceiling = z1 - (max(outline.drop, default=0.0) if outline is not None else 0.0)
    out: Dict[Tuple[str, str], Tuple[float, ...]] = {}
    for cor, end, side, c0, c1, top, _floor, lo, hi, depth, head, flared in _mouth_draws(room, spec):
        plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
        inward = -1.0 if side in "EN" else 1.0
        if not flared:
            lo = min(lo, _outline_collar() - MOUTH_CLEAR)
            hi = min(hi, _outline_collar() - MOUTH_CLEAR)
        head = min(head, ceiling - top - MOUTH_CLEAR)
        lo, hi, head = (v if v >= MOUTH_LEAST else 0.0 for v in (lo, hi, head))
        if outline is not None:
            # The room's wall stands on the door's plane past each end (its collar); a splay
            # reaches no farther than it does, a body's sample in from the plane.

            def stands(a0, a1):
                import numpy as np
                along = [a0 + (a1 - a0) * k / 8 for k in range(9)]
                pts = [(plane + inward * 0.5, a) if side in "EW" else (a, plane + inward * 0.5) for a in along]
                if not np.all(outline.contains(np.array(pts))):
                    return False
                # A floor the relief lifts there would stand over the splay's, a step.
                edge = [(plane + inward * 1e-3, a) if side in "EW" else (a, plane + inward * 1e-3) for a in along]
                return all(abs(outline.rise_at(x, y)) <= 0.01 for x, y in edge)

            lo = lo if lo == 0.0 or stands(c0 - lo, c0) else 0.0
            hi = hi if hi == 0.0 or stands(c1, c1 + hi) else 0.0
        if lo == hi == head == 0.0:
            continue
        out[(cor.id, end)] = (lo, hi, depth, head)
    return out


def mouth_strips(room: RoomSpec, spec: ZoneSpec) -> List[Tuple[str, float, float]]:
    """Each splayed mouth on ``room``'s walls (``room_mouths``) as ``(side, c0, c1)``, its opening
    along the wall: the walk gate holds its edges on the plane as a door's."""
    mouths = room_mouths(room, spec)
    return [(side, c0 - mouths[(cor.id, end)][0], c1 + mouths[(cor.id, end)][1])
            for cor, end, side, c0, c1, _top, _floor in _corridor_openings(room, spec)
            if (cor.id, end) in mouths]


def _on_grid(v: float) -> float:
    from .outline import PLACES
    return round(v, PLACES)


def _corner_margin(wall: float) -> float:
    from .layout import corner_margin
    return corner_margin(wall)


def _outline_collar() -> float:
    from .outline import DOOR_COLLAR
    return DOOR_COLLAR


def _wall_openings(room: RoomSpec, spec: ZoneSpec, mouths) -> Dict[str, List[Tuple[float, float, float]]]:
    """``_door_openings`` with each rough passage's mouth (``room_mouths``) splayed: wider by
    its splay each side and higher by its head, where the room's wall stands back for it."""
    out: Dict[str, List[Tuple[float, float, float]]] = {}
    for cor, end, side, c0, c1, top, _floor in _corridor_openings(room, spec):
        lo, hi, _depth, head = mouths.get((cor.id, end), (0.0, 0.0, 0.0, 0.0))
        out.setdefault(side, []).append((c0 - lo, c1 + hi, top + head))
    return out


def _unit_xy(dx: float, dy: float) -> Tuple[float, float]:
    d = math.hypot(dx, dy)
    return dx / d, dy / d


def _split_convex(piece, axis: int, c: float, eps: float = 1e-4):
    """Convex polygon *piece* ((x, y, z) corners) cut by the line where coordinate *axis*
    is *c*: its two halves, each keeping the corners' order, or ``[piece]`` when the line
    doesn't pass through it. A new corner is on its edge, its z on the face's plane."""
    side = [p[axis] - c for p in piece]
    if min(side) >= -eps or max(side) <= eps:
        return [piece]
    lo: List[Tuple[float, float, float]] = []
    hi: List[Tuple[float, float, float]] = []
    n = len(piece)
    for k in range(n):
        p, q = piece[k], piece[(k + 1) % n]
        sp, sq = side[k], side[(k + 1) % n]
        if sp <= eps:
            lo.append(p)
        if sp >= -eps:
            hi.append(p)
        if (sp < -eps and sq > eps) or (sp > eps and sq < -eps):
            t = sp / (sp - sq)
            m = tuple(p[j] + (q[j] - p[j]) * t for j in range(3))
            m = m[:axis] + (c,) + m[axis + 1:]
            lo.append(m)
            hi.append(m)
    return [h for h in (lo, hi) if len(h) >= 3]


def _merge_openings(openings, lo: float, hi: float
                    ) -> List[Tuple[float, float, float]]:
    """Clip openings to the wall's extent lo..hi and merge overlaps, sorted
    along the wall. A merged opening takes the higher top, so its lintel stays
    clear of every corridor ceiling it covers."""
    clipped = sorted((max(lo, c0), min(hi, c1), top)
                     for c0, c1, top in openings if min(hi, c1) > max(lo, c0))
    merged: List[Tuple[float, float, float]] = []
    for c0, c1, top in clipped:
        if merged and c0 <= merged[-1][1]:
            m0, m1, mt = merged[-1]
            merged[-1] = (m0, max(m1, c1), max(mt, top))
        else:
            merged.append((c0, c1, top))
    return merged


def _ensure_materials(spec: ZoneSpec) -> None:
    """Give a hand-built spec sensible floor/wall/ceiling defaults: all three
    when it defines no materials yet, otherwise each bare name a room or
    corridor uses but the spec lacks. Generated specs name their own
    materials, so nothing unused is added to them."""
    defaults = {
        "floor":   ((100, 95, 90),  "worn stone flagstone floor"),
        "wall":    ((110, 105, 100),"rough hewn stone block wall"),
        "ceiling": ((70, 68, 65),   "dark rough rock ceiling"),
    }
    used = {m for part in (*spec.rooms, *spec.corridors)
            for m in (part.floor_material, part.wall_material, part.ceiling_material)}
    wanted = set(defaults) if not spec.materials else used
    for name, (color, desc) in defaults.items():
        if name in wanted and name not in spec.materials:
            spec.add_material(name, f"{name}.dds", color=color, description=desc)
