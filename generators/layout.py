"""
generators/layout.py
--------------------
Procedural zone layout. Generates a ZoneSpec (rooms + corridors + lights) from
high-level parameters, constrained by a style profile.

The rooms and their graph come from a Layout_Engine (``generators/layout_engine.py``);
the default ``ClassicEngine`` is TinyKeep (scatter → separate → Delaunay → MST +
loop edges). Everything after it lives here: pacing, themes, graph-based
elevation, crossing and conflict fixes, wall-to-wall corridors, gating. The
result is a composed hub-and-branch dungeon without overlaps or tangling. Room
sizes track the theme's measured footprint; the result feeds all three geometry
backends (box, organic cave, heightfield terrain) unchanged.

Deterministic and seedable. The controls make a ZonePlan which
ai.expand.plan_to_spec drives through this generator.
"""

from __future__ import annotations

import dataclasses
import hashlib
import itertools
import json
import math
import random
from functools import partial
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Mapping, NamedTuple, Optional, Sequence, Set, Tuple, Union

from .zone_spec import (
    ZoneSpec, RoomSpec, CorridorSpec, LightSpec, RegionSpec, MaterialSpec,
    GateSpec, HiddenWall,
)
from core.ter import SHADER_OPAQUE

from . import districts as _districts
from . import semantics
from .envelope import Envelope, EnvelopeFitError
from .layout_engine import (ClassicEngine, ENGINES, RELATIONS,
                            LayoutContext, LayoutEngine, entry_stream)
from .geometry import (AUTO_STAIRS, HIDDEN_BACK_DOORS, LEG_TOUCH, MIN_LANE, MeshBuilder,
                       _overlap_depth, digs, bridge_layout, stair_layout)
from .routing import (corridor_route, entryway_line, exit_axis_x, junction, plan_route,
                      plan_u_route, route_footprint, strip_corners)
from .zone_types import STYLE_PROFILE

# Overlap below this (u) is two faces touching, not one inside the other.
_TOUCH = 1e-6
#: A stacked build's corridor keeps this far (u) off a third room's walls on its Level: the
#: gate reads faces within ``analyzer.traverse.OUTLINE_TOL`` (0.05 u) of a room's wall as the
#: room's own, so a tube flush against one leaves its edges an open seam in that room (hall
#: length step 30, task 8: warren graph moderate 28 at Hall length 0.5, seed 625239587, corr_21
#: 0.04 u off room_15's east wall).
_ROOM_TOUCH = 0.06
#: The XY cell the gate compares two corridors' floors on (``analyzer.traverse.
#: _corridor_floor_z``: ``max(4 * adjacency_eps, 16)``). Two tubes 3 u apart on one cell read
#: as crossing there (random placement task 12: warren graph moderate 21, seed 1093450890,
#: corr_13's and corr_23's Switchback stairwells 3.3 u apart, a conflict on the gate).
CONFLICT_CELL = 16.0

# Fitting a layout inside an Envelope: the fewest rooms a build keeps, and how
# many fresh layouts are tried at each room count before dropping a room.
MIN_ENVELOPE_ROOMS = 3
ENVELOPE_ATTEMPTS = 6

# Districts (districts spec Req 3): the zone types they apply to (A2), and how
# many fresh Draws a districted generate makes when a crossing split would add a
# second link between two Districts (Req 3.3) before the error goes out.
DISTRICT_ZONE_TYPES = {"dungeon"}
DISTRICT_ATTEMPTS = 8
# Rounds of new breaches an intrusion zone tries after the crossing and conflict
# passes dropped some (``LayoutGenerator._add_breaches``; district races task 6).
BREACH_ROUNDS = 8
# A new breach's hall span at most, over the longest hall of its two Districts and their links
# sized by the breach's race (task 17: a goblin breach into giants against goblin halls).
BREACH_SPAN = 2.0
# An intruder seated against its host (``LayoutGenerator._seat_intruders``; step 32
# task 1): the turns tried (quarter turns, then mirrored), the grid step of the places
# tried, in breach bounds, and how many of the best places are checked exactly. The step
# is a sixth of a bound (S-311; a third until then): a third stepped over the places that
# give a pair its third breach often enough that a few units' change in the room sizes
# cost raced graph moderate 16 four links over seeds 2001-2035.
SEAT_TURNS = tuple((k, m) for m in (False, True) for k in range(4))
SEAT_STEP = 1.0 / 6.0
SEAT_VERIFY = 16
# How far past the room gap a seat may set an intruder room off a host room (step 187).
SEAT_CONTACT = 0.5

# Drops (district races step 31, Req 7, 8; archive decisions 2, 3). A link between two
# Districts of an intrusion zone is flush unless a salted draw under DROP_SHARE (1 - the
# flush weight 0.9: stock's 11 % of passage ends drop) makes it a drop, entering its lower
# room partway up the wall. The height is drawn from stock's site heights (pooled p50 24 u,
# p90 84 u: a log-normal through those two, redrawn until it falls in MIN_DROP..MAX_DROP),
# then fitted to the corridor (its grade and the lower room's headroom).
DROP_SHARE = 0.1
#: The gate's limit (``analyzer.traverse.AgentModel.max_drop``, decision 2).
MAX_DROP = 80.0
#: Two steps (the gate's ``max_step_up`` is 3 u): anything less barely reads as a drop.
MIN_DROP = 6.0
DROP_P50 = 24.0
DROP_P90 = 84.0
_Z90 = 1.2815515655446004          # the standard normal's 90th percentile
#: Wall kept over a drop's opening, to the lower room's ceiling (u).
DROP_LINTEL = 2.0
#: Wall kept between a drop's opening and another door on that wall (u).
DROP_PIER = 1.0

# Hidden walls (step 329, the S-325 design sections 2 and 3): a panel in a corridor's doorway in
# the room's wall texture that a player walks through (``CorridorSpec.hidden``). Where one goes,
# first choice first: a secret room (a dead end's only corridor, the panel at the other room's
# end), a loop shortcut, a second way to the climax, a District link that is not a Threshold.
HIDDEN_PLACES = ("secret", "shortcut", "climax", "link", "drop")
#: The plan's Hidden walls control (``ZonePlan.hidden_walls``): its scale on the topology rules'
#: ``hidden`` chances (step 454, ``LayoutContext.hidden_scale``). The rules tag which edges get
#: a hidden wall (``chance = { hidden = p }`` on a rule's edge, ``rules/topology/``); ``few``
#: takes the chances as written, ``many`` this many times them (at most always); ``none`` (the
#: default until the user's first look, S-329 task 5) tags none, so a build keeps its bytes.
#: A hidden chance never moves the grow, so every level lays out the same rooms.
HIDDEN_LEVELS = ("none", "few", "many")
HIDDEN_SCALE: Dict[str, float] = {"none": 0.0, "few": 1.0, "many": 4.5}
#: An engine with no rule graph (the classic engine: a city, a dungeon on the classic layout)
#: tags nothing, so it keeps its pre-rules draw (step 454 task 4): each place's share of its
#: eligible corridors by the control (``few`` 1 in 8 dead ends, 1 in 10 loop edges and links).
HIDDEN_SHARES: Dict[str, Dict[str, float]] = {
    "none": {},
    "few": {"secret": 1 / 8, "shortcut": 1 / 10, "climax": 1 / 10, "link": 1 / 10, "drop": 1 / 10},
    "many": {"secret": 1 / 2, "shortcut": 1 / 3, "climax": 1 / 3, "link": 1 / 3, "drop": 1 / 3},
}
#: One way (the S-325 design section 4). A shortcut, climax or link panel is one way at
#: stock's share, 50 of its 120 walkable panels: walked from the far side into the room nearer
#: the entrance only, the way home (step 340: the wall from both sides, solid on its far face
#: once through, ``geometry.MeshBuilder.add_hidden_wall``). A drop's panel (kind 1) stands in
#: its upper end: walked one way, as the drop is.
ONE_WAY_SHARE = 50 / 120
ONE_WAY_PLACES = ("shortcut", "climax", "link")
#: A loop shortcut's way round, over its step through, at least: stock's 45 shortcuts run
#: p10 3.8x, and its 40 panels "under 3x" are the class the survey couldn't trust.
HIDDEN_WAY_ROUND = 3.0
#: Wall kept between a hidden wall's doorway and another door on that wall (u), as a drop's.
HIDDEN_PIER = 1.0

# The entryway (step 346, the S-346 design "How the layout should place one"): the zone-in at
# the dead end of a short passage out of the entrance room, as stock's dungeons start. Its
# shape (step 369): Z, L, straight, U or winding, weighed by the topology rules' entrance
# (``way_in``, step 454; ``topology.graph.WAY_IN_SHAPES``). Sizes in the entrance room's
# race's body heights H.
ENTRY_ZONE_TYPES = frozenset({"dungeon"})
ENTRY_SHAPES = ("z", "l", "straight", "u", "winding")
#: Stock's passages by shape, counting turns of 60 degrees or more (the S-346 design,
#: "Shapes": Z 8, L 11, straight 9, U 1, winding 5 of 34): the shipped rules' ``way_in``, and
#: the draw an engine with no rule graph keeps.
ENTRY_WEIGHTS = (8, 11, 9, 1, 5)
#: The passage's whole length, wall to dead end (stock p25 20 H, p50 31 H).
ENTRY_LENGTH_H = (20.0, 45.0)
#: A straight one's (stock's seven: Upper Guk 5 H, Befallen 9, the Dragon Crypt 15, Qvic 18,
#: Anguish 20, Frozen Shadow 25, Txevu 33).
ENTRY_STRAIGHT_H = (9.0, 33.0)
#: A Z's jog, as a share of its length (stock's small Zs: High Keep 0.57, the Hole 0.49,
#: Nagafen's Lair 0.38, Blackburrow 0.26).
ENTRY_JOG_SHARE = (0.25, 0.55)
#: A Z's first stub, as a share of its two (the same Zs: 0.49, 0.58, 0.34, 0.76).
ENTRY_STUB_SHARE = (0.3, 0.75)
#: An L's two legs (stock 7 to 23 H: Najena, Droga, Cazic-Thule, Ikkinz).
ENTRY_L_LEG_H = (7.0, 23.0)
#: A U's leg across, as a share of its length (two corridor widths and 1 u at least, so its
#: legs out and back keep a passage's width of rock between them), and its leg out, as a
#: share of the rest (stock's one, Lower Guk: 44 u out, 12 across, 100 back).
ENTRY_U_ACROSS = (0.1, 0.25)
ENTRY_U_OUT = (0.35, 0.65)
#: A winding one's four legs, each drawn this share before they are scaled to its length, and
#: its three turns' ways (the first's way the drawn turn): never all three one way, which
#: coils back on itself.
ENTRY_WIND_LEG = (0.15, 0.35)
ENTRY_WIND_TURNS = ((1, -1, 1), (1, 1, -1), (1, -1, -1))
#: A bend's angle, drawn at stock's L and Z turns (p10/p50/p90 56/80/90 degrees) as
#: (quantile, degrees) points; one bend of a winding one turns ``ENTRY_WIND_BEND`` instead.
#: A bend under 90 is cut across (``routing.entryway_line``): the passage turns by the angle
#: there and the rest (under 45, which reads as straight) gently on. A bend drawn
#: ``ENTRY_SQUARE`` or more is built square.
ENTRY_BEND_Q = ((0.0, 50.0), (0.1, 56.0), (0.5, 80.0), (0.9, 90.0), (1.0, 90.0))
ENTRY_WIND_BEND = (45.0, 60.0)
ENTRY_SQUARE = 85.0
#: A cut's long side, as a share of the straight its leg can spare: the door's leg keeps a
#: corridor width out of the wall, the dead end's the zone line and half a width, and a leg
#: between two bends half of it, less half a unit, to each.
ENTRY_CUT_SHARE = (0.5, 0.9)
#: The player lands this share of the length in from the dead end (stock: 23 % median, p25 11 %),
#: and never nearer it than ``ENTRY_LAND_MIN_H`` (a zone line fills ``ENTRY_ZONELINE_H``).
ENTRY_LAND = 0.15
ENTRY_LAND_MIN_H = 3.0
ENTRY_ZONELINE_H = 2.0
# Where nothing fits at the drawn length, the entryway is tried this much shorter (its legs
# in proportion), then at the band's floor.
ENTRY_SHORTER = (0.75, 0.5)


# A style profile's corridor run for the graph placement, in corridor widths
# (``LayoutContext.run_factor``; ``embed.RUN_FACTOR`` otherwise). Winding
# tunnels task 9: a cave's legs come out near the stock tunnels' span
# (``scripts/tunnel_survey.py``) so they are long enough to wind. Winding
# routes task 4: with whole routes winding, 4 is the lowest run that keeps
# half the cave's rough corridors winding (that spec's archive, decision 4).
PROFILE_RUN_FACTOR = {"cave": 4.0}

# Style profiles whose corridors are rough: the graph placement jitters each
# edge off the lattice (``LayoutContext.jitter``; winding control task 8). An
# Envelope build (an outdoor dungeon) jitters whatever its profile (random
# placement task 3); built and hewn dungeons keep the lattice (decision 2).
JITTER_PROFILES = frozenset({"cave"})

# Widths of run a profile's corridors gain per unit of Winding above 1
# (winding-control task 2, that spec's archive, decision 2). The tunnel's
# wander stops paying off by a Winding of about 1.25: each heading keeps
# within half a turn of the leg, so a run's stray tops out near 0.29 x its
# middle. Above 1 a longer run is what leaves room to stray. At a Winding of
# 1 or less the run is the profile's, so those zones keep their bytes.
WINDING_RUN = 2.0


def profile_run_factor(profile: Optional[str], winding: float = 1.0) -> Optional[float]:
    """The graph placement's corridor run, in corridor widths, for a style
    *profile* at a plan's *winding*: ``PROFILE_RUN_FACTOR``, plus
    ``WINDING_RUN`` per unit of winding above 1. None (``embed.RUN_FACTOR``)
    for a profile without a run of its own, at any winding."""
    base = PROFILE_RUN_FACTOR.get(profile or "")
    if base is None or winding <= 1.0:
        return base
    return base + WINDING_RUN * (winding - 1.0)


# Hall length (hall-length step 30; that spec's archive, decisions 2-3): a plan's
# ``hall_length`` L scales each layout's own spacing knob, which is affine in the
# door-to-door length it gives, not proportional (run x2 gives d2d x1.72 built, x1.81
# cave). At L = 1 every knob is 1 and nothing is touched, so zones keep their bytes.
# - The graph placement's run (built, warren, cave): ``hall_run_scale``, by profile.
# - The classic scatter ellipse's spread (classic fortress, city): ``hall_spread_scale``.
# - An Envelope build (an outdoor dungeon): the fit to the hill shrinks the run back, so
#   the separation gap after it carries the length (``hall_gap_scale``), never below
#   today's: rooms keep a full corridor width apart (Z-corridors need it).
# A throat's gap (``embed.THROAT_GAP``) is drawn in units of the run and so never scales.
# Below 1 each knob shortens as far as the separation floor lets it (decision 3).
HALL_RUN_SLOPE = {"cave": 1.25}
HALL_RUN_SLOPE_BUILT = 1.4
HALL_SPREAD_SLOPE = 0.65
#: The least the classic scatter's spread is scaled to: about where the separation floor
#: holds the halls (task 8: city halls 0.86-0.89 of L = 1's at 0.675 and at 0.75 alike).
#: Scattered tighter, the separation only packs the rooms closer, and the crowded corridors
#: clash (loops dropped, more dead ends) and run short jogs (rises capped by the run): city
#: classic moderate failed its bands 7.0% at Hall length 0.5, 2.5% here, as at 1.
HALL_SPREAD_FLOOR = 0.75
HALL_GAP_SLOPE = 1.2


def hall_run_scale(profile: Optional[str], hall_length: float = 1.0) -> float:
    """What the graph placement's run is multiplied by at a plan's *hall_length*, for a
    style *profile* (a cave's halls track the run more closely)."""
    slope = HALL_RUN_SLOPE.get(profile or "", HALL_RUN_SLOPE_BUILT)
    return max(0.25, 1.0 + slope * (hall_length - 1.0))


def hall_spread_scale(hall_length: float = 1.0) -> float:
    """What the classic scatter ellipse's spread is multiplied by at *hall_length*."""
    return max(HALL_SPREAD_FLOOR, 1.0 + HALL_SPREAD_SLOPE * (hall_length - 1.0))


def hall_gap_scale(hall_length: float = 1.0) -> float:
    """What an Envelope build's separation gap is multiplied by at *hall_length*: never
    under 1 (the gap is the separation floor)."""
    return max(1.0, 1.0 + HALL_GAP_SLOPE * (hall_length - 1.0))


#: How many halvings a scattered District's hall scale is found in
#: (``LayoutGenerator._apply_district_halls``; district races task 5).
HALL_K_BISECTIONS = 30
#: A spring placement's District hall relaxations at most, and how near its target
#: (a share) a District's median hall must come to stop early.
HALL_RELAX_ROUNDS = 4
HALL_RELAX_TOLERANCE = 0.05
#: The most a spring placement's District runs are scaled, as a multiple of its default:
#: the corrections for loops that fight the stretch stop there (task 10: seed 564762926
#: ran a giant hall out to 27,000 u).
HALL_SCALE_CAP = 2.0
#: The longest hall a raced District keeps, in body heights H of its race (a link between
#: two Districts: the race that sizes it, the smaller; task 17, archive decision 21):
#: stock's longest door-to-door hall, rounded up (task 10, archive decision 18). Passes
#: over the halls, and halvings per move.
HALL_CAP_H = 164.0
HALL_CAP_PASSES = 4
HALL_CAP_BISECTIONS = 20

#: How many halvings an Envelope build spends finding the widest gap that fits its hill
#: (``LayoutGenerator._widest_fit``): (top - 1) / 8, a quarter at Hall length 3.
HALL_GAP_BISECTIONS = 3


def _turn(x: float, y: float, k: int, mirror: bool) -> Tuple[float, float]:
    """(*x*, *y*) mirrored across the y axis when *mirror*, then turned *k* quarter
    turns anticlockwise (``SEAT_TURNS``)."""
    if mirror:
        x = -x
    for _ in range(k):
        x, y = -y, x
    return x, y


def _turn_rect(rect, k: int, mirror: bool) -> Tuple[float, float, float, float]:
    """An axis-aligned rect ``(x0, y0, x1, y1)`` under :func:`_turn`."""
    (ax, ay), (bx, by) = _turn(rect[0], rect[1], k, mirror), _turn(rect[2], rect[3], k, mirror)
    return min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)


def _seat_hits(xs, ys):
    """Per seat grid place, ``(row, column)`` as ``np.meshgrid(gx, gy)`` lays them out,
    whether some pair meets both its x part *xs* (one row per grid column) and its y part
    *ys* (one row per grid row). The pairs are packed eight to a byte, so a place costs a
    few byte ANDs (no BLAS: its threads cost more than these small products)."""
    import numpy as np
    xs = np.packbits(xs.reshape(xs.shape[0], -1), axis=1)
    ys = np.packbits(ys.reshape(ys.shape[0], -1), axis=1)
    return (ys[:, None, :] & xs[None, :, :]).any(axis=2)


class _DrawMissed(Exception):
    """An Envelope draw whose rooms miss the Envelope once their floors are fitted, found
    before the crossing, conflict and corridor passes (``_rooms_fit_envelope``): the
    draw is rejected there, as ``fits`` would reject it after them (step 37 task 1)."""


class DistrictSplitError(ValueError):
    """A corridor split or swap left two Districts joined by more than their
    one Threshold (districts spec Req 3.3), or two corridors clashing that no
    swap within their Districts could part, or a link between two Districts
    built past its race's HALL_CAP_H: the Draw is rejected. ``reason`` names the check
    that refused it (``scripts/generate_profile.py`` reads it; the message is the same)."""

    def __init__(self, reason: str = "") -> None:
        super().__init__("district threshold split")
        self.reason = reason

# ---------------------------------------------------------------------------
# Style profile loading
# ---------------------------------------------------------------------------

def load_style_profile(profile_name: str) -> dict:
    """Load a style profile JSON by measured-profile name, or return defaults.

    ``profile_name`` is a measured style-profile name (``styles/<name>.json``),
    NOT a zone type — callers map a zone type through
    ``zone_types.STYLE_PROFILE`` first (wilderness -> "outdoor").
    """
    candidates = [
        Path(f"styles/{profile_name}.json"),
        Path(__file__).parent.parent / "styles" / f"{profile_name}.json",
    ]
    for p in candidates:
        if p.exists():
            return json.loads(p.read_text())
    return {}


def _profile_mean(profile: dict, path: list, default: float) -> float:
    """Safely extract a nested mean value from a profile."""
    node = profile
    for key in path:
        if not isinstance(node, dict) or key not in node:
            return default
        node = node[key]
    if isinstance(node, dict) and "mean" in node:
        val = node["mean"]
        return val if val and val > 0 else default
    return default


# An ``above`` / ``below`` edge holds when the floors differ by at least this
# much in its direction; ``level`` when they're within LEVEL_TOL.
RELATION_RISE = 1.0
LEVEL_TOL = 1e-3


def relations_broken(rooms: List[RoomSpec],
                     relations: Dict[Tuple[int, int], str]) -> int:
    """How many vertical relations the final floors don't hold. ``(i, j):
    "above"`` wants room j's floor above room i's (design "Vertical
    relations")."""
    broken = 0
    for (i, j), rel in relations.items():
        dz = rooms[j].floor_z - rooms[i].floor_z
        if rel == "above":
            ok = dz >= RELATION_RISE - LEVEL_TOL
        elif rel == "below":
            ok = dz <= -RELATION_RISE + LEVEL_TOL
        elif rel == "level":
            ok = abs(dz) <= LEVEL_TOL
        else:
            ok = True
        broken += not ok
    return broken


# ---------------------------------------------------------------------------
# The gating rule (``LayoutGenerator._apply_gating`` and ``generators.edits``'s
# ``add_lock``): lock only edges of the BFS tree rooted at the entrance, and put
# each key in a room reachable before its lock.
# ---------------------------------------------------------------------------

def corridor_drop(cor) -> float:
    """A corridor's drop in u (step 31: ``CorridorSpec.drop``, the corridor entering its lower
    room that far up the wall), from a ``CorridorSpec`` or a saved spec's corridor dict; 0 when
    the corridor has none (or the field doesn't exist yet)."""
    d = cor.get("drop") if isinstance(cor, dict) else getattr(cor, "drop", 0)
    try:
        return float(d or 0.0)
    except (TypeError, ValueError):
        return 0.0


def one_way_reach(start: Any, out: Mapping[Any, Iterable[Any]],
                  climaxes: Iterable[Any] = ()) -> Tuple[Set[Any], Set[Any]]:
    """``(passed, forward)``: the reach rule the walk gate and the layout share (S-457 design,
    "One way past a point"). ``out``: node -> the nodes one move takes it to (a drop only
    downward). ``forward`` is every node ``start`` reaches; a node passes when it is reached
    AND some climax (of ``climaxes``, one ``start`` reaches) can be reached from it. A node
    reached that reaches no climax is "trapped". With no climax reached (a zone whose pacing
    marked none) the target is ``start`` itself: strong connectivity, the rule before step
    457. On a strongly connected graph the two agree, so a zone with no one-way link passes
    as before."""
    from collections import deque

    def flood(seeds, links):
        seen = set(seeds)
        todo = deque(seen)
        while todo:
            for v in links.get(todo.popleft(), ()):
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
        return seen

    fwd = flood({start}, out)
    back: Dict[Any, List[Any]] = {}
    for u, vs in out.items():
        for v in vs:
            back.setdefault(v, []).append(u)
    targets = {c for c in climaxes if c in fwd} or {start}
    return fwd & flood(targets, back), fwd


def walk_targets(start: Any, out: Mapping[Any, Iterable[Any]],
                 climaxes: Iterable[Any]) -> Tuple[Any, ...]:
    """The climaxes a check on part of the zone's graph walks on to (step 457): none while the
    whole directed graph ``out`` is strongly connected from ``start`` (the check keeps its rule
    from before, the way back to the entrance), else ``climaxes``: a zone one way past a point
    asks every room for a way on to a climax instead."""
    both, fwd = one_way_reach(start, out)
    return () if both == fwd else tuple(climaxes)


def _arcs_out(arcs: Iterable[Tuple[Any, Any]]) -> Dict[Any, List[Any]]:
    out: Dict[Any, List[Any]] = {}
    for u, v in arcs:
        out.setdefault(u, []).append(v)
    return out


def oneway_drops(spec: ZoneSpec) -> List[str]:
    """The drop corridors that leave no way back (step 457, S-457-Req-3): a drop whose upper
    room can't be walked to again from its lower one (``gate_oneway`` over the corridors
    joining two rooms). The sidecar lists them (``oneway``) for the finishing pass: the zone
    is one way past each. Empty when every drop keeps a way back."""
    index = {r.id: i for i, r in enumerate(spec.rooms)}
    cors = [c for c in room_links(spec) if c.from_room in index and c.to_room in index
            and c.from_room != c.to_room]
    if not any(corridor_drop(c) > 0 for c in cors):
        return []
    edges = [(index[c.from_room], index[c.to_room]) for c in cors]
    oneway = gate_oneway(edges, [corridor_drop(c) for c in cors], [r.floor_z for r in spec.rooms])
    out = {u: [v for v, _k in vs] for u, vs in gate_adjacency(edges, oneway).items()}
    left = []
    for k, c in enumerate(cors):
        if corridor_drop(c) <= 0 or k not in oneway:
            continue
        upper, lower = oneway[k]
        if upper not in one_way_reach(lower, out)[1]:
            left.append(c.id)
    return left


def drop_arc(drop: float, a: int, b: int, za: float, zb: float) -> Optional[Tuple[int, int]]:
    """The one way a drop corridor between rooms ``a`` (floor ``za``) and ``b`` (``zb``) can be
    walked, as ``(upper, lower)``: from the room whose floor is higher down to the other (the
    floor-height rule; equal floors, from ``a`` to ``b``: the corridor's own order). ``None``
    for a corridor with no drop: it goes both ways."""
    if drop <= 0:
        return None
    return (a, b) if za >= zb else (b, a)


def gate_oneway(edges: List[Tuple[int, int]], drops: Sequence[float],
                floors: Sequence[float],
                panels: Sequence[Optional[Tuple[int, int]]] = ()) -> Dict[int, Tuple[int, int]]:
    """The one-way edges of a room graph: edge index -> ``(upper, lower)`` (``drop_arc``) for
    each edge whose corridor drops (``drops[k]``), ``floors`` by room index; else the arc a
    one-way hidden wall is walked (``panels[k]``, ``panel_arc``: into its ``end`` room, its far
    face solid behind the player, step 340). Empty when no corridor drops
    and no panel is one way, and every gating helper then behaves as on the two-way graph."""
    out: Dict[int, Tuple[int, int]] = {}
    for k, (i, j) in enumerate(edges):
        arc = drop_arc(drops[k] if k < len(drops) else 0.0, i, j, floors[i], floors[j])
        if arc is None and k < len(panels):
            arc = panels[k]
        if arc is not None:
            out[k] = arc
    return out


def panel_arc(cor, a: int, b: int) -> Optional[Tuple[int, int]]:
    """The way a one-way hidden wall on a flat corridor is walked, rooms ``a`` (``from``) and
    ``b`` (``to``): ``(other room, its end's room)``. Step 340: the wall from both sides, its
    plane facing the way in passable and its far face solid (``geometry.MeshBuilder
    .add_hidden_wall``), so once through, the wall behind is a wall. None for every other
    corridor, a ``CorridorSpec`` or a saved spec's dict; a panel over a drop is the drop's arc."""
    h = cor.get("hidden") if isinstance(cor, Mapping) else getattr(cor, "hidden", None)
    if not h or corridor_drop(cor) > 0:
        return None
    way, end = (h.get("way"), h.get("end")) if isinstance(h, Mapping) else (h.way, h.end)
    if way != "one_way":
        return None
    return (a, b) if end == "to" else (b, a)


def gate_adjacency(edges: List[Tuple[int, int]],
                   oneway: Optional[Mapping[int, Tuple[int, int]]] = None):
    """``room -> [(next room, edge index)]``: both ways along a two-way edge, only
    ``upper -> lower`` along a one-way one (``oneway``)."""
    from collections import defaultdict
    out = defaultdict(list)
    for k, (i, j) in enumerate(edges):
        arc = oneway.get(k) if oneway else None
        if arc is None:
            out[i].append((j, k))
            out[j].append((i, k))
        else:
            out[arc[0]].append((arc[1], k))
    return out


def corridor_depths(rooms: Sequence[RoomSpec], corridors: Sequence[Any],
                    entrance: int) -> None:
    """Every room's ``graph_depth`` set to its corridor hops from room ``entrance`` as the
    player walks them, breadth first: the corridors joining two rooms (``CorridorSpec`` or a
    saved dict), a drop one way (``gate_oneway``, from the higher floor down). A room the
    entrance can't reach keeps depth 0, as pacing gives it."""
    from collections import deque
    index = {r.id: i for i, r in enumerate(rooms)}

    def get(c, key):
        return c.get(key) if isinstance(c, Mapping) else getattr(c, key, None)
    edges, drops = [], []
    for c in corridors:
        a, b = index.get(get(c, "from_room")), index.get(get(c, "to_room"))
        if a is None or b is None or a == b:
            continue
        edges.append((a, b))
        drops.append(corridor_drop(c))
    adj = gate_adjacency(edges, gate_oneway(edges, drops, [r.floor_z for r in rooms]))
    depth = {entrance: 0}
    todo = deque([entrance])
    while todo:
        cur = todo.popleft()
        for nxt, _k in adj[cur]:
            if nxt not in depth:
                depth[nxt] = depth[cur] + 1
                todo.append(nxt)
    for i, r in enumerate(rooms):
        r.graph_depth = depth.get(i, 0)


def gate_solvable(edges: List[Tuple[int, int]], entrance: int,
                  locks: Mapping[int, Set[str]], keys: Mapping[int, Set[str]],
                  oneway: Optional[Mapping[int, Tuple[int, int]]] = None) -> bool:
    """Can the player never be stranded? ``locks``: edge index -> the gate ids locking it;
    ``keys``: room index -> the gate ids whose key lies there (picked up on entering). A state
    is (room, keys held); the zone is solvable when EVERY state the player can reach from the
    entrance can still reach every room the entrance reaches with no gates. On a two-way graph
    that is the usual "every key before its lock" (any step taken can be walked back); with a
    one-way edge (a drop) it also refuses a key that the player can only fetch by dropping
    somewhere with no way back to its lock."""
    from collections import deque

    out = gate_adjacency(edges, oneway)
    target = {entrance}
    q = deque([entrance])
    while q:
        cur = q.popleft()
        for nxt, _k in out[cur]:
            if nxt not in target:
                target.add(nxt)
                q.append(nxt)
    # One way past a point (step 457): on a graph that isn't strongly connected, a state must
    # reach every room its room reaches with no gates (``walk``), not every room: a player
    # past a drop never walks back, gates or not. Strongly connected, each room's walk is
    # ``target`` and the rule is the one before.
    plain = {u: [v for v, _k in vs] for u, vs in out.items()}
    walk: Optional[Dict[int, Set[int]]] = None
    if walk_targets(entrance, plain, (entrance,)):
        walk = {r: one_way_reach(r, plain)[1] for r in target}

    def moves(state):
        room, held = state
        for nxt, k in out[room]:
            if set(locks.get(k, ())) <= held:
                yield nxt, held | frozenset(keys.get(nxt, ()))

    start = (entrance, frozenset(keys.get(entrance, ())))
    seen = {start}
    q = deque([start])
    while q:
        for nxt in moves(q.popleft()):
            if nxt not in seen:
                seen.add(nxt)
                q.append(nxt)

    good: Set[tuple] = set()       # states known to reach every room they need
    for s in seen:
        if s in good:
            continue
        need = target if walk is None else walk[s[0]]
        rooms_hit, mine, hit_good = set(), {s}, False
        q = deque([s])
        while q:
            cur = q.popleft()
            rooms_hit.add(cur[0])
            for nxt in moves(cur):
                if nxt in good and (walk is None or walk[nxt[0]] >= need):
                    hit_good = True       # more keys never hurt; it reaches all from there
                    break
                if nxt not in mine:
                    mine.add(nxt)
                    q.append(nxt)
            if hit_good:
                break
        if not hit_good and not need <= rooms_hit:
            return False
        good.add(s)
    return True


def gate_tree(edges: List[Tuple[int, int]], entrance: int,
              oneway: Optional[Mapping[int, Tuple[int, int]]] = None):
    """The BFS tree of the room graph from ``entrance``: ``(parent, order,
    children)``. ``parent[entrance]`` is None; ``order`` is the visit order;
    ``children[i]`` lists room i's tree children in that order. Rooms the
    entrance can't reach are in none of them. ``oneway`` (``gate_oneway``):
    a drop edge is walked only from its upper room to its lower."""
    from collections import defaultdict, deque

    adj = defaultdict(list)
    for k, (i, j) in enumerate(edges):
        arc = oneway.get(k) if oneway else None
        if arc is None:
            adj[i].append(j)
            adj[j].append(i)
        else:
            adj[arc[0]].append(arc[1])

    parent: Dict[int, Optional[int]] = {entrance: None}
    order = [entrance]
    q = deque([entrance])
    while q:
        cur = q.popleft()
        for nxt in adj[cur]:
            if nxt not in parent:
                parent[nxt] = cur
                order.append(nxt)
                q.append(nxt)

    children = defaultdict(list)
    for c in order:
        if parent[c] is not None:
            children[parent[c]].append(c)
    return parent, order, children


def gate_subtree(children, node: int) -> set:
    """The rooms behind a lock on ``node``'s tree edge in: its subtree."""
    s = set()
    stack = [node]
    while stack:
        cur = stack.pop()
        s.add(cur)
        stack.extend(children[cur])
    return s


def gate_lockable(far: set, n: int) -> bool:
    """A lock gates a meaningful subtree: at least one room, and not all but
    the entrance's side of it."""
    return 1 <= len(far) < n - 1


def gate_key_room(depths: List[int], entrance: int, far: set,
                  locked_far: set) -> int:
    """The room a lock's key goes in: not behind this lock (``far``) nor any
    lock placed before it (``locked_far``), not the entrance if another will
    do; the one closest to the entrance (``depths``: each room's graph depth),
    first by index on a tie."""
    n = len(depths)
    forbidden = set(far) | locked_far
    candidates = [i for i in range(n) if i not in forbidden and i != entrance]
    if not candidates:
        candidates = [i for i in range(n) if i not in far]
    return min(candidates, key=lambda i: depths[i])


def gate_bars(spec: ZoneSpec, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
              entrance: int) -> Tuple[Set[str], Set[int]]:
    """What the built geometry bars gating from (step 425): ``(corridor ids no lock may
    stand on, room indices no key may lie in)``. No lock on a water column or a hidden
    wall's corridor, nor on one whose rooms the player can't walk to from the entrance
    and back without swimming a shaft (the drops walked one way); no key in such a room,
    in a room a hidden wall opens into, or behind a secret room's panel."""
    from collections import deque
    index = {r.id: i for i, r in enumerate(rooms)}
    by_id = {c.id: c for c in spec.corridors}
    cors = [by_id.get(f"corr_{k}") for k in range(len(edges))]

    def arcs(skip, two_way: bool = False) -> Dict[int, List[int]]:
        out: List[Tuple[int, int]] = []
        for c in spec.corridors:
            if skip(c) or c.from_room not in index or c.to_room not in index:
                continue
            a, b = index[c.from_room], index[c.to_room]
            arc = None if two_way else drop_arc(corridor_drop(c), a, b,
                                                rooms[a].floor_z, rooms[b].floor_z)
            out.extend([arc] if arc is not None else [(a, b), (b, a)])
        return _arcs_out(out)

    def reach(skip, two_way: bool = False) -> Set[int]:
        return one_way_reach(entrance, arcs(skip, two_way))[1]

    # Walked to and back with no swim; in a zone one way past a point (step 457), walked to
    # and on to a climax with no swim.
    climaxes = walk_targets(entrance, arcs(lambda c: False),
                            [i for i, r in enumerate(rooms) if r.role == "climax"])
    dry = one_way_reach(entrance, arcs(lambda c: bool(c.shaft)), climaxes)[0]
    hidden_rooms = {index[x] for c in spec.corridors if c.hidden is not None
                    for x in (c.from_room, c.to_room) if x in index}
    secret = lambda c: c.hidden is not None and c.hidden.place == "secret"
    behind = reach(lambda c: False, True) - reach(secret, True)
    no_key = (set(range(len(rooms))) - dry) | hidden_rooms | behind
    no_lock = {c.id for c, (i, j) in zip(cors, edges)
               if c is not None and (c.shaft or c.hidden is not None
                                     or i not in dry or j not in dry)}
    return no_lock, no_key


def gate_key_rooms(first: int, depths: List[int], entrance: int, far: set,
                   locked_far: set) -> List[int]:
    """The key rooms a lock may take on a graph with one-way edges, in the order to try them:
    ``first`` (``gate_key_room``'s pick), then every other room outside ``far`` and
    ``locked_far``, shallowest first (index on a tie), the entrance last. The caller keeps the
    first that ``gate_solvable`` accepts."""
    forbidden = set(far) | locked_far
    rest = sorted((i for i in range(len(depths)) if i not in forbidden and i != first),
                  key=lambda i: (i == entrance, depths[i], i))
    return [first] + rest


# ---------------------------------------------------------------------------
# Hidden walls (step 329, the S-325 design sections 2 and 3)
# ---------------------------------------------------------------------------

def _plain_link(cor) -> bool:
    """A corridor a hidden wall may stand in: no stair, U-route, Bridge, water column, dug pit,
    ladder, drop, Threshold or a drop's flush return (the design's "never on" list)."""
    return not (cor.steps != 0 or cor.side or cor.bridge or cor.shaft or cor.pit or cor.ladder
                or corridor_drop(cor) > 0 or cor.threshold or cor.drop_return)


def _joined(spec: ZoneSpec, rooms: Sequence[RoomSpec]):
    """``(index, corridors)``: room id -> index, and the corridors joining two of ``rooms``."""
    index = {r.id: i for i, r in enumerate(rooms)}
    return index, [c for c in spec.corridors
                   if c.from_room in index and c.to_room in index and c.from_room != c.to_room]


def hidden_candidates(spec: ZoneSpec, rooms: Sequence[RoomSpec], entrance: int
                      ) -> List[Tuple[str, str, str, str]]:
    """The corridors a hidden wall may stand in, each once as ``(place, corridor id, end,
    secret room id or "")``, in ``HIDDEN_PLACES`` order then corridor order:

    - ``secret``: the only corridor of a dead end (pacing role ``deadend``, one corridor) that
      holds no gate's key; the panel at the other room's end, so the room lies behind it;
    - ``shortcut``: another corridor inside one District; the panel at its ``from`` end for an
      even corridor index, its ``to`` end for an odd one;
    - ``climax``: one into the climax; the panel at the other room's end (a back door the
      player finds from outside);
    - ``link``: one joining two Districts whose pair has another link; the panel at the
      host's end (the lower District id), so the host's hall looks whole;
    - ``drop``: a drop (one way, kind 1 of the design's section 4); the panel at its upper end,
      so the player walks through the "wall" and drops, and from below the sill is out of reach.

    Never one of the entrance room's, a gated corridor, one whose end room holds a gate's key
    (the secret room's own way in included), or one that isn't ``_plain_link``."""
    index, cors = _joined(spec, rooms)
    degree: Dict[int, int] = {}
    pairs: Dict[Tuple[int, int], int] = {}
    for c in cors:
        i, j = index[c.from_room], index[c.to_room]
        degree[i] = degree.get(i, 0) + 1
        degree[j] = degree.get(j, 0) + 1
        di, dj = rooms[i].district, rooms[j].district
        if di != dj:
            key = (min(di, dj), max(di, dj))
            pairs[key] = pairs.get(key, 0) + 1
    locked = {g.corridor_id for g in spec.gates}
    keyed = {index[g.key_room_id] for g in spec.gates if g.key_room_id in index}
    out: Dict[str, list] = {p: [] for p in HIDDEN_PLACES}
    for k, c in enumerate(cors):
        i, j = index[c.from_room], index[c.to_room]
        if entrance in (i, j) or c.id in locked or i in keyed or j in keyed:
            continue
        if corridor_drop(c) > 0 and _plain_link(dataclasses.replace(c, drop=0.0)):
            upper = drop_arc(corridor_drop(c), i, j, rooms[i].floor_z, rooms[j].floor_z)[0]
            out["drop"].append(("drop", c.id, "from" if upper == i else "to", ""))
            continue
        if not _plain_link(c):
            continue
        a, b = rooms[i], rooms[j]
        if a.district != b.district:
            key = (min(a.district, b.district), max(a.district, b.district))
            if pairs[key] > 1:
                out["link"].append(("link", c.id, "from" if a.district == key[0] else "to", ""))
            continue
        dead = [(r, end) for r, m, end in ((b, j, "from"), (a, i, "to"))
                if r.role == "deadend" and degree[m] == 1]
        if dead:
            r, end = dead[0]
            out["secret"].append(("secret", c.id, end, r.id))
        elif "climax" in (a.role, b.role):
            out["climax"].append(("climax", c.id, "to" if a.role == "climax" else "from", ""))
        else:
            out["shortcut"].append(("shortcut", c.id, "from" if k % 2 == 0 else "to", ""))
    return [x for p in HIDDEN_PLACES for x in out[p]]


def unhide_zonelines(spec: ZoneSpec) -> List[str]:
    """Take the panel off each secret room (``HiddenWall.place`` ``secret``) a zone line region
    stands in (``RegionSpec`` of kind ``zoneline``, its middle in the room's box), placed after
    the layout (``ai.expand._add_regions``): a zone line is never behind a hidden wall (the
    S-325 design section 3). Returns the corridors it took a panel from."""
    rooms = {r.id: r for r in spec.rooms}
    lines = [g for g in spec.regions if g.kind == "zoneline"]
    out = []
    for cor in spec.corridors:
        h = cor.hidden
        if h is None or h.place != "secret" or not lines:
            continue
        room = rooms.get(cor.to_room if h.end == "from" else cor.from_room)
        if room is None:
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        if any(x0 <= g.center_x <= x1 and y0 <= g.center_y <= y1 for g in lines):
            cor.hidden = None
            out.append(cor.id)
    return out


def hidden_doorway_clear(cor, end: str, spec: ZoneSpec) -> bool:
    """Is ``cor``'s doorway at ``end`` on an open wall of its room, with ``HIDDEN_PIER`` of
    wall between it and every other door on that wall (a shared doorway can't hold a panel)?"""
    from .geometry import _corridor_openings
    rid = cor.from_room if end == "from" else cor.to_room
    room = next((r for r in spec.rooms if r.id == rid), None)
    if room is None:
        return False
    openings = _corridor_openings(room, spec)
    mine = [o for o in openings if o[0] is cor and o[1] == end]
    if not mine:
        return False
    _c, _e, side, c0, c1, _top, _floor = mine[0]
    return not any(o[0] is not cor and o[2] == side and o[3] < c1 + HIDDEN_PIER
                   and o[4] > c0 - HIDDEN_PIER for o in openings)


def hidden_ways(spec: ZoneSpec, rooms: Sequence[RoomSpec], entrance: int,
                panels: Mapping[str, Tuple[str, str]], behind: Set[str]) -> bool:
    """Is no hidden wall the only way, and no one-way one a trap (the S-325 design sections 3
    and 4)? On the graph the player finds without them: each corridor in ``panels`` (corridor
    id -> ``(end, way)``) taken out, but a one-way panel on a flat corridor kept the way it is
    found (``panel_arc``), every room but those in ``behind`` (the secret rooms, which hold no
    key or climax) still reaches the entrance and is reached from it, a drop walked one way
    (``gate_oneway``). Whoever goes through a one-way panel can always walk back."""
    from collections import deque
    index, cors = _joined(spec, rooms)
    edges = [(index[c.from_room], index[c.to_room]) for c in cors]
    oneway = gate_oneway(edges, [corridor_drop(c) for c in cors], [r.floor_z for r in rooms])
    fwd: Dict[int, List[int]] = {}
    back: Dict[int, List[int]] = {}
    for k, c in enumerate(cors):
        i, j = edges[k]
        if c.id in panels:
            end, way = panels[c.id]
            if way != "one_way" or corridor_drop(c) > 0:
                continue
            arcs = [(i, j) if end == "to" else (j, i)]
        else:
            arcs = [oneway[k]] if k in oneway else [(i, j), (j, i)]
        for u, v in arcs:
            fwd.setdefault(u, []).append(v)
            back.setdefault(v, []).append(u)
    need = {index[r.id] for r in rooms if r.id not in behind}
    # A zone one way past a point (step 457) asks for a way on to a climax, not back.
    full = _arcs_out(a for k, (i, j) in enumerate(edges)
                     for a in ([oneway[k]] if k in oneway else [(i, j), (j, i)]))
    climaxes = walk_targets(entrance, full, [index[r.id] for r in rooms if r.role == "climax"])
    if climaxes:
        return need <= one_way_reach(entrance, fwd, climaxes)[0]
    for adj in (fwd, back):
        seen = {entrance}
        q = deque([entrance])
        while q:
            for v in adj.get(q.popleft(), ()):
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        if not need <= seen:
            return False
    return True


def hidden_solvable(spec: ZoneSpec, rooms: Sequence[RoomSpec], entrance: int,
                    panels: Mapping[str, Tuple[str, str]]) -> bool:
    """Do the zone's gates stay solvable (``gate_solvable``) with the one-way panels in
    ``panels`` read as ``gate_oneway`` reads them (``panel_arc``)? A two-way panel is an
    ordinary edge there (the design's section 3); with no gate, True."""
    if not spec.gates:
        return True
    index, cors = _joined(spec, rooms)
    edges = [(index[c.from_room], index[c.to_room]) for c in cors]
    arcs = []
    for c, (i, j) in zip(cors, edges):
        end, way = panels.get(c.id, ("", ""))
        arcs.append(panel_arc({"hidden": {"end": end, "way": way}, "drop": corridor_drop(c)}, i, j)
                    if c.id in panels else None)
    oneway = gate_oneway(edges, [corridor_drop(c) for c in cors], [r.floor_z for r in rooms], arcs)
    k_of = {c.id: k for k, c in enumerate(cors)}
    locks: Dict[int, Set[str]] = {}
    keys: Dict[int, Set[str]] = {}
    for g in spec.gates:
        if g.corridor_id in k_of:
            locks.setdefault(k_of[g.corridor_id], set()).add(g.id)
        if g.key_room_id in index:
            keys.setdefault(index[g.key_room_id], set()).add(g.id)
    return gate_solvable(edges, entrance, locks, keys, oneway)


def hidden_way_round(spec: ZoneSpec, rooms: Sequence[RoomSpec], cid: str,
                     panels: Mapping[str, Tuple[str, str]]) -> float:
    """Corridor ``cid``'s way round over its step through: the shortest walk between its two
    rooms' middles over the other corridors (none in ``panels``), each step room middle to room
    middle in plan, over the straight line between them; ``inf`` with no way round."""
    import heapq
    index, cors = _joined(spec, rooms)
    edges = [(index[c.from_room], index[c.to_room]) for c in cors]
    k0 = next(k for k, c in enumerate(cors) if c.id == cid)
    a, b = edges[k0]

    def dist(i: int, j: int) -> float:
        p, q = rooms[i], rooms[j]
        return math.hypot(p.center_x - q.center_x, p.center_y - q.center_y)
    adj: Dict[int, List[int]] = {}
    for k, (i, j) in enumerate(edges):
        if k == k0 or cors[k].id in panels:
            continue
        adj.setdefault(i, []).append(j)
        adj.setdefault(j, []).append(i)
    best = {a: 0.0}
    heap = [(0.0, a)]
    while heap:
        d, u = heapq.heappop(heap)
        if u == b:
            return d / max(dist(a, b), 1e-9)
        if d > best.get(u, math.inf):
            continue
        for v in adj.get(u, ()):
            nd = d + dist(u, v)
            if nd < best.get(v, math.inf):
                best[v] = nd
                heapq.heappush(heap, (nd, v))
    return math.inf


# ---------------------------------------------------------------------------
# The entryway (step 346)
# ---------------------------------------------------------------------------

def room_links(spec: ZoneSpec) -> List[CorridorSpec]:
    """The spec's corridors but its entryway (step 346): the ones joining two rooms."""
    return [c for c in spec.corridors if not getattr(c, "entryway", "")]


def entryway_of(spec: ZoneSpec) -> Optional[CorridorSpec]:
    """The spec's entryway (``CorridorSpec.entryway``), or None."""
    return next((c for c in spec.corridors if getattr(c, "entryway", "")), None)


def _entry_line(spec: ZoneSpec, cor: CorridorSpec) -> List[Tuple[float, float]]:
    """The entryway's centreline, wall to dead end: its route line once the walls wound it
    (``CorridorSpec.path``), else its line through its cut bends (``routing.entryway_line``,
    step 369), else its route's legs."""
    if len(cor.path or ()) >= 2:
        return [(float(x), float(y)) for x, y in cor.path]
    line = entryway_line(cor)
    if line is not None:
        return line
    rooms = {r.id: r for r in spec.rooms}
    return [(float(x), float(y)) for x, y in corridor_route(cor, rooms).waypoints]


def entryway_landing(spec: ZoneSpec, cor: Optional[CorridorSpec] = None
                     ) -> Tuple[float, float, float]:
    """Where the player lands in the entryway (the safe point): on its centreline
    ``ENTRY_LAND`` of its length in from the dead end, ``ENTRY_LAND_MIN_H`` H at the least,
    5 u over its floor, as the room's was."""
    cor = cor or entryway_of(spec)
    line = _entry_line(spec, cor)
    h = semantics.body_height(semantics.corridor_race(spec, cor))
    total = sum(math.dist(p, q) for p, q in zip(line, line[1:]))
    back = max(ENTRY_LAND * total, ENTRY_LAND_MIN_H * h)
    for p, q in zip(reversed(line[:-1]), reversed(line[1:])):
        d = math.dist(p, q)
        if back <= d:
            t = back / d if d > 0 else 0.0
            x, y = q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t
            return (round(x, 4), round(y, 4), cor.to_z + 5.0)
        back -= d
    return (line[0][0], line[0][1], cor.to_z + 5.0)


def entryway_zoneline(spec: ZoneSpec, region_id: str, cor: Optional[CorridorSpec] = None
                      ) -> RegionSpec:
    """A zone line filling the entryway's dead end: corridor wide, ``ENTRY_ZONELINE_H`` H deep
    against its end wall, floor to ceiling, so it lies behind the safe point. Unrounded, so its
    far face is the end wall's plane exactly."""
    cor = cor or entryway_of(spec)
    rooms = {r.id: r for r in spec.rooms}
    route = corridor_route(cor, rooms)
    (px, py), (qx, qy) = route.waypoints[-2], route.waypoints[-1]
    d = math.dist((px, py), (qx, qy)) or 1.0
    ux, uy = (qx - px) / d, (qy - py) / d
    h = semantics.body_height(semantics.corridor_race(spec, cor, rooms))
    half = ENTRY_ZONELINE_H * h / 2
    hw, hz = cor.width / 2, cor.height / 2
    return RegionSpec(id=region_id, kind="zoneline",
                      center_x=qx - ux * half, center_y=qy - uy * half,
                      center_z=cor.to_z + hz,
                      extent_x=half if route.axes[-1] else hw,
                      extent_y=hw if route.axes[-1] else half, extent_z=hz)


def entryway_record(spec: ZoneSpec, cor: Optional[CorridorSpec] = None) -> Dict[str, Any]:
    """The sidecar's ``entryway`` (advisory): its corridor, shape, legs, length and width (u),
    the entrance room's wall it leaves by, and the turns its line takes wall to dead end
    (degrees, signed counter-clockwise, step 369: a square bend one turn, a cut one two)."""
    from .routing import entry_wall
    cor = cor or entryway_of(spec)
    rooms = {r.id: r for r in spec.rooms}
    wps = corridor_route(cor, rooms).waypoints
    legs = [round(math.dist(p, q), 1) for p, q in zip(wps, wps[1:])]
    line = entryway_line(cor) or [tuple(p) for p in wps]
    turns = []
    for a, b, c in zip(line, line[1:], line[2:]):
        t = math.degrees(math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]))
        turns.append(round((t + 180.0) % 360.0 - 180.0, 1))
    return {"corridor": cor.id, "shape": cor.entryway, "legs": legs,
            "length": round(sum(legs), 1), "width": round(cor.width, 1),
            "room": cor.from_room, "wall": entry_wall(cor, rooms[cor.from_room]), "turns": turns}


def _box_gap_xy(p: Tuple[float, float], room: RoomSpec) -> float:
    """How far point ``p`` stands outside ``room``'s plan box (Chebyshev; negative inside)."""
    return max(abs(p[0] - room.center_x) - room.width / 2, abs(p[1] - room.center_y) - room.depth / 2)


def _line_clear(line, cor: CorridorSpec, rooms: List[RoomSpec], step: float = 2.0) -> bool:
    """Does an angled corridor's line (``routing.entry_line``) keep a half width clear of
    every room's plan box, and its strip (``routing.strip_corners``: an angled end's cap runs
    wider along the wall) ``ENTRY_SPARE`` clear, bar its own two rooms over its first and
    last runs (where it leaves and enters them)? Sampled every ``step`` u."""
    import math
    from .routing import strip_corners

    def samples(p, q):
        n = max(1, int(math.ceil(math.dist(p, q) / step)))
        return [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n + 1)]

    hw = cor.width / 2
    corners = strip_corners(line, hw)
    if corners is None:
        return False
    last = len(line) - 2
    for j in range(len(line) - 1):
        pts = samples(line[j], line[j + 1])
        (l0, r0), (l1, r1) = corners[j], corners[j + 1]
        edge = samples(l0, l1) + samples(r0, r1) + samples(l0, r0) + samples(l1, r1)
        for r in rooms:
            if (j == 0 and r.id == cor.from_room) or (j == last and r.id == cor.to_room):
                continue
            if any(_box_gap_xy(q, r) < hw - 1e-6 for q in pts) or                     any(_box_gap_xy(q, r) < ENTRY_SPARE - 1e-6 for q in edge):
                return False
    return True


def _route_len(shape) -> float:
    """A planned shape's route door to door (u), along its waypoints."""
    line = shape.route.waypoints
    return sum(math.dist(p, q) for p, q in zip(line, line[1:]))


def _centre_span(wps, room: RoomSpec, eps: float = 2.0) -> float:
    """The longest run of a route's centreline (``wps``) inside ``room``'s plan box shrunk by
    ``eps``: the gate's measure of a room a corridor genuinely cuts through
    (``analyzer.traverse._route_penetration_span``, the room shrunk by the agent's
    ``adjacency_eps``), as ``_crossed_room_centreline`` measures it."""
    hw_, hd_ = room.width / 2, room.depth / 2
    rx0, ry0 = room.center_x - hw_ + eps, room.center_y - hd_ + eps
    rx1, ry1 = room.center_x + hw_ - eps, room.center_y + hd_ - eps
    if rx0 > rx1 or ry0 > ry1:
        rx0, ry0, rx1, ry1 = rx0 - eps, ry0 - eps, rx1 + eps, ry1 + eps
    best = 0.0
    for (x0, y0), (x1, y1) in zip(wps, wps[1:]):
        dx, dy = x1 - x0, y1 - y0
        t0, t1, ok = 0.0, 1.0, True
        for p, q in ((-dx, x0 - rx0), (dx, rx1 - x0), (-dy, y0 - ry0), (dy, ry1 - y0)):
            if abs(p) < 1e-9:
                if q < 0:
                    ok = False
                    break
                continue
            t = q / p
            if p < 0:
                if t > t1:
                    ok = False
                    break
                t0 = max(t0, t)
            else:
                if t < t0:
                    ok = False
                    break
                t1 = min(t1, t)
        if ok and t1 > t0:
            best = max(best, math.hypot(dx, dy) * (t1 - t0))
    return best


def _line_solids(line, cor: CorridorSpec) -> list:
    """An angled corridor's line as ``transitions`` solids: its strip's runs, floor to
    headroom (``_entry_clear``)."""
    from .transitions import _solid, path_pieces
    return [_solid(quad, min(za, zb), max(za, zb) + cor.height)
            for quad, za, zb in path_pieces(line, cor.width / 2, cor.from_z, cor.to_z) or ()]


def _entry_clear(line, cor: CorridorSpec, every: List[CorridorSpec], by_id,
                 taken: Dict[str, list]) -> bool:
    """Does an angled corridor's line keep the player's half-width off every other corridor
    beside it in Z (``transitions.strip_clear``): one already angled by its line (``taken``),
    any other by its legs, bends and Switchback stairwell? With a corridor sharing a room, the
    line's run-out at that room may meet it, and the line may meet its doorway stub and first
    bend there on a Z route (``_resolve_conflicts``' rule for two corridors from one room). The line cuts
    straight across its route's bends, so a long Z or U route's line strays far from the legs
    the layout cleared: hall length step 30, task 8, cave graph at Hall length 3 (seeds
    473448209, 680460140, 839608415, 1855383429: a line across another corridor's stairwell;
    1704093923: two lines crossing)."""
    from .transitions import _corridor_boxes, _solid, path_pieces, strip_clear
    pieces = path_pieces(line, cor.width / 2, cor.from_z, cor.to_z)
    if pieces is None:
        return False
    solids = []
    for other in every:
        if other.id == cor.id:
            continue
        own = taken.get(other.id)
        if own is None:
            boxes = _corridor_boxes(other, by_id)
            n = sum(1 for k, _ in boxes if k >= 0)        # legs, then bends, then a stairwell
            # A Z route's stub and bend at each end are pinned to that room (``floor_pieces``).
            pins = {0: other.from_room, n: other.from_room, n - 1: other.to_room,
                    2 * n - 2: other.to_room} if corridor_route(other, by_id).kind == "z" else {}
            own = taken[other.id] = [
                _solid([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, pins.get(p, ""))
                for p, (_, (x0, y0, x1, y1, z0, z1)) in enumerate(boxes)]
        shared = ({other.from_room, other.to_room} & {cor.from_room, cor.to_room})
        tag = (cor.from_room if cor.from_room in shared else cor.to_room) if shared else ""
        solids.extend(s[:4] + (tag,) for s in own if not s[4] or s[4] not in shared)
    return strip_clear(cor, pieces, solids)


def gate_spec(gate_id: str, cor: CorridorSpec, key_room: RoomSpec,
              tier: int) -> "GateSpec":
    """A Gate: its lock at the middle of ``cor``, its key 5 u over
    ``key_room``'s floor at its centre."""
    return GateSpec(
        id=gate_id,
        corridor_id=cor.id,
        lock_x=(cor.from_x + cor.to_x) / 2,
        lock_y=(cor.from_y + cor.to_y) / 2,
        lock_z=(cor.from_z + cor.to_z) / 2,
        key_room_id=key_room.id,
        key_x=key_room.center_x, key_y=key_room.center_y,
        key_z=key_room.floor_z + 5.0,
        tier=tier,
    )


# Stacked builds (step 7): the floor variation ramps give WITHIN a Level, as a
# band this wide centred on the Level's height. Job B's floor-to-floor height
# grows by it, so two Levels keep the Slab whatever the variation does
# (design "Levels": "bounded so two Levels never meet"). Two Slabs: small next
# to the ~135 u Level, like step 6's gentlest ramps.
LEVEL_VARIATION = 28.0

# How far a U-route stair's door sits in from the end of its wall, and the
# pier between two doors on one wall (``_doors_clash``).
U_DOOR_MARGIN = 2.0
# A jittered layout's (winding control task 8) U-route doors sit this far in:
# past the 2 u a corridor's end runs into the room beside it (``_wall_point``'s
# inset) and the gate's THROAT_CLEAR, so a corridor leaving the wall round
# the corner never stands in the door's Throat (s7 cave 14 moderate, room_2:
# wall across throat). Other layouts keep U_DOOR_MARGIN and their bytes.
U_CORNER_MARGIN = 3.0
# The least wall a door leaves between its opening and its room's corner, as a share of the
# wall's length (step 391): three in four of stock's doors on walls 60 u or longer leave at
# least this (p25 0.062 of the wall; 16 Classic-PoP dungeons and Kael, 404 doors, raster
# chamber split at 2 u). A goblin door 2 u from a 223 u giant wall's corner left a thin
# room-tall strip of wall beside it (P-7-169); at 6 % it leaves 13 u.
DOOR_CORNER_SHARE = 0.06


# How far a raced zone's off-middle door stands from its wall's middle, as a share of the
# wall's half (step 401, ``LayoutGenerator._race_door_across``): past step 394's "centred"
# reading (the door's middle within 0.2 of it), with a margin for the mesh's reading of a
# room's frame, so a door drawn off the middle reads off it.
DOOR_OFF_MIDDLE = 0.25


def corner_margin(wall: float, base: float = 0.0) -> float:
    """The least wall (u) a door on a wall ``wall`` long leaves to the wall's end: ``base`` (a
    route's own margin), or :data:`DOOR_CORNER_SHARE` of the wall where that is more."""
    return max(base, DOOR_CORNER_SHARE * wall)
# A bearing placement's entry angles (random placement task 10,
# ``LayoutGenerator._set_entries``): a run-out leaves its opening at most
# ENTRY_MAX degrees off the wall's normal, and square under ENTRY_MIN.
ENTRY_MAX = 40.0
ENTRY_MIN = 1.0
# The least a straight route's run-outs leave square (its openings face each other).
ENTRY_SWEEP = 25.0
# The shares of its target an entry angle tries before the corridor runs out square.
ENTRY_SHARES = (1.0, 0.5, 0.25)
# How far an angled corridor's strip keeps off any room but the two it joins (the player's
# half width, transitions.PLAYER_HALF_WIDTH).
ENTRY_SPARE = 1.5
# The least wall (u) an angled opening leaves to the next door on its wall.
ENTRY_PIER = 2.0
# Where a U-route's doors may stand along their walls once the two ends have
# been tried (LayoutGenerator._u_cor). A finer grid found no more loops.
U_DOOR_STOPS = (-1.0, -0.5, 0.0, 0.5, 1.0)

#: S-422: how many of a clashing pair's places meeting other corridors
#: ``_resolve_conflicts``'s ``move_pair(..., through=True)`` tries to clear those for, the
#: least moved first, before the pair is dropped or swapped. Each try may move two links.
PAIR_THROUGH_TRIES = 12
# A stacked build's rounds of re-judging corridors after a relax moved floors.
SETTLE_PASSES = 4


class _Stack(NamedTuple):
    """What Job B knows of a stacked build: each room's Level and the
    floor-to-floor height it places them at. ``offset`` moves the whole
    stack up or down (an outdoor dungeon's ``_fit_floors`` sinks it under the
    hill), keeping each Level's band and the Slab between them. ``bases``
    (an intrusion, step 217): each room's Level height before ``offset``, where
    an intruding District climbs its own storeys from the host room it breaks
    into (:meth:`LayoutGenerator._near_storeys`); None: Level x ``level_height``."""
    levels: List[int]
    level_height: float
    variation: float
    offset: float = 0.0
    bases: Optional[Tuple[float, ...]] = None

    def base(self, k: int) -> float:
        if self.bases is not None:
            return self.bases[k] + self.offset
        return self.levels[k] * self.level_height + self.offset

    def band(self, k: int) -> Tuple[float, float]:
        h = self.variation / 2
        return self.base(k) - h, self.base(k) + h


class _Shape(NamedTuple):
    """An edge's corridor as Job B plans it on a stacked build: the corridor
    (``id`` still blank), its route, its floor as ``(rect, zlo, zhi, pin)``
    pieces (``zhi`` is the tube's top; ``pin`` the room a Z-corridor's stub
    and bend stay level with), and the first room it passes through without
    the Slab's clearance (None: clear). ``narrow``: a stair whose leg folds
    only lanes narrower than stock's (``StairLayout.narrow``, step 140)."""
    cor: CorridorSpec
    route: object
    pieces: List[Tuple[Tuple[float, float, float, float], float, float, Optional[int]]]
    blocked: Optional[int]
    narrow: bool = False


# Zone types that use the box backend and therefore support the semantic layer.
# (Cave/wilderness backends are organic/heightfield and out of scope here.)
_SEMANTIC_ZONE_TYPES = {"dungeon", "city"}


def _dais_scale(density: str) -> float:
    """A Features control's scale on a dais line's chance (``room_layouts.DENSITIES``; an
    unknown control as ``normal``)."""
    from .room_layouts import DENSITIES, DEFAULT_DENSITY
    return DENSITIES.get(density or DEFAULT_DENSITY, DENSITIES[DEFAULT_DENSITY])[0]

#: The classic engine's footprint spread round the medium side in a
#: room-graph zone: the split log-normal's ln sd below and above it and its
#: ln offset (``semantics.room_footprint``; random placement task 11). The
#: pacing roles' sizes (``_bias_rooms_by_role``) already spread a zone's
#: sides, so the draw adds the rest of stock's.
CLASSIC_SPREAD: Tuple[float, float, float] = (0.08, 0.7, -0.17)

#: An outdoor dungeon's greatest room side, in H (random placement task 11): one
#: big hall under the hill takes the ground Sites need (``stages.dungeon_keep_clear``
#: covers a room's corners with a capsule), so the footprint limit's 26 H top is
#: lowered under a hill.
ENVELOPE_SIDE_TOP = 22.0
#: Which way a built room of each Size_Class rounds to whole tiles (S-412,
#: ``_size_built_rooms``): toward its race's size mix, the rooms under the great hall down
#: (a tiny, small or medium room first tries the count below), the hall up, a large room to
#: the nearest. Stock's mixes (4-19) all sit over ours.
TILE_TOWARD: Dict[str, int] = {"tiny": -1, "small": -1, "medium": -1, "large": 0, "huge": 1}


def class_band(size: str, race: str, shift: float = 0.0) -> Tuple[float, float]:
    """The sides (u) a Size_Class *size* room of *race*'s keeps to when it is rounded to
    tiles (S-412, ``LayoutGenerator._size_built_rooms``): from the geometric middle between
    its class side (``semantics.class_side`` after the Size control's *shift*) and the class
    below's, to the middle between it and the class above's; open at the ends."""
    order = sorted(semantics.CLASS_POSITION, key=semantics.CLASS_POSITION.get)
    sides = [semantics.class_side(c, race, shift) for c in order]
    k = order.index(size)
    lo = math.sqrt(sides[k - 1] * sides[k]) if k > 0 else 0.0
    hi = math.sqrt(sides[k] * sides[k + 1]) if k + 1 < len(sides) else math.inf
    return lo, hi


#: The outdoor-dungeon entrance room's greatest long/short side ratio.
ENTRANCE_ASPECT = 1.5


# ---------------------------------------------------------------------------
# Topology: the loop control (step 73, S-73-Req-1)
# ---------------------------------------------------------------------------

#: A looped zone's cycle rank per room: warren's, the shipped set with the most loops
#: (0.23 against classic_eq's 0.13; ``rules/topology/warren.toml``'s header).
LOOPED_RANK = 0.23
#: A loop the control adds closes a ring of 3 to 5 rooms (the grammar's rings are 4 or 5,
#: ``topology.rewrite``'s ``LOOP_MAX``; the classic engine's Delaunay loops are often
#: triangles): the two rooms are 2 to 4 hops apart.
LOOP_HOPS = (2, 3, 4)
#: A new loop's corridor is no longer than this times the graph's longest edge, centre to
#: centre (rooms a few hops apart sit a little farther apart than neighbours do).
LOOP_REACH = 1.25
#: A looped zone is drawn with this many times the loops it asks for, each in turn until
#: one ends with more loops than the zone drawn as it was (``LayoutGenerator._looped``): the
#: conflict pass drops a loop whose corridor would clash, so spares stand in, and those left
#: over are trimmed after it (``trim_topology``).
LOOP_SPARES = ((1, LOOP_REACH), (2, LOOP_REACH), (4, 1.5), (4, 2.0))
#: No room takes a loop past this many corridors (the grammar's degree cap).
LOOP_DEGREE = 4
#: A room-graph zone whose floors span less than this is flat (``_top_up_flat``): one Level
#: bin of the quality meter's (``quality.LEVEL_BIN``), the least rise a player reads as a
#: change of floor.
FLAT_RANGE = 8.0
#: A ``branching`` zone's dead-end share (S-432-Req-3): stock's branchiest, Sebilis, 0.39 (step
#: 390 design, "Stock bands"); ``shape_topology`` forks branches until this many are dead ends,
#: judged again on the zone as built (``LayoutGenerator._branched``, S-438-Req-2).
BRANCHING_DEAD = 0.39
#: A fork's new hall is no longer than this times the graph's longest edge, centre to centre:
#: its two rooms were two links apart, round the room between them.
BRANCH_REACH = 2.0


def cycle_rank(n: int, edges: Sequence[Sequence[int]]) -> int:
    """The number of independent loops in a graph of ``n`` rooms: edges less rooms plus
    connected parts (a tree has none)."""
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    parts = n
    pairs = set()
    for e in edges:
        a, b = int(e[0]), int(e[1])
        if a == b or frozenset((a, b)) in pairs:
            continue
        pairs.add(frozenset((a, b)))
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            parts -= 1
    return len(pairs) - n + parts


def spec_dead_end_share(spec: Any) -> float:
    """The share of a built zone's rooms with one corridor to another room (``ZoneSpec`` or
    its dict), as the quality meter counts dead ends (``quality.compute_metrics``)."""
    def get(x, key):
        return x.get(key) if isinstance(x, Mapping) else getattr(x, key, None)
    rooms = get(spec, "rooms") or ()
    if not rooms:
        return 0.0
    ids = {get(r, "id") for r in rooms}
    pairs = set()
    for c in get(spec, "corridors") or ():
        a, b = get(c, "from_room"), get(c, "to_room")
        if a in ids and b in ids and a != b:
            pairs.add(frozenset((a, b)))
    degree = {rid: 0 for rid in ids}
    for p in pairs:
        for rid in p:
            degree[rid] += 1
    return sum(d == 1 for d in degree.values()) / len(rooms)


def spec_cycle_rank(spec: Any) -> int:
    """The loops of a built zone's room graph: its corridors joining two rooms
    (``ZoneSpec`` or its dict)."""
    def get(x, key):
        return x.get(key) if isinstance(x, Mapping) else getattr(x, key, None)
    rooms = get(spec, "rooms") or ()
    index = {get(r, "id"): i for i, r in enumerate(rooms)}
    edges = []
    for c in get(spec, "corridors") or ():
        a, b = index.get(get(c, "from_room")), index.get(get(c, "to_room"))
        if a is not None and b is not None and a != b:
            edges.append((a, b))
    return cycle_rank(len(rooms), edges)


def _hops(n: int, edges: Sequence[Sequence[int]], start: int) -> List[Optional[int]]:
    adj: Dict[int, List[int]] = {}
    for e in edges:
        adj.setdefault(e[0], []).append(e[1])
        adj.setdefault(e[1], []).append(e[0])
    dist: List[Optional[int]] = [None] * n
    dist[start] = 0
    todo = [start]
    for u in todo:
        for v in adj.get(u, ()):
            if dist[v] is None:
                dist[v] = dist[u] + 1
                todo.append(v)
    return dist


def looped_target(n: int, rank: int) -> int:
    """The cycle rank a ``looped`` zone of ``n`` rooms whose engine drew ``rank`` loops aims
    for: ``LOOPED_RANK`` a room, and at least one more than it had."""
    return max(rank + 1, math.ceil(LOOPED_RANK * n))


def shape_topology(topology: str, rooms: Sequence[RoomSpec], edges: Sequence[tuple],
                   levels: Optional[Sequence[int]] = None,
                   keep: Sequence[Tuple[int, int]] = (), spare: int = 1,
                   reach: float = LOOP_REACH, forks: Optional[int] = None) -> List[tuple]:
    """The engine's room graph (``edges``: ``(i, j[, relation])`` room index pairs) shaped to
    a plan's ``topology``, before Job B reads it. ``linear``: a spanning tree, the edges in
    ``keep`` (a placement's throats) first, then the rest in the engine's order; every loop
    edge goes. ``looped``: new loop edges, each between two rooms ``LOOP_HOPS`` apart (a ring
    of 3 to 5) on one Level, neither at ``LOOP_DEGREE`` corridors, no farther apart than
    ``reach`` times the graph's longest edge, nearest first, up to ``spare`` times the
    loops ``looped_target`` asks for: Job B's conflict pass drops a loop whose corridor would
    clash, so the spares stand in, and ``trim_topology`` takes off any left over.
    ``branching``: the loops as drawn, branches forked into dead ends (``_branch_out``), at
    most ``forks`` of them when it is given. Anything else: ``edges`` as they are. No rng: the same rooms and graph give the same
    result. The kept edges keep their order; new ones follow."""
    edges = [tuple(e) for e in edges]
    n = len(rooms)
    if topology == "linear":
        parent = list(range(n))

        def find(i: int) -> int:
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        wanted = {frozenset(p) for p in keep}
        order = ([k for k, e in enumerate(edges) if frozenset(e[:2]) in wanted]
                 + [k for k, e in enumerate(edges) if frozenset(e[:2]) not in wanted])
        tree = set()
        for k in order:
            ra, rb = find(edges[k][0]), find(edges[k][1])
            if ra != rb:
                parent[ra] = rb
                tree.add(k)
        return [e for k, e in enumerate(edges) if k in tree]
    if topology == "branching":
        return _branch_out(rooms, edges, levels, keep, forks=forks)
    if topology != "looped" or n < 3:
        return edges

    def length(i: int, j: int) -> float:
        return math.hypot(rooms[i].center_x - rooms[j].center_x,
                          rooms[i].center_y - rooms[j].center_y)

    reach = reach * max((length(e[0], e[1]) for e in edges), default=0.0)
    rank = cycle_rank(n, edges)
    want = rank + max(1, int(spare)) * (looped_target(n, rank) - rank)
    out = list(edges)
    while cycle_rank(n, out) < want:
        degree = [0] * n
        joined = set()
        for e in out:
            degree[e[0]] += 1
            degree[e[1]] += 1
            joined.add(frozenset(e[:2]))
        best = None
        for i in range(n):
            if degree[i] >= LOOP_DEGREE:
                continue
            hops = _hops(n, out, i)
            for j in range(i + 1, n):
                if (degree[j] >= LOOP_DEGREE or frozenset((i, j)) in joined
                        or hops[j] not in LOOP_HOPS
                        or (levels is not None and levels[i] != levels[j])):
                    continue
                d = length(i, j)
                if d <= reach + 1e-6 and (best is None or (d, i, j) < best):
                    best = (d, i, j)
        if best is None:
            break
        out.append((best[1], best[2]))
    return out


def _branch_out(rooms: Sequence[RoomSpec], edges: List[tuple],
                levels: Optional[Sequence[int]], keep: Sequence[Tuple[int, int]],
                reach: float = BRANCH_REACH, forks: Optional[int] = None) -> List[tuple]:
    """``shape_topology``'s ``branching`` (S-432-Req-3, step 390 design proposal 8): a room in
    line on a branch becomes a dead end off a fork. For a room ``m`` with two corridors, where
    the one to ``b`` is the only way to ``b``'s side (a bridge, so no loop changes), ``b``'s
    side hangs off another room ``c`` on ``m``'s side instead: ``m`` is a dead end and ``c``
    gains a way, often to a hub. ``c`` on ``m``'s Level (the new edge takes ``m``-``b``'s
    relation, so ``b`` keeps its Level), not a dead end itself (so each fork adds one), under
    ``LOOP_DEGREE`` corridors and not ``m``; ``c`` and ``b`` no farther apart than ``reach``
    times the longest edge, and the line between them clear of every other room's floor (a
    hall through a room would be split back into it). A placement's throats (``keep``) stay.
    Nearest pair first, while one more dead end keeps the share at or under ``BRANCHING_DEAD``,
    until ``forks`` forks are made (when given; ``LayoutGenerator._branched`` forks less when
    the zone as built has more dead ends than its graph), or until no pair is left.
    No rng; the kept edges keep their order and the new ones follow."""
    n = len(rooms)
    out = list(edges)
    if n < 4:
        return out

    def length(i: int, j: int) -> float:
        return math.hypot(rooms[i].center_x - rooms[j].center_x,
                          rooms[i].center_y - rooms[j].center_y)

    reach = reach * max((length(e[0], e[1]) for e in out), default=0.0)
    held = {frozenset(p) for p in keep}
    made = 0
    while forks is None or made < forks:
        adj: Dict[int, List[int]] = {i: [] for i in range(n)}
        for e in out:
            adj[e[0]].append(e[1])
            adj[e[1]].append(e[0])
        # Each fork adds one dead end: fork only while the next keeps the share at or under
        # ``BRANCHING_DEAD`` (a fork past it left room for none of the dead ends the build adds
        # later, and a 16-room fortress built 0.5, over its 0.45 band: seeds 1, 6, 37).
        if sum(len(v) == 1 for v in adj.values()) + 1 > BRANCHING_DEAD * n:
            break
        best = None
        for m in range(n):
            if len(adj[m]) != 2 or len(set(adj[m])) != 2:
                continue
            for b in adj[m]:
                if frozenset((m, b)) in held:
                    continue
                rest = [e for e in out if frozenset(e[:2]) != frozenset((m, b))]
                side = _hops(n, rest, m)
                if side[b] is not None:                   # m-b on a loop: not a bridge
                    continue
                for c in range(n):
                    if (c == m or side[c] is None or not 2 <= len(adj[c]) < LOOP_DEGREE
                            or (levels is not None and levels[c] != levels[m])):
                        continue
                    d = length(c, b)
                    if d > reach + 1e-6 or (best is not None and (d, m, c, b) >= best):
                        continue
                    if any(_crosses(rooms[c], rooms[b], rooms[k])
                           for k in range(n) if k not in (c, b)):
                        continue
                    best = (d, m, c, b)
        if best is None:
            break
        _d, m, c, b = best
        old = next(e for e in out if frozenset(e[:2]) == frozenset((m, b)))
        rel = old[2] if len(old) > 2 else None
        if rel is not None and old[0] != m:        # read from m: where b sits relative to m
            rel = {"above": "below", "below": "above"}.get(rel, rel)
        out = [e for e in out if frozenset(e[:2]) != frozenset((m, b))] + [
            (c, b) if rel is None else (c, b, rel)]
        made += 1
    return out


def _crosses(a: RoomSpec, b: RoomSpec, room: RoomSpec) -> bool:
    """Whether the straight line between ``a``'s and ``b``'s centres passes over ``room``'s
    footprint (its rectangle, grown by a quarter of its shorter side)."""
    pad = 0.25 * min(room.width, room.depth)
    hx, hy = room.width / 2 + pad, room.depth / 2 + pad
    x0, y0 = a.center_x - room.center_x, a.center_y - room.center_y
    x1, y1 = b.center_x - room.center_x, b.center_y - room.center_y
    lo, hi = 0.0, 1.0                       # Liang-Barsky against the box
    for p, q in ((-(x1 - x0), x0 + hx), (x1 - x0, hx - x0),
                 (-(y1 - y0), y0 + hy), (y1 - y0, hy - y0)):
        if abs(p) < 1e-12:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            lo = max(lo, t)
        else:
            hi = min(hi, t)
        if lo > hi:
            return False
    return True


#: How many times a layout pass is laid out again with the room its climax moved to as the
#: climax (S-438-Req-1, ``LayoutGenerator._generate_once``).
CLIMAX_RELAYS = 2

#: The climax's footprint bias (``LayoutGenerator._bias_rooms_by_role``): its sides over a
#: standard room's. No room of a zone (or District) is more than its square times the climax's
#: floor (S-438-Req-1).
CLIMAX_FOOTPRINT = 1.6


def trim_topology(topology: str, n: int, edges: List[Tuple[int, int]], target: int,
                  added: Set[frozenset]) -> bool:
    """Job B's graph (``edges``, changed in place) brought back to its topology once the
    crossing and conflict passes are done: a ``linear`` zone loses any loop a split made
    (``target`` 0), a ``looped`` one the spare loops ``shape_topology`` added (``added``)
    past ``target``. Only a loop edge goes, the last first, so the rooms stay joined.
    Returns whether any went."""
    if topology not in ("linear", "looped"):
        return False
    gone = False
    k = len(edges) - 1
    while k >= 0 and cycle_rank(n, edges) > target:
        e = edges[k]
        if topology == "linear" or frozenset(e) in added:
            rest = edges[:k] + edges[k + 1:]
            if cycle_rank(n, rest) < cycle_rank(n, edges):
                del edges[k]
                gone = True
        k -= 1
    return gone


# ---------------------------------------------------------------------------
# Layout generator
# ---------------------------------------------------------------------------

def slope_run(route, width: float) -> float:
    """The run a corridor's rise slopes over as ``geometry.MeshBuilder._emit_route`` builds it,
    the one measure the layout's, an edit's and a resize's grade caps take (step 260,
    S-260-Req-1). A Z or U route carries its rise on its middle leg, less the flat bend square
    at each end (half a ``width`` each). Every other route carries it on its longest leg
    (``_waypoint_zs``), whose end in a door stays flat from the door point to the room's wall
    plane (``routing.DOOR_INSET``, step 256) and whose end at a bend stops at the bend square:
    a straight route slopes between its two rooms' wall planes."""
    from .routing import DOOR_INSET
    wps, axes = route.waypoints, route.axes
    legs = [abs(wps[k + 1][0] - wps[k][0]) if axes[k] else abs(wps[k + 1][1] - wps[k][1])
            for k in range(len(wps) - 1)]
    if route.kind in ("z", "u"):
        return max(0.0, legs[1] - width)
    if len(legs) == 1:
        return max(0.0, legs[0] - 2 * DOOR_INSET)
    return max(0.0, max(legs) - DOOR_INSET - width / 2)


#: :meth:`LayoutGenerator._room_gap` by its two rooms' races (S-172): the gap
#: is fixed by the races alone (``semantics.corridor_size``).
_GAP_BY_RACES: Dict[Tuple[str, str], float] = {}


class LayoutGenerator:
    """
    Generates a ZoneSpec procedurally.

    Usage::

        gen = LayoutGenerator(zone_type="dungeon", seed=42)
        spec = gen.generate("myrealm", room_count=5)
    """

    # Room index -> District id during a districted pass (set per pass).
    _district_assign: Optional[List[int]] = None
    # Room id -> its District's race when some District carries a race of its own
    # (district races Req 4; set per pass), else None: every room and corridor is
    # then sized by the zone's race (``self.race``), as before.
    _room_race: Optional[Dict[str, str]] = None
    # How the rooms join (a plan's ``topology``, step 73): "" leaves the engine's graph as
    # drawn; ``linear``, ``branching`` (step 432) and ``looped`` shape it (``shape_topology``;
    # a graph engine grows a ``branching`` zone's branches itself, ``scale_branching``).
    topology: str = ""
    # A looped pass's spare loops and reach (one of ``LOOP_SPARES``; ``_looped`` sets it).
    _loop_try: Tuple[int, float] = (1, LOOP_REACH)
    # A branching pass's fork cap (None: forks up to ``BRANCHING_DEAD``; ``_branched`` sets
    # it), and the forks the last pass made.
    _fork_cap: Optional[int] = None
    _forked: int = 0
    # The engine's rule graph (step 454 task 4, ``generate``): False until an engine grew one.
    _ruled: bool = False
    _way_in: Tuple[Tuple[Tuple[str, float], ...], Optional[str]] = ((), None)
    # The engine shortened its links to a theme's hall under 1 (S-459 task 7): a link whose
    # corridor crosses a third room is moved round it first, as a raced zone's is (S-412).
    _short_halls: bool = False

    def __init__(self, zone_type: str = "dungeon", seed: Optional[int] = None,
                 engine: Union[LayoutEngine, str, None] = None,
                 profile: Optional[str] = None, winding: float = 1.0,
                 hall_length: float = 1.0):
        # The Layout_Engine that lays out the rooms and their graph (Job A);
        # ``None`` is the classic TinyKeep engine, a string names one in
        # ``layout_engine.ENGINES``.
        if engine is None:
            engine = ClassicEngine()
        elif isinstance(engine, str):
            engine = ENGINES[engine]()
        self.engine: LayoutEngine = engine
        # Normalise / legacy-map the zone type (``outdoor`` -> ``wilderness``)
        # so the backend registry and terrain routing always see the current
        # vocabulary, whatever a caller hands in.
        from .zone_types import canonical_zone_type
        self.zone_type = canonical_zone_type(zone_type) or zone_type
        # Box zones (dungeon/city) build walled rooms and corridor tubes, so
        # their corridors must stay clear of rooms and of each other (task 14):
        # a full-corridor-width room gap, footprint crossings, and no
        # overlapping corridors. Heightfield zones keep the earlier layout,
        # byte for byte (tests/test_hygiene.py pins it).
        self.corridor_clearance = self.zone_type in _SEMANTIC_ZONE_TYPES
        # ``profile`` loads the MEASURED style profile for this zone type
        # (wilderness -> styles/outdoor.json); the profile file name is a style
        # profile, not a zone type (zone_types "Zone-type vocabulary").
        self.profile = load_style_profile(
            STYLE_PROFILE.get(self.zone_type, self.zone_type))
        # *profile* names another measured profile (a ``cave`` Purpose:
        # styles/cave.json; cave spec Req 3). A room-graph zone sizes its rooms
        # from its race's bands, so the profile's floor_area reaches them as a
        # band shift: the side ratio sqrt(area / zone type's area) as a
        # position in the side band, as an outdoor dungeon's scale does
        # (``outdoor_dungeon``). ``generate`` reads ``size_shift``; a plan's
        # Size control adds to ``profile_shift``. No profile: 0.0, as before.
        self.profile_shift = 0.0
        # The graph placement's corridor run, in corridor widths, for this
        # profile (``PROFILE_RUN_FACTOR``), longer at a *winding* above 1
        # (``profile_run_factor``); None: ``embed.RUN_FACTOR``.
        self.run_factor = profile_run_factor(profile, winding)
        self.jitter = (profile or "") in JITTER_PROFILES
        # The plan's Hall length (step 30): each layout's spacing knob scales by it
        # (``hall_run_scale``, ``hall_spread_scale``, ``hall_gap_scale``); 1 leaves all alone.
        self.hall_length = float(hall_length)
        self._hall_profile = profile or ""
        # An Envelope build's separation gap multiplier for the pass running (``generate``
        # finds the widest up to ``hall_gap_scale`` that fits the hill: ``_widest_fit``).
        self._hall_gap = 1.0
        # Set per generate from the engine (``EngineResult.jittered``, ``.bearing``).
        self._straight_doors = False
        self._bearing_doors = False
        # A bearing placement's throats (``EngineResult.throats``, as room id
        # pairs), set per generate: the separation holds them (cave clumps task 3).
        self._throats: set = set()
        # The plan's Hidden walls control (step 329, ``HIDDEN_LEVELS``): none by default.
        self.hidden_walls = "none"
        # The plan's Features control (``room_layouts.DENSITIES``): it scales the odds a room is
        # drawn a dais room before its size as it scales a dais line's chance (S-426).
        self.feature_density = "normal"
        if profile:
            import math
            base_area = _profile_mean(self.profile, ["geometry", "floor_area"], 2_000_000.0)
            self.profile = load_style_profile(profile)
            area = _profile_mean(self.profile, ["geometry", "floor_area"], base_area)
            lo, hi = semantics.ROOM_SIDE_BAND
            self.profile_shift = math.log((area / base_area) ** 0.5) / math.log(hi / lo)
        # Remember the seed so it can be recorded on the ZoneSpec. The geometry
        # backends (cave/terrain) seed from this rather than a hash of the
        # (always-unique, timestamped) name, so a pinned seed reproduces the
        # zone. None stays None → the spec records "no explicit seed".
        self.seed = seed
        self.rng = random.Random(seed)

        # ------------------------------------------------------------------
        # Per-theme scale, derived from the measured style profile.
        #
        # The profile stores the mean whole-zone floor_area for this theme
        # (e.g. ~2M u² for dungeons, ~94M u² for outdoor — outdoor zones are
        # ~40× the footprint). We size individual rooms so the assembled zone
        # lands near that real footprint: each room covers roughly
        # floor_area / room_count, so a room's side ≈ sqrt(area / count).
        #
        # The default room_count assumption here (used only to set the base
        # per-room size) is refined per-generate by _room_size_for(count).
        # ------------------------------------------------------------------
        self._target_floor_area = _profile_mean(
            self.profile, ["geometry", "floor_area"], 2_000_000.0)

        # Ceiling comes straight from the measured mean, clamped to sane bounds.
        # Indoor ceilings ~300-470u, outdoor "ceiling" (hill vertical range)
        # ~1100u — but a single room shouldn't be a kilometre tall, so cap it.
        measured_ceiling = _profile_mean(
            self.profile, ["geometry", "ceiling_height"], 300.0)
        self.ceiling = max(50.0, min(400.0, measured_ceiling * 0.4))

        # Corridor scale tracks room scale (set in _apply_room_scale).
        self.corridor_width = 50.0
        self.corridor_height = max(40.0, self.ceiling * 0.8)

        # Optional overall size multiplier (small/large/huge from a plan),
        # applied on top of the theme-accurate base in _apply_room_scale.
        # Heightfield zones only: a room-graph zone (dungeon, city) sizes its
        # rooms from its race's bands, and the plan's Size control shifts its
        # rooms' position in them instead (``size_shift``,
        # ``semantics.SIZE_SHIFT``; step 7 task 17).
        self.size_multiplier = 1.0
        self.size_shift = self.profile_shift
        # The build's race (``generate``'s ``dungeon_race``): its body height
        # sizes a room-graph zone's rooms, corridors and rises.
        self.race = ""
        # Elevation rises, in body heights (room-graph zones): the plan's
        # Verticality sets them (``ai.expand._VERTICALITY``);
        # ``_apply_room_scale`` turns them into ``step_rise_min/max``.
        self.rise_h = (1.0, 3.5)

        # Placeholder room-size band; refined per generate() by room count.
        self.room_min = 150.0
        self.room_max = 400.0
        self._apply_room_scale(room_count=5)

        # Elevation parameters. elevation_chance is the probability that a
        # connection between two rooms changes height. step_rise is the Z change
        # per elevated connection (room-graph zones: ``rise_h`` x H, set by
        # _apply_room_scale).
        self.elevation_chance = 0.5
        if not self.corridor_clearance:
            self.step_rise_min = 20.0
            self.step_rise_max = 80.0

        # Walkability bound for elevation (corridor-connection task #2). The
        # elevation magnitude used to be picked with no regard to how long the
        # corridor between the two rooms' walls actually is, so close rooms with
        # a big Z delta produced unwalkable cliffs (seeds 1955208177, 678358326).
        #   max_grade — steepest floor slope (rise / run) allowed on a corridor
        #               ramp. 0.5 ≈ 26.6°, comfortably under the traversability
        #               agent's 40° walkable-slope cap.
        self.max_grade = 0.5

        # The engine's record of the last layout (None for classic), with
        # Job B's edge_fidelity and relations_broken added. What the sidecar's
        # layout block reports.
        self.layout_record: Optional[dict] = None

        # Advisory warnings from the last generate() (e.g. ``rooms_reduced``
        # when an Envelope could not hold every requested room).
        self.warnings: List[str] = []

        # A stacked build's Levels (step 7), or None: Job B then runs as in
        # step 6, byte for byte. Set per layout pass by ``_generate_once``.
        self._stack: Optional[_Stack] = None
        self._shapes: Dict[Tuple[int, int], _Shape] = {}
        # Every planned shape by what ``_make_shape`` reads (step 154): the breach judge
        # and the conflict pass re-plan the same stair routes many times over.
        self._shape_memo: Dict[tuple, _Shape] = {}
        # Every stair's candidate routes by what ``_stair_candidates`` reads (step 379):
        # the seat's counts asked them again each time the shapes were cleared.
        self._cand_memo: Dict[tuple, tuple] = {}
        # The Envelope the layout pass fits (outdoor dungeons), or None: a
        # stair route leaving its footprint is the last one tried.
        self._envelope: Optional[Envelope] = None
        # An Envelope build's least entrance-room side (u; ``outdoor_dungeon.
        # layout_in_envelope`` sets it to ``tunnel_wall``), whatever the engine.
        self.entrance_side = 0.0
        # A stair's route as the conflict pass re-routed it (an index into
        # its ``_stair_candidates``), kept while the floors move.
        self._stair_route: Dict[Tuple[int, int], int] = {}
        # A breach routed round to another wall of its rooms (step 150): its U-route's
        # ``(side, a_at, b_at)`` (``_u_cor``) by its two room ids, from-room first.
        self._detours: Dict[Tuple[str, str], Tuple[str, float, float]] = {}

    def _apply_room_scale(self, room_count: int) -> None:
        """
        Room-graph zones (dungeon, city; step 7 task 17): the room band, the
        rooms' height, the corridors and the elevation rises from the build's
        race (``self.race``) through ``semantics``: the classic engine scatters
        around the band's medium side (``size_shift`` moves it) in stock's proportions. The
        room count no longer sizes rooms: a zone's total size follows from its
        rooms.

        Heightfield zones: set room_min/room_max (and corridor width) from the
        theme's measured floor area divided across `room_count` rooms, so the
        assembled zone's footprint tracks the real indoor-vs-outdoor
        proportions.
        """
        if self.corridor_clearance:
            t = semantics.band_position("medium", self.size_shift)
            side = semantics.room_side(self.race, t)
            # The classic engine draws each footprint round the medium side
            # (``LayoutContext.footprint_spread``: ``CLASSIC_SPREAD``).
            self.room_min = self.room_max = side
            # A profile's shift sizes footprints only; heights keep the
            # Size control's position (district-looks task 4).
            self.ceiling = semantics.room_height(
                self.race, semantics.band_position("medium", self.size_shift - self.profile_shift))
            self.corridor_width, self.corridor_height = semantics.corridor_size(self.race)
            h = semantics.body_height(self.race)
            self.step_rise_min, self.step_rise_max = self.rise_h[0] * h, self.rise_h[1] * h
            return
        count = max(1, room_count)
        # Rooms don't tile perfectly (gaps, corridors), so target ~55% of the
        # per-room area share as actual room floor; the rest is spacing.
        per_room_area = (self._target_floor_area / count) * 0.55
        side = max(120.0, per_room_area ** 0.5) * self.size_multiplier
        # Allow natural variation around the target side length.
        self.room_min = side * 0.7
        self.room_max = side * 1.3
        # Corridors scale with rooms but stay walkable-narrow relative to them.
        self.corridor_width = max(40.0, min(side * 0.25, 400.0))
        self.corridor_height = max(40.0, self.ceiling * 0.8)

    # ------------------------------------------------------------------
    # Main generation
    # ------------------------------------------------------------------

    def generate(self,
                 name: str,
                 room_count: int = 5,
                 add_lights: bool = True,
                 elevation: bool = True,
                 locks: int = 0,
                 dungeon_theme: str = "",
                 dungeon_race: str = "",
                 elemental_tint: Optional[str] = None,
                 room_type_overrides: Optional[dict] = None,
                 envelope: Optional[Envelope] = None,
                 districts: bool = False,
                 district_plan: Optional[list] = None,
                 district_relationship: str = "",
                 drop_rooms: bool = True) -> ZoneSpec:
        """
        Generate a zone. *locks* > 0 produces a keyed dungeon with that many
        lock-and-key gates (solvability guaranteed); 0 is a fully open dungeon.

        Content / semantic layer (dungeon theme, Step 1): *dungeon_theme* picks
        the archetype arc (e.g. "fortress", "temple", "sunken_ruin");
        *dungeon_race* sizes the rooms and corridors ("giant", "froglok", …;
        ``semantics.RACE_HEIGHT``);
        *elemental_tint* overrides the archetype's default tint ("" forces none,
        None uses the default). *room_type_overrides* maps room id → semantic
        type for plan-driven assignment. Semantic labelling only runs for the
        box (dungeon/city) zone types — cave/wilderness backends are untouched.

        *envelope* (outdoor dungeons) confines the layout: every room box and
        every corridor's swept box lies inside it. A layout that doesn't fit is
        redrawn; after ``ENVELOPE_ATTEMPTS`` misses a room is dropped, down to
        ``MIN_ENVELOPE_ROOMS``, with a ``rooms_reduced`` warning in
        ``self.warnings``. If even that many don't fit, ``EnvelopeFitError``.
        With *drop_rooms* off no room is dropped: ``EnvelopeFitError`` after
        the attempts at the full count, which are the same layouts the
        dropping run starts with (``outdoor_dungeon.plan_dungeon`` asks for
        the full count everywhere first; random placement task 8).
        Without an Envelope the layout is exactly as before.

        *districts* (districts spec Req 3) splits a dungeon of 8 or more rooms
        into 2-3 Districts joined by one Threshold corridor each
        (``generators.districts``): *district_plan* proposes their Purposes in
        id order, *district_relationship* is ``sequential`` (default),
        ``factional`` or ``abandoned_vs_active``. Only a ``dungeon`` without an
        Envelope takes them (A2); for anything else the switch is ignored. The
        partition's notes (fewer Districts than asked, a Purpose or
        relationship ignored) go to ``self.warnings``. A Draw whose crossing
        split would join two Districts twice is redrawn, up to
        ``DISTRICT_ATTEMPTS`` times, then :class:`DistrictSplitError`. With the
        switch off, or one District resolved, nothing changes (Req 3.4).
        """
        self.warnings = []
        self.race = dungeon_race or ""
        args = (name, add_lights, elevation, locks, dungeon_theme,
                dungeon_race, elemental_tint, room_type_overrides)
        if envelope is None:
            if not (districts and self.zone_type in DISTRICT_ZONE_TYPES):
                return self._looped(lambda: self._generate_once(room_count, *args))
            plan = (list(district_plan or []), district_relationship or "")
            for attempt in range(DISTRICT_ATTEMPTS):
                kept = len(self.warnings)
                try:
                    return self._looped(
                        lambda: self._generate_once(room_count, *args, districts=plan))
                except DistrictSplitError:
                    del self.warnings[kept:]
                    if attempt == DISTRICT_ATTEMPTS - 1:
                        raise
        floor = min(room_count, MIN_ENVELOPE_ROOMS) if drop_rooms else room_count
        self._apply_room_scale(room_count)
        top = hall_gap_scale(self.hall_length)
        for count in range(room_count, floor - 1, -1):
            for _ in range(ENVELOPE_ATTEMPTS):
                try:
                    # A looped plan (step 93): each attempt's draw laid out with more loops
                    # than as drawn where one fits (``_looped``); any other, as before.
                    if top > 1.0:
                        spec = self._looped(
                            lambda: self._widest_fit(top, count, args, envelope), envelope)
                    else:
                        spec = self._looped(
                            lambda: self._generate_once(count, *args, envelope=envelope),
                            envelope)
                except _DrawMissed:
                    continue
                if self.fits(spec, envelope):
                    if count < room_count:
                        self.warnings.append(
                            f"rooms_reduced: {room_count} requested, "
                            f"{count} fit the envelope")
                    return spec
        raise EnvelopeFitError(
            f"{floor} rooms do not fit the envelope after "
            f"{ENVELOPE_ATTEMPTS} attempts")

    def _looped(self, run: Callable[[], ZoneSpec],
                envelope: Optional[Envelope] = None) -> ZoneSpec:
        """``run()`` (one layout pass), for a ``looped`` topology until it ends with more loops
        than the same draw laid out as drawn (step 73): that draw first, then a looped pass
        at each of ``LOOP_SPARES`` (spares, reach) in turn, the rng as it was before the first each time. The
        first with more loops is the layout (so the generator's state is its own); none, and
        the one with the most is laid out once more and warned of (``topology_unchanged``).
        Any other topology: ``run()``, once.

        With an ``envelope`` (an outdoor dungeon's attempt, step 93) a looped pass counts only
        when it fits (``fits``; a pass that misses, ``_DrawMissed``, counts as none): a draw
        that misses as drawn misses here too, and the best fitting pass is the one laid out
        again (any pass, when none fits: the attempt then misses as it would)."""
        if self.topology == "branching" and self.engine.name != "graph":
            return self._branched(run, envelope)
        if self.topology != "looped":
            return run()
        state = self.rng.getstate()
        kept = len(self.warnings)

        def once(topology: str, how: Tuple[int, float]) -> Tuple[ZoneSpec, int]:
            self.rng.setstate(state)
            del self.warnings[kept:]
            self.topology, self._loop_try = topology, how
            try:
                spec = run()
            finally:
                self.topology, self._loop_try = "looped", (1, LOOP_REACH)
            return spec, spec_cycle_rank(spec)

        _, drawn = once("", (1, LOOP_REACH))
        best = None
        for how in LOOP_SPARES:
            try:
                spec, rank = once("looped", how)
            except _DrawMissed:
                continue
            fit = envelope is None or self.fits(spec, envelope)
            if rank > drawn and fit:
                return spec
            if best is None or (fit, rank) > best[1]:
                best = (how, (fit, rank))
        if best is None:
            raise _DrawMissed("no looped pass of this draw fits the envelope")
        spec, _ = once("looped", best[0])
        self.warnings.append(f"topology_unchanged: no more loops fit these rooms "
                             f"({drawn} as drawn)")
        return spec

    def _branched(self, run: Callable[[], ZoneSpec],
                  envelope: Optional[Envelope] = None) -> ZoneSpec:
        """``run()`` for a classic ``branching`` topology, its dead-end share judged on the
        zone as built (S-438-Req-2). The fork counts on the room graph before Job B, whose
        passes can add a dead end or two (a loop the conflict pass drops leaves a room in
        line with one corridor), so a zone forked to ``BRANCHING_DEAD`` could build over its
        quality band. When the built zone's share (``spec_dead_end_share``) is over
        ``BRANCHING_DEAD``, the same draw is laid out again with one fork fewer, the rng as it
        was before the first each time, until it is at or under or no fork is left. The fork
        is greedy, so a pass with fewer forks makes the first of the same forks. A zone built
        at or under the share on its first pass is laid out once, as before.

        With an ``envelope``, a pass with fewer forks counts only when it fits (``fits``; a
        miss, ``_DrawMissed``, counts as none): the first that doesn't ends the search, and
        the last that did is laid out once more."""
        state = self.rng.getstate()
        kept = len(self.warnings)

        def once(cap: Optional[int]) -> ZoneSpec:
            self.rng.setstate(state)
            del self.warnings[kept:]
            self._fork_cap = cap
            try:
                return run()
            finally:
                self._fork_cap = None

        spec = run()
        if envelope is not None and not self.fits(spec, envelope):
            return spec
        good: Optional[int] = None
        cap = self._forked
        while cap > 0 and spec_dead_end_share(spec) > BRANCHING_DEAD + 1e-9:
            cap -= 1
            try:
                trial = once(cap)
            except _DrawMissed:
                trial = None
            if trial is None or (envelope is not None and not self.fits(trial, envelope)):
                return once(good)      # the last pass that fit (None: the first, uncapped)
            spec, good = trial, cap
        return spec

    def _widest_fit(self, top: float, count: int, args: tuple,
                    envelope: Envelope) -> ZoneSpec:
        """One Envelope attempt at a Hall length over 1 (step 30). First the attempt a Hall
        length of 1 makes (today's gap): if it doesn't fit, that is the attempt, as at 1, so
        the next draw is the one 1 makes too. If it fits, the widest separation gap
        multiplier up to *top* whose layout still fits, found by bisection on the same draw
        (the rng as it was before the attempt), then laid out once more at it, so the
        generator's state is that layout's. Either way the draw, so the grown graph, Levels
        and room count, is the one a Hall length of 1 keeps."""
        state = self.rng.getstate()
        kept = len(self.warnings)

        def once(g: float) -> ZoneSpec:
            self.rng.setstate(state)
            del self.warnings[kept:]
            self._hall_gap = g
            try:
                return self._generate_once(count, *args, envelope=envelope)
            finally:
                self._hall_gap = 1.0

        def fitted(g: float) -> Optional[ZoneSpec]:
            """``once(g)`` when it fits, else None (a draw missed before its corridors
            counts as one that doesn't fit)."""
            try:
                spec = once(g)
            except _DrawMissed:
                return None
            return spec if self.fits(spec, envelope) else None

        spec = once(1.0)        # a miss here is the attempt's, as at 1 (``generate``)
        if not self.fits(spec, envelope):
            return spec
        spec = fitted(top)
        if spec is not None:
            return spec
        lo, hi = 1.0, top
        for _ in range(HALL_GAP_BISECTIONS):
            mid = (lo + hi) / 2
            if fitted(mid) is not None:
                lo = mid
            else:
                hi = mid
        return once(lo)

    def _generate_once(self, room_count: int, *args,
                       envelope: Optional[Envelope] = None,
                       districts: Optional[Tuple[list, str]] = None) -> ZoneSpec:
        """One layout pass (``generate`` without the Envelope retry loop), laid out again
        where its climax had to move to the far end (S-438-Req-1). Job B's passes can
        still leave pacing's climax short of the far end (``_climax_short`` keeps most of
        them), and ``_climax_to_far_end`` then moves the role, the boss and the type, but
        not the room's shape. So the pass runs again from the same rng state, with pacing
        told to make the room the climax moved to the climax (``_climax_force``): it is
        then sized, typed and floored as one from the start, and the room it left as its
        own type. Up to ``CLIMAX_RELAYS`` times, until a pass's climaxes hold: Job B can
        shorten the new way too (the new sizes change what crosses what). Where none holds,
        the pass whose moved climaxes are fewest on a room off the climax's size bias
        (``CLIMAX_FOOTPRINT``), then fewest, stands (the first of equals), laid out once more
        when it isn't the last, so the generator's state is its own; so does it where a
        relay fails the draw (``DistrictSplitError``, ``_DrawMissed``). An Envelope build is
        laid out once: its attempts are judged on the Envelope."""
        state = self.rng.getstate()
        kept = len(self.warnings)
        force: Dict[Optional[int], int] = {}

        def run(f: Dict[Optional[int], int]) -> ZoneSpec:
            self.rng.setstate(state)
            del self.warnings[kept:]
            self._climax_force = f
            self._climax_moved = []
            try:
                return self._layout_pass(room_count, *args, envelope=envelope,
                                         districts=districts)
            finally:
                self._climax_force = {}

        def score() -> Tuple[int, int]:
            # Climaxes moved onto a room off the climax's size bias, then climaxes moved.
            return (sum(off for _d, _new, off in self._climax_moved), len(self._climax_moved))

        spec = run(force)
        if envelope is not None:
            return spec
        best = (score(), force)
        for _ in range(CLIMAX_RELAYS):
            if not self._climax_moved:
                return spec
            nxt = dict(force)
            nxt.update({d: new for d, new, _off in self._climax_moved})
            try:
                spec = run(nxt)
            except (DistrictSplitError, _DrawMissed):
                return run(best[1])
            force = nxt
            if score() < best[0]:
                best = (score(), force)
        if not self._climax_moved:
            return spec
        # Still moved after the relays: the pass whose moved climaxes best keep the size
        # (the first of equals), laid out once more if it isn't the last.
        if best[1] is force and best[0] == score():
            return spec
        return run(best[1])

    def _layout_pass(self, room_count: int, name: str, add_lights: bool,
                     elevation: bool, locks: int, dungeon_theme: str,
                     dungeon_race: str, elemental_tint: Optional[str],
                     room_type_overrides: Optional[dict],
                     envelope: Optional[Envelope] = None,
                     districts: Optional[Tuple[list, str]] = None) -> ZoneSpec:
        """One layout pass, as ``_generate_once`` runs it.
        *districts* is ``(district_plan, district_relationship)`` when the
        switch is on for this zone, else None."""
        spec = ZoneSpec(name=name, zone_type=self.zone_type,
                        style_profile=STYLE_PROFILE.get(self.zone_type, self.zone_type),
                        seed=self.seed)

        # Scale rooms to the theme's measured footprint divided across the
        # requested room count, so total zone size matches real proportions.
        # (An Envelope build scales once, by the count asked for: dropping a
        # room must not make the rest bigger.)
        if envelope is None:
            self._apply_room_scale(room_count)
        shared = self._add_default_materials(spec, dungeon_race)
        self._stack = None
        self._envelope = envelope
        self._shapes = {}
        self._shape_memo = {}
        self._cand_memo = {}
        self._stair_route = {}
        self._detours = {}
        # Room index -> District id while a districted pass runs Job B, else
        # None (the crossing and conflict passes keep Districts apart).
        self._district_assign = None
        self._room_race = None
        self._seat_pending = False
        self._fixed_bounds = None
        # Set for the breach pass and after (step 282: the stair cap's breaches), never
        # left over from the last draw.
        self._breach_part = None
        self._hung = None
        self._judged_over: List[Tuple[int, int]] = []
        # Pacing's climaxes, for the passes after it to keep at the far end (S-438-Req-1).
        self._peaks = None
        self._capped: set = set()

        # --- Job A: the rooms and their graph, from the Layout_Engine ----
        # (classic: scatter in an ellipse, separate, Delaunay, MST + a few
        # loop edges). Then Job B: pacing, elevation over the graph,
        # wall-to-wall corridors.
        ctx = self._layout_context(room_count, dungeon_theme, dungeon_race)
        if self.corridor_clearance:
            # Which recipes the rooms may take, so the engine draws its dais rooms before their
            # sizes (S-426): themed as the semantic layer below themes them, and a District's
            # room by any theme (its Purpose is drawn after the layout).
            # A zone too small to split keeps its one theme (``district_count``, Req 3.4).
            split = _districts.district_count(room_count, districts is not None) >= 2
            ctx.themed = self.zone_type in _SEMANTIC_ZONE_TYPES and bool(
                dungeon_theme or dungeon_race or elemental_tint is not None
                or room_type_overrides or split)
            ctx.districted = self.zone_type in _SEMANTIC_ZONE_TYPES and split
            ctx.district_relationship = (districts[1] or "") if districts is not None else ""
        if envelope is not None:
            # An Envelope build (an outdoor dungeon) leaves the lattice too,
            # whatever its walls (random placement task 3).
            ctx.jitter = True
        result = self.engine.generate(ctx, room_count, envelope)
        # The plan's topology (step 73): the engine's graph shaped before anything reads it
        # (a graph engine grows a ``branching`` zone's forks itself, from its rules' branch
        # weights, so the graph its placement laid out is kept),
        # so pacing, elevation and the corridors all see the shaped one; ``trim_topology``
        # takes off what Job B's passes leave past the loops asked for.
        loops_added: Set[frozenset] = set()
        loops_target = 0
        if self.topology in ("linear", "looped") or (
                self.topology == "branching" and self.engine.name != "graph"):
            before = {frozenset(e[:2]) for e in result.edges}
            shaped = shape_topology(self.topology, result.rooms, result.edges, result.levels,
                                    keep=result.throats, spare=self._loop_try[0],
                                    reach=self._loop_try[1], forks=self._fork_cap)
            joined = {frozenset(e[:2]) for e in shaped}
            loops_added = joined - before
            # Each fork is one new edge (its far side hung off a room it had no link to).
            self._forked = len(loops_added) if self.topology == "branching" else 0
            if self.topology == "looped":
                loops_target = looped_target(len(result.rooms),
                                             cycle_rank(len(result.rooms), result.edges))
            result = dataclasses.replace(
                result, edges=shaped,
                throats=[t for t in result.throats if frozenset(t) in joined])
        self._straight_doors = getattr(result, "jittered", False)
        self._bearing_doors = getattr(result, "bearing", False)
        self._short_halls = bool(getattr(result, "short_halls", False))
        rooms = result.rooms
        # The rules' graph-layer tags (step 454) by room id pair: a pass below that splits,
        # swaps or drops a tagged edge leaves its tag behind, so a tag is built only on the
        # edge the rules wrote it on, and never on another.
        self._edge_tags = {frozenset(rooms[i].id for i in pair): tags for pair, tags
                           in (getattr(result, "edge_tags", None) or {}).items()}
        # An engine that grew no rule graph (the classic engine) keeps its pre-rules draws of
        # water columns, hidden walls and the entryway's shape (step 454 task 4); a ruled one's
        # are the rules' (its tags, and the entrance's ``way_in`` and the shape drawn at it).
        self._ruled = bool(getattr(result, "ruled", False))
        self._way_in = (tuple(getattr(result, "way_in", ()) or ()),
                        getattr(result, "way_in_shape", None))
        throat_ix = list(getattr(result, "throats", None) or ())
        self._throats = {frozenset((rooms[i].id, rooms[j].id)) for i, j in throat_ix}
        # A raced District's body heights, for its hall cap (``_cap_district_halls``).
        self._hall_cap_h: Optional[Dict[int, float]] = None
        # Job B works on plain (i, j) pairs; the vertical relations go to the
        # elevation pass alone (only the ones that constrain anything).
        edges = [(e[0], e[1]) for e in result.edges]
        relations = {(e[0], e[1]): e[2] for e in result.edges
                     if len(e) > 2 and e[2] != "any"}
        bad = sorted(set(relations.values()) - set(RELATIONS))
        if bad:
            raise ValueError(f"{self.engine.name}: unknown edge relation(s) {bad}; "
                             f"expected one of {RELATIONS}")

        # Pacing: derive entrance / depth / roles from the graph, then bias
        # room geometry (and later lighting) by role & depth so the zone reads
        # as a progression rather than a flat set of equal rooms. The way in
        # is the Envelope's when it has one (the hill's side), else the
        # engine's; an engine that sizes its own rooms skips the role bias.
        entry = envelope.entry if envelope is not None else None
        if entry is None:
            entry = result.entry
        # Under a hill the Tunnel enters at the top Level, so a stacked layout's
        # entrance is the room nearest the way in on that Level (random
        # placement task 11: sized in stock's proportions, a deeper room's
        # centre could lie nearer the way in on every facing, outdoor seed 2037).
        among = None
        if envelope is not None and result.levels is not None and len(set(result.levels)) > 1:
            top = max(result.levels)
            among = [i for i, lv in enumerate(result.levels) if lv == top]

        # Districts (districts spec A4): find the zone entrance by pacing's
        # rule (no rng), cut the graph into Districts and drop the
        # cross-District edges but the Thresholds, then pace ONCE on the
        # pruned graph with one climax per District. One District (the switch
        # off, fewer than 8 rooms, or no cut meeting the sizes) draws nothing
        # and leaves the edges alone, so the zone is as before (Req 3.4).
        part = None
        climaxes = None
        links = 1
        k = _districts.district_count(len(rooms), districts is not None)
        if k >= 2:
            first = self._find_entrance(rooms, entry, among)
            # An intrusion zone keeps up to INTRUSION_LINKS links per Threshold pair
            # (district races Req 6): the Threshold and its breaches.
            links = (_districts.INTRUSION_LINKS
                     if (districts[1] or "").strip().lower() == _districts.INTRUSION else 1)
            # The relationship shapes the cut (S-456-Req-2); ``climax_groups`` cuts the same.
            # A graph the engine shaped by its relationship before placing it (S-456 task 6)
            # is cut where it was shaped.
            part = _districts.partition_districts(rooms, edges, first, k, self.rng,
                                                  links=links, relationship=districts[1] or "",
                                                  given=getattr(result, "district_cut", None))
            self.warnings.extend(part.notes)
            if part.k < part.requested:
                self.warnings.append(
                    f"districts_reduced: {part.requested} requested, {part.k} "
                    f"fit the room graph")
            if part.k >= 2:
                edges[:] = part.edges
                for i, room in enumerate(rooms):
                    room.district = part.assign[i]
                self._district_assign = part.assign
                climaxes = _districts.district_climaxes(part, part.edges, first)
            else:
                part = None
        climax = result.climax
        force = getattr(self, "_climax_force", None) or {}
        if climaxes is not None:
            for d, new in force.items():
                if d is not None and d < len(climaxes) and part.assign[new] == d:
                    self._climax_room(result, climaxes[d], new)
                    climaxes[d] = new
        elif None in force:
            self._climax_room(result, climax, force[None])
            climax = force[None]
        entrance = self._apply_pacing(rooms, edges, entry, among=among,
                                      size_bias=not self.engine.sizes_rooms,
                                      climax=climax, climaxes=climaxes)
        # The splits and drops below keep the way to each climax as long as they can
        # (S-438-Req-1, :meth:`_climax_short`).
        self._peaks = ((part, entrance, list(climaxes)) if climaxes is not None
                       else (None, entrance, [k for k, r in enumerate(rooms) if r.role == "climax"]))

        # Content / semantic layer (box themes only): label rooms with a
        # semantic type + theme and apply the shape/proportion/ceiling/floor
        # biases BEFORE the re-separate + elevation passes, so the themed shapes
        # resolve for overlaps and elevation builds on the sunk/raised floors.
        # Districts need their Purposes, so a districted dungeon is themed
        # whether or not a theme was asked for (District 0 takes the asked
        # theme, if any; otherwise the Purposes are drawn).
        themed = self.zone_type in _SEMANTIC_ZONE_TYPES and (
            dungeon_theme or dungeon_race or elemental_tint is not None
            or room_type_overrides or part is not None)
        district_specs = None
        if part is not None:
            district_specs, notes = _districts.assign_district_purposes(
                part, dungeon_theme, districts[0], districts[1], self.rng)
            self.warnings.extend(notes)
            spec.districts = district_specs
            # A District with a race of its own takes that race's sizes (Req 4).
            self._apply_district_races(rooms, district_specs, edges, result, part=part,
                                       links=links)
        if themed:
            semantics.label_rooms(
                spec, rooms, self.rng,
                archetype=dungeon_theme, race=dungeon_race,
                tint=elemental_tint, overrides=room_type_overrides,
                districts=district_specs,
                # A room drawn a dais room takes a type that puts one up (S-427-Req-2).
                dais_rooms={rid for rid, rec in ((result.record or {}).get("rooms") or {}).items()
                            if rec.get("dais_room")})
        # Every room-graph room ends inside its race's bands (Req 10): the
        # role and room-type biases can push one past either end.
        if self.corridor_clearance:
            for room in rooms:
                semantics.fit_to_band(room, self._race_of(room))
        # An outdoor dungeon's entrance room must fit a Tunnel under the hill
        # (``outdoor_dungeon.plan_entrance``): its footprint is capped at the
        # medium class side (after the Size control's shift), aspect 1.5, so
        # the size draw's big halls land deeper in, and no side is under
        # ``entrance_side`` (``outdoor_dungeon.tunnel_wall``: the wall facing
        # the way in must hold a terrain cell) (random placement task 11).
        if envelope is not None and self.corridor_clearance:
            top = ENVELOPE_SIDE_TOP * semantics.body_height(self.race)
            for room in rooms:
                semantics.cap_footprint(room, top, float("inf"))
            least = self.entrance_side
            side = semantics.room_side(self.race, semantics.band_position("medium", self.size_shift))
            room = rooms[entrance]
            semantics.cap_footprint(room, max(side, least), ENTRANCE_ASPECT)
            room.width, room.depth = max(room.width, least), max(room.depth, least)

        # A built floor is set out in whole tiles wall to wall (S-311), so its rooms are
        # sized to them here, before they are placed: the separation, the seats and the
        # floors below all work on the sizes the mesh builds.
        if themed:
            self._size_built_rooms(spec, rooms, self._floors_to_be(spec, rooms, part),
                                   entrance, envelope, result)

        # A stacked build (an engine gave rooms on more than one Level) runs
        # Job B in 3D from here: rooms on different Levels may overlap in plan,
        # floors sit at their Level, an edge across Levels is a stair.
        self._stack = self._stack_for(result, rooms)
        self._near_storeys(rooms, part, links)

        # Role biasing resized rooms (climax/hub grew, dead-ends shrank), so
        # re-separate to resolve any overlaps the new sizes introduced. Keep
        # the graph edges — only positions shift slightly.
        self._separate_rooms(rooms, storeys=self._storeys(rooms), throats=self._throats)
        # Each intruder is seated against its host on the rooms' final sizes (step 120):
        # the room types resize rooms (a giant dead end shrinks), and a seat counted on
        # the sizes before them opened past the breach bound.
        # A seat pushes the Districts apart whole (``_separate_districts``), which knows no
        # storeys: the rooms are separated again as above.
        # A race-less intrusion is seated too, on the same hall bound (step 133): nothing
        # scales its Districts, but the engine can still lay an intruder off one host room.
        raceless = (part is not None and links > 1 and self._room_race is None
                    and self._envelope is None)
        seated = getattr(self, "_seat_pending", False) or raceless
        if seated:
            self._seat_pending = False
            if self._seat_intruders(rooms, edges, part, getattr(result, "levels", None)):
                self._separate_rooms(rooms, storeys=self._storeys(rooms), throats=self._throats)

        # A throat's rooms keep one floor where the graph asks nothing else of
        # them (its 12 u run carries little rise; cave clumps task 3).
        elev_rel = relations
        if throat_ix:
            elev_rel = dict(relations)
            for i, j in throat_ix:
                if (i, j) not in relations and (j, i) not in relations:
                    elev_rel[(i, j)] = "level"
        if self._stack is not None:
            self._assign_stacked_elevation(rooms, edges, entrance, elev_rel,
                                           elevation, themed)
        elif elevation:
            self._assign_elevation(rooms, edges, entrance, elev_rel)
        elif themed:
            # Elevation is off, but the semantic layer perturbed floor_z (sunk
            # arenas / sumps, raised thrones). Those biased floors never went
            # through _assign_elevation, so a sunk room next to a flat one over
            # a short run is a corridor steeper than max_grade — the historic
            # cliff-corridor failure mode, reachable with elevation OFF via the
            # semantic sink path. Run the relax pass alone (no random rises): it
            # pulls every room into its neighbours' walkable Z bands, so the
            # sink CHARACTER survives wherever the run can carry it while every
            # corridor stays within the grade cap.
            self._relax_semantic_floors(rooms, edges, entrance)
        # Seated again on the floors (step 142): the seat above counted host rooms in
        # reach before the floors were set, so a pair it counted could still rise past
        # its ramp's grade, and the breach pass refused it. Where the floors leave the
        # intruder short of its breaches it is seated once more on the breach pass's own
        # test (:meth:`_seat_on_floors`).
        if seated:
            self._seat_on_floors(rooms, edges, part, getattr(result, "levels", None), entrance)

        for i, room in enumerate(rooms):
            spec.rooms.append(room)
            if add_lights:
                self._add_room_lights(spec, room, i)

        # Realize the semantic parts that need final geometry + the assembled
        # spec: per-room palette, elemental regions, and lighting mood.
        if themed:
            if part is not None:
                semantics.realize_semantics(spec, self.rng, districts=district_specs,
                                            thresholds=part.thresholds)
            else:
                semantics.realize_semantics(spec, self.rng)
            # Sized before the rooms were placed on the floors realized there (S-311); a
            # floor that came out otherwise is sized here, before any corridor is routed.
            self._size_built_rooms(spec, spec.rooms, [r.floor_material for r in spec.rooms],
                                   entrance, envelope, result)

        # Resolve corridors that would cut through a third room by splitting the
        # edge A–B into A–C–B (C becomes a waypoint room; design option (a) for
        # the `crosses room` class). Runs on the FINAL room geometry so the
        # splits match the built mesh. A split changes the graph, so when a
        # build has elevation (or semantic floors moved) re-relax Z over the new
        # adjacency: the new A–C / C–B edges join rooms whose heights were set
        # against the OLD graph, so a split could otherwise leave a cliff. On a
        # flat zone every floor_z is 0 and the relax is a no-op.
        # An Envelope draw whose rooms already miss the Envelope with their floors fitted
        # on the graph as it stands is rejected here (step 37 task 1): those passes and the
        # corridors were seven tenths of a 30-room outdoor dungeon's layout time, spent on
        # draws ``fits`` then threw away. Nothing past this point reads the rng, and the
        # rooms' plan doesn't change, so the next draw is the one it was.
        if envelope is not None and not self._rooms_fit_envelope(rooms, edges, entrance,
                                                                 envelope):
            raise _DrawMissed()
        self._shapes = {}
        # An intrusion pair the graph joins by fewer than its links gets new
        # breaches on the final rooms (district races Req 6), as loop edges the
        # crossing and conflict passes below judge like any other.
        breach = part is not None and links > 1
        # The conflict passes below keep a pair's last breach over another loop (step 120).
        self._breach_part = part if breach else None
        tried: set = set()
        # The breach bound the seats read, fixed before the passes below split or drop
        # a District's longest hall (step 146).
        if breach:
            self._fix_breach_bounds(rooms, edges, part)
        added = breach and self._add_breaches(rooms, edges, part, links, tried)
        graph_changed = self._resolve_crossings(rooms, edges)
        graph_changed = graph_changed or added
        # Drop a loop edge from any pair of corridors that would cross too close
        # in Z (the residual open-space conflict class the through-room split
        # can't reach). Only loop edges fall, so the graph stays connected.
        graph_changed = self._resolve_conflicts(rooms, edges) or graph_changed
        # A breach those passes dropped gives way to the next candidate. A round stands
        # only where no pair is left with fewer links than before it (step 146; but for a
        # pair's second or third link where another pair gets its first: step 149): with the
        # bound fixed, a later round reaches breaches long enough to clash with the links
        # a pair already kept, and the conflict pass dropped those instead. Undone, its
        # breaches stay tried and the next round takes the next candidates.
        for _ in range(BREACH_ROUNDS if breach else 0):
            self._shapes = {}
            keep, was = list(edges), self._pair_links(edges, part)
            ways = dict(self._detours)
            if not self._add_breaches(rooms, edges, part, links, tried):
                break
            self._resolve_crossings(rooms, edges)
            self._resolve_conflicts(rooms, edges)
            now = self._pair_links(edges, part)
            if not self._links_hold(was, now):
                # A link the round moved to another wall (step 169) goes back with it.
                edges[:] = keep
                if self._detours != ways:
                    self._detours, self._shapes = ways, {}
        # A stair breach the rounds laid gives way to one on a Level the passes freed (step 245).
        if breach and self._flatten_stairs(rooms, edges, part, tried):
            graph_changed = True
        if graph_changed and (elevation or themed):
            from collections import defaultdict

            def relax():
                adj = defaultdict(list)
                for i, j in edges:
                    adj[i].append(j)
                    adj[j].append(i)
                self._relax_elevation(rooms, adj, entrance)

            relax()
            if self._stack is not None:
                # The relax moved floors, and with them what clears what: judge
                # the corridors again on the floors they will be built on.
                for _ in range(SETTLE_PASSES):
                    self._shapes = {}
                    if not self._resolve_conflicts(rooms, edges):
                        break
                    relax()
        # The plan's topology once more (step 73): a linear zone keeps no loop a split made,
        # a looped one no spare loop past the ones asked for. Taking a loop edge away only
        # loosens what the floors were fitted to, so they stand. An intrusion zone's breaches
        # are loops it needs: a linear one keeps them.
        if not (breach and self.topology == "linear"):
            trim_topology(self.topology, len(rooms), edges, loops_target, loops_added)

        # Req 3.3: the splits and swaps above may have joined two Districts a
        # second time (an intrusion pair: more than its links); that Draw is
        # rejected. Else the Thresholds are the cross-District edges as they
        # now stand, and an intrusion pair's others its breaches.
        if part is not None:
            part.thresholds = self._district_thresholds(part, edges, links)
            if themed:
                # The light rule again, on the Thresholds as they now stand (step 62).
                semantics.separate_threshold_lights(spec, part.thresholds)
            if links > 1:
                part.breaches = self._district_breaches(part, edges)
                self._own_storeys(rooms, edges, part)
            part.edges = list(edges)

        if envelope is not None:
            self._fit_floors(rooms, edges, entrance, envelope)
        else:
            # A flooded room keeps its sink under its doors (step 318), now the floors stand.
            floors = [r.floor_z for r in rooms]
            self._keep_flood_sinks(rooms, edges)

        self._shapes = {}
        if envelope is None and floors != [r.floor_z for r in rooms]:
            self._part_stair_doors(rooms, edges)
        # An intrusion zone's links may drop (district races Req 7, 8): chosen as the
        # corridors are built, with a flush return where an intruder is entered only so.
        self._drop_part = part if part is not None and links > 1 else None
        self._drop_links = links
        # And so may every link the rules tagged ``drop`` (step 457) inside one District
        # (``_drop_assign``: the partition, or None with no Districts); a link between two
        # Districts drops only as an intrusion's link.
        self._drop_assign = part.assign if part is not None else None
        # An ``abandoned_vs_active`` zone's Thresholds may drop into their abandoned Districts
        # (step 457 task 4; every District past 0 is abandoned or ruined): edge -> the
        # child-side room a drop must land in. Never a gated one (``_apply_gating``).
        self._drop_into = ({frozenset(t): t[1] for t in part.thresholds}
                           if part is not None and part.relationship == "abandoned_vs_active"
                           else {})
        self.drop_returns: List[dict] = []
        self._build_corridors(spec, rooms, edges)
        # Pacing counted depth on the graph before the passes above split, dropped, trimmed
        # and added corridors and chose the drops: the saved depth is the corridors' as built
        # (step 99: 10 of 30 unedited zones disagreed), so the keys below read it too.
        corridor_depths(rooms, spec.corridors, entrance)
        # The climax at the far end of the graph as built (step 432 task 8).
        self._climax_to_far_end(spec, rooms, entrance, part)
        if part is not None:
            self._check_link_caps(spec, rooms)
        threshold_ids: List[str] = []
        if part is not None:
            threshold_ids = self._record_districts(spec, part, rooms, edges, entrance)
        self.layout_record = self._layout_record(result, rooms, edges, relations,
                                                 elevation)
        if self._stack is not None and self.layout_record is not None:
            # The floor-to-floor height the floors were placed at (the
            # engine's, grown to hold the rooms as themed, plus the variation).
            self.layout_record["level_height"] = self._stack.level_height
        if self.topology in ("linear", "branching", "looped") and self.layout_record is not None:
            self.layout_record["topology"] = self.topology   # the graph was shaped (step 73)

        # Point every surface still on the bare default name at the shared
        # Material_Name (themed rooms already carry their own; Req 1.3).
        for part in (*spec.rooms, *spec.corridors):
            part.floor_material = shared.get(part.floor_material, part.floor_material)
            part.wall_material = shared.get(part.wall_material, part.wall_material)
            part.ceiling_material = shared.get(part.ceiling_material, part.ceiling_material)
        self._match_corridors_to_rooms(spec, shared)

        # Safe point in the entrance room (an entryway's moves it, below).
        if rooms:
            e = rooms[entrance]
            spec.safe_point = (e.center_x, e.center_y, e.floor_z + 5.0)
        # Floors moved after the semantic pass; flooded rooms' water follows them.
        semantics.settle_floods(spec)

        # The planned stairs the rules tagged ``swim`` are water columns where they fit (step 38
        # task 5, step 454): built last, so a zone with none builds as it would without them.
        if rooms:
            self._choose_shafts(spec, rooms[entrance].id)
            # Hidden walls last (step 329), from their own salted rng, on the corridors as
            # built and shafted: a build with the control at none is the one it was.
            self._place_hidden_walls(spec, rooms, entrance)
        # Optional lock-and-key gating (keyed dungeons), after everything it could steer is
        # built (step 425): locks are advisory, so the shafts and hidden walls above never see
        # them and a plan builds the same mesh with any number of locks. Gating takes the
        # geometry as it stands instead (``_apply_gating``). Solvability is guaranteed.
        if locks > 0:
            self._apply_gating(spec, rooms, edges, entrance, n_locks=locks,
                               thresholds=threshold_ids)
        if rooms:
            # The entryway last (step 346), from its own salted rng, on everything as built:
            # gating, shafts, drops and hidden walls never see it. A dungeon's only.
            if self.zone_type in ENTRY_ZONE_TYPES and envelope is None:
                cor = self._add_entryway(spec, rooms, entrance, shared)
                if cor is not None:
                    spec.safe_point = entryway_landing(spec, cor)
                    if self.layout_record is not None:
                        self.layout_record["entryway"] = entryway_record(spec, cor)

        return spec

    # ------------------------------------------------------------------
    # Districts (districts spec Req 3)
    # ------------------------------------------------------------------

    def _apply_district_races(self, rooms: List[RoomSpec], districts: list,
                              edges: Optional[List[Tuple[int, int]]] = None,
                              result=None, part=None, links: int = 1) -> None:
        """District races (Req 4): a District with a race of its own is laid out
        at that race's scale. The engine laid every room out at the zone's race
        (the partition needs its graph first), and every size there is a multiple
        of H, so each of the District's rooms grows by ``H(race) / H(zone race)``,
        footprint, height and its offset from the District's centre alike: the
        same band positions and the same spacing in its own H. Then the Districts
        are pushed apart whole (:meth:`_separate_districts`), and from here every
        room is fitted to its own race's bands and every corridor sized by the
        smaller race of its two rooms (:meth:`_corridor_dims`). *part* (the
        partition) names the Thresholds and an intrusion's breaches; with *links*
        over 1 (an intrusion) each intruder is seated against its host
        (:meth:`_seat_intruders`, run by ``_generate_once`` once the room types have
        sized the rooms). No District with a race: nothing changes, and nothing is
        drawn."""
        if not any(d.race for d in districts):
            return
        race_of = {d.id: (d.race or self.race) for d in districts}
        # A throat between two Districts of different H is an ordinary corridor:
        # the scaling tears its rooms apart, and squaring it up again would drag
        # one far out of its District (task 10: 4000 u halls on seed 445520960).
        h_of = {d: semantics.body_height(r) for d, r in race_of.items()}
        by_id = {r.id: r for r in rooms}
        self._throats = {t for t in self._throats
                         if len({h_of.get(by_id[x].district) for x in t}) == 1}
        halls = (self._district_halls(districts)
                 if edges is not None and self._envelope is None else None)
        self._room_race = {r.id: race_of.get(r.district, self.race) for r in rooms}
        fit = edges is not None and self._envelope is None
        # The Thresholds as the engine drew them, at the zone's sizes: each is laid
        # again at that length in its own race's H (:meth:`_fit_thresholds`).
        drawn = [dataclasses.replace(r) for r in rooms] if fit else None
        if halls is not None:
            # A raced District's halls (Req 5), at the zone's sizes.
            self._apply_district_halls(rooms, edges, result, halls)
        self._scale_district_races(rooms, race_of)
        if fit:
            # Then the Thresholds, at the Districts' own sizes.
            self._fit_thresholds(rooms, edges, halls or {}, drawn, race_of, part)
            self._cap_district_halls(rooms, edges, race_of,
                                     {d.id for d in districts if d.race}, part)
            # Each intruder is seated once the rooms have their final sizes (step 120):
            # ``_generate_once`` runs :meth:`_seat_intruders` after the room types.
            self._seat_pending = links > 1 and part is not None

    def _cap_district_halls(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                            race_of: Dict[int, str], raced: set, part=None) -> None:
        """No hall touching a raced District runs over ``HALL_CAP_H`` of its race's H
        (between two Districts, the race that sizes it, the smaller; task 17): first
        the graph's own breaches past it are dropped (:meth:`_drop_far_breaches`).
        A cave's few long tunnels, scaled
        by the hall length and the race, otherwise run far past anything stock has.
        The outlying end moves toward the other along their centres' line, just far
        enough: inside a District, the end farther from its centre, with the rooms a
        throat joins to it; between two, the whole District farther from the
        entrance's. Throats are left alone. Crossings and overlaps are settled after,
        as for every layout."""
        self._hall_cap_h = ({d: semantics.body_height(r) for d, r in race_of.items() if d in raced}
                            or None)
        self._drop_far_breaches(rooms, edges, part)
        throats = self._throats
        clump = list(range(len(rooms)))

        def root(x: int) -> int:
            while clump[x] != x:
                x = clump[x]
            return x
        for i, j in edges:
            if frozenset((rooms[i].id, rooms[j].id)) in throats:
                clump[root(i)] = root(j)
        # Each District's distance from the entrance's (District 0), in Thresholds.
        near: Dict[int, set] = {}
        for i, j in edges:
            di, dj = rooms[i].district, rooms[j].district
            if di != dj:
                near.setdefault(di, set()).add(dj)
                near.setdefault(dj, set()).add(di)
        depth, queue = {0: 0}, [0]
        while queue:
            d = queue.pop(0)
            for e in sorted(near.get(d, ())):
                if e not in depth:
                    depth[e] = depth[d] + 1
                    queue.append(e)
        moved = False
        for _pass in range(HALL_CAP_PASSES):
            over = False
            for i, j in edges:
                a, b = rooms[i], rooms[j]
                di, dj = a.district, b.district
                cap = self._hall_cap(a, b)
                if (cap is None or frozenset((a.id, b.id)) in throats
                        or self._hall_span(a, b) <= cap):
                    continue
                if di == dj:
                    mine = [r for r in rooms if r.district == di]
                    cx = sum(r.center_x for r in mine) / len(mine)
                    cy = sum(r.center_y for r in mine) / len(mine)
                    far, to = ((i, j) if math.hypot(a.center_x - cx, a.center_y - cy)
                               >= math.hypot(b.center_x - cx, b.center_y - cy) else (j, i))
                    if root(far) == root(to):
                        continue
                    group = [k for k in range(len(rooms)) if root(k) == root(far)]
                else:
                    far, to = ((j, i) if depth.get(dj, 1 << 30) >= depth.get(di, 1 << 30)
                               else (i, j))
                    group = [k for k, r in enumerate(rooms) if r.district == rooms[far].district]
                over = True
                vx = rooms[to].center_x - rooms[far].center_x
                vy = rooms[to].center_y - rooms[far].center_y
                start = [(rooms[k].center_x, rooms[k].center_y) for k in group]

                def place(t: float) -> None:
                    for k, (x, y) in zip(group, start):
                        rooms[k].center_x, rooms[k].center_y = x + t * vx, y + t * vy
                lo, hi = 0.0, 1.0
                for _ in range(HALL_CAP_BISECTIONS):
                    mid = (lo + hi) / 2
                    place(mid)
                    lo, hi = (mid, hi) if self._hall_span(a, b) > cap else (lo, mid)
                place(hi)
                moved = True
            if not over:
                break
        if moved:
            self._separate_districts(rooms)

    def _check_link_caps(self, spec: ZoneSpec, rooms: List[RoomSpec]) -> None:
        """A link between two Districts whose built route runs past :meth:`_hall_cap`
        (its race's ``HALL_CAP_H``) redraws the Draw (:class:`DistrictSplitError`), as a
        second link does: the cap is kept on the centres' span, and a route's bends can
        run a third longer (task 17). Nothing without a raced District."""
        if not self._hall_cap_h:
            return
        by = {r.id: r for r in rooms}
        for cor in spec.corridors:
            a, b = by.get(cor.from_room), by.get(cor.to_room)
            if a is None or b is None or a.district == b.district:
                continue
            cap = self._hall_cap(a, b)
            if cap is None:
                continue
            line = corridor_route(cor, by).waypoints
            if sum(math.dist(p, q) for p, q in zip(line, line[1:])) > cap:
                raise DistrictSplitError("link_over_cap")

    def _drop_far_breaches(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                           part) -> None:
        """An intrusion's breaches the graph kept (``part.breaches``) that the race
        scaling carried past what a new breach may run (:meth:`_breach_bound`, measured
        without them, and :meth:`_hall_cap`) are dropped (task 17, archive decision
        21): only the Threshold of a pair is laid where it was drawn, so the graph's
        other links between the two Districts can end anywhere along a giant
        District grown about its centre, and pulling each in drags the others out.
        :meth:`_add_breaches` finds nearer ones on the final rooms."""
        if part is None or not getattr(part, "breaches", None):
            return
        assign = part.assign
        extra = {frozenset(e) for e in part.breaches}
        base = [e for e in edges if frozenset(e) not in extra]
        drop = set()
        for h, t in part.breaches:
            bound = self._breach_bound(rooms, base, assign, {assign[h], assign[t]})
            cap = self._hall_cap(rooms[h], rooms[t])
            if cap is not None:
                bound = min(bound, cap)
            if self._link_span(rooms[h], rooms[t]) > bound:
                drop.add(frozenset((h, t)))
        if drop:
            edges[:] = [e for e in edges if frozenset(e) not in drop]
            part.breaches = [e for e in part.breaches if frozenset(e) not in drop]

    def _hall_cap(self, a: RoomSpec, b: RoomSpec) -> Optional[float]:
        """The longest :meth:`_hall_span` a hall between *a* and *b* may run
        (:meth:`_cap_district_halls`; breaches keep to it too), or None when
        neither is in a raced District."""
        hs = self._hall_cap_h
        if not hs or (a.district not in hs and b.district not in hs):
            return None
        return HALL_CAP_H * semantics.body_height(self._pair_race(a, b))

    def _scale_district_races(self, rooms: List[RoomSpec], race_of: Dict[int, str]) -> None:
        """:meth:`_apply_district_races`'s scaling: each raced District's rooms by
        ``H(race) / H(zone race)`` about its centre, then the Districts apart."""
        h0 = semantics.body_height(self.race)
        for d, race in race_of.items():
            s = semantics.body_height(race) / h0
            mine = [r for r in rooms if r.district == d]
            if s == 1.0 or not mine:
                continue
            cx = sum(r.center_x for r in mine) / len(mine)
            cy = sum(r.center_y for r in mine) / len(mine)
            for r in mine:
                r.center_x = cx + (r.center_x - cx) * s
                r.center_y = cy + (r.center_y - cy) * s
                r.width *= s
                r.depth *= s
                r.height *= s
        self._separate_districts(rooms)

    # District hall lengths (district races Req 5; archive decision 4). A District
    # carrying a race of its own with a hall length default
    # (``semantics.race_hall_length``; none since step 393) has halls that much longer than
    # the plan's Hall length gives the zone; a Threshold takes the mean of its two
    # ends. Every length is set as a share of the one the layout drew (measured
    # by :meth:`_hall_span`), so a District's halls at 1 are left as they stand
    # and the zone's Hall length (step 30) carries through. An Envelope build (an
    # outdoor dungeon) is left alone: the fit to the hill shrinks any run back
    # (step 30 decision 2).

    @staticmethod
    def _district_halls(districts: list) -> Optional[Dict[int, float]]:
        """Each District's hall length default (1 without a race of its own), or
        None when every one is 1: then nothing is moved."""
        halls = {d.id: semantics.race_hall_length(d.race) if d.race else 1.0
                 for d in districts}
        return None if all(v == 1.0 for v in halls.values()) else halls

    @staticmethod
    def _hall_span(a: RoomSpec, b: RoomSpec, k: float = 1.0) -> float:
        """About how long the hall between *a* and *b* runs door to door, their
        centres' offset scaled by *k*: the wall gap on the axis it leaves by (the
        wider gap, as ``routing.exit_axis_x`` picks) and the jog across it
        between the two walls' middles."""
        cx, cy = k * abs(b.center_x - a.center_x), k * abs(b.center_y - a.center_y)
        gx, gy = cx - (a.width + b.width) / 2, cy - (a.depth + b.depth) / 2
        return max(0.0, gx) + cy if gx >= gy else max(0.0, gy) + cx

    def _link_span(self, a: RoomSpec, b: RoomSpec) -> float:
        """:meth:`_hall_span`, but for a link between rooms of two races' H that runs
        straight across the span they share (:meth:`_races_differ`), just the wall
        gap: what a breach or stand-in between them would be built at (task 17)."""
        if self._races_differ(a, b):
            ex = self._exit_axis_x(a, b)
            if self._straight_across(a, b, ex) is not None:
                if ex:
                    return max(0.0, abs(b.center_x - a.center_x) - (a.width + b.width) / 2)
                return max(0.0, abs(b.center_y - a.center_y) - (a.depth + b.depth) / 2)
        return self._hall_span(a, b)

    def _median_span(self, pairs, k: float = 1.0) -> float:
        """The median :meth:`_hall_span` of *pairs* (room pairs) at offset scale *k*."""
        g = sorted(self._hall_span(a, b, k) for a, b in pairs)
        return g[len(g) // 2]

    def _apply_district_halls(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                              result, halls: Dict[int, float]) -> None:
        """The halls inside each District with a default ``f`` != 1: their median
        :meth:`_hall_span` f times the drawn one.

        - A spring placement (the graph engine, not jittered) is relaxed again from
          where it stands (``embed.spring_relax``) with a run per edge (``runs``):
          the edge's wall gap along its side, times f in such a District (its own
          gap elsewhere, so it holds). Each edge keeps its wall side, so the
          graph's drawing holds. Loops fight a uniform stretch (the rooms keep
          their sizes), so the District's runs are scaled again by what it fell
          short, up to ``HALL_RELAX_ROUNDS`` relaxations; then the rooms are
          separated as the engine does.
        - A scatter (classic) or a jittered placement (a cave's offsets and throats,
          which a plain relax would pull back to centred) scales the District's
          offsets from its centre, as a District race does (task 4), by the k that
          gives it. Rooms a throat joins (step 29) move as one, so a throat keeps
          its gap and is left out of the median."""
        rec = getattr(result, "record", None) or {}
        if (rec.get("engine") == "graph" and rec.get("placement") == "spring"
                and not getattr(result, "jittered", False)):
            self._relax_district_halls(rooms, edges, result, halls)
            return
        throats = self._throats
        for d, f in halls.items():
            mine = [k for k, r in enumerate(rooms) if r.district == d]
            inside = set(mine)
            joined = [(i, j) for i, j in edges if i in inside and j in inside]
            pairs = [(rooms[i], rooms[j]) for i, j in joined
                     if frozenset((rooms[i].id, rooms[j].id)) not in throats]
            if f == 1.0 or not pairs:
                continue
            want = f * self._median_span(pairs)
            lo, hi = 1.0, max(1.0, f)        # k = f makes every span at least f-fold
            for _ in range(HALL_K_BISECTIONS):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if self._median_span(pairs, mid) < want else (lo, mid)
            k = (lo + hi) / 2
            ox = sum(rooms[i].center_x for i in mine) / len(mine)
            oy = sum(rooms[i].center_y for i in mine) / len(mine)
            # Throat clumps (rooms a throat joins) move by their centroid's shift.
            clump = {i: i for i in mine}

            def root(x: int) -> int:
                while clump[x] != x:
                    x = clump[x]
                return x
            for i, j in joined:
                if frozenset((rooms[i].id, rooms[j].id)) in throats:
                    clump[root(i)] = root(j)
            groups: Dict[int, List[int]] = {}
            for i in mine:
                groups.setdefault(root(i), []).append(i)
            for g in groups.values():
                gx = sum(rooms[i].center_x for i in g) / len(g)
                gy = sum(rooms[i].center_y for i in g) / len(g)
                dx, dy = (gx - ox) * (k - 1.0), (gy - oy) * (k - 1.0)
                for i in g:
                    rooms[i].center_x += dx
                    rooms[i].center_y += dy
        self._separate_districts(rooms)

    def _relax_district_halls(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                              result, halls: Dict[int, float]) -> None:
        """:meth:`_apply_district_halls` for a spring placement."""
        from .topology.embed import RUN_FACTOR, Storey, spring_relax
        ids = [r.id for r in rooms]
        levels, lh = result.levels, result.level_height or 0.0
        by_d: Dict[int, List[Tuple[int, int]]] = {}
        gaps: Dict[frozenset, float] = {}
        for i, j in edges:
            a, b = rooms[i], rooms[j]
            gx = abs(b.center_x - a.center_x) - (a.width + b.width) / 2
            gy = abs(b.center_y - a.center_y) - (a.depth + b.depth) / 2
            gaps[frozenset((a.id, b.id))] = max(gx, gy, 1.0)
            # A Threshold holds here; :meth:`_fit_thresholds` lays it. So
            # does an edge between two Levels: its rooms stand over each other (a gap
            # of 1) and no run lengthens its span, which held the median back while
            # the District's other runs were scaled on without end (task 10).
            if (a.district == b.district and halls[a.district] != 1.0
                    and (not levels or levels[i] == levels[j])):
                by_d.setdefault(a.district, []).append((i, j))
        if not by_d:
            return
        nodes = {r.id: Storey(levels[k] if levels else 0, (levels[k] * lh) if levels else 0.0,
                              r.height) for k, r in enumerate(rooms)}
        pos = {r.id: (r.center_x, r.center_y) for r in rooms}
        half = {r.id: (r.width / 2, r.depth / 2) for r in rooms}
        # The engine's run (``_layout_context``), which sets how far rooms repel.
        run = ((RUN_FACTOR if self.run_factor is None else self.run_factor)
               * hall_run_scale(self._hall_profile, self.hall_length) * self.corridor_width)
        pairs = {d: [(rooms[i], rooms[j]) for i, j in es] for d, es in by_d.items()}
        drawn = {d: self._median_span(ps) for d, ps in pairs.items()}
        scale = {d: halls[d] for d in by_d}
        best = None
        for _round in range(HALL_RELAX_ROUNDS):
            runs = dict(gaps)
            for d, es in by_d.items():
                for i, j in es:
                    e = frozenset((ids[i], ids[j]))
                    runs[e] = gaps[e] * scale[d]
            out = spring_relax(ids, [(ids[i], ids[j]) for i, j in edges], pos, half, nodes,
                               run, self.corridor_width + 1.0, runs=runs)
            for r in rooms:
                r.center_x, r.center_y = out[r.id]
            got = {d: self._median_span(ps) / max(drawn[d], 1e-9) for d, ps in pairs.items()}
            miss = max(abs(got[d] / halls[d] - 1.0) for d in got)
            if best is None or miss < best[0]:
                best = (miss, out)
            if miss <= HALL_RELAX_TOLERANCE:
                break
            for d in scale:
                scale[d] = min(scale[d] * halls[d] / max(got[d], 1e-9),
                               HALL_SCALE_CAP * halls[d])
        for r in rooms:
            r.center_x, r.center_y = best[1][r.id]
        if not levels:
            self._separate_rooms(rooms)
        else:
            for lv in sorted(set(levels)):
                self._separate_rooms([r for k, r in enumerate(rooms) if levels[k] == lv])

    def _fit_thresholds(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                        halls: Dict[int, float], drawn: List[RoomSpec],
                        race_of: Dict[int, str], part=None) -> None:
        """Each Threshold laid again as the engine drew it, in the H of the race that
        sizes it (the smaller of its two Districts', :meth:`_pair_race`; task 17,
        archive decision 21). The race scaling grows a District about its own centre,
        which carries its Threshold room far out and leaves the Districts beyond it
        wherever the push apart puts them. Here the Districts beyond (away from the
        entrance's, District 0) move together until the Threshold's far room stands
        off its near one as in *drawn* (the engine's rooms, at the zone's sizes): the
        same side and the same wall gap and jog, times ``k = f * H(link race) /
        H(zone race)``, ``f`` the mean hall default of its ends at that race (a goblin
        hole into giants keeps a goblin hall's length; a Threshold between two giant
        Districts takes their mean, decision 4). No hall inside a District changes;
        then the Districts are pushed apart again. The Threshold is *part*'s, else
        the first edge joining the two."""
        near: Dict[int, List[Tuple[int, int]]] = {}
        for i, j in edges:
            di, dj = rooms[i].district, rooms[j].district
            if di != dj:
                near.setdefault(di, []).append((i, j))
                near.setdefault(dj, []).append((j, i))
        cut = {frozenset((rooms[p].district, rooms[c].district)): (p, c)
               for p, c in (part.thresholds if part is not None else ())}
        h0 = semantics.body_height(self.race)
        seen, queue, moved = {0}, [0], False
        while queue:
            d = queue.pop(0)
            for i, j in near.get(d, ()):
                dj = rooms[j].district
                if dj in seen:
                    continue
                seen.add(dj)
                queue.append(dj)
                t = cut.get(frozenset((d, dj)))
                if t is not None:
                    i, j = t if rooms[t[0]].district == d else (t[1], t[0])
                hd = semantics.body_height(race_of.get(d, self.race))
                he = semantics.body_height(race_of.get(dj, self.race))
                h = min(hd, he)
                ends = [x for x, hx in ((d, hd), (dj, he)) if hx == h]
                k = sum(halls.get(x, 1.0) for x in ends) / len(ends) * h / h0
                # The Districts beyond the Threshold: those reached from dj not via d.
                beyond, stack = {dj}, [dj]
                while stack:
                    x = stack.pop()
                    for _p, q in near.get(x, ()):
                        dq = rooms[q].district
                        if dq != d and dq not in beyond:
                            beyond.add(dq)
                            stack.append(dq)
                p0, q0 = drawn[i], drawn[j]
                a, b = rooms[i], rooms[j]
                ox, oy = q0.center_x - p0.center_x, q0.center_y - p0.center_y
                gx = abs(ox) - (p0.width + q0.width) / 2
                gy = abs(oy) - (p0.depth + q0.depth) / 2
                if gx >= gy:
                    tx = math.copysign((a.width + b.width) / 2 + k * max(gx, 0.0), ox)
                    ty = k * oy
                else:
                    tx = k * ox
                    ty = math.copysign((a.depth + b.depth) / 2 + k * max(gy, 0.0), oy)
                sx = a.center_x + tx - b.center_x
                sy = a.center_y + ty - b.center_y
                if abs(sx) <= 1e-9 and abs(sy) <= 1e-9:
                    continue
                for r in rooms:
                    if r.district in beyond:
                        r.center_x += sx
                        r.center_y += sy
                moved = True
        if moved:
            self._separate_districts(rooms)

    # An intruder seated against its host (step 32 task 1). The race scaling grows a
    # giant host about its own centre and :meth:`_fit_thresholds` lays the intruder off
    # one host room by its Threshold, so its other rooms end far from every other host
    # wall and no goblin-length breach fits. The intruder District (with the Districts
    # beyond it) is moved whole, by a rigid motion, to where most of its rooms face
    # host rooms within the breach bound: its own halls keep their lengths exactly.

    def _seat_intruders(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                        part, levels: Optional[Sequence[int]] = None,
                        heights: bool = False, stack: bool = False) -> bool:
        """Each intrusion Threshold pair in turn (District order): when fewer than
        ``INTRUSION_LINKS`` of the intruder's rooms face a host room within
        :meth:`_breach_bound` (and :meth:`_hall_cap`), the intruder and the Districts
        beyond it are turned (a quarter turn or a mirror, ``SEAT_TURNS``) and moved to
        the place, on a grid of ``SEAT_STEP`` bounds over the host, where most do,
        then the most host rooms, then the Threshold's own two rooms still in reach,
        then the least move. A place is taken only where no moved room comes within
        :meth:`_room_gap` of another room, no hall of either side runs through a room
        of the other, and a pair on one Level within the Threshold's reach is had (the
        Threshold's own, else the nearest becomes the Threshold). A room's corridors
        stay under the breach degree cap. With *heights* (the floors set, step 142) a
        pair is in reach only where the breach pass would lay it (:meth:`_add_breaches`:
        its rise within the run's grade, nothing in its way), and the Threshold kept only
        within its own grade. Draws nothing; with nothing better, nothing moves. True
        when an intruder moved. *stack* (on the floors, step 232): a seat by near floors
        may stand a room over or under another Level's (:meth:`_seat_intruder`)."""
        near = self._district_near(rooms, edges)
        moved = stacked = False
        for n in range(len(part.thresholds)):
            # On the floors, the rooms the pairs before this one would spend (step 236).
            spent = {} if heights else None
            for m in range(n if heights else 0):
                self._seat_intruder(rooms, edges, part, m, near, levels, True, measure=True,
                                    spent=spent)
            got = self._seat_intruder(rooms, edges, part, n, near, levels, heights,
                                      stack_ok=stack, spent=spent)
            moved = bool(got) or moved
            stacked = stacked or got == "near"
        if moved:
            # A seat by near floors may leave a room over or under another Level's room it
            # clears (step 232), and the separation after keeps it there.
            self._separate_districts(rooms, storeys=self._storeys(rooms) if stacked else None)
        return moved

    @staticmethod
    def _district_near(rooms: List[RoomSpec], edges: List[Tuple[int, int]]) -> Dict[int, set]:
        """Each District's neighbours over the edges."""
        near: Dict[int, set] = {}
        for i, j in edges:
            di, dj = rooms[i].district, rooms[j].district
            if di != dj:
                near.setdefault(di, set()).add(dj)
                near.setdefault(dj, set()).add(di)
        return near

    def _seat_on_floors(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]], part,
                        levels, entrance: int) -> None:
        """The intruders seated again once the floors are set (step 142): each pair's reach
        counted on the breach pass's own test (:meth:`_seat_intruders` with *heights*), the
        rooms separated and the floors relaxed over the runs a move changed. The relax and
        the separation can undo what the seat counted, so the move stands only where every
        pair then has at least the reach it had and one has more, on one Level or across
        Levels too (stairs, step 187); else all goes back. Where nothing stands on a stacked
        build, the seats are tried once more with *stack* (step 232, P-7-99): a seat by near
        floors may then stand a room over or under another Level's, weighed on what it costs
        every pair. Only then: a seat that stands without it is kept as it was (raced graph
        moderate 16 seed 2005's warren, seated by plan, keeps the mine's breaches that a
        stacked seat let the mine's own seat after it crowd onto one warren room).
        Step 236 (P-7-103, P-7-104): every count sees the rooms the pairs before it spend
        (:meth:`_seat_intruder`'s *spent*), and on a stacked build the stacked seat is tried
        where the plain one stands too, taken only where every pair keeps the reach the
        plain seat gave it and the breaches the counts would lay climb less (raced graph
        moderate 16 seed 2005: a 253 u stair to 4 u)."""
        def reach(wide=False) -> list:
            # Each pair's count spends its rooms for the next (step 236), in the breach
            # pass's order.
            near, spent = self._district_near(rooms, edges), {}
            return [self._seat_intruder(rooms, edges, part, n, near, levels, True,
                                        measure=wide if isinstance(wide, str)
                                        else "wide" if wide else True, spent=spent)
                    for n in range(len(part.thresholds))]

        def gains(was: list, now: list) -> bool:
            return (len(now) == len(was)
                    and all(a is None or (b is not None and b[0] >= a[0])
                            for a, b in zip(was, now))
                    and any(a is not None and b is not None and b[0] > a[0]
                            for a, b in zip(was, now)))

        # Off a stacked build every pair is on one Level: the two counts are one.
        # A seat by near floors (step 227) stands where every pair then has at least the
        # reach by near stairs it had and one has more, by near stairs at least what it had
        # by any stair, and on one Level at least what it had.
        was = reach()
        was_wide = reach(True) if levels is not None else None
        was_near = reach("near") if levels is not None else None
        was_any = reach("any") if levels is not None else None
        def snap() -> tuple:
            return ([(r.center_x, r.center_y, r.width, r.depth, r.floor_z) for r in rooms],
                    list(edges), list(part.thresholds), list(part.breaches))

        def put(state: tuple) -> None:
            for r, (x, y, w, d, z) in zip(rooms, state[0]):
                r.center_x, r.center_y, r.width, r.depth, r.floor_z = x, y, w, d, z
            edges[:] = state[1]
            part.thresholds[:] = state[2]
            part.breaches[:] = state[3]

        def climbs() -> list:
            # The rises of the breaches the counts would lay, every pair in turn under
            # the cap by stairs of any length, tallest first (step 236).
            near, spent, out = self._district_near(rooms, edges), {}, []
            for n in range(len(part.thresholds)):
                self._seat_intruder(rooms, edges, part, n, near, levels, True,
                                    measure="any", spent=spent, picks=out)
            return sorted(out, reverse=True)

        keep = snap()
        stood = None
        for stack in ((False, True) if self._stack is not None else (False,)):
            if not self._seat_intruders(rooms, edges, part, levels, heights=True, stack=stack):
                continue
            self._separate_rooms(rooms, storeys=self._storeys(rooms), throats=self._throats)
            self._relax_semantic_floors(rooms, edges, entrance)
            now = reach()

            def near_gains() -> bool:
                near_now = reach("near")
                if was_near is None or not gains(was_near, near_now):
                    return False
                # Each pair keeps, by near floors alone, the reach it had by any stair (a
                # far stair given up is a breach the pass may not find again), and none
                # loses reach on one Level (raced graph dramatic 24 seed 2028 lost a breach
                # to another pair's move without this).
                return all(a is None or (b is not None and b[0] >= a[0])
                           for a, b in list(zip(was_any, near_now)) + list(zip(was, now)))

            if gains(was, now) or (was_wide is not None and gains(was_wide, reach(True))) \
                    or near_gains():
                if not stack and self._stack is not None:
                    # A seat by near floors is tried where the plain one stands too (step
                    # 236, P-7-104), and taken only where every pair keeps the reach the
                    # plain seat gave it and the breaches the counts would lay climb less.
                    stood = (snap(), now, reach("near"), reach("any"), climbs())
                    put(keep)
                    continue
                if stood is None or (all(
                        a is None or (b is not None and b[0] >= a[0])
                        for was_s, now_s in ((stood[1], now), (stood[2], reach("near")),
                                             (stood[3], reach("any")))
                        for a, b in zip(was_s, now_s)) and climbs() < stood[4]):
                    stood = None
                    break
            put(keep)
        if stood is not None:
            put(stood[0])
        self._shapes = {}

    def _route_rects(self, rooms: List[RoomSpec], i: int, j: int) -> list:
        """The floor rects of the i-j corridor as :meth:`_crossed_room` plans it."""
        a, b = rooms[i], rooms[j]
        hw = self._cw(a, b) / 2
        return route_footprint(self._flat_route(a, b, hw), hw)

    def _seat_intruder(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]], part,
                       n: int, near: Dict[int, set], levels, heights: bool = False,
                       measure=False, stack_ok: bool = False,
                       spent: Optional[dict] = None, picks: Optional[list] = None):
        """:meth:`_seat_intruders` for Threshold *n*; True when the intruder moved (``"near"``
        when it moved by near floors with *stack_ok*, step 232: its rooms may then stand
        over or under another Level's). With
        *measure*, nothing moves: the pair's reach as it stands (None with no bound), on one
        Level, or with ``"wide"`` across Levels too.
        *spent* (step 236, P-7-103): the breaches the pairs before this one would lay, as
        the breach pass lays them first (:meth:`_spend`): the count sees a host room that
        is their intruder room (or an intruder room that is their host room) with that
        much less room under the breach degree cap; a measure adds this pair's own first
        round to it, for the pairs after (with *picks*, all its breaches, their rises
        noted there).
        Step 276 (P-7-112): a host room's room under the cap counts every corridor it has,
        the pair's own Threshold too, as the breach pass does, and only a new link needs
        room: a link the pair has (its Threshold, a breach laid) is counted where it is."""
        import numpy as np
        p, c = part.thresholds[n]
        host, intr = rooms[p].district, rooms[c].district
        beyond, stack = {intr}, [intr]
        while stack:
            x = stack.pop()
            for q in near.get(x, ()):
                if q != host and q not in beyond:
                    beyond.add(q)
                    stack.append(q)
        inb = [r.district in beyond for r in rooms]
        blk = [k for k in range(len(rooms)) if inb[k]]
        rest = [k for k in range(len(rooms)) if not inb[k]]
        hs = [k for k in rest if rooms[k].district == host]
        ts = [k for k in blk if rooms[k].district == intr]
        bound = self._breach_bound(rooms, edges, part.assign, {host, intr})
        if bound <= 0.0 or not hs or not ts:
            return None if measure else False
        cap = self._hall_cap(rooms[p], rooms[c])
        reach = max(self._link_span(rooms[p], rooms[c]), bound)
        if cap is not None:
            bound, reach = min(bound, cap), min(reach, cap)
        want = _districts.INTRUSION_LINKS
        deg_cap = self._breach_degree_cap(len(rooms), len(set(part.assign)))
        # Every corridor of a host room, the pair's own Threshold too, as the breach pass
        # counts it under the cap; a link the pair has needs no room (step 276, P-7-112).
        joined = {frozenset(e) for e in edges}
        full = {}
        for e in joined:
            for q in e:
                full[q] = full.get(q, 0) + 1
        deg = {k: full.get(k, 0) for k in hs}
        # A host room that is another pair's intruder room, spent by that pair's breaches
        # first, is spent for this one, and an intruder room that is another pair's host
        # room the same (step 236, P-7-103): the breach pass lays the pairs in Threshold
        # order under one degree cap. A room on the same side of both (one host of two
        # intruders) is left as it was: the pass may move a link of it to another wall.
        held = {}
        if spent is not None and deg_cap is not None:
            held = {k: spent.get(("t", k), 0) for k in hs}
            held.update({t: spent.get(("h", t), 0) for t in ts})
        room_left = np.array([want if deg_cap is None
                              else max(0, int(deg_cap) - deg[k] - held.get(k, 0))
                              for k in hs])
        linked = np.array([[frozenset((h, t)) in joined for h in hs] for t in ts],
                          dtype=bool).reshape(len(ts), len(hs))

        def hosted(ok):
            # The links in reach the host rooms can carry, over the last two axes (intruder,
            # host room): those the pair has, and new ones up to each room's room left.
            return ((ok & linked).sum(axis=-2)
                    + np.minimum((ok & ~linked).sum(axis=-2), room_left)).sum(axis=-1)

        # An intruder room with no room left takes no new breach (its links stand).
        t_open = np.array([[frozenset((h, t)) in joined or t == c or not held.get(t)
                            or full.get(t, 0) + held[t] < deg_cap for h in hs] for t in ts])
        crossed = self._crossed_room if self.corridor_clearance else self._crossed_room_centreline
        blocked = self._breach_blocked(rooms) if heights else None

        def stands(h: int, t: int, built: bool = True) -> bool:
            # On the floors (step 142): the breach pass's own test past the span; *built*,
            # a stair's route within the bound as well (step 187).
            if not heights:
                return levels is not None or crossed(rooms, h, t) is None
            return (abs(rooms[h].floor_z - rooms[t].floor_z)
                    <= self._edge_cap(rooms, h, t) + 1e-6 and not blocked(h, t)
                    and not (built and self._stair_over(rooms, h, t, bound)))

        # How many of the intruder's storeys each pair climbs (step 227, P-7-97), as the
        # breach pass orders its breaches (:meth:`_breach_climb`): a seat moves in plan
        # only, so a pair's climb is the same wherever the intruder sits. Near floors are
        # within one storey of the nearest any stair of the pair joins: a climb of at most
        # *near_c*.
        climbs = (np.array([[self._breach_climb(rooms, part.assign, intr, h, t) for h in hs]
                            for t in ts]) if heights and self._stack is not None else None)
        near_c = (int(climbs[climbs > 0].min()) + 1
                  if climbs is not None and (climbs > 0).any() else None)

        def counted(wide):
            """The pairs a seat counts: on one Level; *wide*, on two as well (a planned
            stair, as the breach pass lays one, within its bound as built: step 187);
            ``"near"``, on one Level or by a stair between near floors (step 227)."""
            if wide == "near":
                return climbs <= near_c
            if wide or levels is None:
                return np.ones((len(ts), len(hs)), dtype=bool)
            return np.array([[levels[h] == levels[t] for h in hs] for t in ts])

        level = counted(False)

        def exact(wide, built: bool = True, th: bool = True,
                  charge: bool = False) -> Tuple[int, int, int]:
            """(rooms of the intruder in reach, host rooms in reach, Threshold kept);
            *built* False, a stair counted as the breach pass lays it, however long;
            *th* False, the Threshold's own pair not counted (a breach is another pair);
            *charge*, the breaches the pass would lay for the pair added to *spent*."""
            if heights:
                self._shapes = {}
            same = counted(wide) & t_open
            if not th:
                same[ts.index(c), hs.index(p)] = False
            ok = np.zeros((len(ts), len(hs)), dtype=bool)
            # Each sum is capped at *want*, so the pairs are judged (a stair's shape is
            # planned) only until all three reach it, one Level first.
            pend = sorted((not level[a][b], a, b) for a, t in enumerate(ts)
                          for b, h in enumerate(hs)
                          if same[a][b] and self._link_span(rooms[h], rooms[t]) <= bound)
            for _st, a, b in pend:
                if (not charge and ok.any(axis=1).sum() >= want
                        and ok.any(axis=0).sum() >= want
                        and hosted(ok) >= want):
                    break
                ok[a, b] = stands(hs[b], ts[a], built)
            if heights and built and not (ok.any(axis=1).sum() >= want
                                          and hosted(ok) >= want):
                # A stair past the bound as built (step 299, P-7-118): the breach pass
                # still lays one where nothing within the bound gives the pair its link
                # (its longer-stair tier, step 203), held near the length its climb needs
                # (step 279), so the count sees it too. Raced graph moderate 16 seeds 2017
                # and 2019 counted 0 for such a pair, the seat looked no further, and the
                # pair was built with its Threshold alone (now 3 links each). The routes
                # it tries are put back: a count draws and keeps nothing.
                routes = dict(self._stair_route)
                for _st, a, b in pend:
                    if ok.any(axis=1).sum() >= want and hosted(ok) >= want:
                        break
                    if (not ok[a, b] and not level[a][b]
                            and stands(hs[b], ts[a], False)
                            and self._stair_in_cap(rooms, hs[b], ts[a], bound)):
                        ok[a, b] = True
                self._stair_route, self._shapes = routes, {}
            got = min(int(ok.any(axis=1).sum()),
                      int(hosted(ok)), want)
            if heights and th and measure in (True, "wide") and got > 0:
                # The count asks the conflict pass's judge (step 295, P-7-113): a pair it
                # counts is one the breach pass would lay only where the judge keeps it
                # (straight or on a detour), so the count is the links the pass can lay.
                def judge(okm):
                    return self._judged_reach(
                        rooms, edges, part, n, want, deg_cap,
                        [(hs[b], ts[a]) for _l, a, b in sorted(
                            (self._link_span(rooms[hs[b]], rooms[ts[a]]), a, b)
                            for a, b in zip(*np.nonzero(okm & ~linked)))])
                judged = judge(ok)
                if judged is not None and judged < got:
                    # The loops above stop once *want* pairs stand, before the judge: where
                    # it refuses some, the pairs past that stop are the pass's next tries
                    # (S-393: raced graph moderate 16 seed 2017 counted 2 for a pair whose
                    # judge refused two of its first three, and the pass laid its third
                    # breach, room_5-room_15, past them). Offered too, as the loops judge
                    # them; the routes they plan are put back.
                    routes, more = dict(self._stair_route), ok.copy()
                    for _st, a, b in pend:
                        if not more[a, b]:
                            more[a, b] = stands(hs[b], ts[a], built) or (
                                heights and built and not level[a][b]
                                and stands(hs[b], ts[a], False)
                                and self._stair_in_cap(rooms, hs[b], ts[a], bound))
                    self._stair_route, self._shapes = routes, {}
                    wider = judge(more)
                    if wider is not None:
                        judged = max(judged, wider)
                if judged is not None:
                    got = min(got, judged)
            if charge and spent is not None and deg_cap is not None:
                self._spend(rooms, edges, ok, hs, ts, climbs, full, spent, deg_cap,
                            (want if picks is not None else min(2, want)), picks)
            kept = self._link_span(rooms[p], rooms[c]) <= reach and (
                not heights or abs(rooms[p].floor_z - rooms[c].floor_z)
                <= self._edge_cap(rooms, p, c) + 1e-6)
            return got, min(int(ok.any(axis=0).sum()), want), int(kept)

        # Reach on one Level; ``measure="wide"``, across Levels too (stairs, step 187);
        # ``"near"``, by stairs of any length between near floors, and ``"any"``, by stairs
        # of any length, each but the Threshold's own pair (step 227).
        if measure == "near":
            if near_c is None:
                if spent is not None:
                    exact(True, built=False, th=False, charge=True)
                return None
            return exact("near", built=False, th=False, charge=True)
        if measure == "any":
            return exact(True, built=False, th=False, charge=True)
        if measure:
            return exact(measure == "wide", charge=True)
        # On the floors an intruder moves only where no breach is left in reach (its
        # Threshold's rooms alone): a move risks the breaches it has to the passes after.
        # A pair whose reach by stairs of any length is more than by near floors (step 227)
        # looks by near floors alone.
        need = 2 if heights else want
        base = exact(False)
        looks = (False, True, "near") if heights else (False,)
        any_r = exact(True, built=False, th=False)[0] if near_c is not None else 0
        if base[0] >= need:
            if near_c is None or exact("near", built=False, th=False)[0] >= any_r:
                return False
            looks = ("near",)
        # What a seat by near floors may not cost (step 232, P-7-99): :meth:`_seat_on_floors`
        # keeps such a move only where no pair then has less reach on one Level than it
        # had. The seat's own count can't see that, so each pick is weighed on it here:
        # its own pair's reach on one Level, and each other pair's on one Level and by
        # near floors.
        level0 = base[0]
        others = [m for m in range(len(part.thresholds)) if m != n] if stack_ok else []

        def costs() -> list:
            # Every pair in the breach pass's order, each count spending its rooms for the
            # next (step 236); this pair's own is not weighed here.
            lv_s, nr_s, out = {}, {}, []
            for m in range(len(part.thresholds)):
                got = (self._seat_intruder(rooms, edges, part, m, near, levels, True,
                                           measure=True, spent=lv_s),
                       self._seat_intruder(rooms, edges, part, m, near, levels, True,
                                           measure="near", spent=nr_s))
                if m in others:
                    out.append(got)
            return out

        def dearer(was: list) -> bool:
            if exact(False)[0] < level0:
                return True
            for (lv, nr), (lv1, nr1) in zip(was, costs()):
                if lv is not None and (lv1 is None or lv1[0] < lv[0]):
                    return True
                if nr is not None and (nr1 is None or nr1[0] < nr[0]):
                    return True
            return False

        was_others = None
        # The block about the intruder's centroid; the host and the rest stay.
        px = sum(rooms[k].center_x for k in ts) / len(ts)
        py = sum(rooms[k].center_y for k in ts) / len(ts)
        start = {k: (rooms[k].center_x, rooms[k].center_y, rooms[k].width, rooms[k].depth)
                 for k in blk}
        # The rest's corridors stay put while the intruder moves: planned once.
        fixed = {(i, j): self._route_rects(rooms, i, j) for i, j in edges
                 if not inb[i] and not inb[j]}
        rest_rects = np.array([r for rs in fixed.values() for r in rs] or np.zeros((0, 4)))
        blk_rects = [(r[0] - px, r[1] - py, r[2] - px, r[3] - py) for i, j in edges
                     if inb[i] and inb[j] for r in self._route_rects(rooms, i, j)]
        R = np.array([[rooms[k].center_x, rooms[k].center_y, rooms[k].width, rooms[k].depth]
                      for k in rest])
        Hm = np.array([[rooms[k].center_x, rooms[k].center_y, rooms[k].width, rooms[k].depth]
                       for k in hs])
        gap = np.array([[self._room_gap(rooms[k], rooms[m]) for m in rest] for k in blk])
        # A seat by near floors (step 232, P-7-99) may stand a moved room over or under a
        # room of another Level whose floor and ceiling bands keep the Slab between them, as
        # the separation leaves a stacked build's rooms: a seat moves in plan only, so the
        # bands, and which pairs clear, are the same at every place. The other looks read
        # plan alone (their moves are kept on counts that can't see a stair given up).
        from .topology.embed import may_overlap_in_plan
        storeys = self._storeys(rooms) if heights and stack_ok and "near" in looks else None
        none_over = np.zeros((len(blk), len(rest)), dtype=bool)
        over_near = (np.array([[may_overlap_in_plan(storeys[k], storeys[m]) for m in rest]
                               for k in blk]) if storeys is not None else none_over)
        cw = np.array([[self._cw(rooms[h], rooms[t]) for h in hs] for t in ts])
        differ = np.array([[self._races_differ(rooms[h], rooms[t]) for h in hs] for t in ts])
        rise = np.array([[abs(rooms[h].floor_z - rooms[t].floor_z) for h in hs] for t in ts])
        from .topology.embed import STRAIGHT_NEED
        step = max(SEAT_STEP * bound, 2.0 * self._cw(rooms[p], rooms[c]))
        grid_x = np.arange((Hm[:, 0] - Hm[:, 2] / 2).min() - bound,
                           (Hm[:, 0] + Hm[:, 2] / 2).max() + bound + step, step)
        grid_y = np.arange((Hm[:, 1] - Hm[:, 3] / 2).min() - bound,
                           (Hm[:, 1] + Hm[:, 3] / 2).max() + bound + step, step)
        trow = [blk.index(t) for t in ts]
        hrow = [rest.index(h) for h in hs]
        ci, pi = ts.index(c), hs.index(p)
        # Each intruder room's gap to each host room (step 187): a raced pair's gap is the
        # wider race's corridor plus 1 (giants 67 u) and its bound may be the goblin halls'
        # (72 u), a window the grid's step (a third of a bound, at least two corridor
        # widths) steps over: for each pair whose window is narrower than the step, the
        # places that set it just past that gap, or centred on one another, are tried too.
        g_th = gap[np.ix_(trow, hrow)] + SEAT_CONTACT
        narrow = bound - g_th < step

        def place(turn: int, nx: float, ny: float) -> None:
            k, mirror = SEAT_TURNS[turn]
            for q in blk:
                x, y, w, d = start[q]
                ox, oy = _turn(x - px, y - py, k, mirror)
                r = rooms[q]
                r.center_x, r.center_y = nx + ox, ny + oy
                r.width, r.depth = (d, w) if k % 2 else (w, d)

        # A seat is looked for on one Level, on the grid; where none is found and the pair
        # has no breach in reach even by stair, again (step 187) with pairs across Levels
        # counted (stairs) and the places that set a pair just past its room gap tried too.
        # That second look is taken on the floors only, where a move stands only if the
        # breach pass's own test then counts more (:meth:`_seat_on_floors`): before them a
        # stair's flight, and so its length as built, isn't known.
        # A third look (step 227, P-7-97): a pair whose breaches the breach pass would lay
        # only by stairs climbing past near floors (a warren under a giant hall five of its
        # storeys up, 440 u) is seated where stairs of any length between near floors give
        # it at least as many; the breach pass lays those first (:meth:`_breach_climb`).
        best = None
        for wide in looks:
            if wide is True:
                # A pair with a breach the breach pass would lay, by a stair of any
                # length, looks only by near floors; the rest count a stair only within
                # the bound.
                if exact(True, built=False)[0] >= 2:
                    continue
                base = exact(True)
            elif wide == "near":
                if near_c is None:
                    break
                base = exact("near", built=False, th=False)
                if base[0] >= any_r:
                    break
            same = counted(wide)
            stair = ~level if wide else np.zeros_like(same)
            over = over_near if wide == "near" else none_over
            cands = []
            for turn, (k, mirror) in enumerate(SEAT_TURNS):
                off = np.array([_turn(rooms[q].center_x - px, rooms[q].center_y - py, k, mirror)
                                for q in blk])
                wd = np.array([(rooms[q].depth, rooms[q].width) if k % 2 else
                               (rooms[q].width, rooms[q].depth) for q in blk])
                touch = []
                for z, g in ((0, grid_x), (1, grid_y)):
                    o_t, s_t = off[trow, z][:, None], wd[trow, z][:, None]
                    h_c, h_s = Hm[:, z][None, :], Hm[:, 2 + z][None, :]
                    reach_ = (s_t + h_s) / 2 + g_th
                    at = [g]
                    if wide:
                        pick = same & narrow
                        at += [(h_c - o_t)[pick], (h_c + reach_ - o_t)[pick],
                               (h_c - reach_ - o_t)[pick]]
                    touch.append(np.unique(np.round(np.concatenate(at), 3)) if wide else g)
                gx, gy = touch
                GX, GY = (g.ravel() for g in np.meshgrid(gx, gy))
                # Every intruder room to every host room: its link span at each place. A place's
                # x and y parts are worked out once per grid column and row and taken up by the
                # places that need them, so every value is the one the whole grid would give.
                tw, td = wd[trow, 0][None, :, None], wd[trow, 1][None, :, None]
                hx, hy, hw, hd = (Hm[:, z][None, None, :] for z in range(4))
                dx = np.abs(gx[:, None, None] + off[trow, 0][None, :, None] - hx)
                dy = np.abs(gy[:, None, None] + off[trow, 1][None, :, None] - hy)
                sx, sy = dx - (tw + hw) / 2, dy - (td + hd) / 2
                # A pair's span is at least its larger wall gap, so a place seats more than now
                # only where more intruder rooms than now have a host room with both gaps
                # within the bound: the rest are passed over before their spans are worked out.
                fx = np.packbits(same[None] & (sx <= bound), axis=2)
                fy = np.packbits(sy <= bound, axis=2)
                pl = np.flatnonzero(((fy[:, None] & fx[None]).any(axis=3).sum(axis=2) > base[0]).ravel())
                if not len(pl):
                    continue
                iy, ix = pl // len(gx), pl % len(gx)
                share_y = np.minimum((td + hd) / 2 - dy, np.minimum(td, hd))
                share_x = np.minimum((tw + hw) / 2 - dx, np.minimum(tw, hw))
                dfx = (differ[None] & (sx > 0))[ix]
                dfy = (differ[None] & (sy > 0))[iy]
                nsy = (share_y >= STRAIGHT_NEED * cw[None])[iy]
                nsx = (share_x >= STRAIGHT_NEED * cw[None])[ix]
                dx, dy, sx, sy = dx[ix], dy[iy], sx[ix], sy[iy]
                flat_x = dfx & nsy
                flat_y = dfy & nsx
                span = np.where(sx >= sy, np.maximum(sx, 0) + np.where(flat_x, 0, dy),
                                np.maximum(sy, 0) + np.where(flat_y, 0, dx))
                span = np.where(same[None], span, np.inf)
                ok = span <= bound
                if heights:
                    # The floors stand, so a pair's rise is known: about what its ramp can
                    # carry here (:meth:`_elevation_run`: a near-collinear pair runs straight
                    # across the wall gap, else a Z route ramps on its jog less a width).
                    ex = sx >= sy
                    lat = np.where(ex, dy, dx)
                    straight = (lat <= np.maximum(2.0, cw[None] / 4)) | np.where(ex, flat_x, flat_y)
                    run = np.where(straight, np.maximum(np.where(ex, sx, sy), 0.0),
                                   np.maximum(lat - cw[None], 0.0))
                    fits = (rise[None] <= run * self.max_grade + 1e-6) | stair[None]
                    ok &= fits
                got = np.minimum(np.minimum(ok.any(axis=2).sum(axis=1), hosted(ok)), want)
                spread = np.minimum(ok.any(axis=1).sum(axis=1), want)
                keeps = span[:, ci, pi] <= reach
                if heights:
                    keeps &= fits[:, ci, pi]
                # Only the places that would seat more than now are tested for room and
                # corridor clashes, each with the same sums as the grid's.
                sel = np.flatnonzero(~(span.min(axis=(1, 2)) > reach) & (got > base[0]))
                if not len(sel):
                    continue
                live, ix, iy = pl[sel], ix[sel], iy[sel]
                got, spread, keeps = got[sel], spread[sel], keeps[sel]
                LX, LY = GX[live], GY[live]
                # No moved room within the room gap of another, nor on a corridor of the rest:
                # each test is an x part and a y part, met together where some pair meets both.
                ax = gx[:, None, None] + off[:, 0][None, :, None]
                ay = gy[:, None, None] + off[:, 1][None, :, None]
                bw, bd = wd[:, 0][None, :, None], wd[:, 1][None, :, None]
                bad = _seat_hits((np.abs(ax - R[:, 0][None, None]) < (bw + R[:, 2][None, None]) / 2 + gap[None])
                                 & ~over[None],
                                 np.abs(ay - R[:, 1][None, None]) < (bd + R[:, 3][None, None]) / 2 + gap[None])
                if len(rest_rects):
                    rr = rest_rects[None, None]
                    bad |= _seat_hits(
                        np.minimum(rr[..., 2], ax + bw / 2) - np.maximum(rr[..., 0], ax - bw / 2) > _TOUCH,
                        np.minimum(rr[..., 3], ay + bd / 2) - np.maximum(rr[..., 1], ay - bd / 2) > _TOUCH)
                if blk_rects:
                    br = np.array([_turn_rect(r, k, mirror) for r in blk_rects])
                    x0 = gx[:, None, None] + br[:, 0][None, :, None]
                    x1 = gx[:, None, None] + br[:, 2][None, :, None]
                    y0 = gy[:, None, None] + br[:, 1][None, :, None]
                    y1 = gy[:, None, None] + br[:, 3][None, :, None]
                    rx0, rx1 = (R[:, 0] - R[:, 2] / 2)[None, None], (R[:, 0] + R[:, 2] / 2)[None, None]
                    ry0, ry1 = (R[:, 1] - R[:, 3] / 2)[None, None], (R[:, 1] + R[:, 3] / 2)[None, None]
                    bad |= _seat_hits(np.minimum(x1, rx1) - np.maximum(x0, rx0) > _TOUCH,
                                      np.minimum(y1, ry1) - np.maximum(y0, ry0) > _TOUCH)
                bad = bad[iy, ix]
                move = np.hypot(LX - px, LY - py)
                for m in np.flatnonzero(~bad):
                    g = live[m]
                    cands.append(((int(got[m]), int(spread[m]), int(keeps[m]), -float(move[m]),
                                   -turn), turn, float(GX[g]), float(GY[g])))
            cands.sort(reverse=True)
            # The grid's spans read a corridor as the layout will plan it but for a
            # bearing door's margin: each pick is checked again exactly.
            for key, turn, nx, ny in cands[:SEAT_VERIFY]:
                place(turn, nx, ny)
                got = exact(wide, built=wide != "near", th=wide != "near")
                # By near floors, at least the reach any stair gave (:meth:`_seat_on_floors`).
                if got[0] > base[0] and (wide != "near" or got[0] >= any_r) and \
                        self._seat_clear(rooms, edges, inb, fixed,
                                         storeys if wide == "near" else None) and (
                        best is None or (got, key[3:]) > best[0]):
                    if wide == "near" and stack_ok:
                        if was_others is None:
                            place(0, px, py)
                            was_others = costs()
                            place(turn, nx, ny)
                        if dearer(was_others):
                            continue
                    best = ((got, key[3:]), turn, nx, ny)
            place(0, px, py)
            if best is not None:
                break
        if best is None:
            return False
        place(best[1], best[2], best[3])
        self._seat_links(rooms, edges, part, n, inb, hs, ts, bound, reach, levels, deg_cap)
        return "near" if wide == "near" and stack_ok else True

    def _spend(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]], ok, hs: list,
               ts: list, climbs, full: Dict[int, int], spent: dict, cap: float,
               top: int, picks: Optional[list] = None) -> None:
        """The breaches :meth:`_add_breaches` would lay for one pair (host rooms *hs*,
        intruder rooms *ts*) up to *top* links, among the pairs *ok* marks, added to
        *spent* by room and by ``(side, room)`` (step 236, P-7-103): in the pass's order
        (the fewest of the intruder's storeys climbed, *climbs*, then rooms on no link of
        the pair nor next to one, then rooms on none, nearest first), each room under the
        degree *cap* counting its corridors *full* and those *spent*. With *picks*, each
        breach's rise noted there."""
        import numpy as np
        host, intr = rooms[hs[0]].district, rooms[ts[0]].district
        cross = [e for e in edges if {rooms[e[0]].district, rooms[e[1]].district}
                 == {host, intr}]
        left = top - len(cross)
        if left <= 0:
            return
        nbrs: Dict[int, set] = {}
        for i, j in edges:
            if rooms[i].district == rooms[j].district:
                nbrs.setdefault(i, set()).add(j)
                nbrs.setdefault(j, set()).add(i)
        used = {q for e in cross for q in e}
        near = used | {m for q in used for m in nbrs.get(q, ())}
        have = {frozenset(e) for e in edges}
        cands = sorted((self._link_span(rooms[hs[b]], rooms[ts[a]]),
                        0 if climbs is None else int(climbs[a, b]), hs[b], ts[a])
                       for a, b in zip(*np.nonzero(ok))
                       if frozenset((hs[b], ts[a])) not in have)
        for up in sorted({u for _s, u, _h, _t in cands}):
            for tier in (0, 1, 2):
                for _s, u, h, t in cands:
                    if left <= 0:
                        return
                    if u != up or frozenset((h, t)) in have:
                        continue
                    if (tier == 0 and (h in near or t in near)) or (
                            tier == 1 and (h in used or t in used)):
                        continue
                    if any(full.get(q, 0) + spent.get(q, 0) + 1 > cap for q in (h, t)):
                        continue
                    for side, q in (("h", h), ("t", t)):
                        spent[q] = spent.get(q, 0) + 1
                        spent[(side, q)] = spent.get((side, q), 0) + 1
                    have.add(frozenset((h, t)))
                    used |= {h, t}
                    near |= {h, t} | nbrs.get(h, set()) | nbrs.get(t, set())
                    left -= 1
                    if picks is not None:
                        picks.append(abs(rooms[h].floor_z - rooms[t].floor_z))

    def _seat_clear(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                    inb: List[bool], fixed: Optional[dict] = None,
                    storeys: Optional[list] = None) -> bool:
        """No moved room (*inb*) within :meth:`_room_gap` of another room, and no
        corridor of either side over a room of the other. *fixed* holds the unmoved
        side's corridor rects by edge, as :meth:`_route_rects` plans them. With
        *storeys* (each room's ``embed.Storey``, step 232) two rooms whose bands keep the
        Slab between them (``embed.may_overlap_in_plan``) may stand one over the other."""
        if storeys is not None:
            from .topology.embed import may_overlap_in_plan
        for k, rk in enumerate(rooms):
            if not inb[k]:
                continue
            for m, rm in enumerate(rooms):
                if inb[m] or (storeys is not None
                              and may_overlap_in_plan(storeys[k], storeys[m])):
                    continue
                g = self._room_gap(rk, rm)
                if (abs(rk.center_x - rm.center_x) < (rk.width + rm.width) / 2 + g
                        and abs(rk.center_y - rm.center_y) < (rk.depth + rm.depth) / 2 + g):
                    return False
        for i, j in edges:
            if inb[i] != inb[j]:
                continue
            rects = fixed.get((i, j)) if fixed is not None else None
            for x0, y0, x1, y1 in (self._route_rects(rooms, i, j) if rects is None else rects):
                for m, r in enumerate(rooms):
                    if inb[m] == inb[i]:
                        continue
                    if (min(x1, r.center_x + r.width / 2) - max(x0, r.center_x - r.width / 2) > _TOUCH
                            and min(y1, r.center_y + r.depth / 2)
                            - max(y0, r.center_y - r.depth / 2) > _TOUCH):
                        return False
        return True

    def _seat_links(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]], part, n: int,
                    inb: List[bool], hs: List[int], ts: List[int], bound: float,
                    reach: float, levels, deg_cap) -> None:
        """After a seat: the Threshold stays where its two rooms are still in *reach*,
        else the nearest pair on one Level (across two where none is; with room under the
        degree cap, if any has) becomes it; the graph's own breaches the move carried past *bound* go."""
        p, c = part.thresholds[n]
        have = {frozenset(e) for e in edges}
        if self._link_span(rooms[p], rooms[c]) > reach:
            deg = [0] * len(rooms)
            for e in have:
                for q in e:
                    deg[q] += 1
            deg[p] -= 1
            deg[c] -= 1
            # A pair across Levels (a stair) only where none shares one (step 187: a seat
            # may count stairs alone).
            pairs = sorted((levels is not None and levels[h] != levels[t],
                            deg_cap is not None and max(deg[h], deg[t]) + 1 > deg_cap,
                            self._link_span(rooms[h], rooms[t]), h, t)
                           for h in hs for t in ts)
            _, _, _, h, t = pairs[0]
            k = next(x for x, e in enumerate(edges) if frozenset(e) == frozenset((p, c)))
            if frozenset((h, t)) in have:
                del edges[k]
                part.breaches = [e for e in part.breaches if frozenset(e) != frozenset((h, t))]
            else:
                edges[k] = (h, t)
            part.thresholds[n] = (h, t)
        keep = {frozenset(t) for t in part.thresholds}
        drop = {frozenset(e) for e in part.breaches
                if inb[e[0]] != inb[e[1]] and frozenset(e) not in keep
                and self._link_span(rooms[e[0]], rooms[e[1]]) > bound}
        if drop:
            edges[:] = [e for e in edges if frozenset(e) not in drop]
            part.breaches = [e for e in part.breaches if frozenset(e) not in drop]

    def _separate_districts(self, rooms: List[RoomSpec], iterations: int = 400,
                            storeys: Optional[list] = None) -> None:
        """Push Districts apart whole until no room of one overlaps a room of
        another (with :meth:`_room_gap` between), each District moving as one so
        its own layout keeps its shape; :meth:`_separate_rooms` settles the rest.
        *storeys* (step 232): a pair that ``embed.may_overlap_in_plan`` is left one
        over the other, as :meth:`_separate_rooms` leaves it."""
        groups: Dict[int, List[RoomSpec]] = {}
        for r in rooms:
            groups.setdefault(r.district, []).append(r)
        stacked = set()
        if storeys is not None:
            from .topology.embed import may_overlap_in_plan
            stacked = {(a, b) for a in range(len(rooms)) for b in range(a + 1, len(rooms))
                       if may_overlap_in_plan(storeys[a], storeys[b])}
        for _ in range(iterations):
            moved = False
            for a in range(len(rooms)):
                for b in range(a + 1, len(rooms)):
                    ra, rb = rooms[a], rooms[b]
                    if ra.district == rb.district or (a, b) in stacked:
                        continue
                    gap = self._room_gap(ra, rb)
                    dx = rb.center_x - ra.center_x
                    dy = rb.center_y - ra.center_y
                    ox = (ra.width + rb.width) / 2 + gap - abs(dx)
                    oy = (ra.depth + rb.depth) / 2 + gap - abs(dy)
                    if ox > 1e-9 and oy > 1e-9:
                        if ox < oy:
                            push, attr = ox / 2 * (1 if dx >= 0 else -1), "center_x"
                        else:
                            push, attr = oy / 2 * (1 if dy >= 0 else -1), "center_y"
                        for r in groups[ra.district]:
                            setattr(r, attr, getattr(r, attr) - push)
                        for r in groups[rb.district]:
                            setattr(r, attr, getattr(r, attr) + push)
                        moved = True
            if not moved:
                return

    def _race_of(self, room: RoomSpec) -> str:
        """The race that sizes *room*: its District's own, else the zone's."""
        if self._room_race is None:
            return self.race
        return self._room_race.get(room.id, self.race)

    def _pair_race(self, a: RoomSpec, b: RoomSpec) -> str:
        """The race that sizes the corridor between *a* and *b*: the smaller (by
        H) of their two races, so a Threshold between a giant and a goblin
        District is the goblins' hole (Req 4)."""
        ra, rb = self._race_of(a), self._race_of(b)
        return ra if semantics.body_height(ra) <= semantics.body_height(rb) else rb

    def _corridor_dims(self, a: RoomSpec, b: RoomSpec) -> Tuple[float, float]:
        """``(width, height)`` of the corridor between *a* and *b*."""
        if self._room_race is None:
            return self.corridor_width, self.corridor_height
        return semantics.corridor_size(self._pair_race(a, b))

    def _cw(self, a: RoomSpec, b: RoomSpec) -> float:
        """The width of the corridor between *a* and *b*."""
        return self._corridor_dims(a, b)[0]

    def _room_gap(self, a: RoomSpec, b: RoomSpec) -> float:
        """The separation gap between *a* and *b*: a full corridor width plus 1
        (:meth:`_separate_rooms`), the wider of their two races' corridors when
        Districts carry races, so a corridor of either fits between them."""
        rr = self._room_race
        if rr is None:
            return self.corridor_width + 1.0
        key = (rr.get(a.id, self.race), rr.get(b.id, self.race))    # _race_of each
        g = _GAP_BY_RACES.get(key)
        if g is None:
            g = _GAP_BY_RACES[key] = max(semantics.corridor_size(key[0])[0],
                                         semantics.corridor_size(key[1])[0]) + 1.0
        return g

    def _rise_scale(self, a: RoomSpec, b: RoomSpec) -> float:
        """The elevation rise's scale on the edge *a*-*b*: the corridor's race's H
        over the zone race's (rises are drawn in H, ``rise_h``); 1 with no
        District races."""
        if self._room_race is None:
            return 1.0
        return semantics.body_height(self._pair_race(a, b)) / semantics.body_height(self.race)

    @staticmethod
    def _district_thresholds(part, edges: List[Tuple[int, int]],
                             links: int = 1) -> List[Tuple[int, int]]:
        """The Thresholds after the crossing and conflict passes, as
        ``(parent side, child side)`` in District order, or
        :class:`DistrictSplitError` when those passes joined two Districts by
        anything but one edge per original Threshold (Req 3.3), or, with
        *links* over 1 (an intrusion zone, district races Req 6), by more than
        *links* edges per Threshold pair. A split of a Threshold through a room
        of one of its own two Districts just moves it to that room's other
        edge. Of an intrusion pair's edges the Threshold is the one it was,
        else one still entering its child room, else the first."""
        assign = part.assign
        if len(set(LayoutGenerator._components(len(assign), edges))) > 1:
            raise DistrictSplitError("disconnected")
        cross: Dict[frozenset, List[Tuple[int, int]]] = {}
        for i, j in edges:
            a, b = assign[i], assign[j]
            if a == b:
                continue
            pair = frozenset((a, b))
            if len(cross.get(pair, ())) >= links:
                raise DistrictSplitError("extra_link")
            cross.setdefault(pair, []).append((i, j))
        wanted = [frozenset((assign[p], assign[c])) for p, c in part.thresholds]
        if set(cross) != set(wanted):
            raise DistrictSplitError("threshold_lost")
        out = []
        for (p, c), pair in zip(part.thresholds, wanted):
            got = cross[pair]
            i, j = (next((e for e in got if frozenset(e) == frozenset((p, c))), None)
                    or next((e for e in got if c in e), None) or got[0])
            out.append((i, j) if assign[i] == assign[p] else (j, i))
        return out

    def _add_breaches(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                      part, links: int, tried: set) -> bool:
        """New breaches for each Threshold pair joined by fewer than *links*
        edges (district races Req 6, the lead's call at the task 6 review): a
        host room and an intruder room not yet joined, nearest first by hall
        span, rooms on no link of the pair (nor next to one in their District)
        before the rest, so the breaches spread along the boundary. A pair is
        taken only where its corridor could stand: a run within
        :meth:`_breach_bound` and :meth:`_hall_cap`, its rooms within the run's
        grade (on two Levels of a stacked build, a planned stair, as any edge
        across Levels: step 32 task 1, and step 114 for a zone with no District
        race), no third room in its way, and none the conflict pass would take back
        (:meth:`_judged_links`, step 149).
        Appended to *edges* (loop edges: the passes after may still drop them,
        and the next round takes the next candidate; *tried* holds those already
        added once); True when any was. Draws nothing."""
        assign = part.assign
        blocked = self._breach_blocked(rooms)
        have = {frozenset(e) for e in edges}
        nbrs: Dict[int, set] = {i: set() for i in range(len(rooms))}
        for i, j in edges:
            if assign[i] == assign[j]:
                nbrs[i].add(j)
                nbrs[j].add(i)
        # A breach never takes a room past the quality bands' max_degree.
        cap = self._breach_degree_cap(len(rooms), len(set(assign)))
        deg = [0] * len(rooms)
        for e in have:
            for r in e:
                deg[r] += 1
        added = False
        # The links each pair keeps once the conflict pass has judged the edges (step 149),
        # judged at the first candidate; None where it rejects them as they stand, and then
        # nothing is judged.
        kept, judged = None, False
        # The pairs a breach would have gained but for a link it takes past the hall cap.
        self._capped = set()
        # Every pair its first breach before any its second (step 149): judged, a pair's
        # second breach could take the room or the way another pair's first needed.
        for p, c, top in [(p, c, top) for top in sorted({min(2, links), links})
                          for p, c in part.thresholds]:
            host, intruder = assign[p], assign[c]
            pair = {host, intruder}
            cross = [e for e in edges if {assign[e[0]], assign[e[1]]} == pair]
            want = top - len(cross)
            if want <= 0:
                continue
            bound = self._breach_bound(rooms, edges, assign, pair)
            used = {r for e in cross for r in e}
            near = set(used) | {n for r in used for n in nbrs[r]}
            cands = []
            for h in (i for i in range(len(rooms)) if assign[i] == host):
                for t in (j for j in range(len(rooms)) if assign[j] == intruder):
                    if frozenset((h, t)) in have:
                        continue
                    span = self._link_span(rooms[h], rooms[t])
                    hall_cap = self._hall_cap(rooms[h], rooms[t])
                    if span > bound or (hall_cap is not None and span > hall_cap):
                        continue
                    cands.append((span, h, t))
            cands.sort()
            key, spare = frozenset(pair), None
            self._capped.discard(key)

            def gains(now) -> bool:
                return (now is not None and now[key] > kept[key]
                        and self._links_hold(kept, now))

            # A stair is bounded as built (step 203): the span above is the plan's, and a
            # stair's route folds round its rooms to its flights (a goblin stair 58-70 H on
            # a 12 H bound). Every tier is tried first with only the stairs whose route fits
            # the bound (:meth:`_stair_over`); a longer stair only where none of those gives
            # the pair its link, so no pair loses a breach to the bound; that longer stair
            # no longer than the bound and its climb's flights in a line (step 279).
            # Within each, a breach climbing fewer of the intruder's storeys comes first
            # (step 226, P-7-95): the pair's breaches between near floors before a stair
            # several Levels long, tier by tier, so a far climb is taken only where no
            # nearer pair gives the link (:meth:`_breach_climb`).
            over: Dict[Tuple[int, int], bool] = {}
            climb = {(h, t): self._breach_climb(rooms, assign, intruder, h, t)
                     for _span, h, t in cands}
            order = [(late, up, tier) for late in (False, True)
                     for up in sorted(set(climb.values())) for tier in (0, 1, 2)]
            # A breach on one Level on a detour comes before any stair (step 245, P-7-106):
            # a straight one blocked by a third room may still be laid round it, so a pair
            # whose rooms share a Level isn't joined by a storey's stair instead. Only the
            # detour: a room made for it there (step 169) cost other pairs a link (raced
            # graph moderate 24 seed 2010: one pair's third link took the room another
            # pair's needed).
            flat =[x for x in cands if climb[(x[1], x[2])] == 0]

            def fallback(cs, last: bool) -> None:
                # A detour (step 150), else (*last*) a room made for it (step 169).
                nonlocal want, kept, judged, used, near, added
                if not judged:
                    kept, judged = self._judged_links(rooms, edges, part), True
                now = kept and (self._add_detour(rooms, edges, part, cs, have, tried, deg,
                                                 cap, blocked, key, kept)
                                or (last and self._last_breach(
                                    rooms, edges, part,
                                    # A room made for a stair keeps it near the length its
                                    # climb needs too (step 279, S-279-Req-1).
                                    [x for x in cs if self._stair_in_cap(
                                        rooms, x[1], x[2], bound)],
                                    have, tried, deg, cap, blocked, key, kept)))
                if now:
                    want -= now[key] - kept[key]
                    kept = now
                    h, t = edges[-1]
                    deg[h] += 1
                    deg[t] += 1
                    used |= {h, t}
                    near |= {h, t} | nbrs[h] | nbrs[t]
                    added = True

            for late, up, tier in order:
                if up and flat and want > 0:
                    fallback(flat, False)
                    flat = []
                for span, h, t in cands:
                    if want <= 0:
                        break
                    if climb[(h, t)] != up:
                        continue
                    if frozenset((h, t)) in have or frozenset((h, t)) in tried:
                        continue
                    if tier == 0 and (h in near or t in near):
                        continue
                    if tier == 1 and (h in used or t in used):
                        continue
                    if cap is not None and max(deg[h], deg[t]) + 1 > cap:
                        continue
                    if abs(rooms[h].floor_z - rooms[t].floor_z) > self._edge_cap(rooms, h, t) + 1e-6:
                        continue
                    if blocked(h, t):
                        continue
                    if (h, t) not in over:
                        over[(h, t)] = self._stair_over(rooms, h, t, bound)
                    if over[(h, t)] != late:
                        continue
                    # The longer stair stays near the length its climb needs (step 279,
                    # S-279-Req-1): the bound plus its flights and landings in a line,
                    # on another of its routes where the first runs past that.
                    if late and not self._stair_in_cap(rooms, h, t, bound):
                        continue
                    lay = [(h, t)]
                    if not judged:
                        kept, judged = self._judged_links(rooms, edges, part), True
                    if kept is not None:
                        # Judged alone, then with a spare: a breach the pass would trade
                        # for a link the pair has (its Threshold's door) gains nothing alone,
                        # but two such may stand in for that link and leave the pair one up.
                        now = self._judged_links(rooms, edges + lay, part)
                        self._note_capped(now, kept, key, part)
                        if not gains(now) and spare is not None and (
                                cap is None or all(deg[q] + (q in (h, t)) + 1 <= cap
                                                   for q in spare)):
                            both = self._judged_links(rooms, edges + [spare] + lay, part)
                            if gains(both):
                                now, lay = both, [spare] + lay
                        if not gains(now):
                            if spare is None and now is not None and all(
                                    now[k] >= kept[k] for k in kept):
                                spare = (h, t)
                            continue
                        want -= now[key] - kept[key] - 1      # and 1 below: its gain
                        kept = now
                        if spare in lay:
                            spare = None
                    for h, t in lay:
                        edges.append((h, t))
                        deg[h] += 1
                        deg[t] += 1
                        have.add(frozenset((h, t)))
                        tried.add(frozenset((h, t)))
                        used |= {h, t}
                        near |= {h, t} | nbrs[h] | nbrs[t]
                    want -= 1
                    added = True
            # A pair still with no breach takes one round to another wall of its rooms
            # (step 150): most such pairs' every candidate met the pair's own link, the
            # Threshold's door on the room the two share. A pair short of a later link
            # takes it on a detour too (step 295, P-7-113: raced graph moderate 16 seed
            # 2003's room_7-room_8 clashed straight with the Threshold at room_8), but no
            # room is made for it (step 245: that cost another pair its link).
            if want > 0:
                fallback(cands, top == min(2, links))
            if want > 0 and key in self._capped:
                # A breach that would give the pair this link runs a link past the hall
                # cap (step 208), and none else does: the corridors would refuse the Draw
                # for it (:meth:`_check_link_caps`), so it is refused here, as before the
                # judge saw the cap, and the next Draw tries the pair again.
                raise DistrictSplitError("link_over_cap")
        return added

    def _flatten_stairs(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]], part,
                        tried: set) -> bool:
        """Each stair breach the breach pass laid gives way to a breach on one Level where
        one now stands (step 245, P-7-106): the rounds lay a pair's link as the edges stand
        then, and a stair laid early stays though the passes after free a link on one
        floor. A breach of the pair on one Level of its two rooms, nearest first, laid
        straight (within the pair's bound and :meth:`_hall_cap`, the degree cap and the
        run's grade, no room in its way) or on a detour (:meth:`_add_detour`), takes the
        stair's place where the conflict pass keeps it (:meth:`_judged_links`) and every
        pair keeps its links; the crossing and conflict passes are run on the result, and it
        is undone where a pair then holds fewer. True when any stair gave way."""
        if self._stack is None:
            return False
        assign = part.assign
        ths = {frozenset(t) for t in part.thresholds}
        hosts = {frozenset((assign[p], assign[c])): (assign[p], assign[c])
                 for p, c in part.thresholds}
        blocked = self._breach_blocked(rooms)
        cap = self._breach_degree_cap(len(rooms), len(set(assign)))
        changed = False
        for s in [e for e in edges if frozenset(e) in tried and frozenset(e) not in ths
                  and assign[e[0]] != assign[e[1]] and self._is_stair(*e)]:
            if s not in edges:
                continue
            key = frozenset((assign[s[0]], assign[s[1]]))
            host, intruder = hosts.get(key, (None, None))
            if host is None:
                continue
            self._shapes = {}
            kept = self._judged_links(rooms, edges, part)
            if kept is None:
                continue
            rest = [e for e in edges if e != s]
            have = {frozenset(e) for e in rest}
            deg = [0] * len(rooms)
            for e in have:
                for r in e:
                    deg[r] += 1
            bound = self._breach_bound(rooms, rest, assign, set(key))
            cands = []
            for h in (i for i in range(len(rooms)) if assign[i] == host):
                for t in (j for j in range(len(rooms)) if assign[j] == intruder):
                    if frozenset((h, t)) in have or self._is_stair(h, t):
                        continue
                    span = self._link_span(rooms[h], rooms[t])
                    hall_cap = self._hall_cap(rooms[h], rooms[t])
                    if span > bound or (hall_cap is not None and span > hall_cap):
                        continue
                    cands.append((span, h, t))
            if not cands:
                continue
            cands.sort()
            keep, ways = list(edges), dict(self._detours)
            was = self._pair_links(edges, part)
            routes, warned = dict(self._stair_route), list(self.warnings)
            n = len(rooms)

            def stands(got) -> bool:
                # The passes run on *got*: every pair keeps its links and the zone stays
                # whole, else the stair goes back.
                edges[:] = got
                self._shapes = {}
                try:
                    self._resolve_crossings(rooms, edges)
                    self._resolve_conflicts(rooms, edges)
                    now = self._pair_links(edges, part)
                    ok = (all(now[k] >= was[k] for k in was)
                          and len(set(self._components(n, edges))) == 1)
                except DistrictSplitError:
                    ok = False
                if not ok:
                    edges[:] = keep
                    self._detours = dict(ways)
                    self._stair_route, self.warnings = dict(routes), list(warned)
                self._shapes = {}
                return ok

            done = False
            for span, h, t in cands:
                if cap is not None and max(deg[h], deg[t]) + 1 > cap:
                    continue
                if (abs(rooms[h].floor_z - rooms[t].floor_z) > self._edge_cap(rooms, h, t) + 1e-6
                        or blocked(h, t)):
                    continue
                got = rest + [(h, t)]
                if len(set(self._components(n, got))) > 1:
                    continue
                now = self._judged_links(rooms, got, part)
                if now is None or any(now[k] < kept[k] for k in kept):
                    continue
                tried.add(frozenset((h, t)))
                if stands(got):
                    done = True
                    break
            if not done:
                without = self._judged_links(rooms, rest, part)
                if without is not None:
                    got = list(rest)
                    now = self._add_detour(rooms, got, part, cands, set(have), set(tried),
                                           deg, cap, blocked, key, without)
                    if (now and all(now[k] >= kept[k] for k in kept)
                            and len(set(self._components(n, got))) == 1):
                        tried.add(frozenset(got[-1]))
                        done = stands(got)
                    else:
                        self._detours = dict(ways)
                        self._shapes = {}
            changed = changed or done
        return changed

    def _breach_climb(self, rooms: List[RoomSpec], assign, intruder: int, h: int,
                      t: int) -> int:
        """How many of the intruder's storeys a breach h-t climbs (step 226, P-7-95):
        0 on one Level (and on an unstacked build), else its rise over the intruder's
        storey (its tallest room, the Slab and the floor variation, as
        :meth:`_near_storeys` sizes it), at least 1."""
        if not self._is_stair(h, t):
            return 0
        from .topology.embed import SLAB
        st = self._stack
        storey = min(st.level_height, st.variation + SLAB + max(
            r.height for k, r in enumerate(rooms) if assign[k] == intruder))
        return max(1, round(abs(rooms[h].floor_z - rooms[t].floor_z) / storey))

    def _detour_ways(self, rooms: List[RoomSpec], h: int, t: int):
        """The detours (step 150) a breach h-t may take, as ``_u_cor``'s ``(side, a_at,
        b_at)``: U-routes out of the two walls across the pair's exit axis, the side
        toward *t*'s offset first, each with its doors at the walls' ends
        (``_stair_candidates``' order). Only for two rooms on one Level apart on that
        axis, so neither stub runs by the other room."""
        if self._is_stair(h, t):
            return []
        a, b = rooms[h], rooms[t]
        ex = self._exit_axis_x(a, b)
        sep = (abs(b.center_x - a.center_x) - (a.width + b.width) / 2 if ex
               else abs(b.center_y - a.center_y) - (a.depth + b.depth) / 2)
        if sep <= 0:
            return []
        if ex:
            sides = ("N", "S") if b.center_y >= a.center_y else ("S", "N")
        else:
            sides = ("E", "W") if b.center_x >= a.center_x else ("W", "E")
        return [(side, a_at, b_at) for a_at, b_at in ((1.0, -1.0), (-1.0, 1.0), (1.0, 1.0),
                                                      (-1.0, -1.0))
                for side in sides]

    def _add_detour(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]], part,
                    cands, have: set, tried: set, deg: List[int], cap, blocked,
                    key: frozenset, kept: Dict[frozenset, int]
                    ) -> Optional[Dict[frozenset, int]]:
        """A breach for the pair *key* on a detour (step 150, :meth:`_detour_ways`): the
        nearest of *cands* whose U-route runs within the pair's bound (its built length,
        as :meth:`_check_link_caps` measures), crosses no third room, keeps its rooms
        within the run's grade and gains its pair a link the conflict pass keeps
        (:meth:`_judged_links`). Appended to *edges* with its detour kept, and the pairs'
        links as judged with it returned; None when none is."""
        assign = part.assign
        bound = self._breach_bound(rooms, edges, assign, set(key))
        for _span, h, t in cands:
            e = frozenset((h, t))
            if e in have or e in tried:
                continue
            if cap is not None and max(deg[h], deg[t]) + 1 > cap:
                continue
            a, b = rooms[h], rooms[t]
            limit = bound
            hall_cap = self._hall_cap(a, b)
            if hall_cap is not None:
                limit = min(limit, hall_cap)
            for way in self._detour_ways(rooms, h, t):
                self._detours[(a.id, b.id)] = way
                self._shapes.pop((h, t), None)
                self._shapes.pop((t, h), None)
                cor = self._detour_cor(a, b)
                ok = cor is not None
                if ok:
                    line = self._flat_route(a, b, cor.width / 2).waypoints
                    ok = (sum(math.dist(p, q) for p, q in zip(line, line[1:])) <= limit
                          and abs(a.floor_z - b.floor_z) <= self._edge_cap(rooms, h, t) + 1e-6
                          and not blocked(h, t))
                now = None
                if ok:
                    now = self._judged_links(rooms, edges + [(h, t)], part)
                    self._note_capped(now, kept, key, part)
                    ok = (now is not None and now[key] > kept[key]
                          and self._links_hold(kept, now))
                if ok:
                    edges.append((h, t))
                    have.add(e)
                    tried.add(e)
                    return now
                del self._detours[(a.id, b.id)]
                self._shapes.pop((h, t), None)
                self._shapes.pop((t, h), None)
        return None

    def _room_for_breach(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]], assign,
                         q: int, deg: List[int], cap: float, blocked
                         ) -> List[Tuple[Tuple[int, int], Optional[Tuple[int, int]]]]:
        """How room *q*, at the degree cap, could free a door for a breach (step 169), as
        ``(edge it gives up, edge in its place or None)``: first a loop inside its own
        District it doesn't need (its two rooms stay joined without it; a breach is itself
        a loop, so the zone keeps its loops), the longest first; then a hall inside its
        District hung from another room instead (``_resolve_conflicts``' stand-in, kept
        inside the District): the nearest edge that rejoins the two halves, from a room
        under the cap other than *q*, no longer than the District's longest hall, within
        grade and with no room in its way. A throat stays."""
        n = len(rooms)
        loops, hangs = [], []
        d = assign[q]
        longest = max((self._link_span(rooms[i], rooms[j]) for i, j in edges
                       if assign[i] == assign[j] == d), default=0.0)
        have = {frozenset(e) for e in edges}
        for i, j in edges:
            if q not in (i, j) or assign[i] != assign[j]:
                continue
            if self._throats and frozenset((rooms[i].id, rooms[j].id)) in self._throats:
                continue
            rest = [e for e in edges if e != (i, j)]
            roots = self._components(n, rest)
            if roots[i] == roots[j]:
                loops.append((i, j))
                continue
            near = roots[q]
            sub = []
            for u in range(n):
                if assign[u] != d or roots[u] == near:
                    continue
                for v in range(n):
                    if (assign[v] != d or roots[v] != near or v == q
                            or frozenset((u, v)) in have
                            or max(deg[u] - (u in (i, j)), deg[v]) + 1 > cap):
                        continue
                    span = self._link_span(rooms[u], rooms[v])
                    hall_cap = self._hall_cap(rooms[u], rooms[v])
                    if span > longest or (hall_cap is not None and span > hall_cap):
                        continue
                    sub.append((span, u, v))
            for span, u, v in sorted(sub):
                if (abs(rooms[u].floor_z - rooms[v].floor_z)
                        <= self._edge_cap(rooms, u, v) + 1e-6 and not blocked(u, v)):
                    hangs.append(((i, j), (u, v)))
                    break
        loops.sort(key=lambda e: -self._link_span(rooms[e[0]], rooms[e[1]]))
        return [(e, None) for e in loops] + hangs

    @staticmethod
    def _swapped(edges: List[Tuple[int, int]], deg: List[int], swaps
                 ) -> Tuple[List[Tuple[int, int]], List[int]]:
        """*edges* and the rooms' degrees with each ``(old, new)`` of *swaps* made: *old*
        given up, *new* (or nothing) in its place."""
        es, dg = list(edges), list(deg)
        for old, new in swaps:
            k = es.index(old)
            dg[old[0]] -= 1
            dg[old[1]] -= 1
            if new is None:
                del es[k]
            else:
                es[k] = new
                dg[new[0]] += 1
                dg[new[1]] += 1
        return es, dg

    def _last_breach(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]], part,
                     cands, have: set, tried: set, deg: List[int], cap, blocked,
                     key: frozenset, kept: Dict[frozenset, int]
                     ) -> Optional[Dict[frozenset, int]]:
        """A first breach for the pair *key* where neither its tiers nor a detour
        (:meth:`_add_detour`) found one, as a builder would make room for it (step 169):
        a room at the degree cap gives up a loop it doesn't need inside its District
        (:meth:`_spare_loops`) for the breach, laid straight or on a detour; or one of the
        pair's own links (most often its Threshold, on the room the two share) moves its
        door to another wall (:meth:`_detour_ways`) so a straight breach clears it; or a hall
        in its way its District can't lose hangs from another room (step 187). Each is
        judged as any breach (:meth:`_judged_links`): it gains its pair a link and every
        pair keeps its own. The breach is appended to *edges* last, a loop it took the
        place of dropped, and the pairs' links as judged returned; None when none is."""
        assign = part.assign
        bound = self._breach_bound(rooms, edges, assign, set(key))
        own = [e for e in edges if frozenset((assign[e[0]], assign[e[1]])) == key]

        def holds(now) -> bool:
            self._note_capped(now, kept, key, part)
            return (bool(now) and now[key] > kept[key]
                    and self._links_hold(kept, now))

        def forget(i: int, j: int) -> None:
            self._shapes.pop((i, j), None)
            self._shapes.pop((j, i), None)

        for _span, h, t in cands:
            e = frozenset((h, t))
            if e in have or e in tried:
                continue
            a, b = rooms[h], rooms[t]
            straight = (abs(a.floor_z - b.floor_z) <= self._edge_cap(rooms, h, t) + 1e-6
                        and not blocked(h, t))
            over = [q for q in (h, t) if cap is not None and deg[q] + 1 > cap]
            if over:
                # One loop off each room at the cap, the two rooms' together.
                if any(deg[q] > cap for q in over):
                    continue
                # Each room at the cap frees a door (the two rooms' choices together).
                plans: List[list] = [[]]
                for q in over:
                    nxt = []
                    for d in plans:
                        es, dg = self._swapped(edges, deg, d)
                        nxt += [d + [x] for x in self._room_for_breach(rooms, es, assign, q,
                                                                       dg, cap, blocked)]
                    plans = nxt
                for d in plans:
                    rest, dd = self._swapped(edges, deg, d)
                    now = straight and self._judged_links(rooms, rest + [(h, t)], part)
                    if not holds(now):
                        # (Laid on a detour, the detour is kept: _add_detour's.)
                        now = self._add_detour(rooms, rest, part, [(_span, h, t)], set(have),
                                               set(tried), dd, cap, blocked, key, kept)
                        if not now:
                            continue
                    for old, new in d:
                        have.discard(frozenset(old))
                        if new is not None:
                            have.add(frozenset(new))
                    edges[:], deg[:] = self._swapped(edges, deg, d)
                    edges.append((h, t))
                    have.add(e)
                    tried.add(e)
                    return now
                continue
            if not straight:
                continue
            # The pair's own link moved off the breach's way: a detour of its own.
            for u, v in own:
                ids = (rooms[u].id, rooms[v].id)
                if ids in self._detours or ids[::-1] in self._detours:
                    continue
                limit = bound
                hall_cap = self._hall_cap(rooms[u], rooms[v])
                if hall_cap is not None:
                    limit = min(limit, hall_cap)
                for way in self._detour_ways(rooms, u, v):
                    self._detours[ids] = way
                    forget(u, v)
                    cor = self._detour_cor(rooms[u], rooms[v])
                    ok = cor is not None
                    if ok:
                        line = self._flat_route(rooms[u], rooms[v], cor.width / 2).waypoints
                        ok = (sum(math.dist(p, q) for p, q in zip(line, line[1:])) <= limit
                              and abs(rooms[u].floor_z - rooms[v].floor_z)
                              <= self._edge_cap(rooms, u, v) + 1e-6
                              and not blocked(u, v))
                    if ok:
                        now = self._judged_links(rooms, edges + [(h, t)], part)
                        if holds(now):
                            edges.append((h, t))
                            have.add(e)
                            tried.add(e)
                            return now
                    del self._detours[ids]
                    forget(u, v)
            # A hall in the breach's way that its District can't lose (a bridge) hangs from
            # another room (step 187), as the conflict pass swaps two tree halls: where the
            # breach (or the Threshold it makes a loop) would else be dropped for it.
            self._hung = []
            try:
                now = self._judged_links(rooms, edges + [(h, t)], part)
                hung = self._hung
            finally:
                self._hung = None
            if not (hung and holds(now)):
                continue
            # A hall the crossing pass makes (a split's half) hangs from the edges as that
            # pass leaves them, as the passes after the breach pass would see them.
            base = list(edges)
            if not all(old in base for old, _new in hung):
                self._judged_links(rooms, edges, part, split=base)
                if not all(old in base for old, _new in hung):
                    continue
            dd = [0] * len(rooms)
            for u, v in base:
                dd[u] += 1
                dd[v] += 1
            rest, dd = self._swapped(base, dd, hung)
            now = self._judged_links(rooms, rest + [(h, t)], part)
            if not holds(now):
                continue
            have.clear()
            have.update(frozenset(x) for x in rest)
            edges[:], deg[:] = rest, dd
            edges.append((h, t))
            have.add(e)
            tried.add(e)
            return now
        return None

    def _judged_links(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                      part, split: Optional[list] = None) -> Optional[Dict[frozenset, int]]:
        """Each Threshold pair's links (:meth:`_pair_links`) once the passes after the
        breach pass (:meth:`_resolve_crossings`, then :meth:`_resolve_conflicts`) have
        judged a copy of *edges*, or None where they would reject the Draw (step 149). The
        breach pass lays a breach only where this grows its pair and shrinks none: 58 of
        step 146's 93 pairs left with no breach had theirs taken back by the conflict pass
        (a breach over its own Threshold's door, or over a bridge), each a try spent. Both
        passes are run, as the crossing pass reorders the edges and a clash drops the
        first of its two. Their stair routes and warnings are put back after, and the
        shapes they planned kept but for the stairs they moved. With *split* (a list), only
        the crossing pass is run, and *split* takes the edges it leaves.

        A link whose planned route the passes leave past :meth:`_hall_cap` counts as no
        link (step 208): :meth:`_check_link_caps` refuses the Draw for it, so a breach
        that reroutes a Threshold's stair round itself past the cap gains its pair
        nothing, and the pass tries the pair's next. Counted, not refused, so a link
        already past the cap without the breach doesn't stop every breach being judged."""
        trial = list(edges)
        shapes, routes, said = self._shapes, dict(self._stair_route), len(self.warnings)
        ways = dict(self._detours)
        self._shapes = dict(shapes)
        over = []
        try:
            self._resolve_crossings(rooms, trial)
            if split is not None:
                split[:] = trial
            else:
                self._resolve_conflicts(rooms, trial)
                over = self._links_over_cap(rooms, trial)
        except DistrictSplitError:
            self._judged_over = []
            return None
        finally:
            for k in set(routes) | set(self._stair_route):
                if routes.get(k) != self._stair_route.get(k):
                    if k in shapes:
                        self._shapes[k] = shapes[k]
                    else:
                        self._shapes.pop(k, None)
            self._stair_route = routes
            if self._detours != ways:
                # A link the conflict pass moved to a detour goes back (S-413), its shape
                # with it.
                idx = {r.id: k for k, r in enumerate(rooms)}
                for ids in set(ways) | set(self._detours):
                    if ways.get(ids) == self._detours.get(ids) or not all(x in idx for x in ids):
                        continue
                    for k in ((idx[ids[0]], idx[ids[1]]), (idx[ids[1]], idx[ids[0]])):
                        if k in shapes:
                            self._shapes[k] = shapes[k]
                        else:
                            self._shapes.pop(k, None)
                self._detours = ways
            del self.warnings[said:]
        self._judged_over = over
        return self._pair_links([e for e in trial if e not in over], part)

    def _judged_reach(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]], part,
                      n: int, want: int, cap, pairs: List[Tuple[int, int]]) -> Optional[int]:
        """The links Threshold *n*'s pair holds once the breach pass has laid, of *pairs*
        (host room, intruder room; nearest first), those the conflict pass's judge keeps
        (:meth:`_judged_links`: each gains the pair a link and every pair keeps its own),
        straight or on a detour (:meth:`_add_detour`), up to *want* (step 295, P-7-113).
        A seat's count reads this as its ceiling: raced graph moderate 16 seeds 2003 and
        2013 counted 3 in reach where the judge refused every new link but one (a breach
        clashing with the pair's Threshold or its breach at a shared room). None where
        the judge rejects the edges as they stand. Draws nothing and leaves the build's
        state (shapes, detours, stair routes) as it was."""
        p, c = part.thresholds[n]
        key = frozenset((part.assign[p], part.assign[c]))
        state = (self._shapes, self._breach_part, dict(self._detours),
                 dict(self._stair_route), self._judged_over, self._capped)
        # The judge as the breach pass runs it (its conflict pass keeps a pair's last
        # breach, step 120; a breach stair's cap, step 282).
        self._breach_part, self._shapes, self._capped = part, {}, set()
        try:
            kept = self._judged_links(rooms, edges, part)
            if kept is None:
                return None
            got = list(edges)
            have = {frozenset(e) for e in got}
            deg = [0] * len(rooms)
            for e in have:
                for q in e:
                    deg[q] += 1
            blocked = self._breach_blocked(rooms)
            for h, t in pairs:
                if kept[key] >= want:
                    break
                if frozenset((h, t)) in have:
                    continue
                now = self._judged_links(rooms, got + [(h, t)], part)
                if now is not None and now[key] > kept[key] and self._links_hold(kept, now):
                    got.append((h, t))
                else:
                    now = self._add_detour(rooms, got, part, [(0.0, h, t)], have, set(),
                                           deg, cap, blocked, key, kept)
                    if not now:
                        continue
                have.add(frozenset((h, t)))
                deg[h] += 1
                deg[t] += 1
                kept = now
            return kept[key]
        finally:
            (self._shapes, self._breach_part, self._detours, self._stair_route,
             self._judged_over, self._capped) = state

    def _note_capped(self, now, kept: Dict[frozenset, int], key: frozenset, part) -> None:
        """Notes the pair *key* in ``self._capped`` where the breach :meth:`_judged_links`
        just judged (to *now*) would have gained it a link but for a link it took past the
        hall cap (step 208): :meth:`_add_breaches` refuses a Draw that leaves such a pair
        short of that link."""
        if not now or not self._judged_over:
            return
        raw = dict(now)
        for u, v in self._judged_over:
            k = frozenset((part.assign[u], part.assign[v]))
            if k in raw:
                raw[k] += 1

        def gains(links) -> bool:
            return links[key] > kept[key] and self._links_hold(kept, links)
        if gains(raw) and not gains(now):
            self._capped.add(key)

    def _links_over_cap(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]]
                        ) -> List[Tuple[int, int]]:
        """The links between two Districts in *edges* whose planned route (:meth:`_shape`,
        door to door, as :meth:`_check_link_caps` measures the built one) runs past
        :meth:`_hall_cap`, on every build: a stair's route folds its flights and a clash
        reroutes it (step 208), and on one Level a detour or a link across two races' H
        runs past the span it was bounded on (step 214). None without a raced District."""
        if not self._hall_cap_h:
            return []
        out = []
        for i, j in edges:
            a, b = rooms[i], rooms[j]
            if a.district == b.district:
                continue
            cap = self._hall_cap(a, b)
            if cap is None:
                continue
            line = self._shape(rooms, i, j).route.waypoints
            if sum(math.dist(p, q) for p, q in zip(line, line[1:])) > cap:
                out.append((i, j))
        return out

    def _route_fits(self, rooms: List[RoomSpec], i: int, j: int):
        """``fits(shape)``: whether a planned route of edge i-j runs within
        :meth:`_hall_cap` door to door, as :meth:`_check_link_caps` measures it built;
        always True for an edge within one District or with no cap (step 214). A breach
        stair's route also runs within its climb's cap on the floors as they stand
        (:meth:`_stair_cap`, step 282)."""
        a, b = rooms[i], rooms[j]
        cap = None if a.district == b.district else self._hall_cap(a, b)
        held = self._stair_cap(rooms, i, j)
        if held is not None:
            cap = held + 1e-6 if cap is None else min(cap, held + 1e-6)
        if cap is None:
            return lambda shape: True

        def fits(shape) -> bool:
            return _route_len(shape) <= cap
        return fits

    def _stair_cap(self, rooms: List[RoomSpec], i: int, j: int) -> Optional[float]:
        """The longest route door to door a breach stair between *i* and *j* may run on
        the floors as they stand (step 282, S-282-Req-1): step 279's cap
        (:meth:`_stair_too_long`), its bound (and :meth:`_hall_cap`) plus
        :meth:`_stair_climb_run` on its final climb. None for any other link, and outside
        the breach passes. Step 279 held it where a breach is laid; the floors move after
        and the crossing and conflict passes reroute stairs, so 6 built breach stairs over
        raced graph moderate 12 and 16 seeds 2001-2030 ran past it (16/2001
        room_4-room_14 laid at 103 u, rerouted to 949 u on a 75 u climb)."""
        part = self._breach_part
        if part is None or not self._is_stair(i, j):
            return None
        assign = part.assign
        pair = {assign[i], assign[j]}
        if len(pair) < 2 or frozenset((i, j)) in {frozenset(t) for t in part.thresholds}:
            return None
        if not any({assign[p], assign[c]} == pair for p, c in part.thresholds):
            return None
        bound = self._breach_bound(rooms, [], assign, pair)
        cap = self._hall_cap(rooms[i], rooms[j])
        limit = bound if cap is None else min(bound, cap)
        return limit + self._stair_climb_run(rooms, i, j)

    def _stair_over(self, rooms: List[RoomSpec], i: int, j: int, bound: float) -> bool:
        """Whether a link across Levels (a planned stair) runs past *bound* (and
        :meth:`_hall_cap`) as built, its route's length door to door (step 187): the span
        a breach is bounded on is the plan's, and a stair folds its flight's run into the
        route (a goblin stair counted across two Levels ran 632 u on a 72 u bound, 105 H).
        False for a link on one Level, whose route is its span. The seat's count of stairs
        (its wide pass on the floors) is bounded by it; the breach pass lays such a stair
        only where no stair within it, nor a link on one Level, gives the pair its link
        (step 203)."""
        if not self._is_stair(i, j):
            return False
        cap = self._hall_cap(rooms[i], rooms[j])
        limit = bound if cap is None else min(bound, cap)
        line = self._shape(rooms, i, j).route.waypoints
        return sum(math.dist(p, q) for p, q in zip(line, line[1:])) > limit + 1e-6

    def _stair_climb_run(self, rooms: List[RoomSpec], i: int, j: int) -> float:
        """The run a stair between *i* and *j* needs for its climb laid in a line (step
        279, S-279-Req-1): its flights' treads and a landing between each, as
        :func:`~generators.geometry.stair_plan` plans them in the corridor's H
        (``FLIGHT_RISE_H`` a flight, ``LANDING_H`` a landing)."""
        from .geometry import FLIGHT_RISE_H, LANDING_H, corridor_body_h, stair_plan
        h = corridor_body_h(self._corridor_dims(rooms[i], rooms[j])[1])
        plan = stair_plan(rooms[i].floor_z - rooms[j].floor_z, math.inf,
                          flight_cap=FLIGHT_RISE_H * h, landing=LANDING_H * h)
        return plan.risers * plan.tread + (plan.n_flights - 1) * plan.landing

    def _stair_too_long(self, rooms: List[RoomSpec], i: int, j: int, bound: float) -> bool:
        """Whether a stair past *bound* (:meth:`_stair_over`) also runs past what its climb
        explains (step 279, S-279-Req-1): its route door to door longer than the bound (and
        :meth:`_hall_cap`) plus :meth:`_stair_climb_run`, the hall the bound allows and the
        flights and landings of its climb in a line. Step 203's longer-stair tier laid a
        goblin stair 699 u on an 81 u climb (raced graph moderate 16 seed 2006), where its
        bound and flights come to 273 u. False for a link on one Level."""
        if not self._is_stair(i, j):
            return False
        cap = self._hall_cap(rooms[i], rooms[j])
        limit = bound if cap is None else min(bound, cap)
        line = self._shape(rooms, i, j).route.waypoints
        return (sum(math.dist(p, q) for p, q in zip(line, line[1:]))
                > limit + self._stair_climb_run(rooms, i, j) + 1e-6)

    def _stair_in_cap(self, rooms: List[RoomSpec], i: int, j: int, bound: float) -> bool:
        """Whether a stair between *i* and *j* can run within :meth:`_stair_too_long`'s
        cap (step 279, S-279-Req-1): as :meth:`_shape` plans it, else on the first of its
        routes (``_stair_candidates``) clear of every room, of stock's lanes, inside the
        Envelope and within the hall cap and the cap, which is then its pick
        (``_stair_route``, as a reroute's). :meth:`_shape` takes a stair's first clear
        route: raced graph moderate 16 seed 2006's room_2-room_8 took a 699 u U-route on
        an 81 u climb where routes of 268 u and 192 u stood clear (it now takes the 268 u,
        the first)."""
        if not self._stair_too_long(rooms, i, j, bound):
            return True
        cap = self._hall_cap(rooms[i], rooms[j])
        limit = (bound if cap is None else min(bound, cap)) + self._stair_climb_run(rooms, i, j)
        fits = self._route_fits(rooms, i, j)
        for n, cor in enumerate(self._stair_candidates(rooms, i, j)):
            s = self._make_shape(rooms, i, j, cor)
            line = s.route.waypoints
            if (s.blocked is None and not s.narrow and self._in_envelope(s) and fits(s)
                    and sum(math.dist(p, q) for p, q in zip(line, line[1:]))
                    <= limit + 1e-6):
                self._stair_route[(i, j)] = n
                self._shapes.pop((i, j), None)
                return True
        return False

    def _breach_blocked(self, rooms: List[RoomSpec]):
        """The breach pass's test for a third room in a pair's way, ``blocked(i, j)``:
        its planned shape's on a stacked build, else the room-crossing test."""
        if self._stack is not None:
            def blocked(i, j):
                return self._shape(rooms, i, j).blocked is not None
        else:
            crossed = self._crossed_room if self.corridor_clearance else self._crossed_room_centreline

            def blocked(i, j):
                return crossed(rooms, i, j) is not None
        return blocked

    def _breach_bound(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                      assign, pair: set) -> float:
        """The longest :meth:`_hall_span` a new breach between the two Districts of
        *pair* may run: ``BREACH_SPAN`` times the longest hall inside the two Districts
        sized by the breach's race (the smaller, :meth:`_pair_race`), so a goblin breach
        into giants is measured against goblin halls, not giant ones (task 17, archive
        decision 21). Their links don't count (step 120): the Threshold is laid where the
        engine drew it, and a breach would raise the bound of the next. Seating, breaches
        and returns all read this one bound: once the seats stand it is fixed
        (:meth:`_fix_breach_bounds`, step 146), so the crossing and conflict passes, which
        split a District's longest hall or drop it, don't shrink the reach a seat counted.
        0 when there is none."""
        fixed = getattr(self, "_fixed_bounds", None)
        if fixed is not None and frozenset(pair) in fixed:
            return fixed[frozenset(pair)]
        mine = [k for k in range(len(rooms)) if assign[k] in pair]
        h = min(semantics.body_height(self._race_of(rooms[k])) for k in mine) if mine else 0.0
        spans = [self._link_span(rooms[i], rooms[j]) for i, j in edges
                 if assign[i] == assign[j] and assign[i] in pair
                 and semantics.body_height(self._pair_race(rooms[i], rooms[j])) == h]
        if not spans:
            return 0.0
        # A breach crosses at least the gap the two Districts' rooms keep apart (the wider
        # race's corridor plus 1, :meth:`_room_gap`): a bound under it can never be met, and
        # the pair keeps its Threshold alone (S-311: raced graph moderate 16 seed 2007's
        # sanctum, its own halls 32 u, bound 64.7 u against the giants' 67 u gap). So the
        # longest hall it is twice of is never shorter than that gap.
        sides = [next((rooms[k] for k in mine if assign[k] == d), None) for d in sorted(pair)]
        gap = self._room_gap(*sides) if len(sides) == 2 and None not in sides else 0.0
        return BREACH_SPAN * max(max(spans), gap)

    def _fix_breach_bounds(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                           part) -> None:
        """Each Threshold pair's :meth:`_breach_bound` fixed on the rooms and edges as the
        seats left them (step 146): the bound the last seat counted reach on. The breach
        pass, its rounds and the returns read it after the crossing passes split a hall
        (A-C-B: two shorter spans) or the conflict pass drops one; measured again there
        it fell (race-less classic moderate 12 seed 2004: 386 u at the seat, 170 u at the
        breach pass), so a pair the seat put in reach was out of it."""
        self._fixed_bounds = None
        assign = part.assign
        self._fixed_bounds = {
            frozenset((assign[p], assign[c])):
                self._breach_bound(rooms, edges, assign, {assign[p], assign[c]})
            for p, c in part.thresholds}

    @staticmethod
    def _links_hold(was: Dict[frozenset, int], now: Dict[frozenset, int]) -> bool:
        """Whether each pair's links *now* hold against *was* (step 149): no pair loses a
        link, but where a pair gets its first breach another may give up a breach past
        its own first: a pair's one way to a breach can clash with another pair's second,
        and the pass after takes one of the two."""
        first = any(was[k] < 2 <= now[k] for k in was)
        return all(now[k] >= (min(was[k], 2) if first else was[k]) for k in was)

    @staticmethod
    def _pair_links(edges: List[Tuple[int, int]], part) -> Dict[frozenset, int]:
        """Each Threshold pair's links in *edges* (its Threshold and breaches), by the
        pair of District ids."""
        assign = part.assign
        out = {frozenset((assign[p], assign[c])): 0 for p, c in part.thresholds}
        for i, j in edges:
            k = frozenset((assign[i], assign[j]))
            if k in out:
                out[k] += 1
        return out

    def _breach_degree_cap(self, n_rooms: int, n_districts: int) -> Optional[float]:
        """The most corridors a breach may leave on a room: the quality bands' max_degree
        for this zone (``generators.quality.bands_for``), the strictest across
        verticalities (the layout isn't told one); None when unbounded."""
        from . import quality
        highs = [quality.bands_for(self.zone_type, self.engine.name, n_rooms, v,
                                   n_districts)["max_degree"][1]
                 for v in ("flat", "moderate", "dramatic")]
        highs = [h for h in highs if h is not None]
        return min(highs) if highs else None

    @staticmethod
    def _district_breaches(part, edges: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """An intrusion zone's breaches as the edges now stand: every edge
        between two Districts but the Thresholds, as ``(host side, intruder
        side)``, the host being the lower District id (the Threshold's parent
        side: ids follow cut depth)."""
        assign = part.assign
        thresholds = {frozenset(t) for t in part.thresholds}
        out = []
        for i, j in edges:
            if assign[i] == assign[j] or frozenset((i, j)) in thresholds:
                continue
            out.append((i, j) if assign[i] < assign[j] else (j, i))
        return out

    @staticmethod
    def _record_districts(spec: ZoneSpec, part, rooms: List[RoomSpec],
                          edges: List[Tuple[int, int]], entrance: int) -> List[str]:
        """Fill ``spec.districts`` (rooms, entrance, climax, Threshold
        corridor) and flag the Threshold corridors. Returns the Threshold
        corridor ids in District order (District 1's first). A District's
        climax is the room pacing made its climax."""
        _districts.fill_district_rooms(spec.districts, part, rooms, entrance)
        cor_by_pair = {frozenset(e): f"corr_{k}" for k, e in enumerate(edges)}
        cors = {c.id: c for c in spec.corridors}
        ids = []
        for d, (p, c) in enumerate(part.thresholds, start=1):
            cid = cor_by_pair[frozenset((p, c))]
            cors[cid].threshold = True
            spec.districts[d].threshold_corridor = cid
            ids.append(cid)
        for dist in spec.districts:
            boss = [r.id for r in rooms if r.district == dist.id and r.role == "climax"]
            if boss:
                dist.climax_room = boss[0]
        return ids

    @staticmethod
    def _layout_record(result, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                       relations: Dict[Tuple[int, int], str],
                       elevation: bool) -> Optional[dict]:
        """The engine's record plus what Job B did to its graph:
        ``edge_fidelity`` (the engine's edges still present as corridors, over
        their count) and ``relations_broken`` (``above`` / ``below`` / ``level``
        edges whose final floors don't hold the relation; None with elevation
        off, where relations don't act)."""
        if result.record is None:
            return None
        rec = dict(result.record)
        # Each room's District is the partition's, set after the engine ran (P-7-14).
        district = {r.id: r.district for r in rooms}
        rec["rooms"] = {rid: {**room, "district": district.get(rid, room.get("district", 0))}
                        for rid, room in rec.get("rooms", {}).items()}
        grammar = {frozenset((e[0], e[1])) for e in result.edges}
        final = {frozenset(e) for e in edges}
        rec["edge_fidelity"] = (len(grammar & final) / len(grammar)) if grammar else 1.0
        rec["relations_broken"] = (relations_broken(rooms, relations)
                                   if elevation else None)
        if getattr(result, "jittered", False):
            # The placement jittered its edges and Job B ran facing pairs
            # straight across their shared span (winding control task 8).
            rec["jitter"] = True
        if getattr(result, "bearing", False):
            # The doors stand where the line between the rooms' centres
            # crosses the wall (a cave's bearing placement, P-2-26).
            rec["bearing"] = True
        return rec

    def _layout_context(self, room_count: int, theme: str,
                        race: str) -> LayoutContext:
        """The seam's one coupling to this generator (design "The seam")."""
        from .topology.rewrite import BuildContext   # see layout_engine.__getattr__
        # Hall length (step 30): a longer or shorter run for the graph placement and a
        # wider or narrower scatter for the classic one. An Envelope build lengthens its
        # halls in the separation instead (``_separate_rooms``).
        run_factor, spread = self.run_factor, 1.0
        if self.hall_length != 1.0 and self._envelope is None:
            from .topology.embed import RUN_FACTOR
            base = RUN_FACTOR if run_factor is None else run_factor
            run_factor = base * hall_run_scale(self._hall_profile, self.hall_length)
            spread = hall_spread_scale(self.hall_length)
        return LayoutContext(
            rng=self.rng,
            room_min=self.room_min, room_max=self.room_max,
            ceiling=self.ceiling, corridor_width=self.corridor_width,
            separate=self._separate_rooms,
            footprint_spread=CLASSIC_SPREAD if self.corridor_clearance else None,
            build=BuildContext(zone_type=self.zone_type, theme=theme, race=race,
                               race_scale=semantics.race_scale(race),
                               room_count=room_count),
            size_shift=self.size_shift,
            height_shift=self.size_shift - self.profile_shift,
            run_factor=run_factor, jitter=self.jitter, seed=self.seed,
            bearing=self.jitter, hall_spread=spread,
            # Which recipes the rooms may take, so the engine draws its dais rooms before
            # their sizes (S-426); ``generate`` adds what only it knows (a tint, overrides,
            # Districts).
            themed=(self.zone_type in _SEMANTIC_ZONE_TYPES and bool(theme or race))
            if self.corridor_clearance else None,
            dais_scale=_dais_scale(self.feature_density),
            hidden_scale=HIDDEN_SCALE.get(self.hidden_walls, 0.0),
            topology=self.topology)

    # ------------------------------------------------------------------
    # Gating — solvability-guaranteed lock & key placement
    # ------------------------------------------------------------------

    def _apply_gating(self, spec: ZoneSpec, rooms: List[RoomSpec],
                      edges: List[Tuple[int, int]], entrance: int,
                      n_locks: int, thresholds: Optional[List[str]] = None) -> None:
        """
        Place `n_locks` lock-and-key gates on the room graph such that the
        dungeon is ALWAYS solvable.

        Method (a constrained graph-rewrite): lock only edges of the BFS tree
        rooted at the entrance. Cutting a tree edge cleanly partitions rooms
        into a "near" set (containing the entrance) and a "far" subtree. The
        key for that lock is placed in a room in the near set, outside any
        deeper locked subtree. This guarantees every key is obtainable before
        the door it opens — nested or sequential, never a deadlock.

        *thresholds* (a districted zone: the Threshold corridor ids, shallow
        to deep) are locked first (umbrella 23.7), then the tree edges as
        usual. Each Threshold is a bridge, so it is a tree edge and its far
        side is its District and the Districts beyond; its key goes on the
        near side by the same rule. (An intrusion pair's breaches make its
        Threshold a loop edge: it is locked first only while the tree runs
        through it.)

        Gating runs after the water columns and hidden walls are chosen and
        reads them, never the other way round (step 425: a lock must not change
        the mesh). A lock never stands on a water column (``shaft``) or a hidden
        wall's corridor, and a lock's two rooms and its key's room are each
        walked to from the entrance and back without swimming a shaft (the rule
        ``_choose_shafts`` kept for them before step 425; ``gate_bars``). A key is never in a
        room a hidden wall opens into, nor behind a secret room's panel, and a
        one-way panel is walked its one way (``panel_arc``), as the hidden walls
        kept for the gates before (``hidden_candidates``, ``hidden_solvable``).

        A corridor with a ``drop`` (step 31) is one-way, from its upper room
        to its lower (``drop_arc``). The tree then follows the one-way edges,
        and each key is the first room (``gate_key_rooms``) that keeps the
        player from ever being stranded (``gate_solvable``): never past a drop
        with no way back to its lock. A lock no key room can serve is left
        out. With no drop this is exactly the two-way rule above.
        """
        n = len(rooms)
        if n < 3 or not edges:
            return

        by_id = {c.id: c for c in spec.corridors}
        drops = [corridor_drop(by_id[f"corr_{k}"]) if f"corr_{k}" in by_id else 0.0
                 for k in range(len(edges))]
        panels = [panel_arc(by_id[f"corr_{k}"], i, j) if f"corr_{k}" in by_id else None
                  for k, (i, j) in enumerate(edges)]
        oneway = gate_oneway(edges, drops, [r.floor_z for r in rooms], panels)
        no_lock, no_key = gate_bars(spec, rooms, edges, entrance)
        # An abandoned District's Threshold that drops (step 457 task 4) is never gated.
        into = getattr(self, "_drop_into", None) or {}
        no_lock = no_lock | {f"corr_{k}" for k, e in enumerate(edges)
                             if drops[k] > 0 and frozenset(e) in into}

        parent, order, children = gate_tree(edges, entrance, oneway)
        depths = [r.graph_depth for r in rooms]

        # Candidate lock edges: tree edges that gate a meaningful subtree.
        tree_edges = [(c, parent[c]) for c in order if parent[c] is not None]
        tree_edges.sort(key=lambda e: rooms[e[0]].graph_depth, reverse=True)

        corr_by_pair = {}
        for k, (i, j) in enumerate(edges):
            corr_by_pair[frozenset((i, j))] = f"corr_{k}"

        if thresholds:
            pair_by_corr = {c: p for p, c in corr_by_pair.items()}
            first = []
            for cid in thresholds:
                a, b = tuple(pair_by_corr[cid])
                if parent.get(a) != b and parent.get(b) != a:
                    # An intrusion pair's breaches (district races Req 6) can
                    # carry the tree past its Threshold: no longer a bridge, it
                    # is no tree edge to lock first.
                    continue
                child = a if parent.get(a) == b else b
                first.append((child, parent[child]))
            first.sort(key=lambda e: rooms[e[0]].graph_depth)
            taken = {frozenset(e) for e in first}
            tree_edges = first + [e for e in tree_edges if frozenset(e) not in taken]

        chosen = []
        for child, par in tree_edges:
            if len(chosen) >= n_locks:
                break
            if corr_by_pair.get(frozenset((child, par))) in no_lock:
                continue                  # a shaft's, a hidden wall's (step 425)
            far = gate_subtree(children, child)
            if not gate_lockable(far, n):
                continue
            chosen.append((child, par, far))

        # Place locks shallow→deep (tier 0 = outermost).
        chosen.sort(key=lambda c: rooms[c[0]].graph_depth)
        locked_far: set = set()
        edge_of = {f"corr_{k}": k for k in range(len(edges))}
        locks: Dict[int, Set[str]] = {}
        keys: Dict[int, Set[str]] = {}
        for tier, (child, par, far) in enumerate(chosen):
            corr_id = corr_by_pair.get(frozenset((child, par)))
            if corr_id is None:
                continue

            key_room = gate_key_room(depths, entrance, far, locked_far | no_key)
            if oneway:
                gid, k = f"gate_{tier}", edge_of[corr_id]
                for cand in gate_key_rooms(key_room, depths, entrance, far, locked_far):
                    if cand in no_key:
                        continue
                    trial_keys = {**keys, cand: keys.get(cand, set()) | {gid}}
                    trial_locks = {**locks, k: locks.get(k, set()) | {gid}}
                    if gate_solvable(edges, entrance, trial_locks, trial_keys, oneway):
                        key_room, keys, locks = cand, trial_keys, trial_locks
                        break
                else:
                    continue
            elif key_room in no_key:
                continue

            cor = next(c for c in spec.corridors if c.id == corr_id)
            spec.gates.append(gate_spec(f"gate_{tier}", cor, rooms[key_room], tier))
            locked_far |= far

    # ------------------------------------------------------------------
    # Pacing — graph-derived roles & depth
    # ------------------------------------------------------------------

    def _apply_pacing(self, rooms: List[RoomSpec],
                      edges: List[Tuple[int, int]],
                      entry: Optional[Tuple[float, float]] = None,
                      size_bias: bool = True,
                      climax: Optional[int] = None,
                      climaxes: Optional[List[int]] = None,
                      among: Optional[List[int]] = None,
                      oneway: Optional[Mapping[int, Tuple[int, int]]] = None) -> int:
        """
        Analyse the room graph to assign each room a role and depth:

          - entrance : a peripheral room (outermost from the layout centroid),
                       so players enter from the edge, not the middle. With an
                       *entry* point (an Envelope's way in), the room nearest
                       it instead.
          - depth    : graph hops from the entrance (BFS). The progression axis.
          - climax   : the room with the greatest graph depth (boss chamber),
                       or the *climax* room an engine names (the graph
                       engine's ``deep`` room). The entrance wins if the two
                       coincide (an Envelope's way in can pick the deep room);
                       the climax then falls back to the deepest by hops. One
                       room has no climax.
          - hub      : a crossroads (graph degree >= 3).
          - deadend  : a leaf (degree 1) that isn't the entrance.
          - standard : everything else.

        Then bias room geometry by role & depth so the shape reflects the pacing
        (unless *size_bias* is False: an engine that sizes its own rooms).
        Returns the entrance room index.

        *climaxes* (a districted zone, one per District): those rooms are the
        climaxes and the single-climax rule above is skipped. Depth stays BFS
        from the zone entrance.

        *oneway* (``gate_oneway``: edge index -> (upper, lower), the drop
        corridors of step 31): depth is then hops walked from the entrance,
        a drop only downward. Roles still count every corridor at a room.
        """
        n = len(rooms)
        if n == 0:
            return 0

        # Build adjacency and degree.
        from collections import defaultdict, deque
        adj = defaultdict(list)
        for i, j in edges:
            adj[i].append(j)
            adj[j].append(i)
        walk = adj
        if oneway:
            walk = defaultdict(list)
            for room, pairs in gate_adjacency(edges, oneway).items():
                walk[room] = [m for m, _k in pairs]

        entrance = self._find_entrance(rooms, entry, among)

        # BFS graph-depth from the entrance.
        gdepth = {entrance: 0}
        q = deque([entrance])
        while q:
            cur = q.popleft()
            for nxt in walk[cur]:
                if nxt not in gdepth:
                    gdepth[nxt] = gdepth[cur] + 1
                    q.append(nxt)
        for i in range(n):
            rooms[i].graph_depth = gdepth.get(i, 0)

        # Climax = the engine's pick, else the deepest room (ties broken by
        # lowest index for determinism). Depth stays BFS from the entrance.
        if climaxes is not None:
            peaks = set(climaxes)
        elif n == 1:
            peaks = {entrance}
        else:
            if climax is None or not 0 <= climax < n or climax == entrance:
                climax = max(range(n), key=lambda i: (rooms[i].graph_depth, -i))
            peaks = {climax}

        # Assign roles.
        for i in range(n):
            deg = len(adj[i])
            if i == entrance:
                rooms[i].role = "entrance"
            elif i in peaks:
                rooms[i].role = "climax"
            elif deg >= 3:
                rooms[i].role = "hub"
            elif deg == 1:
                rooms[i].role = "deadend"
            else:
                rooms[i].role = "standard"

        if size_bias:
            self._bias_rooms_by_role(rooms)
        return entrance

    def _climax_short(self, n: int, edges: Sequence[Tuple[int, int]]) -> int:
        """How many links pacing's climaxes (``_peaks``) fall short of the farthest room on
        *edges*, summed over the Districts (S-438-Req-1): each counted from its District's
        entrance, inside the District, as ``_climax_to_far_end`` counts them once the
        corridors are built. A District's entrance is its Threshold's child room, the
        Threshold as ``_district_thresholds`` will choose it from *edges* (the one it was,
        else one still entering its child room, else the first), so a pass that drops a
        Threshold for a breach counts the entrance that moves. 0 with no climax to keep (outside a layout pass)."""
        peaks = getattr(self, "_peaks", None)
        if not peaks or not peaks[2]:
            return 0
        part, entrance, climaxes = peaks
        adj: List[List[int]] = [[] for _ in range(n)]
        for u, v in edges:
            if u != v:
                adj[u].append(v)
                adj[v].append(u)
        if part is None:
            groups = [(entrance, None, climaxes[0])]
        else:
            assign = part.assign
            starts = [entrance]
            for p, c in part.thresholds:
                pair = {assign[p], assign[c]}
                got = [e for e in edges if {assign[e[0]], assign[e[1]]} == pair]
                e = (next((e for e in got if set(e) == {p, c}), None)
                     or next((e for e in got if c in e), None) or (got[0] if got else None))
                starts.append(c if e is None else
                              e[0] if assign[e[0]] == assign[c] else e[1])
            groups = [(starts[d], d, climaxes[d]) for d in range(min(len(starts), len(climaxes)))]
        short = 0
        for start, d, peak in groups:
            hops = {start: 0}
            todo = [start]
            for cur in todo:
                for nxt in adj[cur]:
                    if nxt not in hops and (d is None or part.assign[nxt] == d):
                        hops[nxt] = hops[cur] + 1
                        todo.append(nxt)
            if peak in hops:
                short += max(hops.values()) - hops[peak]
        return short

    def _climax_room(self, result, old: Optional[int], new: int) -> None:
        """Room *new* made the climax in place of *old* before pacing (a pass laid out again,
        ``_generate_once``). An engine that sizes its own rooms drew *old* as its deep end
        (the rules' ``deep`` kind at its Size_Class) or a District's climax, often a draw
        traded big before placement (``layout_engine.climaxes_drawn_big``): where *old* is the
        bigger floor, *new* takes the engine's draw of *old* (footprint and ceiling, and its
        record's size and shape), so the climax is drawn big where it now stands, and *old*
        keeps its own (S-440, P-7-190); the two trade the kind (the rules' ``deep``, which the
        semantic layer types as the climax's) and the record's kind and dais. Traded, the
        draws left the old room small, and when the climax went back to it after the build it
        stood off the size bias (step 440 task 7: graph off-bias 20 of 1262 copied, 31
        traded, over step 438's six layouts, seeds 1-160).
        A raced zone's great hall (``EngineResult.hall``) with more than one link is the
        zone's biggest room by design (``embed.crown_hall``), so *new* takes its draw kept to
        the hall's lead (``embed.HALL_LEAD`` of its floor, as every other room is kept): copied
        whole, the hall's draw left a second hall-sized room, and the one that ended plain
        outgrew the throne (goblin warren 16 seed 24: the throne went back to the great hall
        room_15, tile-rounded to 140.5 u square, and room_10 stayed a 156 x 154.6 storeroom).
        Until S-440 the two traded draws as ``layout_engine.deep_to_far_end`` trades them on
        the graph, and seed 24's throne stood in room_10's 56 u square. Pacing's size bias
        does the rest (an engine that doesn't size its rooms)."""
        rooms = result.rooms
        if old is None or old == new or not self.engine.sizes_rooms:
            return
        a, b = rooms[old], rooms[new]
        if a.width * a.depth <= b.width * b.depth:
            return
        links = sum(1 for e in result.edges if old in (e[0], e[1]))
        # A linked great hall's draw goes to the climax kept to the hall's lead.
        lead = 1.0
        if old == getattr(result, "hall", None) and links > 1:
            from .topology.embed import HALL_LEAD
            lead = math.sqrt(HALL_LEAD)
        b.width, b.depth, b.height = a.width * lead, a.depth * lead, a.height
        a.kind, b.kind = b.kind, a.kind
        recs = (getattr(result, "record", None) or {}).get("rooms") or {}
        ra, rb = recs.get(a.id), recs.get(b.id)
        if ra is None or rb is None:
            return
        for key in ("size", "shape", "drawn"):
            rb.pop(key, None)
            if key in ra:
                rb[key] = ra[key]
        for key in ("kind", "dais_room", "dais_odds"):
            va, vb = ra.pop(key, None), rb.pop(key, None)
            if vb is not None:
                ra[key] = vb
            if va is not None:
                rb[key] = va

    @staticmethod
    def _far_adjacency(n: int, edges: Sequence[Tuple[int, int]]) -> List[List[int]]:
        adj: List[List[int]] = [[] for _ in range(n)]
        for a, b in edges:
            if a != b:
                adj[a].append(b)
                adj[b].append(a)
        return adj

    def _far_climax_moves(self, rooms: List[RoomSpec], adj: List[List[int]], entrance: int,
                          part=None) -> List[Tuple[int, int, Optional[int]]]:
        """``(old, new, District)`` (District None without Districts) for each climax short of its far end on *adj* (per District from
        the District's entrance, inside it, as ``_climax_to_far_end`` counts): the room it
        moves to is the farthest (the biggest floor, then the most links, then the first;
        never the entrance or one whose type holds water or lava)."""
        from collections import deque
        n = len(rooms)
        if part is not None:
            starts = _districts.district_entrances(part, entrance)
            groups = [(d, starts[d], {k for k in range(n) if part.assign[k] == d})
                      for d in range(len(starts))]
        else:
            groups = [(None, entrance, set(range(n)))]
        out: List[Tuple[int, int, Optional[int]]] = []
        for dist, start, members in groups:
            peaks = [k for k in members if rooms[k].role == "climax"]
            if len(peaks) != 1:
                continue
            old = peaks[0]
            hops = {start: 0}
            todo = deque([start])
            while todo:
                cur = todo.popleft()
                for nxt in adj[cur]:
                    if nxt in members and nxt not in hops:
                        hops[nxt] = hops[cur] + 1
                        todo.append(nxt)
            far = max(hops.values())
            if hops.get(old, -1) >= far:
                continue
            # A room whose type holds water or lava keeps it: its region and its floor were
            # made for it, so it never trades types with the climax.
            ends = [k for k, h in hops.items() if h == far and rooms[k].role != "entrance"
                    and not getattr(semantics.ROOM_TYPES.get(rooms[k].semantic_type), "region", "")]
            if not ends:
                continue
            new = max(ends, key=lambda k: (rooms[k].width * rooms[k].depth,
                                           len(set(adj[k])), -k))
            out.append((old, new, dist))
        return out

    def _climax_to_far_end(self, spec: ZoneSpec, rooms: List[RoomSpec], entrance: int,
                           part=None) -> List[str]:
        """The climax moved to the room farthest from the entrance once Job B has built the
        corridors (S-432-Req-1, step 432 task 8), per District where there are Districts
        (from the District's entrance, inside it). Pacing picks the deepest room on the
        graph as it stood; the passes after it split links through rooms, drop and swap
        loops, add breaches and choose the Thresholds again, and left the climax a link or
        more short in a tenth to a third of zones. Hops are walked either way, as
        ``quality.climax_depth`` counts them. A climax short of the farthest trades places
        with the farthest room (the biggest floor, then the most links, then the first; never
        one whose type holds water or lava): that room takes the climax role, ``boss`` and
        the boss room's type (with its prop hints, encounter and light mood), and the old
        climax takes the far room's type and a role by its links, as pacing gives one.
        Shapes, footprints, floors and every corridor stay as built: roles and types are
        suggestions; only each type's ceiling mood goes with it (``semantics.retype_ceiling``,
        S-459 task 6). Returns the ids of the rooms that became a climax."""
        n = len(rooms)
        if n < 2:
            return []
        index = {r.id: k for k, r in enumerate(rooms)}
        pairs = []
        for c in spec.corridors:
            a, b = index.get(c.from_room), index.get(c.to_room)
            if a is not None and b is not None:
                pairs.append((a, b))
        adj = self._far_adjacency(n, pairs)
        lights = {lt.id: lt for lt in spec.lights}
        moved: List[str] = []
        # A zone one way past a point (step 457) moves a climax only where a climax stays
        # reachable from every room (``one_way_reach``): with every drop keeping a way back,
        # any room will do, as before.
        cors = [c for c in spec.corridors if index.get(c.from_room) is not None
                and index.get(c.to_room) is not None]
        walked = [(index[c.from_room], index[c.to_room]) for c in cors]
        ow = gate_oneway(walked, [corridor_drop(c) for c in cors], [r.floor_z for r in rooms])
        out = {u: [v for v, _k in vs] for u, vs in gate_adjacency(walked, ow).items()}
        one_way = bool(walk_targets(entrance, out, (entrance,)))
        peaks = {k for k, r in enumerate(rooms) if r.role == "climax"}
        for old, new, dist in self._far_climax_moves(rooms, adj, entrance, part):
            if one_way:
                trial = (peaks - {old}) | {new}
                if len(one_way_reach(entrance, out, trial)[0]) < len(one_way_reach(entrance, out, peaks)[0]):
                    continue
                peaks = trial
            a, b = rooms[old], rooms[new]
            # The pass is laid out again with this room the climax (``_generate_once``),
            # noting whether a room of its District (or zone) is past the climax's size bias.
            group = [r for r in rooms if part is None or r.district == a.district]
            off = (max(r.width * r.depth for r in group)
                   > CLIMAX_FOOTPRINT ** 2 * b.width * b.depth + 1e-6)
            self._climax_moved = getattr(self, "_climax_moved", None) or []
            self._climax_moved.append((dist, new, off))
            lit = {k: lights.get(f"light_{k}_{rooms[k].semantic_type or rooms[k].role}")
                   for k in (old, new)}
            deg = len(set(adj[old]))
            a.role = "hub" if deg >= 3 else "deadend" if deg == 1 else "standard"
            b.role = "climax"
            a.boss, b.boss = False, a.boss
            # The boss room's type goes with the boss (each District's boss room is its
            # climax type, step 62); its shape, size and floor stay as built.
            for f in ("semantic_type", "prop_hints", "encounter_intent"):
                va, vb = getattr(a, f), getattr(b, f)
                setattr(a, f, vb)
                setattr(b, f, va)
            # Its ceiling mood goes with the type (S-459 task 6): the climax stands as tall
            # as the boss room's type stands it, not at the low ceiling of the type it had.
            semantics.retype_ceiling(spec, b, a.semantic_type)
            semantics.retype_ceiling(spec, a, b.semantic_type)
            if a.semantic_type or b.semantic_type:
                # A themed light is its type's mood (``semantics``): the moods swap too.
                la, lb = lit[old], lit[new]
                if la is not None and lb is not None:
                    (la.r, la.g, la.b), (lb.r, lb.g, lb.b) = (lb.r, lb.g, lb.b), (la.r, la.g, la.b)
                for k, lt in lit.items():
                    if lt is not None:
                        lt.id = f"light_{k}_{rooms[k].semantic_type or rooms[k].role}"
            else:
                for k, lt in lit.items():
                    if lt is not None:
                        lt.id = f"light_{k}_{rooms[k].role}"
                        lt.r, lt.g, lt.b = self._room_light_rgb(rooms[k])
            moved.append(b.id)
        return moved

    @staticmethod
    def _find_entrance(rooms: List[RoomSpec],
                       entry: Optional[Tuple[float, float]] = None,
                       among: Optional[List[int]] = None) -> int:
        """Pacing's zone entrance (no rng): the room nearest *entry* when
        there is a way in (of the rooms ``among``, when given), else the one
        farthest from the layout centroid."""
        n = len(rooms)
        if entry is not None:
            # Entrance = the room nearest the way in.
            ex, ey = entry
            return min(
                among or range(n),
                key=lambda i: (rooms[i].center_x - ex) ** 2 + (rooms[i].center_y - ey) ** 2,
            )
        # Entrance = the room farthest from the layout centroid (peripheral).
        cx = sum(r.center_x for r in rooms) / n
        cy = sum(r.center_y for r in rooms) / n
        return max(
            range(n),
            key=lambda i: (rooms[i].center_x - cx) ** 2 + (rooms[i].center_y - cy) ** 2,
        )

    def _floors_to_be(self, spec: ZoneSpec, rooms: List[RoomSpec], part) -> List[str]:
        """Each room's floor material as ``semantics.realize_semantics`` will give it, read
        before the rooms are placed (S-311): realized on a copy of the spec and the rooms,
        which nothing keeps (it draws nothing from the rng)."""
        import copy

        trial = copy.deepcopy(spec)
        trial.rooms = copy.deepcopy(list(rooms))
        trial.regions, trial.lights = [], []
        if part is not None:
            semantics.realize_semantics(trial, random.Random(0), districts=trial.districts,
                                        thresholds=part.thresholds)
        else:
            semantics.realize_semantics(trial, random.Random(0))
        return [r.floor_material for r in trial.rooms]

    def _size_built_rooms(self, spec: ZoneSpec, rooms: Sequence[RoomSpec], floors: Sequence[str],
                          entrance: int, envelope, result=None) -> None:
        """Size each room with a built floor (*floors*: each room's floor material) to whole
        tiles of that floor across and deep (S-311, ``covered.whole_tiles``), about its
        centre: the nearest whole tile count inside its race's bands (and an outdoor
        dungeon's entrance caps), so a tile grid set out from one wall
        (``covered.floor_grids``) meets the opposite wall in a whole tile too, and a band at
        either is whole tiles. A natural floor keeps its size.

        A room the engine drew a Size_Class for (*result*'s record) rounds toward its race's
        size mix (S-412): only to a count inside its class's band (:func:`class_band`; a
        tiny or small room's open down to the race's floor), down first for a tiny, small
        or medium room, up only for a huge one (the great hall), the nearest for a large
        one (``TILE_TOWARD``); a race no taller than ``covered.HALF_TILE_H`` may end on a
        half tile, as stock's do; a room no count fits keeps its drawn size.
        Both rooms of a stair round to the nearest whole count as before, so its stair still
        lands (``embed.stair_floor`` drew the upper at least medium; a lower room rounded down
        to the small side left its stair no route clear of a third room, and froglok lost
        a link to the crossing split in 19 of seeds 1-160)."""
        from .covered import HALF_TILE_H, laid_tile, whole_tiles
        from .textures.library import kind

        sizes = ((getattr(result, "record", None) or {}).get("rooms") or {}) if result is not None else {}
        stair_rooms = self._stair_rooms(result)
        for i, (room, floor) in enumerate(zip(rooms, floors)):
            if not floor or kind(floor, "floor") != "built":
                continue
            race = self._race_of(room)
            lo, hi = 0.0, math.inf
            if self.corridor_clearance:
                lo, hi = semantics.room_bands(race)[0]
            if envelope is not None and self.corridor_clearance:
                hi = min(hi, ENVELOPE_SIDE_TOP * semantics.body_height(self.race))
                if i == entrance:
                    side = semantics.room_side(self.race, semantics.band_position("medium", self.size_shift))
                    hi = min(hi, max(side, self.entrance_side))
                    lo = max(lo, self.entrance_side)
            tile = laid_tile(spec, floor)
            # A dais room rounds as the class it was drawn at (S-426, ``embed.dais_size``).
            rec = sizes.get(room.id) or {}
            size = rec.get("drawn") or rec.get("size")
            if not self.corridor_clearance or size not in semantics.CLASS_POSITION or i in stair_rooms:
                room.width = whole_tiles(room.width, tile, lo, hi)
                room.depth = whole_tiles(room.depth, tile, lo, hi)
                continue
            b0, b1 = class_band(size, race, self.size_shift)
            toward = TILE_TOWARD[size]
            if semantics.CLASS_POSITION[size] < semantics.CLASS_POSITION["medium"]:
                b0 = 0.0        # a small room may round down to the race's floor: toward the mix
            elif size == "medium":
                # a medium room down as far as a small room's side: the median room, toward the mix
                b0 = semantics.class_side("small", race, self.size_shift)
            half = semantics.body_height(race) <= HALF_TILE_H
            for axis in ("width", "depth"):
                s = getattr(room, axis)
                band = (s, math.inf) if toward > 0 else (min(b0, s), max(b1, s))
                setattr(room, axis, whole_tiles(s, tile, lo, hi, toward, band, half))

    @staticmethod
    def _stair_rooms(result) -> Set[int]:
        """Both rooms (indices) of every engine edge across Levels (S-412)."""
        levels = getattr(result, "levels", None) if result is not None else None
        if not levels:
            return set()
        out = set()
        for e in result.edges:
            a, b = e[0], e[1]
            if levels[a] != levels[b]:
                out.update((a, b))
        return out

    def _bias_rooms_by_role(self, rooms: List[RoomSpec]) -> None:
        """
        Scale room geometry by role so pacing is visible in the shape:
          - climax : grand — larger footprint, taller ceiling
          - hub    : spacious crossroads
          - deadend: intimate — smaller
          - entrance/standard: baseline
        """
        role_scale = {
            "climax":   (CLIMAX_FOOTPRINT, 1.5),   # (footprint, ceiling) multipliers
            "hub":      (1.3, 1.15),
            "entrance": (1.1, 1.0),
            "deadend":  (0.7, 0.85),
            "standard": (1.0, 1.0),
        }
        for r in rooms:
            fs, cs = role_scale.get(r.role, (1.0, 1.0))
            r.width *= fs
            r.depth *= fs
            # Room-graph zones are clamped to the race's bands afterwards.
            r.height = r.height * cs if self.corridor_clearance else max(40.0, r.height * cs)

    # ------------------------------------------------------------------
    # Separation (engines reach it through LayoutContext.separate)
    # ------------------------------------------------------------------

    def _separate_rooms(self, rooms: List[RoomSpec],
                        iterations: Optional[int] = None,
                        storeys: Optional[list] = None,
                        throats: Optional[set] = None) -> None:
        """
        Step 2: push overlapping rooms apart (no physics engine needed). Each
        iteration nudges any overlapping pair apart along their centre-to-centre
        vector until the layout settles with a gap between rooms.

        The gap is a FULL corridor width: a Z-corridor's middle leg is a whole
        corridor wide and sits centred in the gap between the two facing walls,
        so a narrower gap put that leg (the ramp, when elevated) inside both
        rooms (task 14, seed 1955208177 corr_4). One unit of slack on top lets
        the iterative push stop a hair short and still clear the corridor.
        Heightfield zones keep the earlier half-width gap.

        *storeys* (a stacked build, step 7): each room's ``embed.Storey``. A
        pair that ``embed.may_overlap_in_plan`` (different Levels, the Slab
        between them) is left where it is, one over the other.

        *throats* (a cave's bearing placement, cave clumps task 3): room id
        pairs (frozensets) to hold ``embed.THROAT_GAP`` apart with their doors
        in line (:meth:`_separate_with_throats`). None or empty: as before.
        """
        stacked = None
        if storeys is not None:
            from .topology.embed import may_overlap_in_plan
            stacked = {(a, b) for a in range(len(rooms)) for b in range(a + 1, len(rooms))
                       if may_overlap_in_plan(storeys[a], storeys[b])}
        if throats and self.corridor_clearance:
            self._separate_with_throats(rooms, throats, stacked, iterations or 200)
            return
        if self.corridor_clearance:
            # (Before stock scale this read max(width, 30): corridors were at
            # least 40 u, so the 30 never applied. Stock corridors are 3 H.)
            gap = self.corridor_width + 1.0
            # An Envelope build's halls lengthen here (hall length step 30): the fit to
            # the hill shrinks any longer run back, so the gap after it carries them.
            if self._envelope is not None and self._hall_gap != 1.0:
                gap *= self._hall_gap
            iterations = iterations or 200
        else:
            gap = max(self.corridor_width * 0.5, 30.0)
            iterations = iterations or 60
        n = len(rooms)
        # The pair loop below runs a few hundred sweeps of n(n-1)/2 pairs, so
        # everything fixed for the call is worked out once (S-172): the pairs
        # to test (stacked ones dropped), each pair's gap (:meth:`_room_gap`)
        # and its required half-separation on each axis (AABB + gap). The
        # centres sit in plain lists while it runs and go back to the rooms
        # after, with the same arithmetic in the same order, so every layout
        # is unchanged.
        pairs = []
        for a in range(n):
            ra = rooms[a]
            for b in range(a + 1, n):
                if stacked and (a, b) in stacked:
                    continue
                rb = rooms[b]
                g = gap if self._room_race is None else self._room_gap(ra, rb)
                pairs.append((a, b, (ra.width + rb.width) / 2 + g, (ra.depth + rb.depth) / 2 + g))
        cx = [r.center_x for r in rooms]
        cy = [r.center_y for r in rooms]
        for _ in range(iterations):
            moved = False
            for a, b, min_dx, min_dy in pairs:
                dx = cx[b] - cx[a]
                ox = min_dx - abs(dx)   # overlap on X
                if not ox > 0:
                    continue
                dy = cy[b] - cy[a]
                oy = min_dy - abs(dy)   # overlap on Y
                if not oy > 0:
                    continue
                # Resolve along the axis of least penetration
                if ox < oy:
                    push = ox / 2 * (1 if dx >= 0 else -1)
                    cx[a] -= push
                    cx[b] += push
                else:
                    push = oy / 2 * (1 if dy >= 0 else -1)
                    cy[a] -= push
                    cy[b] += push
                moved = True
            if not moved:
                break
        for r, x, y in zip(rooms, cx, cy):
            r.center_x, r.center_y = x, y

    def _pair_gap(self, a: RoomSpec, b: RoomSpec, gap: float) -> float:
        """*gap* (the zone's corridor width plus 1), or with District races the
        pair's own (:meth:`_room_gap`), as :meth:`_separate_rooms` takes it."""
        return gap if self._room_race is None else self._room_gap(a, b)

    def _separate_with_throats(self, rooms: List[RoomSpec], throats: set,
                               stacked: Optional[set], iterations: int) -> None:
        """:meth:`_separate_rooms` for a cave's bearing placement with throats
        (cave clumps task 3; that spec's archive decision 2). First each
        throat's far room is squared up off its partner's wall
        (:meth:`_snap_throats`): ``embed.THROAT_GAP`` wall to wall, slid along
        the wall no further than both doors still stand on one line
        (``embed.throat_slack``), so its short corridor runs straight. Then
        pairs are pushed apart as before, a throat's to THROAT_GAP, every
        other pair's to a corridor width plus 1; rooms joined by throats move
        together when pushed by another, so the throats hold. With District
        races (district races Req 4) the corridor width is the pair's race's,
        in the slack and the gap alike (THROAT_GAP stays: it never scales)."""
        from .topology.embed import THROAT_GAP
        gap = self.corridor_width + 1.0
        at = {r.id: k for k, r in enumerate(rooms)}
        pairs = sorted({tuple(sorted((at[a], at[b]))) for a, b in (tuple(p) for p in throats)
                        if a in at and b in at})
        pairs = [p for p in pairs if not (stacked and p in stacked)]
        kept = self._snap_throats(rooms, pairs, gap, THROAT_GAP)
        # The rooms each throat-joined group moves together.
        root = list(range(len(rooms)))

        def find(x: int) -> int:
            while root[x] != x:
                root[x] = root[root[x]]
                x = root[x]
            return x
        for a, b in sorted(kept):
            ra_, rb_ = find(a), find(b)
            if ra_ != rb_:
                root[max(ra_, rb_)] = min(ra_, rb_)
        group: Dict[int, List[int]] = {}
        for k in range(len(rooms)):
            group.setdefault(find(k), []).append(k)
        # Groups pushed whole first; if that hasn't settled (a group wedged
        # between others can rock back and forth), room by room, a throat
        # that no longer stands as one (:meth:`_throat_stands`) then kept a
        # corridor width plus 1 apart like any pair.
        if self._push_apart(rooms, stacked, iterations, gap, THROAT_GAP, kept,
                            lambda k: group[find(k)]):
            return
        self._push_apart(rooms, stacked, iterations, gap, THROAT_GAP, kept, None)

    def _push_apart(self, rooms: List[RoomSpec], stacked: Optional[set], iterations: int,
                    gap: float, tgap: float, kept: set, group) -> bool:
        """:meth:`_separate_with_throats`'s pushes: pairs of *kept* ``tgap``
        apart, others *gap*. With *group* (room index -> the rooms that move
        with it) a pair in two groups moves both groups; without, rooms move
        alone and a throat counts only while it stands. True when settled."""
        for _ in range(iterations):
            moved = False
            held = kept if group is not None else {
                (a, b) for a, b in kept if self._throat_stands(rooms[a], rooms[b], tgap)}
            for a in range(len(rooms)):
                for b in range(a + 1, len(rooms)):
                    if stacked and (a, b) in stacked:
                        continue
                    ra, rb = rooms[a], rooms[b]
                    g = tgap if (a, b) in held else self._pair_gap(ra, rb, gap)
                    dx = rb.center_x - ra.center_x
                    dy = rb.center_y - ra.center_y
                    ox = (ra.width + rb.width) / 2 + g - abs(dx)
                    oy = (ra.depth + rb.depth) / 2 + g - abs(dy)
                    if ox > 1e-9 and oy > 1e-9:
                        ga = group(a) if group is not None else [a]
                        gb = group(b) if group is not None else [b]
                        movers = (ga, gb) if ga is not gb else ([a], [b])
                        if ox < oy:
                            push = ox / 2 * (1 if dx >= 0 else -1)
                            for k in movers[0]:
                                rooms[k].center_x -= push
                            for k in movers[1]:
                                rooms[k].center_x += push
                        else:
                            push = oy / 2 * (1 if dy >= 0 else -1)
                            for k in movers[0]:
                                rooms[k].center_y -= push
                            for k in movers[1]:
                                rooms[k].center_y += push
                        moved = True
            if not moved:
                return True
        return False

    def _snap_throats(self, rooms: List[RoomSpec], pairs: List[Tuple[int, int]],
                      gap: float, tgap: float) -> set:
        """Square each throat up (:meth:`_square_throat`), over each tree of
        throats breadth first from its lowest room; returns the throats that
        stand (index pairs). A far room that would come within the separation
        gap of another room of its tree stays where it was, and its throat
        is an ordinary corridor; so is a throat closing a loop of throats
        unless it already stands as one."""
        nbrs: Dict[int, List[int]] = {}
        for a, b in pairs:
            nbrs.setdefault(a, []).append(b)
            nbrs.setdefault(b, []).append(a)
        is_pair = set(pairs)
        kept: set = set()
        done: set = set()

        def box_gap(p: RoomSpec, q: RoomSpec) -> float:
            return max(abs(q.center_x - p.center_x) - (p.width + q.width) / 2,
                       abs(q.center_y - p.center_y) - (p.depth + q.depth) / 2)
        for start in sorted(nbrs):
            if start in done:
                continue
            done.add(start)
            tree = [start]
            queue = [start]
            while queue:
                a = queue.pop(0)
                for b in sorted(nbrs[a]):
                    pair = (min(a, b), max(a, b))
                    if b in done:
                        if pair not in kept and self._throat_stands(rooms[a], rooms[b], tgap):
                            kept.add(pair)
                        continue
                    done.add(b)
                    queue.append(b)
                    rb = rooms[b]
                    was = (rb.center_x, rb.center_y)
                    self._square_throat(rooms[a], rb, tgap)
                    if any(box_gap(rb, rooms[c]) < (tgap if (min(b, c), max(b, c)) in is_pair
                                                    else self._pair_gap(rb, rooms[c], gap)) - 1e-6
                           for c in tree if c != a):
                        rb.center_x, rb.center_y = was
                    else:
                        kept.add(pair)
                    tree.append(b)
        return kept

    def _square_throat(self, ra: RoomSpec, rb: RoomSpec, tgap: float) -> None:
        """Put *rb* ``tgap`` off *ra*'s wall facing it (the axis they're most
        apart on), slid along that wall as it stood, up to
        ``embed.throat_slack`` either way. In place on *rb*."""
        from .topology.embed import throat_slack
        gx = abs(rb.center_x - ra.center_x) - (ra.width + rb.width) / 2
        gy = abs(rb.center_y - ra.center_y) - (ra.depth + rb.depth) / 2
        if gx >= gy:
            lim = throat_slack((ra.depth + rb.depth) / 2, self._cw(ra, rb))
            sx = 1.0 if rb.center_x >= ra.center_x else -1.0
            rb.center_x = ra.center_x + sx * ((ra.width + rb.width) / 2 + tgap)
            rb.center_y = ra.center_y + max(-lim, min(lim, rb.center_y - ra.center_y))
        else:
            lim = throat_slack((ra.width + rb.width) / 2, self._cw(ra, rb))
            sy = 1.0 if rb.center_y >= ra.center_y else -1.0
            rb.center_y = ra.center_y + sy * ((ra.depth + rb.depth) / 2 + tgap)
            rb.center_x = ra.center_x + max(-lim, min(lim, rb.center_x - ra.center_x))

    def _throat_stands(self, ra: RoomSpec, rb: RoomSpec, tgap: float) -> bool:
        """Do *ra* and *rb* already stand as a throat: ``tgap`` apart (within
        a unit) on the axis they're most apart on, slid within
        ``embed.throat_slack``?"""
        from .topology.embed import throat_slack
        gx = abs(rb.center_x - ra.center_x) - (ra.width + rb.width) / 2
        gy = abs(rb.center_y - ra.center_y) - (ra.depth + rb.depth) / 2
        if gx >= gy:
            lim = throat_slack((ra.depth + rb.depth) / 2, self._cw(ra, rb))
            off = abs(rb.center_y - ra.center_y)
        else:
            lim = throat_slack((ra.width + rb.width) / 2, self._cw(ra, rb))
            off = abs(rb.center_x - ra.center_x)
        return abs(max(gx, gy) - tgap) <= 1.0 and off <= lim + 1e-6

    def _resolve_crossings(self, rooms: List[RoomSpec],
                           edges: List[Tuple[int, int]]) -> bool:
        """Split any edge whose corridor floor overlaps a third room.

        Design option (a) for the `crosses room` class (suspect table): when the
        A–B corridor's route footprint penetrates a third room C, replace the
        edge A–B with A–C and C–B so C becomes a WAYPOINT room. A player then
        walks A → (through C's floor, a real room) → B instead of the corridor
        cutting through C's collidable walls. The graph stays connected (A and B
        were joined and still are, now via C), so P3/P4/P6 hold on the new graph.

        Operates on the FINAL room geometry (called after the last
        `_separate_rooms`), so the crossings it resolves are the ones the built
        mesh and `corridor_continuity` actually see. Runs to a fixpoint because a
        fresh A–C or C–B sub-edge can itself cross a different room. Edges that
        become duplicates or self-loops after a split are dropped. Returns True
        if any edge changed (the caller re-relaxes elevation on the new graph).

        Districted (``self._district_assign``, districts spec Req 3.3): a split
        whose waypoint would join two Districts by a new edge drops A–B
        instead when the graph stays whole without it (a loop edge, as the
        partition drops). A bridge is swapped for the shortest edge on the
        same District pair that rejoins its two halves crossing no room (as
        `_resolve_conflicts` swaps a clashing bridge); with none, it is split
        anyway and the District check after this pass rejects the Draw.
        """
        if self._stack is not None:
            # Stacked: judged in 3D, a corridor over or under a room with the
            # Slab's clearance doesn't cross it (step 7).
            crossed_room = partial(self._crossed_room_3d, rooms)
        else:
            crossed_room = partial(
                self._crossed_room if self.corridor_clearance
                else self._crossed_room_centreline, rooms)

        stacked = self._stack is not None
        split = set()
        changed = False
        # Work queue of edges to (re)check; splitting pushes the two halves back.
        pending = list(edges)
        resolved: List[Tuple[int, int]] = []
        seen = set()
        # Bound iterations: each split adds C as a waypoint; with n rooms the
        # chain through distinct waypoints can't exceed n edges, so cap at n^2.
        budget = max(64, len(rooms) * len(rooms))
        while pending and budget > 0:
            budget -= 1
            i, j = pending.pop()
            if i == j:
                changed = True
                continue
            key = (min(i, j), max(i, j))
            c = crossed_room(i, j)
            if (c is not None and self.corridor_clearance and (self.race or self._short_halls)
                    and self._way_round(rooms, edges, i, j, crossed_room)):
                # Raced, or a theme's short halls (S-459 task 7): the link's doors moved
                # along its walls, or a detour, clear of every room (S-412, as S-413's
                # conflict pass): the graph is unchanged.
                changed = True
                c = None
            if c is not None and stacked:
                # Stacked: a split's halves may each be blocked by the other's
                # room (a stair round a corner of its own Level), so an edge
                # is split once; met again it is kept, for _resolve_conflicts
                # to drop or swap (_clear_blocked).
                if key in split:
                    c = None
                else:
                    split.add(key)
                    c = self._split_room(rooms, i, j, c, split)
            if c is None:
                if key not in seen:
                    seen.add(key)
                    resolved.append((i, j))
                continue
            if (self._district_assign is not None
                    and self._joins_districts(i, j, c)):
                rest = resolved + pending
                if self._connected_without(len(rooms), rest, i, j):
                    changed = True
                    continue
                swap = self._district_swap(rooms, rest, i, j, crossed_room)
                if swap is not None:
                    changed = True
                    pending.append(swap)
                    continue
            how = self._split_shortens(rooms, resolved + pending, i, j, c, crossed_room)
            if how is not None:
                # The split would leave a climax short of its far end (S-438-Req-1), or C
                # past the degree cap (S-459 task 3): the link moved round C, or a loop
                # dropped, keeps the way as long and C's links in band.
                changed = True
                if how == "round" and key not in seen:
                    seen.add(key)
                    resolved.append((i, j))
                continue
            # Split A–B into A–C and C–B; re-check both halves.
            changed = True
            pending.append((i, c))
            pending.append((c, j))

        if stacked:
            # Never drop an edge for want of budget (the graph must stay whole).
            for i, j in pending:
                key = (min(i, j), max(i, j))
                if i != j and key not in seen:
                    seen.add(key)
                    resolved.append((i, j))
        if changed:
            edges[:] = resolved
        return changed

    def _split_shortens(self, rooms: List[RoomSpec], rest: List[Tuple[int, int]], i: int, j: int,
                        c: int, crossed_room) -> Optional[str]:
        """How the crossing pass keeps link i-j, which crosses room c, off a split, or None to
        split it: a split that leaves pacing's climaxes shorter
        of their far ends than the link does (:meth:`_climax_short`) gives way to the link
        moved round c (``"round"``, :meth:`_way_round`; a raced zone's tried it already),
        else, when *rest* (the graph without the link) keeps i and j joined, to dropping the
        link, a loop (``"drop"``), when that leaves them less short than the split. The split made a room a link
        nearer the entrance, or a way past it a link longer: most of the climaxes Job B left
        short (S-438-Req-1, step 432 Decision 11).

        A split that would take c past the quality bands' degree cap
        (:meth:`_split_over_degree`) gives way the same way, first to the link moved round c,
        then to dropping it when it is a loop; a bridge is still split (S-459 task 3)."""
        n = len(rooms)
        if self._split_over_degree(rooms, rest, i, j, c):
            if (self.corridor_clearance and not (self.race or self._short_halls)
                    and self._way_round(rooms, rest, i, j, crossed_room)):
                return "round"
            da = self._district_assign
            if da is not None and da[i] != da[j] and not any(
                    {da[u], da[v]} == {da[i], da[j]} for u, v in rest):
                return None     # a District pair's last link: never dropped here
            if self._connected_without(n, rest, i, j):
                return "drop"
            return None
        split = self._climax_short(n, rest + [(i, c), (c, j)])
        if split <= self._climax_short(n, rest + [(i, j)]):
            return None
        if (self.corridor_clearance and not (self.race or self._short_halls)
                and self._way_round(rooms, rest, i, j, crossed_room)):
            return "round"
        da = self._district_assign
        if da is not None and da[i] != da[j] and not any(
                {da[u], da[v]} == {da[i], da[j]} for u, v in rest):
            return None         # a District pair's last link: never dropped here
        if self._connected_without(n, rest, i, j) and self._climax_short(n, rest) < split:
            return "drop"
        return None

    def _split_over_degree(self, rooms: List[RoomSpec], rest: List[Tuple[int, int]], i: int,
                           j: int, c: int) -> bool:
        """Whether splitting link i-j through room c (A-C and C-B in its place) would leave c
        more links than the quality bands' max_degree allows (:meth:`_breach_degree_cap`).
        The graph engines hold a room to ``rewrite.MAX_DEGREE`` links; a split was the one
        pass that added two more unchecked, so a big hub at 4 links that a short-hall zone's
        links ran through ended at 6 (S-459 task 3)."""
        da = self._district_assign
        cap = self._breach_degree_cap(len(rooms), len(set(da)) if da is not None else 1)
        if cap is None:
            return False
        near = {v if u == c else u for u, v in rest if c in (u, v) and u != v}
        return len(near | {i, j}) > cap

    def _way_round(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]], i: int, j: int,
                   crossed_room) -> bool:
        """Raced (S-412): link i-j, whose corridor crosses a third room, moved to the first
        of its ways round it (:meth:`_shift_ways`, its doors along the facing walls, least
        moved first; then :meth:`_detour_ways`, a U-route) that crosses no room
        (*crossed_room*, the crossing pass's test), keeps its rooms within the run's grade
        and runs no longer than the zone's longest link (and its hall cap), the order
        S-413 gave the conflict pass. Kept in ``_detours``; False, the link as it was,
        when none is, and the pass splits it through the room as before. Tile rounding
        (S-412) resized rooms after placement, and froglok's links lost to a split rose
        from 29 to 44 over seeds 1-160."""
        if self._is_stair(i, j):
            return False
        a, b = rooms[i], rooms[j]
        ids = (a.id, b.id)
        if ids in self._detours or ids[::-1] in self._detours:
            return False
        ways = self._shift_ways(rooms, i, j) + self._detour_ways(rooms, i, j)
        if not ways:
            return False

        def forget() -> None:
            for e in ((i, j), (j, i)):
                self._shapes.pop(e, None)

        def run(u: int, v: int) -> float:
            line = (self._shape(rooms, u, v).route if self._stack is not None
                    else self._flat_route(rooms[u], rooms[v], self._cw(rooms[u], rooms[v]) / 2)
                    ).waypoints
            return sum(math.dist(p, q) for p, q in zip(line, line[1:]))

        limit = max((run(u, v) for u, v in edges if {u, v} != {i, j}), default=0.0)
        cap = self._hall_cap(a, b)
        if cap is not None:
            limit = min(limit, cap)
        for way in ways:
            self._detours[ids] = way
            forget()
            if self._detour_cor(a, b) is None or run(i, j) > limit:
                continue
            # The grade on the route as moved (a jog shorter than a corridor width has no
            # ramp, ``_elevation_run``).
            if abs(a.floor_z - b.floor_z) > self._edge_cap(rooms, i, j) + 1e-6:
                continue
            if self._stack is not None:
                sh = self._shape(rooms, i, j)
                if sh.blocked is None and self._in_envelope(sh):
                    return True
            elif crossed_room(i, j) is None:
                return True
        del self._detours[ids]
        forget()
        return False

    def _split_room(self, rooms: List[RoomSpec], i: int, j: int, c: int,
                    split: set) -> int:
        """The room a stacked build splits edge i-j through: ``c``, the third room its
        planned corridor meets, unless a half (i-c or c-j) is an edge already split, which
        is then kept blocked and dropped or swapped (``_resolve_conflicts``). For a stair,
        the third room another of its routes meets first, where neither half was split
        (step 118: a stair tower's stairwell, narrower and shorter than the lanes in a line,
        met room_1 first on one route of a dungeon's room_3 to room_4 stair, whose split
        led back to room_1 to room_4, split already; its next route met room_0, as before).
        Else ``c``."""
        def fresh(k: int) -> bool:
            return all((min(a, b), max(a, b)) not in split for a, b in ((i, k), (k, j)))

        if fresh(c) or not self._is_stair(i, j):
            return c
        for cor in self._stair_candidates(rooms, i, j):
            k = self._make_shape(rooms, i, j, cor).blocked
            if k is not None and k not in (i, j) and fresh(k):
                return k
        return c

    def _joins_districts(self, i: int, j: int, c: int) -> bool:
        """Would splitting edge i–j through room c add a District pair the
        edge didn't have? (Within a District, c must be in it; a Threshold
        may move to c on either of its two sides.)"""
        a = self._district_assign
        return a[c] not in (a[i], a[j])

    @staticmethod
    def _components(n: int, edges: List[Tuple[int, int]]) -> List[int]:
        """Each room's union-find root over *edges*."""
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for u, v in edges:
            ru, rv = find(u), find(v)
            if ru != rv:
                parent[ru] = rv
        return [find(x) for x in range(n)]

    def _connected_without(self, n: int, edges: List[Tuple[int, int]], i: int, j: int) -> bool:
        """Are rooms i and j joined by *edges* (which leave out the i–j edge
        being judged)?"""
        roots = self._components(n, edges)
        return roots[i] == roots[j]

    def _district_swap(self, rooms: List[RoomSpec], rest: List[Tuple[int, int]],
                       i: int, j: int, crossed_room) -> Optional[Tuple[int, int]]:
        """Districted: a stand-in for bridge i–j (*rest* is the graph without
        it): the shortest edge joining its two halves on the same District
        pair (one District, or the Threshold's two) that crosses no room, or
        None. (One crossing a room of its own Districts would be split again,
        and could be swapped back: no fixpoint.) A link between two Districts
        keeps to :meth:`_hall_cap` (task 17)."""
        da = self._district_assign
        roots = self._components(len(rooms), rest)
        pair = frozenset((da[i], da[j]))
        near, far = roots[i], roots[j]
        cands = sorted(
            ((u, v) for u in range(len(rooms)) if roots[u] == near
             for v in range(len(rooms)) if roots[v] == far
             if frozenset((da[u], da[v])) == pair and self._link_fits(rooms, u, v)),
            key=lambda e: (rooms[e[0]].center_x - rooms[e[1]].center_x) ** 2
            + (rooms[e[0]].center_y - rooms[e[1]].center_y) ** 2)
        for u, v in cands:
            if crossed_room(u, v) is None:
                return (u, v)
        return None

    def _over_degree(self, rooms: List[RoomSpec], es: List[Tuple[int, int]],
                     u: int, v: int) -> bool:
        """Whether a new link u-v in a raced zone would take a room past the breach
        degree cap (:meth:`_breach_degree_cap`): a drop's flush return skips it (task
        17: with the Thresholds laid as drawn, a giant hub room took both Thresholds, a
        breach and a return, degree 5 over the bands' 4). Always False without a raced
        District."""
        if not self._hall_cap_h:
            return False
        cap = self._breach_degree_cap(len(rooms), len({r.district for r in rooms}))
        if cap is None:
            return False
        deg = sum(1 for e in es if u in e), sum(1 for e in es if v in e)
        return max(deg) + 1 > cap

    def _link_fits(self, rooms: List[RoomSpec], u: int, v: int) -> bool:
        """Whether a stand-in u-v keeps to :meth:`_hall_cap` when it joins two
        Districts (task 17: a swap or substitute picked by centres alone ran a
        goblin link to 359 H). Inside a District, and with no raced District,
        always."""
        a, b = rooms[u], rooms[v]
        if a.district == b.district:
            return True
        cap = self._hall_cap(a, b)
        return cap is None or self._link_span(a, b) <= cap

    def _crossed_room_centreline(self, rooms: List[RoomSpec], i: int, j: int
                                 ) -> Optional[int]:
        """The first third room the i–j corridor's CENTRELINE passes through
        for more than a corridor width, or None. Heightfield zones split on
        this; box zones use the stricter footprint test (`_crossed_room`)."""
        hw = self.corridor_width / 2
        eps = 2.0  # match analyzer.traverse AgentModel.adjacency_eps default

        def _seg_enters_rect(p0, p1, rx0, ry0, rx1, ry1) -> bool:
            """True when the segment p0→p1 passes through the rect INTERIOR for
            a non-trivial span (Liang–Barsky clip; the clipped length must
            exceed one corridor width, so a centreline grazing a wall or just
            clipping a corner is not counted as a crossing)."""
            x0, y0 = p0
            x1, y1 = p1
            dx, dy = x1 - x0, y1 - y0
            t0, t1 = 0.0, 1.0
            for p, q in ((-dx, x0 - rx0), (dx, rx1 - x0),
                         (-dy, y0 - ry0), (dy, ry1 - y0)):
                if abs(p) < 1e-9:
                    if q < 0:
                        return False  # parallel to this edge and outside it
                    continue
                t = q / p
                if p < 0:
                    if t > t1:
                        return False
                    if t > t0:
                        t0 = t
                else:
                    if t < t0:
                        return False
                    if t < t1:
                        t1 = t
            if t1 <= t0:
                return False
            span = ((dx * (t1 - t0)) ** 2 + (dy * (t1 - t0)) ** 2) ** 0.5
            return span > hw

        a, b = rooms[i], rooms[j]
        wps = self._flat_route(a, b, hw).waypoints
        for k, r in enumerate(rooms):
            if k == i or k == j:
                continue
            rhw, rhd = r.width / 2, r.depth / 2
            # Shrink by eps so a centreline merely running ALONG a wall face
            # (never entering the interior) isn't counted; only a centreline
            # that passes THROUGH the room's interior is a real cut.
            x0, y0 = r.center_x - rhw + eps, r.center_y - rhd + eps
            x1, y1 = r.center_x + rhw - eps, r.center_y + rhd - eps
            if x0 >= x1 or y0 >= y1:
                continue
            for s in range(len(wps) - 1):
                if _seg_enters_rect(wps[s], wps[s + 1], x0, y0, x1, y1):
                    return k
        return None

    def _crossed_room(self, rooms: List[RoomSpec], i: int, j: int
                      ) -> Optional[int]:
        """The first third room the i–j corridor's FLOOR overlaps, or None.

        The whole footprint counts, not just the centreline: a corridor whose
        edge clips a room's corner still stacks its floor on (or, elevated,
        under) that room's and runs its walls through it (task 14).
        """
        a, b = rooms[i], rooms[j]
        hw = self._cw(a, b) / 2
        rects = route_footprint(self._flat_route(a, b, hw), hw)
        for k, r in enumerate(rooms):
            if k == i or k == j:
                continue
            rx0, ry0 = r.center_x - r.width / 2, r.center_y - r.depth / 2
            rx1, ry1 = r.center_x + r.width / 2, r.center_y + r.depth / 2
            for (x0, y0, x1, y1) in rects:
                if (min(x1, rx1) - max(x0, rx0) > _TOUCH
                        and min(y1, ry1) - max(y0, ry0) > _TOUCH):
                    return k
        return None

    def _resolve_conflicts(self, rooms: List[RoomSpec],
                           edges: List[Tuple[int, int]]) -> bool:
        """Remove every pair of corridors whose floors overlap.

        Design suspect-table conflict row / option (b): two corridors whose
        route footprints overlap in XY conflict at any height — over or under,
        the result is stacked floors, and a box build has one depth band (task
        14 dropped the old Z-clearance exemption). Two corridors from the SAME
        room may share that room's doorway stub and bend; anywhere else they
        conflict too (seed 7, 30 rooms: corr_8's far stub crossed corr_2's jog
        19 u higher). The through-room split (`_resolve_crossings`) removes most
        conflicts; a pair that crosses in open space survives it.

        Before the graph changes, a stair moves to another route, one link's doors
        move along its walls (S-413), else both links move together, or a stair goes
        round the links in its way (S-414); then the same with U-route detours (S-416:
        a door move before a U-route; facing rooms keep their straight corridor). A conflict
        left drops a REMOVABLE loop (non-tree) edge when either corridor is one,
        so the graph stays connected. When both are tree edges, one is swapped
        for the shortest edge that rejoins the two halves without crossing a
        room or clashing with another corridor.

        Runs after `_resolve_crossings` on the final geometry. A change can
        clear several conflicts at once, so it re-detects after each one.
        Returns True if any edge changed (the caller re-relaxes elevation).
        """
        def hw_of(i: int, j: int) -> float:
            """Half the width of edge i-j's corridor (its race's, with District races)."""
            return self._cw(rooms[i], rooms[j]) / 2

        def route_for(i: int, j: int):
            return self._flat_route(rooms[i], rooms[j], hw_of(i, j))

        def leg_rects(route, hw):
            wps = route.waypoints
            rects = []
            for k in range(len(wps) - 1):
                (x0, y0), (x1, y1) = wps[k], wps[k + 1]
                rects.append((min(x0, x1) - hw, min(y0, y1) - hw,
                              max(x0, x1) + hw, max(y0, y1) + hw))
            return rects

        def overlaps(ra, rb) -> bool:
            for (ax0, ay0, ax1, ay1) in ra:
                for (bx0, by0, bx1, by1) in rb:
                    if ax0 <= bx1 and bx0 <= ax1 and ay0 <= by1 and by0 <= ay1:
                        return True
            return False

        def floor_pieces(i: int, j: int, route):
            """The route's floor as built, as (rect, room) pieces: `room` is the
            room whose floor a piece is pinned to (a Z-corridor's stub and bend
            square at each end stay flat at that room's height, whatever the
            later relax does), or None for floor that may slope."""
            hw = hw_of(i, j)
            wps = route.waypoints
            if route.kind != "z":
                return [(r, None) for r in route_footprint(route, hw)]

            def box(p, q):
                return (min(p[0], q[0]) - hw, min(p[1], q[1]) - hw,
                        max(p[0], q[0]) + hw, max(p[1], q[1]) + hw)
            return [(box(wps[0], wps[1]), i), (box(wps[1], wps[1]), i),
                    (box(wps[1], wps[2]), None),
                    (box(wps[2], wps[2]), j), (box(wps[2], wps[3]), j)]

        def shared_clash(pa, pb, shared: set) -> bool:
            """Two corridors from the same room may share that room's doorway
            stub; anywhere else their floors must not overlap."""
            for (ra, ka) in pa:
                for (rb, kb) in pb:
                    if ka is not None and ka == kb and ka in shared:
                        continue
                    if (min(ra[2], rb[2]) - max(ra[0], rb[0]) > _TOUCH
                            and min(ra[3], rb[3]) - max(ra[1], rb[1]) > _TOUCH):
                        return True
            return False

        def components_without(idx: int, es: List[Tuple[int, int]]):
            """Union-find roots of the graph with edge es[idx] left out."""
            parent = list(range(len(rooms)))

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            for k, (u, v) in enumerate(es):
                if k == idx:
                    continue
                ru, rv = find(u), find(v)
                if ru != rv:
                    parent[ru] = rv
            return [find(x) for x in range(len(rooms))]

        def is_removable(idx: int, es: List[Tuple[int, int]]) -> bool:
            """True when edge es[idx] is a loop edge: its two endpoints stay
            connected after removing it (so dropping it keeps the graph whole)."""
            roots = components_without(idx, es)
            ei, ej = es[idx]
            return roots[ei] == roots[ej]

        cache = {}

        def shape(e):
            """(leg rects, floor pieces) of edge e's corridor, cached."""
            if e not in cache:
                rt = route_for(*e)
                cache[e] = (leg_rects(rt, hw_of(*e)), floor_pieces(e[0], e[1], rt))
            return cache[e]

        # Heightfield zones keep the earlier rule: corridors sharing a room may
        # meet anywhere, and a pair whose endpoint Z bands sit more than the
        # clearance apart (matches analyzer.traverse.corridor_conflicts) may
        # pass over one another.
        clearance = max(self.corridor_height + 1.0, 6.0)

        def clash(ea, eb) -> bool:
            """Do the corridors of edges ea and eb overlap where they mustn't?"""
            if self._stack is not None:
                return self._clash_3d(rooms, ea, eb)
            shared = set(ea) & set(eb)
            if not self.corridor_clearance:
                if shared:
                    return False
                za = [rooms[ea[0]].floor_z, rooms[ea[1]].floor_z]
                zb = [rooms[eb[0]].floor_z, rooms[eb[1]].floor_z]
                if (min(za) - clearance > max(zb)
                        or min(zb) - clearance > max(za)):
                    return False
                return overlaps(shape(ea)[0], shape(eb)[0])
            if shared:
                # Corridors from one room meet at its doorway; they conflict
                # only where they overlap beyond it.
                return shared_clash(shape(ea)[1], shape(eb)[1], shared)
            return overlaps(shape(ea)[0], shape(eb)[0])

        def skip(e: Tuple[int, int]) -> int:
            """Stacked: how many Levels past one a stand-in for edge *e* would climb in one
            stair (0 for a link on one Level or one apart, and unstacked). A stand-in is
            sought among links of the fewest first, then the shortest (S-455 task 9): stacked
            rooms overlap in plan, so the nearest pair is often two or three Levels apart,
            and a tomb's lost stair down came back as one tower from the entrance to a room
            three Levels under it (seed 3, 277 u), skipping the way down it stood for."""
            if self._stack is None:
                return 0
            lv = self._stack.levels
            return max(0, abs(lv[e[0]] - lv[e[1]]) - 1)

        def substitute(idx: int, es: List[Tuple[int, int]]):
            """A replacement for bridge es[idx]: the shortest edge joining the
            two halves its removal leaves that crosses no room and clashes with
            no other corridor, of those that skip the fewest Levels
            (:func:`skip`), or None."""
            roots = components_without(idx, es)
            side = roots[es[idx][0]]
            rest = [e for k, e in enumerate(es) if k != idx]
            # Districted: the stand-in joins the same District pair (one
            # District, or the Threshold's two), so no new link appears.
            da = self._district_assign
            pair = (frozenset((da[es[idx][0]], da[es[idx][1]]))
                    if da is not None else None)
            cands = sorted(
                ((u, v) for u in range(len(rooms)) if roots[u] == side
                 for v in range(len(rooms)) if roots[v] != side
                 if pair is None or (frozenset((da[u], da[v])) == pair
                                     and self._link_fits(rooms, u, v))),
                key=lambda e: (skip(e), (rooms[e[0]].center_x - rooms[e[1]].center_x) ** 2
                               + (rooms[e[0]].center_y - rooms[e[1]].center_y) ** 2))
            # (Stacked: a stand-in must be clear of every room, its own
            # included, judged in 3D.)
            crossed = ((lambda rs, i, j: self._shape(rs, i, j).blocked)
                       if self._stack is not None else self._crossed_room)
            for e in cands:
                if (crossed(rooms, *e) is None
                        and not any(clash(e, o) for o in rest)):
                    return e
            return None

        def clear_blocked() -> bool:
            """Stacked: an edge a third room still blocks, on every route it
            has, after its one split (``_resolve_crossings``) can't be built
            clear: its stub or leg would stand in that room. It goes the way a
            clash does: a loop edge is dropped, a tree edge swapped for a clear
            one. Kept and reported (``crosses_room``) only when nothing clear
            rejoins the graph.

            So too a stair its own rooms block on every route (S-440): no route
            folds it (each middle leg too short for two lanes, ``cramped``) or
            keeps its stairwell off its legs. Two rooms stacked nearly one over
            the other (lv_18_3's room_3 over room_6, 4 u apart) leave every
            U-route's doors closer than two lanes and the corridor; built, the
            hand-count stair stretched over the leg fails the walk. Kept and
            reported (``stair_unplaced``, :meth:`_crossed_room_3d`) only when
            nothing clear rejoins the graph."""
            changed = False
            for k in range(len(edges) - 1, -1, -1):
                i, j = edges[k]
                blocked = self._shape(rooms, i, j).blocked
                if blocked is None:
                    continue
                if is_removable(k, edges):
                    del edges[k]
                else:
                    e = substitute(k, edges)
                    if e is None:
                        if blocked not in (i, j):
                            self.warnings.append(
                                f"crosses_room: {rooms[i].id}-{rooms[j].id}")
                        continue
                    edges[k] = e
                changed = True
            return changed

        def restore_dropped(before: List[Tuple[int, int]]) -> None:
            """Stacked: an edge dropped for a clash comes back when it now
            clears every room and corridor (the corridor it met may have moved
            or gone too), a stair on any of its routes. A clash drops the
            first edge of its pair that can go, so this is often a loop that
            needn't have fallen."""
            have = {frozenset(e) for e in edges}
            for e in before:
                if frozenset(e) in have:
                    continue
                edges.append(e)
                k = len(edges) - 1
                if self._is_stair(*e):
                    clear = self._reroute_stair(rooms, edges, (k,))
                else:
                    clear = (self._shape(rooms, *e).blocked is None
                             and not any(self._clash_3d(rooms, e, o)
                                         for o in edges[:k]))
                if clear:
                    have.add(frozenset(e))
                else:
                    edges.pop()

        def forget(i: int, j: int) -> None:
            for e in ((i, j), (j, i)):
                cache.pop(e, None)
                self._shapes.pop(e, None)

        def route_len(i: int, j: int) -> float:
            line = (self._shape(rooms, i, j).route if self._stack is not None
                    else route_for(i, j)).waypoints
            return sum(math.dist(p, q) for p, q in zip(line, line[1:]))

        def straight(i: int, j: int) -> bool:
            """Is link i-j, as it stands, one straight leg (facing rooms' doors in line)?"""
            route = (self._shape(rooms, i, j).route if self._stack is not None
                     else route_for(i, j))
            return route.kind == "straight"

        def ways_of(i: int, j: int, u: bool) -> list:
            """S-416: where link i-j may move: its doors along its walls
            (:meth:`_shift_ways`), or with *u* a detour (:meth:`_detour_ways`: a U-route
            out of the walls across its exit axis). Facing rooms joined straight keep a
            straight corridor: their doors move only in line, and never to a U-route."""
            if straight(i, j):
                return [] if u else self._shift_ways(rooms, i, j, inline=True)
            if u and self._bearing_doors:
                # A cave's tunnels run as long as stock's (``test_winding``: their median
                # within stock's p25-p75): U-routes there ran a median 270 u, and nine more
                # of them over cave seeds 0-9 put the median past stock's p75 (S-416).
                return []
            return self._detour_ways(rooms, i, j) if u else self._shift_ways(rooms, i, j)

        def detour(idx: int, u: bool = False) -> bool:
            """S-413 (every zone since S-416): edge ``edges[idx]``, a link within a
            Level, moved to its doors along its walls or, with *u*, a detour
            (:func:`ways_of`) that crosses no room, keeps its rooms within the run's grade, runs no longer than
            the zone's longest link as it stands (and its hall cap) and clashes with no
            other corridor, where the pair it clashed in would else lose a link. Rooms
            round a great hall sent two corridors out of one wall, or round one corner,
            and the pass dropped one (P-5-325). False, the edge as it was, when none is."""
            i, j = edges[idx]
            if self._is_stair(i, j):
                return False
            a_, b_ = rooms[i], rooms[j]
            ids = (a_.id, b_.id)
            if ids in self._detours or ids[::-1] in self._detours:
                return False
            ways = ways_of(i, j, u)
            if not ways:
                return False
            limit = max((route_len(*e) for k, e in enumerate(edges) if k != idx), default=0.0)
            cap = self._hall_cap(a_, b_)
            if cap is not None:
                limit = min(limit, cap)
            for way in ways:
                self._detours[ids] = way
                forget(i, j)
                if self._detour_cor(a_, b_) is None or route_len(i, j) > limit:
                    continue
                # The grade on the route as moved: a jog shorter than a corridor width has no
                # ramp, so its rooms must sit level (``_elevation_run``).
                if abs(a_.floor_z - b_.floor_z) > self._edge_cap(rooms, i, j) + 1e-6:
                    continue
                if self._stack is not None:
                    sh = self._shape(rooms, i, j)
                    if sh.blocked is not None or not self._in_envelope(sh):
                        continue
                elif self._crossed_room(rooms, i, j) is not None:
                    continue
                if not any(clash((i, j), e) for k, e in enumerate(edges) if k != idx):
                    return True
            del self._detours[ids]
            forget(i, j)
            return False

        def placements(idx: int, partner: int, u: bool = False, loose: bool = False) -> list:
            """S-414: where edge ``edges[idx]`` may go when its partner in a clash moves
            too, as ``(how, at)`` pairs: ``("stair", n)`` a stair's route ``n`` of
            :meth:`_stair_candidates` (other routes of stock's lanes clear of every room,
            within its caps and the Envelope; not a narrow one: froglok seed 58's, built as
            a water column, joined its floors by no swim),
            ``("way", way)`` a link's doors along its walls or, with *u*, a detour
            (:func:`ways_of`, held to what :func:`detour` holds a move to), each clashing with no corridor but ``edges[partner]``. Each keeps
            the shape it was judged on. Empty for a link already moved. With *loose*
            (S-422, :func:`move_pair`'s *through*), clashes with the other corridors are
            left for the caller to clear."""
            i, j = edges[idx]
            a_, b_ = rooms[i], rooms[j]
            out = []
            others = [e for k, e in enumerate(edges) if k not in (idx, partner)]
            if self._is_stair(i, j):
                fits = self._route_fits(rooms, i, j)
                held = self._stair_cap(rooms, i, j)
                now = self._shape(rooms, i, j)
                wide = []
                for n, cor in enumerate(self._stair_candidates(rooms, i, j)):
                    sh = self._make_shape(rooms, i, j, cor)
                    if (sh.cor == now.cor or sh.blocked is not None
                            or not self._in_envelope(sh) or not fits(sh)
                            or (held is not None and _route_len(sh) > held + 1e-6)):
                        continue
                    if sh.narrow:
                        continue
                    self._shapes[(i, j)] = sh
                    if loose or not any(self._clash_3d(rooms, (i, j), e) for e in others):
                        wide.append((("stair", n), sh))
                self._shapes[(i, j)] = now
                return wide
            ids = (a_.id, b_.id)
            if ids in self._detours or ids[::-1] in self._detours:
                return out
            ways = ways_of(i, j, u)
            if not ways:
                return out
            limit = max((route_len(*e) for k, e in enumerate(edges) if k != idx), default=0.0)
            cap = self._hall_cap(a_, b_)
            if cap is not None:
                limit = min(limit, cap)
            for way in ways:
                self._detours[ids] = way
                forget(i, j)
                if self._detour_cor(a_, b_) is None or route_len(i, j) > limit:
                    continue
                if abs(a_.floor_z - b_.floor_z) > self._edge_cap(rooms, i, j) + 1e-6:
                    continue                 # the grade on the route as moved
                if self._stack is not None:
                    sh = self._shape(rooms, i, j)
                    if sh.blocked is not None or not self._in_envelope(sh):
                        continue
                elif self._crossed_room(rooms, i, j) is not None:
                    continue
                else:
                    sh = shape((i, j))
                if loose or not any(clash((i, j), e) for e in others):
                    out.append((("way", way), sh))
            del self._detours[ids]
            forget(i, j)
            return out

        def move_pair(a: int, b: int, u: bool = False, through: bool = False) -> bool:
            """S-414: the clashing edges ``edges[a]`` and ``edges[b]`` moved together, one
            or both to a placement of :func:`placements` (a stair to another route, a link
            to other doors or, with *u*, a detour), the least moved first, so neither clashes with
            the other or with any corridor, where the pass would else drop or swap one.
            False, both as they were, when no pair of placements does.

            With *through* (S-422), the pair's places may meet at most two other corridors
            not yet moved, each then moved clear of everything (:func:`clear_hits`), as
            :func:`stair_through` takes a stair round the links in its way: a stair and a
            link out of one room, each with places clear of the other but none clear of a
            third corridor too, were the largest share of the clashes left."""
            ends = (edges[a], edges[b])
            opts = [placements(a, b, u, through), placements(b, a, u, through)]
            if not opts[0] and not opts[1]:
                return False
            kept = []
            for (i, j) in ends:
                ids = (rooms[i].id, rooms[j].id)
                kept.append((self._stair_route.get((i, j)), self._shapes.get((i, j)),
                             cache.get((i, j)), ids, self._detours.get(ids)))

            def put(side: int, where) -> None:
                (i, j), (route, sh0, c0, ids, way0) = ends[side], kept[side]
                forget(i, j)
                if where is None:                # as it was
                    if self._is_stair(i, j):
                        if route is None:
                            self._stair_route.pop((i, j), None)
                        else:
                            self._stair_route[(i, j)] = route
                    elif way0 is None:
                        self._detours.pop(ids, None)
                    else:
                        self._detours[ids] = way0
                    if sh0 is not None:
                        self._shapes[(i, j)] = sh0
                    if c0 is not None:
                        cache[(i, j)] = c0
                    return
                (how, at), sh = where
                if how == "stair":
                    self._stair_route[(i, j)] = at
                else:
                    self._detours[ids] = at
                if self._stack is not None:
                    self._shapes[(i, j)] = sh
                else:
                    cache[(i, j)] = sh

            def narrow(side: int, where) -> bool:
                if where is None:
                    sh0 = kept[side][1]
                    return bool(sh0 is not None and getattr(sh0, "narrow", False))
                return bool(getattr(where[1], "narrow", False))

            # Stock's lanes first, as :meth:`_reroute_stair` takes a route: the pairs
            # with fewer narrow stairs, then the least moved.
            combos = sorted(((narrow(0, wa) + narrow(1, wb), na + nb, na, nb)
                             for na, wa in enumerate([None] + opts[0])
                             for nb, wb in enumerate([None] + opts[1]) if na or nb))
            alls = ([None] + opts[0], [None] + opts[1])
            tries = PAIR_THROUGH_TRIES
            for _n, _d, na, nb in combos:
                put(0, alls[0][na])
                put(1, alls[1][nb])
                if clash(*ends):
                    continue
                if not through:
                    return True
                hit = [k for k, e in enumerate(edges) if k not in (a, b)
                       and (clash(ends[0], e) or clash(ends[1], e))]
                if len(hit) > 2 or any(moved_already(k) for k in hit):
                    continue
                if clear_hits(ends, hit, u):
                    return True
                tries -= 1
                if tries <= 0:
                    break
            put(1, None)
            put(0, None)
            return False

        def moved_already(k: int) -> bool:
            """Is link ``edges[k]`` moved already (in ``_detours``)?"""
            u, v = edges[k]
            return ((rooms[u].id, rooms[v].id) in self._detours
                    or (rooms[v].id, rooms[u].id) in self._detours)

        def clear_hits(ends, hit, u_ok: bool) -> bool:
            """Each corridor ``edges[k]`` of *hit* that still clashes with one of *ends*
            moved clear of everything: a link within a Level by :func:`detour` (with
            *u_ok*, a detour too), a stair to another route (:meth:`_reroute_stair`).
            False, every one put back as it was, when one can't be."""
            moved = []
            for k in hit:
                u, v = edges[k]
                was = (self._stair_route.get((u, v)), self._shapes.get((u, v)))
                if not any(clash(e, edges[k]) for e in ends):
                    continue                 # an earlier move cleared it
                if (self._reroute_stair(rooms, edges, (k,)) if self._is_stair(u, v)
                        else detour(k) or (u_ok and detour(k, True))):
                    moved.append((k, was))
                else:
                    break
            else:
                return True
            for k, (route, old) in moved:
                u, v = edges[k]
                forget(u, v)
                if self._is_stair(u, v):
                    if route is None:
                        self._stair_route.pop((u, v), None)
                    else:
                        self._stair_route[(u, v)] = route
                    if old is not None:
                        self._shapes[(u, v)] = old
                else:
                    del self._detours[(rooms[u].id, rooms[v].id)]
            return False

        def stair_through(a: int, b: int, u: bool = False) -> bool:
            """S-414: a stair of the clashing pair ``edges[a]``, ``edges[b]`` moved to
            another of its routes (of stock's lanes, clear of every room, within its caps
            and the Envelope) where at most two corridors not yet moved are
            still in its way, each then moved clear of everything: a link within a
            Level by :func:`detour` (with *u*, a detour too), a stair to another route (:meth:`_reroute_stair`).
            The stair's way round them, where neither a lone move nor the pair's could. False, all as
            they were, when no route does."""
            u_ok = u
            for s in (a, b):
                i, j = edges[s]
                if not self._is_stair(i, j):
                    continue
                route0, now = self._stair_route.get((i, j)), self._shape(rooms, i, j)
                fits = self._route_fits(rooms, i, j)
                held = self._stair_cap(rooms, i, j)
                tries = []
                for n, cor in enumerate(self._stair_candidates(rooms, i, j)):
                    sh = self._make_shape(rooms, i, j, cor)
                    if (sh.cor == now.cor or sh.blocked is not None
                            or not self._in_envelope(sh) or not fits(sh)
                            or (held is not None and _route_len(sh) > held + 1e-6)):
                        continue
                    if sh.narrow:
                        continue
                    self._shapes[(i, j)] = sh
                    hit = [k for k, e in enumerate(edges) if k != s and clash((i, j), e)]
                    if len(hit) <= 2 and not any(
                            (rooms[edges[k][0]].id, rooms[edges[k][1]].id) in self._detours
                            or (rooms[edges[k][1]].id, rooms[edges[k][0]].id) in self._detours
                            for k in hit):
                        tries.append((n, sh, hit))
                for n, sh, hit in tries:
                    self._shapes[(i, j)] = sh
                    self._stair_route[(i, j)] = n
                    moved = []
                    for k in hit:
                        u, v = edges[k]
                        was = (self._stair_route.get((u, v)), self._shapes.get((u, v)))
                        if not clash((i, j), edges[k]):
                            continue         # an earlier move cleared it
                        if (self._reroute_stair(rooms, edges, (k,)) if self._is_stair(u, v)
                                else detour(k) or (u_ok and detour(k, True))):
                            moved.append((k, was))
                        else:
                            break
                    else:
                        return True
                    for k, (route, old) in moved:
                        u, v = edges[k]
                        forget(u, v)
                        if self._is_stair(u, v):
                            if route is None:
                                self._stair_route.pop((u, v), None)
                            else:
                                self._stair_route[(u, v)] = route
                            if old is not None:
                                self._shapes[(u, v)] = old
                        else:
                            del self._detours[(rooms[u].id, rooms[v].id)]
                forget(i, j)
                if route0 is None:
                    self._stair_route.pop((i, j), None)
                else:
                    self._stair_route[(i, j)] = route0
                self._shapes[(i, j)] = now
            return False

        # No Z clearance exemption: two corridors whose floors overlap in XY
        # are stacked floors (or intersecting ones) at ANY height difference,
        # and a box build must have one depth band (task 14). Flat floors all
        # sit at 0, so for them this is the same footprint test as before.
        # A conflict between two tree edges (neither can drop) is resolved by
        # swapping one for another edge that rejoins the graph cleanly.
        def drop(k: int) -> None:
            """Loop ``edges[k]`` goes for a clash, or its stand-in takes its place where its
            loss would leave pacing's climaxes shorter of their far ends
            (:meth:`_climax_short`, S-440): the shortest edge joining the same District pair
            (as :func:`substitute` keeps it), no longer between centres than the zone's
            longest link, clear of every room and clashing with no other corridor, that
            leaves them no shorter than the loop did. Dropping the loop moved the climax off
            its room after the build (``_climax_to_far_end``), onto a room drawn smaller:
            goblin warren 16 seed 24's great hall (room_15, 19740 u²) lost it to room_10
            (3158 u²) when room_1-room_5 fell to room_0-room_2 (either loop's loss left it a
            link short), and laid out again on the hall's draw the two traded the climax back
            and forth (``_generate_once``)."""
            n = len(rooms)
            rest = edges[:k] + edges[k + 1:]
            now = self._climax_short(n, edges) if self._peaks and self.corridor_clearance else 0
            if self._climax_short(n, rest) <= now:
                del edges[k]
                return
            da = self._district_assign
            pair = frozenset((da[edges[k][0]], da[edges[k][1]])) if da is not None else None
            have = {frozenset(e) for e in edges}

            def span(e):
                return ((rooms[e[0]].center_x - rooms[e[1]].center_x) ** 2
                        + (rooms[e[0]].center_y - rooms[e[1]].center_y) ** 2)

            reach = max(span(e) for e in edges)
            cands = sorted(((u, v) for u in range(n) for v in range(u + 1, n)
                            if frozenset((u, v)) not in have and span((u, v)) <= reach
                            and (pair is None or (frozenset((da[u], da[v])) == pair
                                                  and self._link_fits(rooms, u, v)))),
                           key=lambda e: (skip(e), span(e)))
            crossed = ((lambda rs, i, j: self._shape(rs, i, j).blocked)
                       if self._stack is not None else self._crossed_room)
            for e in cands:
                if (self._climax_short(n, rest + [e]) <= now and crossed(rooms, *e) is None
                        and not any(clash(e, o) for o in rest)):
                    edges[k] = e
                    return
            del edges[k]

        before = list(edges)
        removed_any = False
        if self._stack is not None:
            removed_any = clear_blocked()
        stuck = set()
        safety = (4 * len(edges) + 8 if self.corridor_clearance
                  else len(edges) + 4)
        while safety > 0:
            pair = next(((a, b) for a in range(len(edges))
                         for b in range(a + 1, len(edges))
                         if (edges[a], edges[b]) not in stuck
                         and clash(edges[a], edges[b])), None)
            if pair is None:
                break
            a, b = pair
            if self._stack is not None and self._reroute_stair(rooms, edges, (a, b)):
                # Stacked: a stair moved to another of its routes, clear of
                # every room and corridor; the graph is unchanged.
                safety -= 1
                continue
            if self.corridor_clearance and (
                    detour(a) or detour(b) or move_pair(a, b) or stair_through(a, b)
                    or move_pair(a, b, through=True)
                    or detour(a, True) or detour(b, True) or move_pair(a, b, True)
                    or stair_through(a, b, True) or move_pair(a, b, True, through=True)):
                # Every zone (S-416): a link's doors moved along its walls (S-413), else
                # both links of the pair moved together, a stair to another route, or a
                # stair round the links in its way (S-414); only when none of those clears
                # the clash, the same with U-route detours. Facing rooms joined straight
                # keep a straight corridor (:func:`ways_of`). The graph is unchanged.
                safety -= 1
                continue
            k = (self._hall_over_link(edges, a, b, is_removable)
                 if self.corridor_clearance and getattr(self, "_hung", None) is not None
                 else None)
            if k is not None:
                # Judging a pair's first breach (:meth:`_last_breach`, step 187): the breach
                # (or the Threshold it makes a loop) over a hall its District can't lose
                # keeps, and the hall is hung from another room.
                e = substitute(k, edges)
                if e is not None:
                    self._hung.append((edges[k], e))
                    edges[k] = e
                    safety -= 1
                    removed_any = True
                    continue
            if (self._peaks and is_removable(a, edges) and is_removable(b, edges)
                    and self._sole_breach(edges[a], edges) == self._sole_breach(edges[b], edges)
                    and self._climax_short(len(rooms), edges[:b] + edges[b + 1:])
                    < self._climax_short(len(rooms), edges[:a] + edges[a + 1:])):
                # Two loops, either may go: the one whose loss leaves pacing's climaxes
                # less short of their far ends goes (S-438-Req-1), else the first as before.
                drop(b)
            elif is_removable(a, edges) and not (self._sole_breach(edges[a], edges)
                                                 and not self._sole_breach(edges[b], edges)
                                                 and is_removable(b, edges)):
                drop(a)
            elif is_removable(b, edges):
                drop(b)
            else:
                for k in ((b, a) if self.corridor_clearance else ()):
                    e = substitute(k, edges)
                    if e is not None:
                        edges[k] = e
                        break
                else:
                    stuck.add((edges[a], edges[b]))
                    continue
            safety -= 1
            removed_any = True

        # Districted: a stand-in must join the same District pair, so two tree
        # edges can clash with nothing to swap in, and the corridors would be
        # built through each other (district-looks task 5, seed 1867829545).
        # That Draw is redrawn, as a second link between Districts is.
        if self._district_assign is not None and any(
                a in edges and b in edges and clash(a, b) for a, b in stuck):
            raise DistrictSplitError("tree_edges_clash")

        if self._stack is not None:
            restore_dropped(before)
        return removed_any

    def _hall_over_link(self, edges: List[Tuple[int, int]], a: int, b: int,
                        is_removable) -> Optional[int]:
        """Of two clashing edges ``edges[a]`` and ``edges[b]``, the index of a hall inside
        one District that is a bridge (*is_removable* false) where the other is one of a
        Threshold pair's last two links (:meth:`_sole_breach`), a loop: dropping it would
        cost the pair its breach, where hanging the hall from another room costs nothing
        (step 187; ``_resolve_conflicts`` tries a stand-in first). None otherwise."""
        part = getattr(self, "_breach_part", None)
        if part is None:
            return None
        assign = part.assign
        for link, hall in ((a, b), (b, a)):
            i, j = edges[hall]
            if (assign[i] == assign[j] and self._sole_breach(edges[link], edges)
                    and not is_removable(hall, edges) and is_removable(link, edges)):
                return hall
        return None

    def _sole_breach(self, e: Tuple[int, int], edges: List[Tuple[int, int]]) -> bool:
        """Whether dropping *e* would leave its intrusion Threshold pair with no breach
        (step 120): *e* joins a Threshold's two Districts and the pair has two links or
        fewer in *edges* (its Threshold and one breach: whichever goes, one link is
        left). A clash between two loop edges drops the other one first, so an intrusion
        keeps a breach (``_resolve_crossings`` puts the breaches it re-adds first, where
        the clash rule would drop them). False outside the breach passes."""
        part = getattr(self, "_breach_part", None)
        if part is None:
            return False
        assign = part.assign
        pair = {assign[e[0]], assign[e[1]]}
        if len(pair) < 2 or not any({assign[p], assign[c]} == pair for p, c in part.thresholds):
            return False
        return sum({assign[o[0]], assign[o[1]]} == pair for o in edges) <= 2

    def _assign_elevation(self, rooms: List[RoomSpec],
                          edges: List[Tuple[int, int]],
                          entrance: int = 0,
                          relations: Optional[Dict[Tuple[int, int], str]] = None
                          ) -> None:
        """
        Step 6: assign floor heights over the graph via BFS from the entrance,
        so connected rooms can sit at different Z and corridors ramp/step
        between them. Height changes propagate along edges (not arbitrarily),
        which keeps elevation coherent rather than random.

        *relations* maps an edge ``(i, j)`` to where room j sits relative to
        room i (design "Vertical relations"); an edge not in it is ``any``:
          - ``any``: the change happens with ``elevation_chance``, up or down
            at random (rng draws: chance, rise, sign; the rise and sign only
            when the chance hits and the rise survives the cap).
          - ``above`` / ``below``: the change always happens, in that
            direction (rng draws: rise only).
          - ``level``: no change (no rng draws).
        The rise is bounded by the run the same way for all of them, so
        ``_relax_elevation`` may still pull a room to keep a loop walkable.

        The content layer's sink/raise (the floor_z each room arrives with)
        is a bias on top of the walk (S-116, P-2-12): the walk carries the
        unbiased floor from room to room and each ``any`` room sits at that
        floor plus its own bias, held within its corridor's grade cap of the
        room it was reached from. So a sunk arena sits below its neighbours
        and its neighbours don't inherit the sink. An ``above`` / ``below`` /
        ``level`` edge keeps its relation to the floor as built (no bias).
        """
        from collections import defaultdict, deque
        adj = defaultdict(list)
        for i, j in edges:
            adj[i].append(j)
            adj[j].append(i)

        bias = [r.floor_z for r in rooms]
        walk = {entrance: 0.0}
        visited = {entrance}
        q = deque([entrance])
        while q:
            cur = q.popleft()
            for nxt in adj[cur]:
                if nxt in visited:
                    continue
                visited.add(nxt)
                rel = self._relation(relations, cur, nxt)
                z = walk[cur] if rel == "any" else rooms[cur].floor_z
                if rel == "level":
                    pass
                elif rel != "any" or self.rng.random() < self.elevation_chance:
                    rise = self.rng.uniform(self.step_rise_min, self.step_rise_max)
                    if self._room_race is not None:
                        rise *= self._rise_scale(rooms[cur], rooms[nxt])
                    # Bound the rise by what the corridor run can carry at a
                    # walkable grade. The geometry confines the rise to one leg;
                    # capping by the interior-jog length (the shortest leg a
                    # staircase could ride) keeps BOTH the stair case and the
                    # gentler ramp case within max_grade. A rise steeper than
                    # that would be a cliff — rooms end up closer in Z rather
                    # than unreachable.
                    run = self._elevation_run(rooms[cur], rooms[nxt])
                    rise = min(rise, run * self.max_grade)
                    if rise >= 1.0:
                        if rel == "any":
                            sign = self.rng.choice([1, -1])
                        else:
                            sign = 1 if rel == "above" else -1
                        z += rise * sign
                if rel == "any":
                    walk[nxt] = z
                    cap = self._edge_cap(rooms, cur, nxt)
                    base = rooms[cur].floor_z
                    z = min(max(z + bias[nxt], base - cap), base + cap)
                else:
                    walk[nxt] = z - bias[nxt]
                rooms[nxt].floor_z = z
                q.append(nxt)

        # The BFS caps only TREE edges. A loop (non-tree) edge connects two
        # rooms placed down separate tree paths, so its corridor can still be an
        # unwalkable cliff even though every tree step was capped (seed 4
        # corr_3). Relax the whole graph: pull every room into the walkable Z
        # band of ALL its neighbours until it settles, so every corridor — tree
        # or loop — ends up walkable.
        self._relax_elevation(rooms, adj, entrance)
        self._top_up_flat(rooms, adj, entrance, relations)

    def _top_up_flat(self, rooms: List[RoomSpec], adj, entrance: int,
                     relations: Optional[Dict[Tuple[int, int], str]] = None) -> Optional[int]:
        """A zone the elevation draw left flat gets its height (S-432 task 3). A plan that asks
        for height draws a rise on each link with ``elevation_chance``, but most links of a small
        room-graph zone have no run to carry one (rooms a jog apart sit level), so a zone with
        two to four climbable links misses them all now and then, or the relax pulls its one
        rise back over a short loop link. When the floors span less than ``FLAT_RANGE``, the
        side beyond the longest climbable bridge (an ``any`` link no loop runs through, away
        from the entrance) goes down by the mean rise, capped at the link's run times
        ``max_grade``, and the relax runs again; the first bridge whose rise survives it at
        ``FLAT_RANGE`` or more keeps it. No rng, and a zone with height is untouched. Returns
        the room the side was reached through, or None."""
        zs = [r.floor_z for r in rooms]
        if not zs or max(zs) - min(zs) >= FLAT_RANGE:
            return None
        n = len(rooms)
        links = sorted({(min(i, j), max(i, j)) for i in adj for j in adj[i]})
        cands = []
        for i, j in links:
            if self._relation(relations, i, j) != "any":
                continue
            seen, todo = {j}, [j]
            for cur in todo:
                for nxt in adj[cur]:
                    if nxt not in seen and not (cur == j and nxt == i):
                        seen.add(nxt)
                        todo.append(nxt)
            if i in seen:                                  # on a loop
                continue
            near, far = (i, j) if entrance not in seen else (j, i)
            side = seen if entrance not in seen else set(range(n)) - seen
            run = self._elevation_run(rooms[near], rooms[far])
            cands.append((-run, near, far, side))
        rise_mean = (self.step_rise_min + self.step_rise_max) / 2
        before = [r.floor_z for r in rooms]
        for neg_run, near, far, side in sorted(cands, key=lambda c: c[:3]):
            rise = min(rise_mean, -neg_run * self.max_grade)
            if rise < FLAT_RANGE:
                break                                      # the rest carry less
            for k in side:
                rooms[k].floor_z -= rise
            self._relax_elevation(rooms, adj, entrance)
            zs = [r.floor_z for r in rooms]
            if max(zs) - min(zs) >= FLAT_RANGE:
                return far
            for room, z in zip(rooms, before):             # the relax undid it: next one
                room.floor_z = z
        return None

    @staticmethod
    def _relation(relations: Optional[Dict[Tuple[int, int], str]],
                  i: int, j: int) -> str:
        """Where room j sits relative to room i: the relation of edge (i, j),
        or of (j, i) turned round; ``any`` when neither carries one."""
        if not relations:
            return "any"
        rel = relations.get((i, j))
        if rel is not None:
            return rel
        rel = relations.get((j, i), "any")
        return {"above": "below", "below": "above"}.get(rel, rel)

    def _relax_semantic_floors(self, rooms: List[RoomSpec],
                               edges: List[Tuple[int, int]],
                               entrance: int = 0) -> None:
        """
        Relax semantic sink/raise floor biases into walkable bands WITHOUT the
        BFS random-rise pass. Used when elevation is off but the semantic layer
        moved floor_z: builds the same adjacency _assign_elevation uses and runs
        the proven _relax_elevation clamp so every corridor satisfies the grade
        cap while the sink character survives where the run can carry it.
        """
        from collections import defaultdict
        adj = defaultdict(list)
        for i, j in edges:
            adj[i].append(j)
            adj[j].append(i)
        self._relax_elevation(rooms, adj, entrance)

    def _relax_elevation(self, rooms: List[RoomSpec], adj, entrance: int,
                         iterations: int = 200) -> None:
        """
        Iteratively pull each room's floor_z into the intersection of its
        neighbours' walkable Z bands (|dz| <= run * max_grade per corridor).
        A room already inside every band doesn't move, so consistent verticality
        is preserved; only cliffs get compressed. The entrance stays fixed as
        the Z reference. Converges because each pass is a clamp toward feasibility.

        The pass is Gauss-Seidel: a room clamped against a neighbour read earlier
        in the SAME sweep can leave that neighbour a hair off-band, so the exit
        must settle well below the per-corridor cap's 0.01 tolerance. Exiting at
        `moved < 0.01` left a residual that pushed the occasional corridor a few
        thousandths past `run * max_grade + 0.01` (seed 3600, corr_2). Tighten the
        fixpoint to `moved < 1e-4` so the band constraint holds inside tolerance
        on every edge. (The cap's 0.01 tolerance itself is never widened.)
        Even 1e-4 is a grade over the cap on a short enough ramp, so
        ``_project_elevation`` then settles any residual exactly (S-270).
        """
        for _ in range(iterations):
            moved = 0.0
            for i in adj:
                if i == entrance:
                    continue
                lo, hi = float("-inf"), float("inf")
                for m in adj[i]:
                    cap = self._edge_cap(rooms, i, m)
                    lo = max(lo, rooms[m].floor_z - cap)
                    hi = min(hi, rooms[m].floor_z + cap)
                if self._stack is not None:
                    # Stacked: the room stays in its Level's band.
                    blo, bhi = self._stack.band(i)
                    lo, hi = max(lo, blo), min(hi, bhi)
                if lo <= hi:
                    newz = min(max(rooms[i].floor_z, lo), hi)
                else:
                    # Conflicting neighbours (rare): least-violating midpoint.
                    newz = (lo + hi) / 2
                moved = max(moved, abs(newz - rooms[i].floor_z))
                rooms[i].floor_z = newz
            if moved < 1e-4:
                break
        self._project_elevation(rooms, adj, entrance)

    def _project_elevation(self, rooms: List[RoomSpec], adj, entrance: int,
                           tol: float = 1e-9) -> None:
        """
        Exact finish for the relax pass. Its clamp converges only toward the
        bands: it exits with corridors up to ~1e-4 over their caps, and tight
        bands (a zero-run Z jog pins its two rooms level) can leave it stuck at
        the conflicting-neighbours midpoint, a few hundredths over around a
        cycle (seed 22, 22 rooms, dramatic). Any residual is a grade over the
        cap on a short enough ramp: a Z jog 0.0073 u past its width carried
        0.0000086 u too much, a floor face at 0.5012 (S-270, dungeon graph 20
        moderate seed 7 corr_19). So when any corridor is over its cap at all
        (past float noise, ``tol``), each floor becomes
        ``max(min_k(z_k + d(k, i)), z_e - d(e, i))``, with ``d`` the shortest
        path over the per-corridor caps and ``e`` the entrance. Both terms are
        1-Lipschitz in ``d``, so every corridor is within its cap; a room
        already consistent keeps its height, and the entrance keeps its floor
        as the Z reference. Both are Bellman-Ford fixpoints over the edges.
        """
        nodes = list(adj)
        caps = {}
        worst = 0.0
        for i in nodes:
            for m in adj[i]:
                cap = self._edge_cap(rooms, i, m)
                caps[(m, i)] = cap
                worst = max(worst,
                            abs(rooms[i].floor_z - rooms[m].floor_z) - cap)
        if worst <= tol:
            return
        inf = float("inf")
        # A corridor's band is the tighter of its two ends' caps.
        caps = {(m, i): min(cap, caps.get((i, m), inf))
                for (m, i), cap in caps.items()}
        z ={i: rooms[i].floor_z for i in nodes}
        low = dict(z)
        dist = {i: (0.0 if i == entrance else inf) for i in nodes}
        for _ in range(len(nodes) + 1):
            changed = False
            for (m, i), cap in caps.items():
                if low[m] + cap < low[i]:
                    low[i] = low[m] + cap
                    changed = True
                if dist[m] + cap < dist[i]:
                    dist[i] = dist[m] + cap
                    changed = True
            if not changed:
                break
        ze = z.get(entrance, 0.0)
        for i in nodes:
            rooms[i].floor_z = max(low[i], ze - dist[i])
            if self._stack is not None:
                blo, bhi = self._stack.band(i)
                rooms[i].floor_z = min(max(rooms[i].floor_z, blo), bhi)

    def _fit_floors(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                    entrance: int, envelope: Envelope, passes: int = 4) -> None:
        """
        Move floors into the Envelope's height band. Each room may sit between
        the floor limit and the lowest ceiling over its footprint less its own
        height. The whole layout first shifts by the smallest headroom, so it
        sits as high as it can (nearest the surface, where the Entrance will
        reach it) with every room at or under its band's top and the relative
        heights kept; then rooms are clamped into their bands and the grade
        relax re-run, a few times. Whatever still misses is left for ``fits``
        to reject. (Shifting the entrance to ITS top instead left rooms under
        a lower surface — a hill's flank — above theirs, and the relax pulled
        them back up through the rock: a third of host-hill builds dropped
        rooms.)

        A stacked build (step 7 task 7) shifts the whole stack: its offset
        moves with the floors, so the relax keeps each room in its Level's
        band at the new height (it pulled them back to where the engine put
        them before) and the Slab between Levels holds; a room's band is then
        its Envelope band within its Level's.
        """
        from collections import defaultdict
        bands = []
        for r in rooms:
            top = envelope.ceiling_over(r.center_x - r.width / 2, r.center_y - r.depth / 2,
                                        r.center_x + r.width / 2, r.center_y + r.depth / 2)
            bands.append((envelope.floor_limit, top - r.height))
        shift = min(hi - r.floor_z for r, (_lo, hi) in zip(rooms, bands))
        for r in rooms:
            r.floor_z += shift
        if self._stack is not None:
            self._stack = self._stack._replace(offset=self._stack.offset + shift)
            for k, (lo, hi) in enumerate(bands):
                blo, bhi = self._stack.band(k)
                if max(lo, blo) <= min(hi, bhi):
                    bands[k] = (max(lo, blo), min(hi, bhi))
        adj = defaultdict(list)
        for i, j in edges:
            adj[i].append(j)
            adj[j].append(i)
        for _ in range(passes):
            for r, (lo, hi) in zip(rooms, bands):
                r.floor_z = min(max(r.floor_z, lo), hi)
            self._relax_elevation(rooms, adj, entrance)

    def _keep_flood_sinks(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]]) -> None:
        """Sink each flooded room (a Room_Type whose region is water) under the floors of the
        rooms it joins, by its water's depth and ``semantics.FLOOD_FREEBOARD`` (step 318,
        S-318-Req-1). The semantic sink is a bias the elevation passes may undo (the relax
        pulls a room into its neighbours' bands); here it is taken again once the floors stand,
        so every door's corridor runs down into the water from a floor over it (entered by
        water, ``semantics.flood_levels``). The room goes no lower than every edge's cap
        (``_edge_cap``: its ramp's grade, a throat's level) and its Level's band allow; where
        that stops short it goes as far as it can, and the semantic pass caps the water, or
        sinks a pool in the floor (``semantics.settle_lava``). A neighbour that is flooded
        too asks nothing of it (two pools at one floor). Only a flooded room moves."""
        from collections import defaultdict
        adj = defaultdict(list)
        for i, j in edges:
            adj[i].append(j)
            adj[j].append(i)

        def floods(r: RoomSpec) -> bool:
            rt = semantics.ROOM_TYPES.get(r.semantic_type)
            return rt is not None and rt.region == "water"

        for i in sorted(adj):
            room = rooms[i]
            if not floods(room):
                continue
            race = (self._room_race or {}).get(room.id, self.race)
            need = semantics.FLOOD_DEPTH_H * semantics.body_height(race) + semantics.FLOOD_FREEBOARD
            dry = [m for m in adj[i] if not floods(rooms[m])]
            if not dry:
                continue
            target = min(rooms[m].floor_z for m in dry) - need
            lo = max(rooms[m].floor_z - self._edge_cap(rooms, i, m) for m in adj[i])
            if self._stack is not None:
                lo = max(lo, self._stack.band(i)[0])
            new = max(target, lo)
            if new < room.floor_z - 1e-9:
                room.floor_z = new

    def _rooms_fit_envelope(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                            entrance: int, envelope: Envelope) -> bool:
        """Does every room box lie inside *envelope* with the floors fitted
        (``_fit_floors``) on *edges* as they stand? The floors (and the stack's
        offset) are put back as they were: the draw goes on to the crossing pass
        unchanged, and its floors are fitted again on the final graph."""
        floors = [r.floor_z for r in rooms]
        stack = self._stack
        try:
            self._fit_floors(rooms, edges, entrance, envelope)
            return all(envelope.contains_box(
                r.center_x - r.width / 2, r.center_y - r.depth / 2, r.floor_z,
                r.center_x + r.width / 2, r.center_y + r.depth / 2, r.floor_z + r.height)
                for r in rooms)
        finally:
            for r, z in zip(rooms, floors):
                r.floor_z = z
            self._stack = stack

    @staticmethod
    def fits(spec: ZoneSpec, envelope: Envelope) -> bool:
        """Does every room box and corridor swept box lie inside *envelope*?

        A corridor is tested leg by leg (``route_footprint``), each leg's box
        spanning from the lower floor to the higher floor plus its height,
        and a Switchback's stairwell (``stair_layout``, the box the builder
        folds the stair into beside its leg) over the same heights: a
        stairwell past the footprint's edge puts stair floor under the map's
        edge (step 7 task 19)."""
        for r in spec.rooms:
            if not envelope.contains_box(
                    r.center_x - r.width / 2, r.center_y - r.depth / 2, r.floor_z,
                    r.center_x + r.width / 2, r.center_y + r.depth / 2,
                    r.floor_z + r.height):
                return False
        rooms = {r.id: r for r in spec.rooms}
        for c in spec.corridors:
            z0 = min(c.from_z, c.to_z)
            z1 = max(c.from_z, c.to_z) + c.height
            pieces = list(route_footprint(corridor_route(c, rooms), c.width / 2))
            lay = stair_layout(c, rooms)
            if lay is not None and lay.stairwell is not None:
                pieces.append(lay.stairwell)
            for x0, y0, x1, y1 in pieces:
                if not envelope.contains_box(x0, y0, z0, x1, y1, z1):
                    return False
        return True

    def _route_legs(self, a: RoomSpec, b: RoomSpec) -> List[float]:
        """
        Lengths of the axis-aligned legs of the corridor that will connect *a*
        and *b*, in order. Mirrors generators.geometry.add_corridor's routing:
        a single-element list for a straight corridor, or [stub, jog, stub] for
        a Z-corridor (parallel facing walls). Used to keep the elevation cap and
        the stair/ramp choice consistent with the geometry actually built.
        """
        # Route through the shared planner so the legs we measure match the
        # geometry actually built. The exit axes come from the footprint
        # separation, exactly as _wall_point cut the walls, computed per end so
        # a genuine cross-axis pair measures as an L. Corridors here always
        # record both rooms, so corridor_route resolves the same axes; planning
        # directly off the wall points keeps this independent of a CorridorSpec
        # (the corridor is not built yet when this is called). A detour
        # (step 150) measures its U-route.
        route = self._flat_route(a, b, self._cw(a, b) / 2)
        wps, axes = route.waypoints, route.axes
        # Each leg runs along a single axis; measure only that axis's delta (a
        # straight leg carries a sub-slack cross offset we must not count, to
        # match the former _route_legs exactly).
        return [abs(wps[k + 1][0] - wps[k][0]) if axes[k]
                else abs(wps[k + 1][1] - wps[k][1])
                for k in range(len(wps) - 1)]

    def _elevation_run(self, a: RoomSpec, b: RoomSpec) -> float:
        """
        The run length the elevation cap is measured against: the length of
        floor that actually slopes (``slope_run``). A Z-corridor's middle leg
        carries the rise, but its two ends lie inside the flat bend squares, so
        only the stretch between them ramps; a straight corridor ramps between
        its rooms' wall planes (step 260). A jog shorter than a corridor width
        has no ramp at all and its two rooms sit level.
        """
        if not self.corridor_clearance:
            # Heightfield zones: the earlier whole-leg caps.
            legs = self._route_legs(a, b)
            return legs[1] if len(legs) >= 3 else legs[0]
        return slope_run(self._flat_route(a, b, self._cw(a, b) / 2), self._cw(a, b))

    def _build_corridors(self, spec: ZoneSpec, rooms: List[RoomSpec],
                         edges: List[Tuple[int, int]]) -> None:
        """
        Step 7: a wall-to-wall corridor for each graph edge, ramping/stepping
        where the two rooms differ in height.

        A stacked build takes each corridor from its planned shape
        (``_shape``): an edge across Levels is a planned stair
        (``steps = AUTO_STAIRS``), on facing walls or a U-route.
        """
        for k, (i, j) in enumerate(edges):
            spec.corridors.append(self._corridor_for(rooms, k, i, j))
        if self._stack is not None:
            self._mark_bridges(spec.corridors[len(spec.corridors) - len(edges):],
                               rooms, edges)
        if getattr(self, "_drop_part", None) is not None or self._drop_tagged(rooms, edges):
            self._place_drops(spec, rooms, edges)
        self._set_entries(spec.corridors[len(spec.corridors) - len(edges):], rooms,
                          spec.corridors)

    def _corridor_for(self, rooms: List[RoomSpec], k: int, i: int, j: int) -> CorridorSpec:
        """Edge ``k`` (rooms ``i``, ``j``)'s corridor, ``corr_k``, with its rooms' walls opened
        for it. A stacked build takes it from its planned shape (``_shape``)."""
        a, b = rooms[i], rooms[j]
        if self._stack is not None:
            cor = dataclasses.replace(self._shape(rooms, i, j).cor, id=f"corr_{k}")
            if cor.side:
                for r in (a, b):
                    if cor.side not in r.open_walls:
                        r.open_walls.append(cor.side)
            else:
                self._open_facing_walls(a, b)
                self._open_facing_walls(b, a)
            return cor
        # Elevation is carried by a smooth ramp (steps=0). The geometry
        # backend subdivides the slope finely, so it is both walkable to the
        # per-triangle traversability agent (every face within a step of its
        # neighbour) and flush at both openings (the ramp floor reaches each
        # room's exact floor_z at its wall). A staircase would meet the
        # per-mesh step-up limit only with sub-player-height steps and exact
        # landings; the ramp is the robust choice and _assign_elevation has
        # already capped the grade to a walkable slope.
        detour = self._detour_cor(a, b)
        if detour is not None:
            if not detour.side:
                # Its doors moved along the facing walls (S-413).
                self._open_facing_walls(a, b)
                self._open_facing_walls(b, a)
            for r in (a, b) if detour.side else ():
                if detour.side not in r.open_walls:
                    r.open_walls.append(detour.side)
            return dataclasses.replace(detour, id=f"corr_{k}")
        fx, fy = self._wall_point(a, b)
        tx, ty = self._wall_point(b, a)
        width, height = self._corridor_dims(a, b)
        cor = CorridorSpec(
            id=f"corr_{k}",
            from_x=fx, from_y=fy,
            to_x=tx, to_y=ty,
            from_z=a.floor_z, to_z=b.floor_z,
            width=width,
            height=height,
            steps=0,
            from_room=a.id, to_room=b.id,
        )
        self._open_facing_walls(a, b)
        self._open_facing_walls(b, a)
        return cor

    # ------------------------------------------------------------------
    # Drops and one-way loops (district races step 31, Req 7, 8)
    # ------------------------------------------------------------------

    @staticmethod
    def _drop_height(rng: random.Random) -> float:
        """A drop's height as stock spreads them: log-normal through stock's site p50 and
        p90 (``DROP_P50``, ``DROP_P90``), redrawn until it lies in ``MIN_DROP``..``MAX_DROP``
        (at most 64 tries; then the median)."""
        mu, sigma = math.log(DROP_P50), math.log(DROP_P90 / DROP_P50) / _Z90
        for _ in range(64):
            h = rng.lognormvariate(mu, sigma)
            if MIN_DROP <= h <= MAX_DROP:
                return h
        return DROP_P50

    def _drop_fits(self, spec: ZoneSpec, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                   cor: CorridorSpec, k: int, h: float,
                   accepted: Optional[Mapping[int, float]] = None, entrance: int = -1
                   ) -> List[Tuple[float, bool, Tuple[Tuple[int, float], ...]]]:
        """The ``(height, flip, moves)`` fits of drop edge ``k``'s corridor, best first: the
        height it can take nearest ``h`` at each end that can be the lower, whether the
        corridor must run the other way for it, and the floors moved for it (``(room index,
        new floor)`` pairs: the lower room's first, then the upper's; empty when none moves);
        none where it can take no drop.

        The drop enters the lower room (``geometry.drop_end``) ``h`` u up its wall: the
        corridor's end there is raised by ``h`` and the corridor runs level or down to it from
        the upper room's floor, never up (step 457 task 7: a corridor that climbs to its lip
        and falls back past where it started reads as a trick, not a fall). So the drop is at
        most the floors' difference and at least that less the corridor's grade
        (``_edge_cap``). Where the floors part by less than ``h``, they part toward it: the
        lower room sinks first, then the upper room rises, each as far as its own corridors'
        grades, its Level's band and the drops ``accepted`` let it, every other room staying
        put (``_floor_room``; never the ``entrance``), and the drop takes what that leaves.
        The opening keeps ``DROP_LINTEL`` of wall under the lower room's ceiling and
        ``DROP_PIER`` beside any other door on its wall (the wall below it stays, so it can't
        share a doorway). Either room can be the lower, the higher one only by sinking under
        the other: the one that takes a height nearer ``h`` first (the lower, or the ``to``
        room on equal floors, on a tie); ``flip`` when that's the ``from`` room as the floors
        stand before the moves (``drop_end`` reads the ``to`` end as the lower on equal
        floors, so the corridor is reversed); the other end second, for a caller to take when
        the first leaves no way back (step 457). A stair, U-route or Bridge takes none: they
        meet their floors as planned."""
        from types import SimpleNamespace
        from .geometry import _corridor_openings, drop_end
        if cor.steps != 0 or cor.side or cor.bridge:
            return []
        i, j = edges[k]
        cap = self._edge_cap(rooms, i, j)
        if not math.isfinite(cap):
            return []
        by_id = {r.id: r for r in rooms}
        first = drop_end(dataclasses.replace(cor, drop=1.0), by_id)
        ends = [first, "from" if first == "to" else "to"]
        build = SimpleNamespace(rooms=rooms, corridors=spec.corridors)
        fits: List[Tuple[float, bool, Tuple[Tuple[int, float], ...]]] = []
        accepted = accepted or {}
        for end in ends:
            li, ui = (j, i) if end == "to" else (i, j)
            lower, upper = rooms[li], rooms[ui]
            d0 = upper.floor_z - lower.floor_z
            top = min(MAX_DROP, lower.height - cor.height - DROP_LINTEL)
            want = min(h, top)
            low_z, up_z = lower.floor_z, upper.floor_z
            if d0 < want:
                if li != entrance:
                    floor = self._floor_room(spec, rooms, edges, li, accepted, up=False)
                    if floor is not None:
                        low_z = max(floor, up_z - want)
                if up_z - low_z < want and ui != entrance:
                    ceil = self._floor_room(spec, rooms, edges, ui, accepted, up=True)
                    if ceil is not None:
                        up_z = min(ceil, low_z + want)
            gap = up_z - low_z
            lo = max(MIN_DROP, d0 - cap)
            hi = min(top, gap)
            if lo > hi:
                continue
            openings = _corridor_openings(lower, build)
            mine = [o for o in openings if o[0] is cor and o[1] == end]
            if not mine:
                continue
            _c, _e, side, c0, c1, _top, _floor = mine[0]
            if any(o[0] is not cor and o[2] == side and o[3] < c1 + DROP_PIER and o[4] > c0 - DROP_PIER
                   for o in openings):
                continue
            got = min(max(h, lo), hi)
            moves: Tuple[Tuple[int, float], ...] = ()
            if got > d0 + 1e-9:
                # The floors part by ``got``: the lower room sinks first, the upper rises for
                # the rest.
                low_z = max(low_z, upper.floor_z - got)
                up_z = low_z + got
                moves = tuple((x, z) for x, z in ((li, low_z), (ui, up_z))
                              if abs(z - rooms[x].floor_z) > 1e-9)
            fit = (got, end != first, moves)
            if fits and abs(got - h) < abs(fits[0][0] - h) - 1e-9:
                fits.insert(0, fit)
            else:
                fits.append(fit)
        return fits

    def _floor_room(self, spec: ZoneSpec, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                    x: int, accepted: Mapping[int, float], up: bool) -> Optional[float]:
        """The lowest floor room ``x`` can sink to (``up`` False) or the highest it can rise
        to (``up`` True) for a drop (step 457 task 7), every other room staying put: each of
        its corridors within its grade (``_edge_cap`` of the room at its other end), each drop
        ``accepted`` beside it keeping its fall (no lip over its upper room's floor), and a
        stacked build's room in its Level's band (``_Stack.band``). None where it can't move:
        an Envelope build (its floors are fitted to the ground over them), or a room with a
        stair or a Bridge on a corridor."""
        if getattr(self, "_envelope", None) is not None:
            return None
        rid = rooms[x].id
        z = rooms[x].floor_z
        for c in spec.corridors:
            if rid in (c.from_room, c.to_room) and (c.steps != 0 or c.bridge):
                return None
        sign = 1.0 if up else -1.0
        if self._stack is not None:
            lim = self._stack.band(x)[1 if up else 0]
        else:
            lim = sign * float("inf")
        for m, (a, b) in enumerate(edges):
            if x not in (a, b):
                continue
            o = b if a == x else a
            cap = self._edge_cap(rooms, x, o)
            if not math.isfinite(cap):
                return None
            zo = rooms[o].floor_z
            near = zo + sign * cap
            h = accepted.get(m, 0.0)
            if h:
                # ``drop_arc``: the higher floor is the drop's upper room. An upper room sinks
                # no lower than its lip; a lower room rises no higher than its fall allows.
                if not up and z >= zo:
                    near = max(near, zo + h)
                if up and z < zo:
                    near = min(near, zo - h)
            lim = min(lim, near) if up else max(lim, near)
        if up:
            return lim if lim > z + 1e-9 else None
        return lim if lim < z - 1e-9 else None

    def _part_floors(self, spec: ZoneSpec, rooms: List[RoomSpec], floors: List[float],
              moves: Tuple[Tuple[int, float], ...]) -> None:
        """Move the floors a drop parted (``_drop_fits``' ``moves``): each room's corridors'
        ends on its old floor and its light move with it (a drop's raised end is set from the
        floor when the drops are kept)."""
        for x, z in moves:
            room = rooms[x]
            old = room.floor_z
            for c in spec.corridors:
                if c.from_room == room.id and abs(c.from_z - old) < 1e-6:
                    c.from_z = z
                if c.to_room == room.id and abs(c.to_z - old) < 1e-6:
                    c.to_z = z
            for light in spec.lights:
                if light.id == f"light_{x}_{room.role}":
                    light.z += z - old
            room.floor_z = z
            floors[x] = z

    # ------------------------------------------------------------------
    # Hidden walls (step 329, the S-325 design)
    # ------------------------------------------------------------------

    def _place_hidden_walls(self, spec: ZoneSpec, rooms: List[RoomSpec], entrance: int) -> None:
        """Build the hidden walls (``CorridorSpec.hidden``) the topology rules tagged
        (step 454: an edge's ``hidden`` tag, read by room pair off ``self._edge_tags``; the
        Hidden walls control scales the rules' chances, ``HIDDEN_SCALE``). Nothing is drawn
        here but each panel's way, from an rng salted off the zone seed (``:hidden``), so
        nothing else draws differently; an untagged corridor never gets one.

        A tagged corridor takes its place from where it stands (``hidden_candidates``, in
        ``HIDDEN_PLACES`` order: secret, shortcut, climax, link, drop) and its panel when its
        doorway is on an open wall clear of every other door there (``hidden_doorway_clear``;
        a back door's two doorways, ``geometry.HIDDEN_BACK_DOORS``, step 340), a shortcut's way
        round is at least ``HIDDEN_WAY_ROUND`` its step through (``hidden_way_round``), and the
        panel is never the only way (``hidden_ways``): with every panel's corridor taken out,
        every room but the ones behind a secret room's panel still reaches, and is reached
        from, the entrance. The rules' check said the tag is safe on the graph; these stay as
        the second guard, since the layout changes the graph after it grows. A tagged edge
        built plain is listed in the sidecar's layout block (``hidden.plain``) with why.

        An engine with no rule graph (``self._ruled`` False: the classic engine) tags nothing,
        so it keeps its pre-rules draw (step 454 task 4): every candidate draws its place at
        ``HIDDEN_SHARES[self.hidden_walls]`` and its way, and a drawn one takes its panel under
        the same guards, as on master before the rules wrote the tags."""
        from .topology.graph import HIDDEN as HIDDEN_TAG
        ruled = self._ruled
        shares = {} if ruled else HIDDEN_SHARES.get(self.hidden_walls) or {}
        tagged = {pair for pair, tags in (getattr(self, "_edge_tags", None) or {}).items()
                  if HIDDEN_TAG in tags}
        if not (tagged if ruled else shares):
            return
        rng = random.Random(f"{self.seed}:hidden")
        taken: Dict[str, Tuple[str, str]] = {}
        behind: Set[str] = set()
        by_id = {c.id: c for c in spec.corridors}
        index = {r.id: i for i, r in enumerate(rooms)}
        built: List[str] = []
        plain: Dict[str, str] = {}
        seen: Set[frozenset] = set()
        for place, cid, end, secret in hidden_candidates(spec, rooms, entrance):
            cor = by_id[cid]
            pair = frozenset((cor.from_room, cor.to_room))
            if ruled:
                if pair not in tagged:
                    continue
                seen.add(pair)
                # Every tagged candidate draws its way, so a refusal moves no other draw.
                one = rng.random() < ONE_WAY_SHARE
            else:
                # Every candidate draws its place and its way (the pre-rules draw).
                drawn, one = rng.random() < shares.get(place, 0.0), rng.random() < ONE_WAY_SHARE
                if not drawn:
                    continue
            name = f"{cor.from_room}-{cor.to_room}"
            way = "one_way" if place == "drop" else "both"
            if one and place in ONE_WAY_PLACES:
                # Walked into the room nearer the entrance, the way home (on a tie, its end
                # as drawn).
                way = "one_way"
                a, b = rooms[index[cor.from_room]], rooms[index[cor.to_room]]
                if a.graph_depth != b.graph_depth:
                    end = "from" if a.graph_depth < b.graph_depth else "to"
            # A back door is disguised at both its doorways (step 340, ``hidden_ends``).
            ends = ("from", "to") if place in HIDDEN_BACK_DOORS else (end,)
            if not all(hidden_doorway_clear(cor, e, spec) for e in ends):
                plain[name] = "doorway not clear"
                continue
            if place == "shortcut" and hidden_way_round(spec, rooms, cid, taken) < HIDDEN_WAY_ROUND:
                plain[name] = "way round too short"
                continue
            trial = {**taken, cid: (end, way)}
            hid = behind | ({secret} if secret else set())
            if not (hidden_ways(spec, rooms, entrance, trial, hid)
                    and hidden_solvable(spec, rooms, entrance, trial)):
                plain[name] = "the only way"
                continue
            taken, behind = trial, hid
            cor.hidden = HiddenWall(end=end, way=way, place=place)
            built.append(cor.id)
        # A tagged corridor that is no place for a panel (the entrance room's, a stair, a
        # Bridge, a column, a District's only link), or a tagged edge with no corridor.
        for cor in spec.corridors:
            pair = frozenset((cor.from_room, cor.to_room))
            if pair in tagged and pair not in seen:
                seen.add(pair)
                plain[f"{cor.from_room}-{cor.to_room}"] = (
                    "the entrance's" if rooms[entrance].id in pair else
                    "not a plain way" if not _plain_link(cor) else "no place")
        for pair in sorted(tagged - seen, key=sorted):
            plain["-".join(sorted(pair))] = "no corridor"
        if ruled and getattr(self, "layout_record", None) is not None:
            self.layout_record["hidden"] = {"built": built, "plain": plain}

    def _add_entryway(self, spec: ZoneSpec, rooms: List[RoomSpec], entrance: int,
                      shared: Mapping[str, str]) -> Optional[CorridorSpec]:
        """The entryway (step 346): a passage out of a free wall of the entrance room to the
        zone-in's dead end (``CorridorSpec.entryway``), or None where none fits.

        Its shape is the rules' (step 454, S-454 decision 9): the entrance node's ``way_in``
        weighs the shapes, and the engine draws one at them (``layout_engine.way_in_shape``,
        the first value of the entry stream), so this draws no shape; an entrance with no
        ``way_in`` asks for no entryway, and none is built. An engine with no rule graph (the
        classic engine) keeps its pre-rules draw: the shape at stock's weights
        (``ENTRY_SHAPES``, ``ENTRY_WEIGHTS``; step 369), the same first value.

        The rest is drawn first, from the same stream (``layout_engine.entry_stream``, salted
        off the zone seed, ``:entry``), so no other draw moves: for every shape its length,
        legs, turn ways and bends (``_entry_plan``), at the entrance room's race's corridor
        width and height, level at its floor, and which way it turns. The walls with no door
        yet are tried, the one facing farthest from the layout's middle first; on each the
        drawn turn, then the mirror, the doorway at the wall's middle and then slid half its
        free run along it either way; then the other shapes the weights allow (by weight) the
        same; then all again ``ENTRY_SHORTER`` and at the
        band's floor (legs in proportion, none under its least); then all of that again plain
        (a Z's stubs even, every bend square, as step 346 drew them). The first whose whole
        footprint (its legs, ``routing.route_footprint``, and its cut bends' strip) clears
        every room (but its own room at its stub) and every corridor and stairwell by half a
        corridor width, and its own legs by a corridor width, is kept: its room's wall opened,
        its materials its room's."""
        from .transitions import path_pieces
        if self._ruled:
            weights, first = self._way_in
            if first is None:
                return None
        else:
            weights = tuple(zip(ENTRY_SHAPES, ENTRY_WEIGHTS))
        e = rooms[entrance]
        race = self._race_of(e)
        h = semantics.body_height(race)
        width, height = self._corridor_dims(e, e)
        hw = width / 2
        rng = entry_stream(self.seed)
        if self._ruled:
            rng.random()          # the shape's value: the engine drew it at the rules' weights
        else:
            first = rng.choices(ENTRY_SHAPES, weights=ENTRY_WEIGHTS)[0]
        plans = {shape: self._entry_plan(rng, shape, h, width) for shape in ENTRY_SHAPES}
        turn = 1.0 if rng.random() < 0.5 else -1.0
        by_id = {r.id: r for r in spec.rooms}
        mid_x = sum(r.center_x for r in rooms) / len(rooms)
        mid_y = sum(r.center_y for r in rooms) / len(rooms)
        out = {"E": (1.0, 0.0), "W": (-1.0, 0.0), "N": (0.0, 1.0), "S": (0.0, -1.0)}
        away = (e.center_x - mid_x, e.center_y - mid_y)
        walls = sorted((w for w in "ENWS" if w not in e.open_walls),
                       key=lambda w: -(out[w][0] * away[0] + out[w][1] * away[1]))
        taken = self._entry_taken(spec, by_id)
        zlo, zhi = e.floor_z, e.floor_z + height
        weight = dict(weights)
        order = [first] + sorted((s for s in ENTRY_SHAPES if s != first and weight.get(s, 0) > 0),
                                 key=lambda s: -weight[s])
        # Shorter tries keep the drawn proportions, down to the band's floor; no new draws.
        scales = {}
        for shape in order:
            length, band = plans[shape][0], plans[shape][1]
            floor_len = band[0] * h
            scales[shape] = list(dict.fromkeys(
                [1.0] + [k for k in ENTRY_SHORTER if length * k > floor_len] + [floor_len / length]))
        tries = [(shape, scales[shape][i]) for i in range(max(map(len, scales.values())))
                 for shape in order if i < len(scales[shape])]
        # Last, every try again plain: a Z's stubs even and every bend square (step 346's).
        plain = {}
        for shape, (length, band, legs, least, ways, bends) in plans.items():
            if shape == "z":
                legs = [(legs[0] + legs[2]) / 2, legs[1], (legs[0] + legs[2]) / 2]
            plain[shape] = (length, band, legs, least, ways, [(90.0, True, 0.0)] * len(ways))
        tries = [(plans, shape, k) for shape, k in tries] + [(plain, shape, k) for shape, k in tries]
        for drawn, shape, k in tries:
            _length, _band, legs, least, ways, bends = drawn[shape]
            run = [max(leg * k, lo) for leg, lo in zip(legs, least)]
            for wall in walls:
                along = e.depth if wall in "EW" else e.width
                if along < width + 2 * HIDDEN_PIER + 2.0:
                    continue
                # The doorway at the wall's middle, else slid half its free run either way.
                free = max(along / 2 - hw - HIDDEN_PIER - 1.0, 0.0)
                for sign, slide in [(s, f) for f in (0.0, 0.5, -0.5) for s in (turn, -turn)]:
                    cor = self._entry_cor(e, wall, shape, run, ways, bends, sign, width, height,
                                          keep=ENTRY_ZONELINE_H * h + hw, offset=slide * free)
                    route = corridor_route(cor, by_id)
                    if not self._entry_self_clear(route, hw):
                        continue
                    pieces = route_footprint(route, hw)
                    line = entryway_line(cor)
                    if line is not None:
                        # The cut bends' strip, past its first run (out of the wall on its stub).
                        for quad, _za, _zb in (path_pieces(line, hw, zlo, zlo) or [])[1:]:
                            xs, ys = [p[0] for p in quad], [p[1] for p in quad]
                            pieces.append((min(xs), min(ys), max(xs), max(ys)))
                    padded = [(x0 - hw, y0 - hw, x1 + hw, y1 + hw) for x0, y0, x1, y1 in pieces]
                    if self._entry_clashes(spec, e, pieces, padded, taken, zlo, zhi):
                        continue
                    floor = shared.get(e.floor_material, e.floor_material)
                    wall_mat = shared.get(e.wall_material, e.wall_material)
                    cor.floor_material = semantics.race_material(spec, floor, race)
                    cor.wall_material = semantics.race_material(spec, wall_mat, race)
                    ceiling = shared.get(e.ceiling_material, e.ceiling_material)
                    cor.ceiling_material = (semantics.race_material(spec, ceiling, race)
                                            if ceiling in spec.materials
                                            else shared.get("ceiling", cor.ceiling_material))
                    e.open_walls.append(wall)
                    spec.corridors.append(cor)
                    return cor
        return None

    @staticmethod
    def _entry_plan(rng: random.Random, shape: str, h: float, width: float):
        """One shape's draws for the entryway (step 369), in u at its full length: ``(length,
        band, legs, least, ways, bends)``. Its length in its band (``ENTRY_STRAIGHT_H`` for a
        straight one, else ``ENTRY_LENGTH_H``); its legs from the wall out (a Z's jog
        ``ENTRY_JOG_SHARE`` of it and its first stub ``ENTRY_STUB_SHARE`` of the stubs; an
        L's first leg in ``ENTRY_L_LEG_H``; a U's leg across ``ENTRY_U_ACROSS`` and its leg
        out ``ENTRY_U_OUT`` of the rest; a winding one's four ``ENTRY_WIND_LEG`` each, scaled
        to the length) and each leg's least (a corridor width out of the wall,
        ``ENTRY_LAND_MIN_H`` into the dead end, an L's ``ENTRY_L_LEG_H``, a Z's jog a width
        and 1 u, a U's leg across and a winding one's legs between two widths and 1 u); each
        corner's way (1 the drawn turn's, -1 the other) and bend ``(degrees, the sharp turn
        first, cut share)`` (``ENTRY_BEND_Q``, one of a winding one's ``ENTRY_WIND_BEND``)."""
        band = ENTRY_STRAIGHT_H if shape == "straight" else ENTRY_LENGTH_H
        length = rng.uniform(*band) * h
        end_least = ENTRY_LAND_MIN_H * h
        apart = 2 * width + 1.0
        if shape == "straight":
            legs, least, ways = [length], [end_least], ()
        elif shape == "z":
            jog = length * rng.uniform(*ENTRY_JOG_SHARE)
            stub = (length - jog) * rng.uniform(*ENTRY_STUB_SHARE)
            legs, least, ways = [stub, jog, length - jog - stub], [width, width + 1.0, end_least], (1, -1)
        elif shape == "l":
            lo = max(ENTRY_L_LEG_H[0] * h, length - ENTRY_L_LEG_H[1] * h)
            hi = min(ENTRY_L_LEG_H[1] * h, length - ENTRY_L_LEG_H[0] * h)
            leg = rng.uniform(lo, hi)
            legs, least, ways = [leg, length - leg], [ENTRY_L_LEG_H[0] * h] * 2, (1,)
        elif shape == "u":
            across = length * rng.uniform(*ENTRY_U_ACROSS)
            leg = (length - across) * rng.uniform(*ENTRY_U_OUT)
            legs, least, ways = [leg, across, length - across - leg], [width, apart, end_least], (1, 1)
        else:
            shares = [rng.uniform(*ENTRY_WIND_LEG) for _ in range(4)]
            legs = [length * s / sum(shares) for s in shares]
            least = [width, apart, apart, end_least]
            ways = ENTRY_WIND_TURNS[rng.randrange(len(ENTRY_WIND_TURNS))]
        bends = []
        for _ in ways:
            u = rng.random()
            (q0, a0), (q1, a1) = next((p, q) for p, q in zip(ENTRY_BEND_Q, ENTRY_BEND_Q[1:])
                                      if u <= q[0])
            bends.append([a0 + (a1 - a0) * (u - q0) / (q1 - q0), rng.random() < 0.5,
                          rng.uniform(*ENTRY_CUT_SHARE)])
        if shape == "winding":
            bends[rng.randrange(len(bends))][0] = rng.uniform(*ENTRY_WIND_BEND)
        return length, band, legs, least, ways, [tuple(b) for b in bends]

    @staticmethod
    def _entry_cor(e: RoomSpec, wall: str, shape: str, legs: Sequence[float], ways: Sequence[int],
                   bends: Sequence[Tuple[float, bool, float]], sign: float, width: float,
                   height: float, keep: float = 0.0, offset: float = 0.0) -> CorridorSpec:
        """The entryway's corridor out of ``e``'s ``wall``, ``offset`` along it from its middle
        (to the ``sign`` side when positive): its ``legs`` from the wall (the first out square
        through it), turning square at each corner the way ``ways`` says (1 to the ``sign``
        side), each bend drawn under ``ENTRY_SQUARE`` cut across at its angle
        (``CorridorSpec.turns``, ``routing.entryway_line``): its long side ``share`` of the
        straight the leg can spare (a corridor width out of the wall on the door's leg,
        ``keep`` into the dead end on the last, half of a leg between two bends less half a
        unit), its short side as the angle makes it. A cut under 1 u, or a strip that would
        fold (``routing.strip_corners``), is built square."""
        nx, ny = {"E": (1.0, 0.0), "W": (-1.0, 0.0), "N": (0.0, 1.0), "S": (0.0, -1.0)}[wall]
        tx, ty = -ny * sign, nx * sign
        inset = 2.0
        fx = e.center_x + nx * (e.width / 2 - inset) + tx * offset
        fy = e.center_y + ny * (e.depth / 2 - inset) + ty * offset
        runs = [legs[0] + inset] + list(legs[1:])
        d = (nx, ny)
        wps = [(fx, fy)]
        for k, run in enumerate(runs):
            p = wps[-1]
            wps.append((p[0] + d[0] * run, p[1] + d[1] * run))
            if k < len(ways):
                s = ways[k] * sign
                d = (-d[1] * s, d[0] * s)
        n = len(runs)
        # What each leg can spare for a cut at its start and at its end.
        spare = []
        for k, run in enumerate(runs):
            if k == 0:
                spare.append((0.0, max(run - inset - width, 0.0)))
            elif k == n - 1:
                spare.append((max(run - keep, 0.0), 0.0))
            else:
                spare.append((max(run / 2 - 0.5, 0.0),) * 2)
        turns = []
        for i, (angle, sharp_first, share) in enumerate(bends, start=1):
            back_room, on_room = spare[i - 1][1], spare[i][0]
            back = on = 0.0
            if angle < ENTRY_SQUARE:
                g = math.tan(math.radians(90.0 - angle))      # the cut's short side over its long
                if sharp_first:
                    on = min(share * on_room, back_room / g)
                    back = on * g
                else:
                    back = min(share * back_room, on_room / g)
                    on = back * g
                if max(back, on) < 1.0:
                    back = on = 0.0
            c = wps[i]
            turns.append((c[0] - fx, c[1] - fy, back, on))
        to = wps[-1]
        cor = CorridorSpec(id="entry", from_x=fx, from_y=fy, to_x=to[0], to_y=to[1],
                           from_z=e.floor_z, to_z=e.floor_z, width=width, height=height,
                           from_room=e.id, to_room="", entryway=shape, turns=turns)
        line = entryway_line(cor)
        if line is not None and strip_corners(line, width / 2) is None:
            cor.turns = [(x, y, 0.0, 0.0) for x, y, _b, _o in turns]
        return cor

    @staticmethod
    def _entry_self_clear(route, hw: float) -> bool:
        """Do the entryway's legs keep a corridor width of rock between any two that don't meet
        at a bend (a U's out and back, a winding one's)? Two legs one leg apart that run the
        same way (a Z's stubs) part at once, and are not compared."""
        wps = route.waypoints
        rects = route_footprint(route, hw)[:len(wps) - 1]
        heads = [(math.copysign(1.0, q[0] - p[0]) if axis else 0.0,
                  0.0 if axis else math.copysign(1.0, q[1] - p[1]))
                 for p, q, axis in zip(wps, wps[1:], route.axes)]
        for i in range(len(rects)):
            for j in range(i + 2, len(rects)):
                if j == i + 2 and heads[i] == heads[j]:
                    continue
                a, b = rects[i], rects[j]
                if (min(a[2], b[2]) - max(a[0], b[0]) > -2 * hw + _TOUCH
                        and min(a[3], b[3]) - max(a[1], b[1]) > -2 * hw + _TOUCH):
                    return False
        return True

    @staticmethod
    def _entry_taken(spec: ZoneSpec, by_id: Mapping[str, RoomSpec]) -> list:
        """Every corridor's legs, bends and stairwell, in plan, each with its two room ids and
        the corridor's tube heights (its lowest floor, its highest ceiling)."""
        out = []
        for c in spec.corridors:
            ends = {c.from_room, c.to_room}
            tube = (min(c.from_z, c.to_z), max(c.from_z, c.to_z) + c.height)
            out.extend((tuple(r), ends, tube)
                       for r in route_footprint(corridor_route(c, by_id), c.width / 2))
            lay = stair_layout(c, by_id)
            if lay is not None and lay.stairwell is not None:
                out.append((tuple(lay.stairwell), ends, tube))
        return out

    def _entry_clashes(self, spec: ZoneSpec, e: RoomSpec, pieces, padded, taken,
                       zlo: float, zhi: float) -> bool:
        """Does the entryway's footprint (``pieces``, ``padded`` by its clearance) come near a
        room (its own only past its stub; a room over or under it with the Slab between is
        clear, ``_z_clear``), a corridor or a stairwell not over or under it with the Slab
        between (one that shares no room with it on the gate's ``CONFLICT_CELL`` grid too), or
        leave the Envelope?"""
        def hit(a, b) -> bool:
            return (min(a[2], b[2]) - max(a[0], b[0]) > _TOUCH
                    and min(a[3], b[3]) - max(a[1], b[1]) > _TOUCH)
        for r in spec.rooms:
            (x0, y0, _), (x1, y1, _) = r.bounds
            box = (x0, y0, x1, y1)
            if r is e:
                if any(hit(p, box) for k, p in enumerate(padded) if k != 0):
                    return True
                continue
            if any(hit(p, box) for p in padded) and not self._z_clear(zlo, zhi, r):
                return True
        def cells(r):
            return (math.floor(r[0] / CONFLICT_CELL), math.floor(r[1] / CONFLICT_CELL),
                    math.floor((r[2] - _TOUCH) / CONFLICT_CELL),
                    math.floor((r[3] - _TOUCH) / CONFLICT_CELL))
        from .topology.embed import SLAB
        for t, ends, (tlo, thi) in taken:
            if zlo >= thi + SLAB - 1e-6 or zhi + SLAB <= tlo + 1e-6:
                # Over or under it with the Slab between: the gate's corridor_conflicts
                # passes a pair whose floors are a tube's height and more apart.
                continue
            for p, q in zip(padded, pieces):
                if hit(p, t):
                    return True
                if e.id not in ends:
                    # The gate compares two corridors that share no room cell by cell
                    # (``analyzer.traverse.corridor_conflicts``): apart in plan, one cell clashes.
                    a, b = cells(q), cells(t)
                    if a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]:
                        return True
        return self._envelope is not None and not all(self._envelope.covers(*p) for p in pieces)

    @staticmethod
    def _strongly_connected(n: int, edges: List[Tuple[int, int]],
                            oneway: Mapping[int, Tuple[int, int]]) -> bool:
        """Is every room reachable from every other, a drop walked only downward?"""
        from collections import deque
        if n == 0:
            return True
        fwd = gate_adjacency(edges, oneway)
        back: Dict[int, list] = {}
        for u, outs in list(fwd.items()):
            for v, _k in outs:
                back.setdefault(v, []).append(u)
        for adj in ({u: [v for v, _k in outs] for u, outs in fwd.items()}, back):
            seen = {0}
            q = deque([0])
            while q:
                for v in adj.get(q.popleft(), ()):
                    if v not in seen:
                        seen.add(v)
                        q.append(v)
            if len(seen) < n:
                return False
        return True

    def _drop_tagged(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]]) -> List[int]:
        """The edges the rules tagged ``drop`` (step 457, read by room pair off
        ``self._edge_tags``) that may drop as tagged links: each inside one District (a link
        between two drops only as an intrusion's, ``_place_drops``), or an
        ``abandoned_vs_active`` zone's Threshold (``_drop_into``, step 457 task 4). Empty for
        an engine with no rule graph, so a zone with no tag draws no drop."""
        from .topology.graph import DROP
        pairs = {pair for pair, tags in (getattr(self, "_edge_tags", None) or {}).items()
                 if DROP in tags}
        if not pairs:
            return []
        assign = getattr(self, "_drop_assign", None)
        into = getattr(self, "_drop_into", None) or {}
        return [k for k, (i, j) in enumerate(edges)
                if frozenset((rooms[i].id, rooms[j].id)) in pairs
                and (assign is None or assign[i] == assign[j] or frozenset((i, j)) in into)]

    @staticmethod
    def _fit_landing(rooms: List[RoomSpec], edge: Tuple[int, int], flip: bool,
                     moves: Tuple[Tuple[int, float], ...] = ()) -> int:
        """The room a fit (``_drop_fits``: ``flip`` it) of the drop on ``edge`` lands in: the
        lower floor's, or on equal floors the ``to`` end's as run (``geometry.drop_end``); a fit
        that moves floors (``moves``) lands in the lower of its rooms as moved."""
        i, j = edge
        if moves:
            z = {i: rooms[i].floor_z, j: rooms[j].floor_z, **dict(moves)}
            return i if z[i] < z[j] else j
        if rooms[i].floor_z != rooms[j].floor_z:
            return i if rooms[i].floor_z < rooms[j].floor_z else j
        return i if flip else j

    @staticmethod
    def _reach_holds(n: int, edges: List[Tuple[int, int]],
                     oneway: Mapping[int, Tuple[int, int]], entrance: int = 0,
                     climaxes: Sequence[int] = ()) -> bool:
        """The walk gate's rule on the room graph (step 457, ``one_way_reach``): every room
        reached from ``entrance``, a drop walked only downward, and from every room a climax
        (of ``climaxes``) reached; with none, a way back to the entrance (strong
        connectivity)."""
        if n == 0:
            return True
        out = {u: [v for v, _k in outs] for u, outs in gate_adjacency(edges, oneway).items()}
        return len(one_way_reach(entrance, out, climaxes)[0]) == n

    def _keep_drop(self, k: int, fits: List[Tuple[float, bool, Tuple[Tuple[int, float], ...]]],
                   accepted: Dict[int, float], edges: List[Tuple[int, int]],
                   floors: List[float], entrance: int, climaxes: Sequence[int]
                   ) -> Optional[Tuple[float, bool, Tuple[Tuple[int, float], ...]]]:
        """The fit of drop edge ``k`` to keep with the drops ``accepted`` (step 457): the first
        of ``fits`` (``_drop_fits``) that keeps the directed graph strongly connected, else the
        first the reach rule passes (``_reach_holds``: the zone is then one way past it), or
        None. A fit that moves floors is judged on the floors it leaves."""
        tries = []
        for fit in fits:
            h, flip, moves = fit
            trial = {**accepted, k: h}
            drops = [trial.get(m, 0.0) for m in range(len(edges))]
            tried = list(edges)
            if flip:
                tried[k] = tried[k][::-1]
            zs = list(floors)
            for x, z in moves:
                zs[x] = z
            tries.append((fit, tried, gate_oneway(tried, drops, zs)))
        for fit, tried, ow in tries:
            if self._strongly_connected(len(floors), tried, ow):
                return fit
        for fit, tried, ow in tries:
            if self._reach_holds(len(floors), tried, ow, entrance, climaxes):
                return fit
        return None

    def _place_drops(self, spec: ZoneSpec, rooms: List[RoomSpec],
                     edges: List[Tuple[int, int]]) -> None:
        """Choose and set a zone's drops (district races Req 7, 8; step 457), its corridors
        built (``corr_k`` is ``edges[k]``).

        The links the rules tagged ``drop`` (``_drop_tagged``) are candidates each, with a
        height drawn after the intrusion's draws below from the same salted rng (so a zone with
        no tag draws as before): each is fitted (``_drop_fits``, which may reverse it so it falls
        from the higher floor) and kept by the reach rule below. A tagged link that can't take
        its drop stays flush; its drop never moves to another link.

        The reach rule (step 457, ``_reach_holds``, the walk gate's): every room reached from
        the entrance and a climax reached from every room. A drop is kept where a fit leaves
        the directed graph strongly connected (each fit tried so), else where a fit passes the
        rule: the zone is then one way past it (``oneway_drops``, the sidecar's ``oneway``).

        Each link between two Districts draws, from an rng salted off the zone seed (so
        nothing else draws differently): a drop with chance ``DROP_SHARE`` and a height
        (``_drop_height``). Each drop drawn goes to its own link if that link can take one,
        else to the next of the zone's other cross links (in a salted shuffle) that can, so a
        link that can't drop (a stair, no headroom, too short a run, a lone way back) doesn't
        lower the share. A link can take a drop where it fits its corridor (``_drop_fit``,
        which may reverse it) and the directed graph stays strongly connected with it. Where
        every link of a pair would then drop, the intruder (the pair's higher District id) is
        entered only by drops, so it first gets a flush return (``_add_return``) from its room
        farthest from where the drops meet it, while the pair has fewer than its links; with
        no return the drop is kept where the reach rule holds, the intruder entered one way as
        a whole (step 457 task 4). A drop sets ``CorridorSpec.drop`` and raises the
        corridor's lower end by it (``geometry.drop_end``); room floors don't move.

        A seated intruder keeps all its links (step 32), so every link of it dropping is rare
        and no new link may join a full pair; there the one-way loop is the pair whose every
        link drops into the intruder but one flush link that leaves it from a room past the
        landings: that link is the return (``_mark_returns``, step 114)."""
        from .geometry import drop_end
        part = self._drop_part
        assign = part.assign if part is not None else None
        tagged = self._drop_tagged(rooms, edges)
        cors = spec.corridors[len(spec.corridors) - len(edges):]
        rng = random.Random(f"{self.seed}:drops")
        cross = ([k for k, (i, j) in enumerate(edges) if assign[i] != assign[j]]
                 if part is not None else [])
        picked: List[int] = []
        heights: List[float] = []
        for k in cross:
            if rng.random() < DROP_SHARE:
                picked.append(k)
                heights.append(self._drop_height(rng))
            else:
                self._drop_height(rng)
        rest = [k for k in cross if k not in picked]
        rng.shuffle(rest)
        order = picked + rest
        # The tagged links' heights, after the intrusion's draws (step 457).
        tag_heights = [(k, self._drop_height(rng)) for k in tagged]

        def pair_of(e) -> Tuple[int, int]:
            return tuple(sorted((assign[e[0]], assign[e[1]])))

        by_id = {r.id: r for r in rooms}
        floors = [r.floor_z for r in rooms]
        accepted: Dict[int, float] = {}
        self.drop_returns = []
        peaks = getattr(self, "_peaks", None)
        entrance = peaks[1] if peaks else 0
        climaxes = [m for m, r in enumerate(rooms) if r.role == "climax"]

        def keep(k: int, fits, accepted: Dict[int, float]):
            return self._keep_drop(k, fits, accepted, edges, floors, entrance, climaxes)

        def fits_of(k: int, want: float, accepted: Dict[int, float]):
            return self._drop_fits(spec, rooms, edges, cors[k], k, want, accepted, entrance)

        laid: List[dict] = []
        returned: set = set()
        for want in heights:
            while order:
                k = order.pop(0)
                fits = fits_of(k, want, accepted)
                if not fits:
                    continue
                pair = pair_of(edges[k])
                ks = [m for m, e in enumerate(edges) if pair_of(e) == pair]
                if pair not in returned and all(m in accepted for m in ks if m != k):
                    # Every link of the pair would drop: the intruder gets a way back where
                    # one fits; with none it is entered one way as a whole, kept where the
                    # reach rule holds (step 457 task 4).
                    host, intruder = pair
                    landings = {edges[m][0] if assign[edges[m][0]] == intruder else edges[m][1]
                                for m in ks}
                    ret = (self._add_return(spec, rooms, edges, part, host, intruder, landings)
                           if len(ks) < self._drop_links else None)
                    if ret is not None:
                        returned.add(pair)
                        laid.append(ret)
                    else:
                        # Entered one way as a whole: every drop of the pair lands in the
                        # intruder, else the link stays flush as before.
                        if any(assign[self._fit_landing(rooms, edges[m], False)] != intruder
                               for m in ks if m != k):
                            continue
                        fits = [f for f in fits
                                if assign[self._fit_landing(rooms, edges[k], f[1], f[2])] == intruder]
                        if not fits:
                            continue
                kept = keep(k, fits, accepted)
                if kept is not None:
                    h, flip, moves = kept
                    accepted = {**accepted, k: h}
                    self._part_floors(spec, rooms, floors, moves)
                    if flip:
                        edges[k] = edges[k][::-1]
                        self._reverse(cors[k])
                    break
        # The tagged links (step 457), each once where it stands.
        for k, want in tag_heights:
            if k in accepted:
                continue
            fits = fits_of(k, want, accepted)
            into = (getattr(self, "_drop_into", None) or {}).get(frozenset(edges[k]))
            if into is not None:
                # An abandoned District's Threshold drops into it, never out (task 4).
                fits = [f for f in fits if self._fit_landing(rooms, edges[k], f[1], f[2]) == into]
            kept = keep(k, fits, accepted)
            if kept is not None:
                h, flip, moves = kept
                accepted = {**accepted, k: h}
                self._part_floors(spec, rooms, floors, moves)
                if flip:
                    edges[k] = edges[k][::-1]
                    self._reverse(cors[k])
        # A return laid is a return only once the drops it was laid for stand: every other
        # link of its pair accepted. A drop refused after its return was laid leaves that
        # corridor a plain flush breach, unmarked (step 32 task 3).
        by_cor = {c.id: c for c in spec.corridors}
        for ret in laid:
            pair = pair_of(edges[ret["edge"]])
            if all(m in accepted for m, e in enumerate(edges)
                   if m != ret["edge"] and pair_of(e) == pair):
                by_cor[f"corr_{ret['edge']}"].drop_return = True
                self.drop_returns.append(ret)
        for k, h in accepted.items():
            cor = cors[k]
            cor.drop = round(h, 2)
            # Rounded up, a drop fitted to its lintel's limit (``_drop_fit``) would pass it
            # (graph 16 seed 2003 at step 149: 27.5477 u to 27.55 u, 0.002 u into the lintel).
            lower = by_id[cor.to_room if drop_end(cor, by_id) == "to" else cor.from_room]
            if cor.drop > lower.height - cor.height - DROP_LINTEL:
                cor.drop = round(cor.drop - 0.01, 2)
            # Nor past its floors' difference, where the corridor would climb to its lip (task 7).
            upper = by_id[cor.from_room if lower.id == cor.to_room else cor.to_room]
            if lower.floor_z + cor.drop > upper.floor_z:
                cor.drop = math.floor((upper.floor_z - lower.floor_z) * 100) / 100
            if drop_end(cor, by_id) == "to":
                cor.to_z = by_id[cor.to_room].floor_z + cor.drop
            else:
                cor.from_z = by_id[cor.from_room].floor_z + cor.drop
        if part is not None:
            self._mark_returns(cors, rooms, edges, assign, cross, returned, by_cor)

    def _mark_returns(self, cors: List[CorridorSpec], rooms: List[RoomSpec],
                      edges: List[Tuple[int, int]], assign, cross: List[int], returned: set,
                      by_cor: Dict[str, CorridorSpec]) -> None:
        """The returns a pair's own links make (district races Req 8, step 114): a pair
        (not one ``_add_return`` already served) with two or more links, every one but one a
        drop landing in the intruder (the pair's higher District id), whose one flush link
        leaves the intruder from a room at least a hop (inside the intruder) from every
        landing. The player drops in and crosses the District to get out, so that link is
        flagged ``drop_return`` and recorded in ``drop_returns``. Labels only: nothing moves."""
        from .geometry import drop_end
        by_id = {r.id: r for r in rooms}
        index = {r.id: k for k, r in enumerate(rooms)}
        pairs: Dict[Tuple[int, int], List[int]] = {}
        for k in cross:
            i, j = edges[k]
            pairs.setdefault(tuple(sorted((assign[i], assign[j]))), []).append(k)
        for pair in sorted(pairs):
            ks = pairs[pair]
            flush = [m for m in ks if not cors[m].drop]
            if pair in returned or len(ks) < 2 or len(flush) != 1:
                continue
            host, intruder = pair
            landings = set()
            for m in ks:
                if m == flush[0]:
                    continue
                cor = cors[m]
                lower = cor.to_room if drop_end(cor, by_id) == "to" else cor.from_room
                landings.add(index[lower])
            if any(assign[r] != intruder for r in landings):
                continue
            f = flush[0]
            t, h = edges[f] if assign[edges[f][0]] == intruder else edges[f][::-1]
            hops = self._hops_inside(edges, assign, intruder, landings)
            if hops.get(t, 0) <= 0:
                continue
            by_cor[cors[f].id].drop_return = True
            self.drop_returns.append({"edge": f, "from": rooms[t].id, "to": rooms[h].id,
                                      "hops": hops[t]})

    @staticmethod
    def _hops_inside(edges: List[Tuple[int, int]], assign, district: int,
                     landings: set) -> Dict[int, int]:
        """Hops from the nearest of ``landings`` to each room of ``district`` that they
        reach over the District's own edges."""
        from collections import deque
        inside: Dict[int, list] = {}
        for i, j in edges:
            if assign[i] == assign[j] == district:
                inside.setdefault(i, []).append(j)
                inside.setdefault(j, []).append(i)
        hops = {r: 0 for r in landings}
        q = deque(sorted(landings))
        while q:
            cur = q.popleft()
            for nxt in inside.get(cur, ()):
                if nxt not in hops:
                    hops[nxt] = hops[cur] + 1
                    q.append(nxt)
        return hops

    @staticmethod
    def _reverse(cor: CorridorSpec) -> None:
        """Run ``cor`` the other way: its ends, heights and rooms swapped (a drop between
        equal floors landing in its ``from`` room, ``_drop_fit``). Routes plan the same either
        way round (``routing.plan_route``: the Z's jog and the L's corner are symmetric)."""
        cor.from_x, cor.to_x = cor.to_x, cor.from_x
        cor.from_y, cor.to_y = cor.to_y, cor.from_y
        cor.from_z, cor.to_z = cor.to_z, cor.from_z
        cor.from_room, cor.to_room = cor.to_room, cor.from_room
        cor.entry = cor.entry[::-1]

    def _add_return(self, spec: ZoneSpec, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                    part, host: int, intruder: int, landings: set) -> Optional[dict]:
        """A flush return for an intruder entered only by drops (district races Req 8, the
        user's example): a new link from the intruder room farthest (hops inside the
        intruder) from the drops' ``landings`` back to a host room, so the player crosses the
        District to get out. Farthest rooms first (never a landing, unless the intruder is one
        room), each to its host rooms nearest first by hall span, a pair taken where a breach
        could be (``_add_breaches``: one Level, within grade, no room in the way) whose
        corridor clashes with no other (``_resolve_conflicts`` on a copy keeps every edge).
        Appended to ``edges`` and ``spec.corridors`` (``corr_k`` stays edge ``k``) and to
        ``part.breaches``; returns ``{"edge", "from", "to", "hops"}``, or None."""
        assign = part.assign
        hops = self._hops_inside(edges, assign, intruder, landings)
        far = sorted((r for r in hops if hops[r] > 0 or len(hops) == 1), key=lambda r: (-hops[r], r))
        hosts = [i for i in range(len(rooms)) if assign[i] == host]
        if self._stack is not None:
            def blocked(i, j):
                return self._shape(rooms, i, j).blocked is not None
        else:
            crossed = self._crossed_room if self.corridor_clearance else self._crossed_room_centreline

            def blocked(i, j):
                return crossed(rooms, i, j) is not None
        have = {frozenset(e) for e in edges}
        bound = self._breach_bound(rooms, edges, assign, {host, intruder})
        for t in far:
            for span, h in sorted((self._link_span(rooms[h], rooms[t]), h) for h in hosts):
                if span > bound or frozenset((h, t)) in have or self._is_stair(h, t):
                    continue
                # Raced: a return keeps its rooms inside the degree cap; with none, the
                # drop passes on (task 17).
                if self._over_degree(rooms, edges, h, t):
                    continue
                if abs(rooms[h].floor_z - rooms[t].floor_z) > self._edge_cap(rooms, h, t) + 1e-6:
                    continue
                if blocked(h, t):
                    continue
                trial = list(edges) + [(h, t)]
                kept = list(trial)
                warned, ways = len(self.warnings), dict(self._detours)
                try:
                    self._resolve_conflicts(rooms, kept)
                except DistrictSplitError:
                    kept = []
                del self.warnings[warned:]
                if self._detours != ways:
                    # The corridors are built: a return that needs another link moved to a
                    # detour (S-413) clashes as it stands.
                    self._detours, self._shapes, kept = ways, {}, []
                if {frozenset(e) for e in kept} != {frozenset(e) for e in trial}:
                    continue
                edges.append((h, t))
                spec.corridors.append(self._corridor_for(rooms, len(edges) - 1, h, t))
                part.breaches.append((h, t))
                return {"edge": len(edges) - 1, "from": rooms[t].id, "to": rooms[h].id,
                        "hops": hops[t]}
        return None

    def _set_entries(self, corridors: List[CorridorSpec], rooms: List[RoomSpec],
                     every: List[CorridorSpec]) -> None:
        """A bearing placement's entry angles (random placement task 10): each
        plain corridor's run-outs leave their openings toward the other opening,
        up to ``ENTRY_MAX`` off the wall's normal (``CorridorSpec.entry``), so a
        corridor meets a room at an angle as the room stands. Left square when
        both angles are under ``ENTRY_MIN`` or the angled line would fold
        (``routing.entry_line``), or when its wider opening would come within
        ``ENTRY_PIER`` of another door on its wall (``every``: all the build's
        corridors). Nothing without a bearing placement."""
        if not self._bearing_doors:
            return
        import math
        from .routing import ENTRY_RUN, entry_line, line_run
        by_id = {r.id: r for r in rooms}
        cap = math.radians(ENTRY_MAX)
        # What every corridor takes up, for ``_entry_clear``: its legs, bends and stairwell
        # until it is angled, then its angled line's strip.
        taken: Dict[str, list] = {}
        for cor in corridors:
            if cor.steps != 0 or cor.side or cor.bridge:
                continue
            wps = corridor_route(cor, by_id).waypoints
            fr, to = by_id[cor.from_room], by_id[cor.to_room]
            # Toward the other opening; when the openings face each other square (a
            # straight route through a shared span), toward the other room's centre, so
            # the tunnel sweeps across between rooms that stand at an angle.
            target = [0.0, 0.0]
            for fars in ((wps[-1], wps[0]), ((to.center_x, to.center_y), (fr.center_x, fr.center_y))):
                for e, (p, q, far) in enumerate(((wps[0], wps[1], fars[0]), (wps[-1], wps[-2], fars[1]))):
                    nx, ny = q[0] - p[0], q[1] - p[1]
                    tx, ty = far[0] - p[0], far[1] - p[1]
                    a = math.atan2(nx * ty - ny * tx, nx * tx + ny * ty)
                    target[e] = max(-cap, min(cap, a))
                if any(abs(math.degrees(a)) >= ENTRY_MIN for a in target):
                    break
            if len(wps) == 2 and math.dist(wps[0], wps[1]) >= 2 * ENTRY_RUN:
                # A straight route long enough to sweep across leaves at least ENTRY_SWEEP
                # off square, toward the other room's side (left when they stand square on).
                sweep = math.radians(ENTRY_SWEEP)
                target = [math.copysign(max(abs(a), sweep), a) for a in target]
            if len(wps) > 2:
                # A bend closer than 3/4 of a corridor width to its opening leaves no room to angle.
                target = [a if math.dist(p, q) >= 0.75 * cor.width else 0.0
                          for a, (p, q) in zip(target, ((wps[0], wps[1]), (wps[-1], wps[-2])))]
            # The first that keeps clear: both ends, then one end alone, at full, half and a
            # quarter of the target; an angled line can fold, bend within a half width of a
            # room (rooms close together: the run-outs overshoot), or leave its rise too
            # short a run between its flat run-outs (steeper than max_grade).
            angles = []
            for share in ENTRY_SHARES:
                for keep in ((1, 1), (1, 0), (0, 1)):
                    tried = [round(math.degrees(a * share * k), 2) for a, k in zip(target, keep)]
                    tried = [a if abs(a) >= ENTRY_MIN else 0.0 for a in tried]
                    if not any(tried):
                        continue
                    cor.entry = tried
                    line = entry_line(corridor_route(cor, by_id), cor.width / 2, ENTRY_RUN)
                    if line is None or not _line_clear(line, cor, rooms):
                        continue
                    # The run its rise slopes over: the inner edge of a bend (``line_run``,
                    # step 265), not the centre line, which is longer there.
                    carry = line_run(line, cor.width / 2)
                    if abs(cor.to_z - cor.from_z) <= carry * self.max_grade \
                            and _entry_clear(line, cor, every, by_id, taken):
                        angles = tried
                        break
                if angles:
                    break
            cor.entry = angles
            if angles:
                taken[cor.id] = _line_solids(line, cor)
        # A wider, shifted opening must keep a pier to the doors beside it.
        from types import SimpleNamespace
        from .geometry import _door_openings
        build = SimpleNamespace(rooms=rooms, corridors=every)

        def pier(room: RoomSpec) -> float:
            """The least wall between two doors on one of the room's walls."""
            least = math.inf
            for cuts in _door_openings(room, build).values():
                cuts = sorted(cuts)
                least = min([least] + [b[0] - a[1] for a, b in zip(cuts, cuts[1:])])
            return least

        for cor in corridors:
            if not cor.entry:
                continue
            for rid in (cor.from_room, cor.to_room):
                angled = pier(by_id[rid])
                if angled >= ENTRY_PIER:
                    continue
                kept, cor.entry = cor.entry, []
                if pier(by_id[rid]) <= angled:
                    cor.entry = kept        # as tight square: not the angle's doing
                else:
                    break

    # ------------------------------------------------------------------
    # Stacked builds (step 7): Job B in 3D
    # ------------------------------------------------------------------

    @staticmethod
    def _stack_for(result, rooms: List[RoomSpec]) -> Optional[_Stack]:
        """The build's ``_Stack`` when the engine gave rooms on more than one
        Level, else None (one Level is step 6's Job B, unchanged). The
        floor-to-floor height is the engine's, grown so the tallest room as
        themed still has the Slab over it, plus ``LEVEL_VARIATION``."""
        levels = result.levels
        if levels is None or len(set(levels)) < 2:
            return None
        from .topology.embed import SLAB
        lh = max(result.level_height or 0.0, max(r.height for r in rooms) + SLAB)
        return _Stack(list(levels), lh + LEVEL_VARIATION, LEVEL_VARIATION)

    def _storeys(self, rooms: List[RoomSpec]) -> Optional[list]:
        """Each room's ``embed.Storey`` at its Level's height (None unstacked)."""
        if self._stack is None:
            return None
        from .topology.embed import Storey
        st = self._stack
        if st.bases is not None:
            # Storeys of two heights (an intruder's own, step 217): a gap of one Slab
            # between two bases no longer leaves the floor variation room, so each
            # room's Storey is its band, floor to ceiling.
            h = st.variation / 2
            return [Storey(lv, st.base(k) - h, r.height + 2 * h)
                    for k, (lv, r) in enumerate(zip(st.levels, rooms))]
        return [Storey(lv, st.base(k), r.height)
                for k, (lv, r) in enumerate(zip(st.levels, rooms))]

    def _near_storeys(self, rooms: List[RoomSpec], part, links: int) -> None:
        """An intruding District's rooms past its host's Levels climb storeys of their
        own (step 217). An intruder (an intrusion zone's Threshold child side) on a
        Level its host District has stands at the host's floor height there, so a
        breach on that Level stays flat. A Level below all of the host's goes on from
        the host's lowest Level in storeys sized on the intruder's own tallest room, as
        the zone sizes its own (``_stack_for``); a Level above them first clears the
        host's rooms on its top Level, then climbs the intruder's storeys. So a goblin warren
        dug under a giant fortress sits a goblin storey under the giant hall it breaks
        into, not a giant's (seed 2033: rooms at -250 under a hall at 0, a stair link
        of 238 u). Its own Levels still shape it, and the host's rooms keep theirs. A
        Level between two of the host's is placed between their heights in step.
        Nothing on an unstacked build, a zone without an intrusion, or when no
        intruder's storey comes out shorter."""
        st = self._stack
        if st is None or part is None or links <= 1 or not part.thresholds:
            return
        from .topology.embed import SLAB
        assign, levels = part.assign, st.levels
        bases = [lv * st.level_height for lv in levels]
        done, changed = {0}, False
        pending = list(part.thresholds)
        while pending:
            ready = [t for t in pending if assign[t[0]] in done]
            if not ready:
                break
            for p, c in ready:
                pending.remove((p, c))
                host, d = assign[p], assign[c]
                done.add(d)
                mine = [k for k, r in enumerate(rooms) if assign[k] == d]
                lh = min(st.level_height,
                         max(rooms[k].height for k in mine) + SLAB + st.variation)
                at = {levels[k]: bases[k] for k, a in enumerate(assign) if a == host}
                lo, hi = min(at), max(at)
                # The first storey up clears the host's rooms on its top Level, so an
                # intruder room may still stand over one (the Slab and the variation
                # between them, as the zone's own storey keeps); a storey down need only
                # clear the intruder's own rooms.
                up = min(st.level_height, st.variation + SLAB + max(
                    rooms[k].height for k, a in enumerate(assign) if a == host and levels[k] == hi))
                for k in mine:
                    lv = levels[k]
                    if lv in at:
                        b = at[lv]
                    elif lv > hi:
                        b = at[hi] + up + (lv - hi - 1) * lh
                    elif lv < lo:
                        b = at[lo] - (lo - lv) * lh
                    else:
                        below = max(x for x in at if x < lv)
                        above = min(x for x in at if x > lv)
                        b = at[below] + (at[above] - at[below]) * (lv - below) / (above - below)
                    changed = changed or abs(b - bases[k]) > 1e-6
                    bases[k] = b
        if changed:
            self._stack = st._replace(bases=tuple(bases))

    def _own_storeys(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                     part) -> None:
        """An intruder's Levels that no link holds level with another District climb its
        own storeys (step 226, P-7-94), once its links stand. :meth:`_near_storeys` keeps
        an intruder on a Level its host also has at the host's height, so a breach there
        is flat; but where none is, a goblin warren on two giant Levels climbed a giant
        storey inside itself (raced graph dramatic 16 seed 2027: a 241 u stair breach
        between its upper room and the mine under it). Which Levels the breaches hold is
        known only after the seats and the breach pass, so it is judged here, on the
        links as they stand: an intruder's Level holds where one of its rooms on it has a
        link to another District's room on that Level. Its other Levels climb its own
        storeys (``_near_storeys``' size) from the nearest held one, up from the lowest
        and down from it, each Level's floors moved together. A Level moves only nearer
        the one it climbs from, and only where none of its rooms then comes within the
        Slab of another District's room that it overlaps in plan (with the separation's
        corridor gap) and cleared before: first a storey of its own, then one that clears
        the host's rooms on the Level it climbs from (as above the host's top Level),
        else it stays. Every link that changes is a stair, so no ramp's grade moves. The
        crossing and conflict passes judged the corridors on the floors as they were, so a
        District's move stands only where no corridor of its moved rooms then has a third
        room in its way and neither pass would change the graph (:meth:`_links_sound`):
        raced graph dramatic 24 seed 2022's stair breach to a sanctum room brought a
        Level down would have run through a room under it.
        Nothing on an unstacked build or without an intrusion; Districts in Threshold
        order, so an intruder's own intruder reads its moved floors."""
        st = self._stack
        if st is None or not part.thresholds:
            return
        from .topology.embed import SLAB, Storey, may_overlap_in_plan
        assign, levels = part.assign, st.levels
        bases = [st.base(k) - st.offset for k in range(len(rooms))]
        h = st.variation / 2
        gap = self.corridor_width + 1.0
        sound = None

        def band(k: int, base: float):
            return Storey(levels[k], base - h, rooms[k].height + 2 * h)

        def meets(a: RoomSpec, b: RoomSpec) -> bool:
            return (abs(a.center_x - b.center_x) < (a.width + b.width) / 2 + gap
                    and abs(a.center_y - b.center_y) < (a.depth + b.depth) / 2 + gap)

        for p, c in part.thresholds:
            host, d = assign[p], assign[c]
            mine = [k for k in range(len(rooms)) if assign[k] == d]
            others = [m for m in range(len(rooms)) if assign[m] != d]
            held = {levels[i] for e in edges for i, j in (e, e[::-1])
                    if assign[i] == d and assign[j] != d and levels[i] == levels[j]}
            if not held:
                continue
            lh = min(st.level_height,
                     max(rooms[k].height for k in mine) + SLAB + st.variation)
            now = {levels[k]: bases[k] for k in mine}

            def clear(lv: int, b: float) -> bool:
                for k in (k for k in mine if levels[k] == lv):
                    was, then = band(k, now[lv]), band(k, b)
                    for m in others:
                        if levels[m] == lv or not meets(rooms[k], rooms[m]):
                            continue
                        there = band(m, bases[m])
                        if may_overlap_in_plan(was, there) and not may_overlap_in_plan(then, there):
                            return False
                return True

            def tallest(lv: int) -> float:
                return max((rooms[m].height for m in range(len(rooms))
                            if assign[m] == host and levels[m] == lv), default=0.0)

            new = dict(now)
            own = sorted(now)
            for lv in (x for x in own if x > min(held) and x not in held):
                prev = max(x for x in own if x < lv)
                for b in (new[prev] + (lv - prev) * lh,
                          new[prev] + max(lh, min(st.level_height,
                                                  st.variation + SLAB + tallest(prev)))
                          + (lv - prev - 1) * lh):
                    if b < now[lv] - 1e-6 and clear(lv, b):
                        new[lv] = b
                        break
            for lv in (x for x in reversed(own) if x < min(held)):
                nxt = min(x for x in own if x > lv)
                b = new[nxt] - (nxt - lv) * lh
                if b > now[lv] + 1e-6 and clear(lv, b):
                    new[lv] = b
            dz = {k: new[levels[k]] - now[levels[k]] for k in mine
                  if abs(new[levels[k]] - now[levels[k]]) > 1e-6}
            if not dz:
                continue
            if sound is None:
                sound = self._links_sound(rooms, edges)
            before = self._stack
            for k, z in dz.items():
                rooms[k].floor_z += z
                bases[k] += z
            self._stack = st._replace(bases=tuple(bases))
            after = self._links_sound(rooms, edges, set(dz), sound)
            if after is not None:
                # The move stands as the conflict pass leaves it: a stair it moved to
                # another route off a corridor the new floors put in its way keeps that
                # route (step 231), as the settle passes after a relax keep theirs.
                sound = after
                self._stair_route = dict(after[3])
                self._detours = dict(after[4])     # and a link it moved to a detour (S-413)
            else:
                # A corridor the move touches would now cross a room or another
                # corridor: the passes that judged them ran on the floors as they were.
                for k, z in dz.items():
                    rooms[k].floor_z -= z
                    bases[k] -= z
                self._stack = before
        self._shapes = {}

    def _links_sound(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                     moved: Optional[set] = None, was=None):
        """What :meth:`_own_storeys` keeps of the corridors as judged (step 226): which
        edges' planned shapes no third room blocks, whether the crossing and conflict
        passes would change the graph, both judged on copies (nothing kept), and the stair
        routes those passes leave (step 231: a pass that finds two corridors clashing moves
        a stair to another clear route before it touches the graph, so "the graph stays"
        holds only with those routes; seed 2016's kobold Level brought down put a giant
        breach's pit on the far wall's door of the warren's own pit, its walls across the
        warren's floor). Each pass's change is the graph it would leave (None where it
        leaves the graph as it is, ``"split"`` where it could not settle a clash: a
        ``DistrictSplitError``). With *moved* (rooms whose floors moved) and *was* (this,
        before they did): None where an edge of a moved room is now blocked that wasn't, or
        either pass would now change the graph otherwise than it would before (step 232,
        P-7-102: a change already pending before the move no longer hides a new one); else
        the state now."""
        hung = getattr(self, "_hung", None)
        keep = (dict(self._stair_route), dict(self._detours), list(self.warnings),
                None if hung is None else list(hung))
        self._shapes = {}
        clear = {(i, j) for i, j in edges if self._shape(rooms, i, j).blocked is None}
        def graph(es: list):
            return frozenset(frozenset(e) for e in es)

        try:
            xs, cs = list(edges), list(edges)
            crosses = graph(xs) if self._resolve_crossings(rooms, xs) else None
            clashes = graph(cs) if self._resolve_conflicts(rooms, cs) else None
        except DistrictSplitError:
            crosses = clashes = "split"
        routes, ways = dict(self._stair_route), dict(self._detours)
        self._stair_route, self._detours, self.warnings = keep[0], keep[1], keep[2]
        self._hung = keep[3]
        self._shapes = {}
        now = (clear, crosses, clashes, routes, ways)
        if was is None:
            return now
        lost = any(e in was[0] and e not in clear for e in edges
                   if e[0] in moved or e[1] in moved)
        if lost or (crosses is not None and crosses != was[1]) or (
                clashes is not None and clashes != was[2]):
            return None
        return now

    def _is_stair(self, i: int, j: int) -> bool:
        return self._stack is not None and self._stack.levels[i] != self._stack.levels[j]

    def _edge_cap(self, rooms: List[RoomSpec], i: int, m: int) -> float:
        """How far apart the floors of an edge's two rooms may be: its ramp's
        run times ``max_grade``. A stair edge (across Levels) is carried by a
        planned stair at the stair grade (RISER_CAP / TREAD_DEPTH), which
        folds into a Switchback when its leg is short, so any rise its Levels
        ask for fits: its band is unbounded and each room keeps to its own
        Level's band instead (``_Stack.band``). A throat (cave clumps task 3)
        keeps its two rooms level: its 12 u run is too short a ramp to read as
        one room opening into the next."""
        if self._is_stair(i, m):
            return float("inf")
        if self._throats and frozenset((rooms[i].id, rooms[m].id)) in self._throats:
            return 0.0
        return self._elevation_run(rooms[i], rooms[m]) * self.max_grade

    def _assign_stacked_elevation(self, rooms: List[RoomSpec],
                                  edges: List[Tuple[int, int]], entrance: int,
                                  relations: Optional[Dict[Tuple[int, int], str]],
                                  elevation: bool, themed: bool) -> None:
        """Floors of a stacked build: Level x level height, plus a variation
        inside ``_Stack.band`` (the semantic sink/raise, then step 6's random
        rises over the edges within a Level, capped by the run as there). A
        stair edge passes its room's variation on unchanged. Then the relax
        pass, which keeps every room in its band."""
        from collections import defaultdict, deque
        st = self._stack
        half = st.variation / 2
        adj = defaultdict(list)
        for i, j in edges:
            adj[i].append(j)
            adj[j].append(i)
        delta = [min(max(r.floor_z, -half), half) for r in rooms]

        def fold(z: float, lo: float, hi: float) -> float:
            # z reflected back into [lo, hi] at its ends, as often as it takes.
            span = hi - lo
            if span <= 0.0:
                return (lo + hi) / 2
            t = (z - lo) % (2 * span)
            return lo + (t if t <= span else 2 * span - t)

        if elevation:
            # The sink/raise rides on the walk as a bias, as in
            # ``_assign_elevation`` (S-116): the walk carries the unbiased
            # variation, each ``any`` room adds its own bias within the cap.
            # A stair edge's ``above`` / ``below`` is the Levels' to keep, so
            # a room reached up or down a stair takes its bias too (S-124),
            # unless an ``above`` / ``below`` within its own Level ties its
            # floor. ``level`` partners share one floor, so they share one
            # bias (S-128, P-2-45): the group's strongest sink or raise. The
            # first partner reached carries it like any free room (within
            # the band, and the grade cap off a ramp); the rest, however
            # reached, take its floor and walk. The entrance's group takes
            # its bias at the entrance (S-134, P-2-54), which stays the Z
            # reference wherever its floor sits: the walk starts from 0.
            bias = list(delta)
            own = list(delta)
            group = list(range(len(rooms)))

            def root(k: int) -> int:
                while group[k] != k:
                    group[k] = group[group[k]]
                    k = group[k]
                return k

            for (i, j), rel in (relations or {}).items():
                if rel == "level" and not self._is_stair(i, j):
                    group[root(i)] = root(j)
            members = defaultdict(list)
            for k in range(len(rooms)):
                members[root(k)].append(k)
            for ks in members.values():
                strongest = max((bias[k] for k in ks), key=abs)
                for k in ks:
                    bias[k] = strongest
            # The rng draws are unchanged.
            placed = {}
            if len(members[root(entrance)]) > 1:
                delta[entrance] = bias[entrance]
                placed[root(entrance)] = (delta[entrance], 0.0)
            tied = {k for (i, j), rel in (relations or {}).items()
                    if rel != "level" and not self._is_stair(i, j) for k in (i, j)}
            walk = {entrance: 0.0}
            visited = {entrance}
            q = deque([entrance])
            # A group is entered where its reaching edges best allow its bias
            # (S-134, P-2-54): a ramp ``any`` edge into it waits while another
            # member is still unreached, so a stair into the group (its full
            # bias) places it first, and a waiting member takes its floor.
            # With only waiting edges left, the group enters over its longest
            # ramp. The rule doesn't read the bias, so a build with its sinks
            # zeroed walks the same tree and draws the same rises.
            waiting = []

            def waits(cur: int, nxt: int) -> bool:
                g = root(nxt)
                return (len(members[g]) > 1 and g not in placed
                        and not self._is_stair(cur, nxt)
                        and self._relation(relations, cur, nxt) == "any"
                        and any(m != nxt and m not in visited for m in members[g]))

            def reach(cur: int, nxt: int) -> None:
                visited.add(nxt)
                rel = self._relation(relations, cur, nxt)
                free = rel == "any" or (self._is_stair(cur, nxt) and nxt not in tied)
                z = walk[cur] if free else delta[cur]
                if not self._is_stair(cur, nxt) and rel != "level" and (
                        rel != "any" or self.rng.random() < self.elevation_chance):
                    rise = self.rng.uniform(self.step_rise_min, self.step_rise_max)
                    if self._room_race is not None:
                        rise *= self._rise_scale(rooms[cur], rooms[nxt])
                    rise = min(rise, self._elevation_run(rooms[cur], rooms[nxt])
                               * self.max_grade)
                    if rise >= 1.0:
                        z += rise * self.rng.choice([1, -1])
                if free:
                    # The unbiased floor folds back into the band at its
                    # edges (S-124, P-2-37) rather than piling on them (a
                    # 20-80 u rise overshoots a 28 u band), so a sink or
                    # raise mostly has room inside the band.
                    z = fold(z, -half, half)
                    walk[nxt] = z
                    z += bias[nxt]
                    if not self._is_stair(cur, nxt):
                        cap = self._edge_cap(rooms, cur, nxt)
                        z = min(max(z, delta[cur] - cap), delta[cur] + cap)
                else:
                    walk[nxt] = z - own[nxt]
                g = root(nxt)
                if g in placed:
                    z, walk[nxt] = placed[g]
                delta[nxt] = min(max(z, -half), half)
                if len(members[g]) > 1:
                    placed.setdefault(g, (delta[nxt], walk[nxt]))
                q.append(nxt)

            while True:
                while q:
                    cur = q.popleft()
                    for nxt in adj[cur]:
                        if nxt in visited:
                            continue
                        if waits(cur, nxt):
                            waiting.append((cur, nxt))
                            continue
                        reach(cur, nxt)
                waiting = [(c, n) for c, n in waiting if n not in visited]
                if not waiting:
                    break
                # A member of a group placed meanwhile first, in order; else
                # the longest waiting ramp.
                ready = [e for e in waiting if root(e[1]) in placed]
                e = ready[0] if ready else max(
                    waiting, key=lambda e: self._edge_cap(rooms, *e))
                waiting.remove(e)
                reach(*e)
        for k, r in enumerate(rooms):
            r.floor_z = st.base(k) + delta[k]
        if elevation or themed:
            self._relax_elevation(rooms, adj, entrance)

    def _mark_bridges(self, corridors: List[CorridorSpec], rooms: List[RoomSpec],
                      edges: List[Tuple[int, int]]) -> None:
        """Step 7 task 11: a corridor within a Level that passes over a room
        on a lower Level becomes a Bridge over it (``CorridorSpec.bridge``)
        wherever ``geometry.bridge_layout`` can place one: the deck stays
        where the corridor already runs (the Slab over the lower ceiling, so
        the crossing split and the conflict pass left it alone), and the
        lower room's ceiling opens in a slot under it. The slot's shaft
        (the slot, from the lower ceiling to the corridor's ceiling) must be
        clear of every other room, every other corridor and every other
        Bridge's shaft; one Bridge per lower room. Corridors and rooms keep
        their routes, floors and sizes, so nothing else moves, and a build
        with no such corridor is unchanged. No rng draws."""
        levels = self._stack.levels
        by_id = {r.id: r for r in rooms}
        shafts: List[Tuple[Tuple[float, float, float, float], float, float]] = []
        bridged = set()
        for k, (i, j) in enumerate(edges):
            if levels[i] != levels[j]:
                continue
            cor = corridors[k]
            for m, hall in enumerate(rooms):
                if levels[m] >= levels[i] or m in bridged:
                    continue
                for cand in (dataclasses.replace(cor, bridge=hall.id),
                             self._straight_cor(rooms, edges, k, cor, hall)):
                    bl = cand and bridge_layout(cand, by_id)
                    if not bl:
                        continue
                    # Every layout (task 10: a spring layout's door 2 u into a breach's
                    # slot, seed 1773177717), not only a jittered one's (winding task 10).
                    if self._slot_meets_door(bl.slot, hall, corridors, k):
                        continue
                    shaft = (bl.slot, bl.ceiling, bl.top)
                    if self._shaft_clear(rooms, edges, k, m, shaft, shafts):
                        for f in ("from_x", "from_y", "to_x", "to_y", "bridge"):
                            setattr(cor, f, getattr(cand, f))
                        self._shapes[(i, j)] = self._make_shape(rooms, i, j, cor)
                        bridged.add(m)
                        shafts.append(shaft)
                        break
                if cor.bridge:
                    break

    def _straight_cor(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                      k: int, cor: CorridorSpec, hall: RoomSpec
                      ) -> Optional[CorridorSpec]:
        """Corridor ``k`` as a Bridge over ``hall`` on one straight leg: both
        doors on the same cross line, inside both rooms' facing walls (and as
        near the hall's middle as they allow), so the deck needn't turn. None
        when the walls share too little, when it is the route already, or
        when the new route meets a room or another corridor (the planned
        pieces, with the Slab between)."""
        if cor.side:
            return None                  # a detour (step 150) keeps its U-route
        i, j = edges[k]
        a, b = rooms[i], rooms[j]
        hw = cor.width / 2
        along_x = self._exit_axis_x(a, b)
        (ax0, ay0, _), (ax1, ay1, _) = a.bounds
        (bx0, by0, _), (bx1, by1, _) = b.bounds
        lo, hi = (max(ay0, by0), min(ay1, by1)) if along_x else (max(ax0, bx0), min(ax1, bx1))
        lo, hi = lo + 2 * hw, hi - 2 * hw
        if hi < lo:
            return None
        mid = hall.center_y if along_x else hall.center_x
        c = min(hi, max(lo, mid))
        if along_x:
            if abs(cor.from_y - c) < 1e-6 and abs(cor.to_y - c) < 1e-6:
                return None
            new = dataclasses.replace(cor, from_y=c, to_y=c, bridge=hall.id)
        else:
            if abs(cor.from_x - c) < 1e-6 and abs(cor.to_x - c) < 1e-6:
                return None
            new = dataclasses.replace(cor, from_x=c, to_x=c, bridge=hall.id)
        # The rise was capped on the route the corridor had (step 260: warren graph dramatic
        # 20, seed 8, corr_19 straightened off a U-route, 11.6 u over a 19 u run): the straight
        # one must carry it too.
        if abs(new.to_z - new.from_z) > slope_run(corridor_route(new, {r.id: r for r in rooms}),
                                                  new.width) * self.max_grade + 1e-6:
            return None
        shape = self._make_shape(rooms, i, j, new)
        if shape.blocked is not None:
            return None
        # Every other corridor, those leaving i or j too: moving the doors can
        # put one into a door already on that wall (seed 432395022, Winding 2:
        # room_6-room_2 straightened onto room_2's west-wall stair door, the
        # two openings 14 u apart at 18 u wide, an open seam). As
        # ``_clash_3d``, a stub pinned to a shared room may share it.
        for q, e in enumerate(edges):
            if q == k:
                continue
            shared = set(e) & {i, j}
            other = self._shape(rooms, *e)
            if self._pieces_clash(shape.pieces, other.pieces, shared):
                return None
            if any(self._doors_clash(new, other.cor, rooms[m]) for m in shared):
                return None
        return new

    @classmethod
    def _slot_meets_door(cls, slot, hall: RoomSpec, corridors: List[CorridorSpec],
                         k: int) -> bool:
        """Does a Bridge's ``slot`` in ``hall`` overlap the piece of a door's corridor inside
        ``hall`` (from the wall to ``_wall_point``'s inset)? The slot is a Throat of the
        hall's floor, and that piece's side walls would stand in it (winding control task 10:
        seed 2071938654, Winding 2, room_5's straight west door 2 u into corr_8's slot, "wall
        across throat"). ``_shaft_clear`` reads the shaft only from the hall's ceiling up."""
        (x0, y0, _), (x1, y1, _) = hall.bounds
        inset = 2.0                      # _wall_point's inset
        for q, other in enumerate(corridors):
            if q == k:
                continue
            at = cls._door_on_wall(other, hall)
            if at is None:
                continue
            wall, c = at
            hw = other.width / 2
            piece = {"W": (x0, c - hw, x0 + inset, c + hw), "E": (x1 - inset, c - hw, x1, c + hw),
                     "S": (c - hw, y0, c + hw, y0 + inset), "N": (c - hw, y1 - inset, c + hw, y1)}[wall]
            if (min(slot[2], piece[2]) - max(slot[0], piece[0]) > _TOUCH
                    and min(slot[3], piece[3]) - max(slot[1], piece[1]) > _TOUCH):
                return True
        return False

    @staticmethod
    def _pieces_clash(pa, pb, shared) -> bool:
        """Do two corridors' planned pieces overlap without the Slab between?
        A piece pinned to a room both corridors leave (``shared``) may meet
        the other's piece pinned there: they share that doorway's stub."""
        from .topology.embed import SLAB

        def cells(r):
            return (math.floor(r[0] / CONFLICT_CELL), math.floor(r[1] / CONFLICT_CELL),
                    math.floor((r[2] - _TOUCH) / CONFLICT_CELL), math.floor((r[3] - _TOUCH) / CONFLICT_CELL))

        for (ra, za0, za1, ka) in pa:
            for (rb, zb0, zb1, kb) in pb:
                if ka is not None and ka == kb and ka in shared:
                    continue
                if not (zb0 - za1 < SLAB and za0 - zb1 < SLAB):
                    continue
                if (min(ra[2], rb[2]) - max(ra[0], rb[0]) > _TOUCH
                        and min(ra[3], rb[3]) - max(ra[1], rb[1]) > _TOUCH):
                    return True
                if not shared:
                    # The gate compares two corridors sharing no room cell by cell on its
                    # CONFLICT_CELL grid, so pieces apart in plan but on one cell clash too.
                    a, b = cells(ra), cells(rb)
                    if a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]:
                        return True
        return False

    @staticmethod
    def _door_on_wall(cor: CorridorSpec, room: RoomSpec):
        """``(wall, along)``: the wall of ``room`` that ``cor``'s door is on
        (N, S, E or W) and the door's centre along it; None when ``cor``
        doesn't leave ``room`` or its door isn't on a wall line."""
        if cor.from_room == room.id:
            x, y = cor.from_x, cor.from_y
        elif cor.to_room == room.id:
            x, y = cor.to_x, cor.to_y
        else:
            return None
        inset, tol = 2.0, 0.5            # _wall_point's inset
        hx, hy = room.width / 2 - inset, room.depth / 2 - inset
        if abs(x - (room.center_x + hx)) < tol:
            return "E", y
        if abs(x - (room.center_x - hx)) < tol:
            return "W", y
        if abs(y - (room.center_y + hy)) < tol:
            return "N", x
        if abs(y - (room.center_y - hy)) < tol:
            return "S", x
        return None

    @classmethod
    def _doors_clash(cls, a: CorridorSpec, b: CorridorSpec, room: RoomSpec) -> bool:
        """Do ``a``'s and ``b``'s doors on one wall of ``room`` overlap, or
        stand closer than a pier of ``U_DOOR_MARGIN`` between them? Two doors
        at one point share the opening (facing corridors out of one wall)."""
        da, db = cls._door_on_wall(a, room), cls._door_on_wall(b, room)
        if da is None or db is None or da[0] != db[0]:
            return False
        gap = abs(da[1] - db[1])
        return 1e-6 < gap < (a.width + b.width) / 2 + U_DOOR_MARGIN

    def _shaft_clear(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                     k: int, m: int, shaft, shafts) -> bool:
        """Is a Bridge's shaft (``(slot, zlo, zhi)``) for corridor ``k`` over
        room ``m`` clear of every other room, every other corridor's planned
        pieces and the ``shafts`` already kept? Touching is clear."""
        (x0, y0, x1, y1), zlo, zhi = shaft
        tol = 1e-6

        def hits(rect, z0, z1) -> bool:
            return (min(x1, rect[2]) - max(x0, rect[0]) > _TOUCH
                    and min(y1, rect[3]) - max(y0, rect[1]) > _TOUCH
                    and z0 < zhi - tol and zlo < z1 - tol)

        for q, r in enumerate(rooms):
            if q == m:
                continue
            (rx0, ry0, _), (rx1, ry1, _) = r.bounds
            if hits((rx0, ry0, rx1, ry1), r.floor_z, r.floor_z + r.height):
                return False
        for q, e in enumerate(edges):
            if q == k:
                continue
            for rect, z0, z1, _pin in self._shape(rooms, *e).pieces:
                if hits(rect, z0, z1):
                    return False
        return not any(hits(rect, z0, z1) for rect, z0, z1 in shafts)

    @staticmethod
    def _z_clear(zlo: float, zhi: float, room: RoomSpec) -> bool:
        """Is a corridor tube from ``zlo`` (its lowest floor) to ``zhi`` (its
        highest ceiling) over or under ``room`` with the Slab between?"""
        from .topology.embed import SLAB
        return (zlo >= room.floor_z + room.height + SLAB - 1e-6
                or zhi + SLAB <= room.floor_z + 1e-6)

    def _facing_cor(self, a: RoomSpec, b: RoomSpec, steps: int) -> CorridorSpec:
        """The step 6 corridor between the facing walls of *a* and *b*."""
        fx, fy = self._wall_point(a, b)
        tx, ty = self._wall_point(b, a)
        width, height = self._corridor_dims(a, b)
        return CorridorSpec(id="", from_x=fx, from_y=fy, to_x=tx, to_y=ty,
                            from_z=a.floor_z, to_z=b.floor_z,
                            width=width, height=height,
                            steps=steps, from_room=a.id, to_room=b.id,
                            pit=steps == AUTO_STAIRS and self._dug(a, b))

    def _u_cor(self, a: RoomSpec, b: RoomSpec, side: str, a_at: float = -1.0,
               b_at: float = 1.0) -> Optional[CorridorSpec]:
        """A stair on a U-route out of the walls of *a* and *b* facing *side*.
        ``a_at`` and ``b_at`` place each door along its wall, -1 to 1 in the
        direction from a to b: a's -1 and b's 1 are the ends away from the
        other room (the middle leg then runs the length of both), a's 1 and
        b's -1 the ends toward it (the middle leg stays clear of a corridor
        leaving the far part of that wall). None when a wall can't hold the
        door or the middle leg is too short to fold a Switchback."""
        width, height = self._corridor_dims(a, b)
        hw = width / 2
        inset = 2.0                      # as _wall_point
        exit_x = side in ("E", "W")
        sign = 1.0 if side in ("N", "E") else -1.0

        def wall(r: RoomSpec) -> float:
            if exit_x:
                return r.center_x + sign * (r.width / 2 - inset)
            return r.center_y + sign * (r.depth / 2 - inset)

        ta, tb = (a.center_y, b.center_y) if exit_x else (a.center_x, b.center_x)
        ha, hb = (a.depth / 2, b.depth / 2) if exit_x else (a.width / 2, b.width / 2)
        # A jittered layout keeps its stair doors U_CORNER_MARGIN off the wall's end.
        margin = U_CORNER_MARGIN if self._straight_doors else U_DOOR_MARGIN
        # ... and a door keeps a share of its wall to the corner (step 391).
        reach_a = ha - hw - corner_margin(2 * ha, margin)
        reach_b = hb - hw - corner_margin(2 * hb, margin)
        if reach_a < 0 or reach_b < 0:
            return None
        sgn = 1.0 if tb >= ta else -1.0
        da = ta + sgn * reach_a * a_at
        db = tb + sgn * reach_b * b_at
        if abs(db - da) < 2 * hw + 2 * MIN_LANE:
            return None
        (fx, fy), (tx, ty) = (((wall(a), da), (wall(b), db)) if exit_x
                              else ((da, wall(a)), (db, wall(b))))
        return CorridorSpec(id="", from_x=fx, from_y=fy, to_x=tx, to_y=ty,
                            from_z=a.floor_z, to_z=b.floor_z,
                            width=width, height=height,
                            steps=AUTO_STAIRS, from_room=a.id, to_room=b.id,
                            side=side, pit=self._dug(a, b))

    def _dug(self, a: RoomSpec, b: RoomSpec) -> bool:
        """Is a climb between *a* and *b* a pit ramp (step 218)? Where either room's
        race digs (``geometry.digs``): a digging District's own climbs and its
        breaches."""
        return digs(self._race_of(a)) or digs(self._race_of(b))

    def _stair_candidates(self, rooms: List[RoomSpec], i: int, j: int
                          ) -> List[CorridorSpec]:
        """The ways a stair between rooms i and j (on different Levels) may
        go, in the order tried: between their facing walls when the rooms
        stand a corridor apart on that axis (as separation leaves two rooms
        on one Level), then U-routes on the four sides, the two across the
        pair's offset first (the longest middle legs), each with its doors at
        the far ends of the walls, then the near end of one or both, then
        along the walls (``U_DOOR_STOPS``), so a stair the ends can't place
        still has a way past a room's corner or a corridor beside it.

        Memoised on everything it reads (step 379): the two rooms' ids, boxes, floors
        and Room_Types, their races (or none) and the pass's door and corridor settings.
        The seat's counts clear the shapes before each count (:meth:`_seat_intruder`),
        and each count's :meth:`_shape` tried a stair's hundred-odd U-routes again."""
        a, b = rooms[i], rooms[j]
        key = (i, j, self._straight_doors, self._bearing_doors, self._room_race is None,
               self.corridor_width, self.corridor_height) + tuple(
            (r.id, r.center_x, r.center_y, r.width, r.depth, r.floor_z, r.semantic_type,
             self._race_of(r)) for r in (a, b))
        hit = self._cand_memo.get(key)
        if hit is not None:
            return list(hit)
        out = self._plan_candidates(a, b)
        self._cand_memo[key] = tuple(out)
        return out

    def _plan_candidates(self, a: RoomSpec, b: RoomSpec) -> List[CorridorSpec]:
        """:meth:`_stair_candidates`, unmemoised."""
        out = []
        ex = self._exit_axis_x(a, b)
        sep = (abs(b.center_x - a.center_x) - (a.width + b.width) / 2 if ex
               else abs(b.center_y - a.center_y) - (a.depth + b.depth) / 2)
        if sep >= self._cw(a, b):
            out.append(self._facing_cor(a, b, AUTO_STAIRS))
        across_x = abs(b.center_x - a.center_x) >= abs(b.center_y - a.center_y)
        sides = ("N", "S", "E", "W") if across_x else ("E", "W", "N", "S")
        ends = [(-1.0, 1.0), (1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)]
        along = [(p, q) for p in U_DOOR_STOPS for q in U_DOOR_STOPS
                 if abs(p) != 1.0 or abs(q) != 1.0]
        for a_at, b_at in ends + along:
            for side in sides:
                cor = self._u_cor(a, b, side, a_at, b_at)
                if cor is not None:
                    out.append(cor)
        return out

    def _make_shape(self, rooms: List[RoomSpec], i: int, j: int,
                    cor: CorridorSpec) -> _Shape:
        """``cor``'s planned floor as pieces, and the first room it passes
        through without the Slab's clearance. A stair is judged against its
        own two rooms too (only its end stubs may enter them, through their
        doors); a corridor within a Level only against third rooms, as
        ``_crossed_room``. A stair the builder can't fold (``cramped``) is
        blocked by its own first room.

        Memoised on everything it reads (step 154): the rooms' boxes in order, the two
        indices and the corridor's route fields. The breach judge (:meth:`_judged_links`)
        runs the conflict pass once per candidate, and each run's :meth:`_reroute_stair`
        re-planned every route of the same stairs on the same rooms."""
        key = (i, j, cor.from_x, cor.from_y, cor.to_x, cor.to_y, cor.from_z, cor.to_z,
               cor.width, cor.height, cor.steps, cor.from_room, cor.to_room, cor.side,
               tuple(cor.entry), cor.shaft, cor.pit,
               tuple((r.id, r.center_x, r.center_y, r.floor_z, r.width, r.depth, r.height)
                     for r in rooms))
        hit = self._shape_memo.get(key)
        if hit is not None:
            return hit._replace(cor=cor)
        shape = self._plan_shape(rooms, i, j, cor)
        self._shape_memo[key] = shape
        return shape

    def _plan_shape(self, rooms: List[RoomSpec], i: int, j: int,
                    cor: CorridorSpec) -> _Shape:
        """:meth:`_make_shape`, unmemoised."""
        by_id = {r.id: r for r in rooms}
        route = corridor_route(cor, by_id)
        wps = list(route.waypoints)
        n = len(wps) - 1
        zs, _carry = MeshBuilder._waypoint_zs(
            wps, None if route.carry < 0 else route.carry, cor.from_z, cor.to_z)
        hw, H = cor.width / 2, cor.height
        z_kind = route.kind == "z"
        pieces = []
        for k in range(n):
            (x0, y0), (x1, y1) = wps[k], wps[k + 1]
            pin = (i if k == 0 else j if k == n - 1 else None) if z_kind else None
            pieces.append(((min(x0, x1) - hw, min(y0, y1) - hw,
                            max(x0, x1) + hw, max(y0, y1) + hw),
                           min(zs[k], zs[k + 1]), max(zs[k], zs[k + 1]) + H, pin))
        for w in range(1, n):
            cx, cy = wps[w]
            pin = (i if w == 1 else j if w == n - 1 else None) if z_kind else None
            pieces.append(((cx - hw, cy - hw, cx + hw, cy + hw), zs[w], zs[w] + H, pin))
        stair = cor.steps < 0
        well = -1                                    # the stairwell's piece
        narrow = False
        if stair:
            # Its stairwell is all a shape reads of the stair: a pit ramp's square,
            # its sections undrawn (step 376).
            lay = stair_layout(cor, by_id, bounds=True)
            if lay is None or lay.cramped:
                return _Shape(cor, route, pieces, i)
            narrow = lay.narrow
            if lay.stairwell is not None:
                # A stairwell over its own route's other legs (each fold of the stair's
                # sides met a leg and no spiral fitted, ``stair_layout``): the leg runs
                # over or under the flights, no headroom on the gate. Blocked by its own
                # first room, as a cramped stair (step 130: three intrusion builds' Z
                # routes, a jog too short to fold beside clear of the legs either end). A
                # touch under ``LEG_TOUCH`` aside, as a spiral's square keeps off its legs.
                if any(_overlap_depth(lay.stairwell, pieces[k][0]) > LEG_TOUCH
                       for k in range(n) if k != lay.carry):
                    return _Shape(cor, route, pieces, i, narrow)
                well = len(pieces)
                pieces.append((lay.stairwell, min(cor.from_z, cor.to_z),
                               max(cor.from_z, cor.to_z) + H, None))
        blocked = None
        for k, r in enumerate(rooms):
            own = k in (i, j)
            if own and not stair:
                continue
            rx0, ry0 = r.center_x - r.width / 2, r.center_y - r.depth / 2
            rx1, ry1 = r.center_x + r.width / 2, r.center_y + r.depth / 2
            # A third room's band: the lowest floor and highest top of the legs over it.
            band = [math.inf, -math.inf]
            for p, ((x0, y0, x1, y1), zlo, zhi, _pin) in enumerate(pieces):
                if own and ((k == i and p == 0) or (k == j and p == n - 1)):
                    continue
                ox, oy = min(x1, rx1) - max(x0, rx0), min(y1, ry1) - max(y0, ry0)
                if not own and p < n and ox > _TOUCH and oy > _TOUCH:
                    band = [min(band[0], zlo), max(band[1], zhi)]
                # A stairwell keeps ``_ROOM_TOUCH`` off its own rooms' walls too: one
                # 0.007 u off its room's wall left its side walls an open seam in that
                # room (step 130: cave dramatic 30 rooms seed 17, corr_20 by room_10).
                gap = _TOUCH if own and p != well else -_ROOM_TOUCH
                if ox > gap and oy > gap and not self._z_clear(zlo, zhi, r):
                    blocked = k
                    break
                # Nor does a stairwell stand a hair off a room's wall line above or
                # below it (step 140: cave dramatic 30 rooms seed 17, corr_17's 0.046 u
                # under room_9's): it keeps ``_ROOM_TOUCH`` off or meets it outright.
                if p == well and ((-_ROOM_TOUCH < ox <= 1e-6 and oy > 0)
                                  or (-_ROOM_TOUCH < oy <= 1e-6 and ox > 0)):
                    blocked = k
                    break
            if (blocked is None and band[0] <= band[1] and not self._z_clear(*band, r)
                    and _centre_span(wps, r) > hw):
                # Legs over and under a room the centreline cuts through, each clear alone:
                # the gate judges the band of all the legs over such a room
                # (``analyzer.traverse.stacked_rooms``), so the route must clear that whole
                # band (hall length step 30, task 8: cave graph dramatic 18 at Hall length
                # 0.5, seed 1068169087, corr_10's U-route over room_11 at 116 and under it
                # at -190).
                blocked = k
            if blocked is not None:
                break
        return _Shape(cor, route, pieces, blocked, narrow)

    def _shape(self, rooms: List[RoomSpec], i: int, j: int) -> _Shape:
        """Edge i-j's planned corridor on a stacked build (cached until the
        floors move). Within a Level it is step 6's facing-wall corridor; an
        edge across Levels is a planned stair on the first candidate route
        (``_stair_candidates``) that is clear of every room, its Switchback's
        stairwell included, and lanes as wide as stock's where a route has them
        (step 140: else a clear one of narrower lanes), else the first one only
        a third room blocks (the crossing split can route round that room),
        else the first."""
        key = (i, j)
        if key in self._shapes:
            return self._shapes[key]
        a, b = rooms[i], rooms[j]
        if not self._is_stair(i, j):
            shape = self._make_shape(rooms, i, j, self._detour_cor(a, b)
                                     or self._facing_cor(a, b, 0))
        else:
            cands = self._stair_candidates(rooms, i, j)
            order = list(range(len(cands)))
            fits = self._route_fits(rooms, i, j)
            pick = self._stair_route.get(key)
            picked = None                   # a reroute's pick stands, narrow or not
            held = self._stair_cap(rooms, i, j)
            if pick is not None and pick < len(cands):
                first = self._make_shape(rooms, i, j, cands[pick])
                # A breach stair's pick stands within its climb's cap on the floors as
                # they stand (step 282): a climb the floors shrank asks a shorter route.
                if first.blocked is None and (held is None or _route_len(first) <= held + 1e-6):
                    picked = first
                    order.insert(0, order.pop(pick))
            # Planned in order and only as far as the first pick (step 190): the first
            # route inside the Envelope, clear and of stock's lanes (or the reroute's
            # pick) is the one the pools below would take, so the rest go unplanned.
            # A stair's routes are judged by the wide seat at every place it tries.
            # A digging race's climb (step 218) takes the first such route that holds its
            # pit ramp; where none does, the first as before (a built stair).
            dug = bool(cands) and cands[0].pit and picked is None
            by_id = {r.id: r for r in rooms} if dug else None
            shapes = []
            for n in order:
                s = picked if picked is not None and n == pick else self._make_shape(
                    rooms, i, j, cands[n])
                shapes.append(s)
                if (s.blocked is None and (not s.narrow or s is picked)
                        and self._in_envelope(s) and (s is picked or fits(s))
                        and (not dug or stair_layout(s.cor, by_id, bounds=True).pit)):
                    self._shapes[key] = s
                    return s
            if dug:
                s = next((s for s in shapes if s.blocked is None and not s.narrow
                          and self._in_envelope(s) and fits(s)), None)
                if s is not None:
                    self._shapes[key] = s
                    return s
            # Routes inside the Envelope's footprint first (step 7 task 19).
            inside = [s for s in shapes if self._in_envelope(s)]
            shape = None
            # A link between two Districts takes a clear route within its hall cap first
            # (step 214): the corridors refuse a Draw with one past it
            # (:meth:`_check_link_caps`), and the first clear route of a stair's 19 ran
            # past it where a later one ran half as long.
            for pool in (inside, shapes):
                shape = (next((s for s in pool if s.blocked is None and not s.narrow
                               and fits(s)), None)
                         or next((s for s in pool if s.blocked is None and fits(s)), None)
                         or next((s for s in pool if s.blocked is None
                                     and (not s.narrow or s is picked)), None)
                         or next((s for s in pool if s.blocked is None), None)
                         or next((s for s in pool if s.blocked not in (i, j)), None))
                if shape is not None:
                    break
            if shape is None and shapes:
                shape = shapes[0]
            if shape is None:
                shape = self._make_shape(rooms, i, j, self._facing_cor(a, b, AUTO_STAIRS))
                shape = shape._replace(blocked=i)
        self._shapes[key] = shape
        return shape

    def _in_envelope(self, shape: _Shape) -> bool:
        """Is every piece of ``shape`` (legs, bends, a Switchback's
        stairwell) inside the Envelope's footprint? True with no Envelope.
        Outdoors a stair route past it runs under the map's edge (step 7
        task 19): the other routes are tried first, and ``fits`` rejects a
        layout left with one."""
        env = self._envelope
        return env is None or all(env.covers(*p[0]) for p in shape.pieces)

    def _reroute_stair(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]],
                       pair: Tuple[int, int]) -> bool:
        """Two corridors clash: move whichever of them is a stair to another
        of its routes that is clear of every room and clashes with no other
        corridor. False when neither can move. Routes of lanes as wide as
        stock's first (step 140)."""
        for idx in pair:
            i, j = edges[idx]
            if not self._is_stair(i, j):
                continue
            old = self._shapes.get((i, j))

            def takes(n: int, shape: _Shape) -> bool:
                if shape.blocked is not None or not self._in_envelope(shape):
                    return False
                self._shapes[(i, j)] = shape
                if any(self._clash_3d(rooms, (i, j), e)
                       for k, e in enumerate(edges) if k != idx):
                    return False
                self._stair_route[(i, j)] = n
                return True

            # Routes of stock's lanes in order, then the narrow ones in order, planned
            # only as far as the pick (step 196): a route of stock's lanes is tried as
            # soon as it is planned, a narrow one waits for all of those to fail. A link
            # between two Districts tries those within its hall cap before any past it
            # (step 214), as :meth:`_shape` picks.
            # A breach stair moves only to a route within its climb's cap (step 282,
            # S-282-Req-1): the conflict pass rerouted 16/2001's room_4-room_14 from
            # 103 u to 949 u on a 75 u climb (cap 363 u).
            fits = self._route_fits(rooms, i, j)
            held = self._stair_cap(rooms, i, j)
            narrow, over = [], []
            for n, cor in enumerate(self._stair_candidates(rooms, i, j)):
                shape = self._make_shape(rooms, i, j, cor)
                if held is not None and _route_len(shape) > held + 1e-6:
                    continue
                if not fits(shape):
                    over.append((n, shape))
                elif shape.narrow:
                    narrow.append((n, shape))
                elif takes(n, shape):
                    return True
            over.sort(key=lambda x: x[1].narrow)
            if any(takes(n, shape) for n, shape in narrow + over):
                return True
            if old is not None:
                self._shapes[(i, j)] = old
            else:
                self._shapes.pop((i, j), None)
        return False

    def _part_stair_doors(self, rooms: List[RoomSpec], edges: List[Tuple[int, int]]) -> None:
        """Keep two doors apart where floors moved after the last conflicts pass (a flooded
        room's sink). A stair planned again on the new floors may take another route, whose
        door stands in a door already on that wall: the merged opening is an open seam to
        the walk gate (sunken ruin graph 13, seed 6, ``room_1``). Such a stair moves to a
        route clear of every room and corridor (:meth:`_reroute_stair`)."""
        if self._stack is None:
            return
        for pair in itertools.combinations(range(len(edges)), 2):
            ea, eb = (edges[k] for k in pair)
            doors = [self._shape(rooms, *e).cor for e in (ea, eb)]
            if any(self._doors_clash(*doors, rooms[m]) for m in set(ea) & set(eb)):
                self._reroute_stair(rooms, edges, pair)

    def _crossed_room_3d(self, rooms: List[RoomSpec], i: int, j: int
                         ) -> Optional[int]:
        """``_crossed_room`` on a stacked build: the third room edge i-j's
        planned corridor passes through without the Slab's clearance, or
        None. A stair no route can place clear of its own rooms can't be
        split; it is kept and reported in ``warnings`` (``stair_unplaced``)."""
        blocked = self._shape(rooms, i, j).blocked
        if blocked is None:
            return None
        if blocked in (i, j):
            note = f"stair_unplaced: {rooms[i].id}-{rooms[j].id}"
            if note not in self.warnings:
                self.warnings.append(note)
            return None
        return blocked

    def _choose_shafts(self, spec: ZoneSpec, entrance: str) -> List[str]:
        """Build the planned stairs the rules tagged ``swim`` as water columns (step 38 task 5,
        S-38-Req-3; step 454, S-454-Req-2). The topology rules write the tag (a stair edge's
        ``chance = { swim = ... }``, drawn as the graph grows); this draws nothing (but for an
        engine with no rule graph, which keeps its pre-rules draw at ``shafts.SHAFT_SHARE``,
        step 454 task 4). A tagged edge's corridor is a shaft where it can be one: a planned stair, a
        Switchback with its stairwell (``shafts.shaft_fits``), no drop, no Bridge, no dug pit,
        and a shaft is never the only way to a climax, there and back, the drops walked one
        way (the second guard to ``rewrite.tag_violation``: the passes after the grow move the
        deep end and change the graph). A tagged edge that can't take one, or that the layout
        split, swapped or dropped, is built plain, and the sidecar's layout block lists it
        (``swim.plain``, with why). An untagged corridor is never a shaft. Locks are not read:
        gating runs after this and keeps its locks and keys off the shafts (step 425,
        ``_apply_gating``), so a lock never changes which stairs are shafts. A shaft keeps its
        stair's route and stairwell (every clash check reads them) and gets ``shaft`` and a
        water region over its stairwell (``shafts.shaft_region``). Returns their ids."""
        from collections import deque

        from core.ter import SHADER_ALPHA
        from . import shafts
        from .semantics import FLOOD_COLOR, FLOOD_MATERIAL
        from .topology.graph import SWIM as SWIM_TAG
        by_id = {r.id: r for r in spec.rooms}
        needs = {r.id for r in spec.rooms if r.role == "climax"}
        needs.discard(entrance)

        def ways(skip: set) -> bool:
            """Is every needed room reachable from the entrance and back, past no ``skip``?"""
            fwd: Dict[str, List[str]] = {}
            back: Dict[str, List[str]] = {}
            for c in spec.corridors:
                if c.id in skip or c.from_room not in by_id or c.to_room not in by_id:
                    continue
                a, b = c.from_room, c.to_room
                arc = drop_arc(corridor_drop(c), a, b, by_id[a].floor_z, by_id[b].floor_z)
                pairs = [arc] if arc is not None else [(a, b), (b, a)]
                for u, v in pairs:
                    fwd.setdefault(u, []).append(v)
                    back.setdefault(v, []).append(u)

            def reach(adj):
                seen, todo = {entrance}, deque([entrance])
                while todo:
                    for v in adj.get(todo.popleft(), ()):
                        if v not in seen:
                            seen.add(v)
                            todo.append(v)
                return seen
            if one_way:
                # One way past a point (step 457): each climax walked to with no swim.
                return needs <= reach(fwd)
            return needs <= reach(fwd) and needs <= reach(back)

        # A zone one way past a point (step 457): the drops leave a room no way back.
        one_way = bool(oneway_drops(spec))
        tagged = {pair for pair, tags in (getattr(self, "_edge_tags", None) or {}).items()
                  if SWIM_TAG in tags}
        # An engine with no rule graph tags nothing: it keeps its pre-rules draw (step 454 task
        # 4), each planned stair a column at ``shafts.SHAFT_SHARE`` where it fits.
        rng = None if self._ruled else random.Random(f"{self.seed}:shafts")
        picked: List[str] = []
        plain: Dict[str, str] = {}
        seen: set = set()
        for cor in spec.corridors:
            pair = frozenset((cor.from_room, cor.to_room))
            if rng is not None:
                if cor.steps != AUTO_STAIRS or rng.random() >= shafts.SHAFT_SHARE:
                    continue
            elif pair not in tagged:
                continue
            seen.add(pair)
            name = f"{cor.from_room}-{cor.to_room}"
            if cor.steps != AUTO_STAIRS:
                plain[name] = "not a stair"
                continue
            if corridor_drop(cor) > 0 or cor.bridge:
                plain[name] = "a drop" if corridor_drop(cor) > 0 else "a Bridge"
                continue
            # A water column comes before a spiral (step 126): its stair is the Switchback
            # ``stair_layout`` lays for a shaft, where the layout planned a spiral only
            # if that stairwell keeps clear of the rooms and corridors laid round the
            # spiral's square.
            planned = stair_layout(cor, by_id)
            if planned is not None and planned.pit:
                plain[name] = "a dug pit"      # a dug pit keeps its ramp (step 218)
                continue
            cor.shaft = True
            lay = stair_layout(cor, by_id)
            why = ("no stairwell" if not shafts.shaft_fits(lay) else
                   "the only way" if not ways(set(picked) | {cor.id}) else
                   "stairwell blocked" if (lay.stairwell != planned.stairwell
                                           and not self._stairwell_clear(spec, cor, lay)) else "")
            if why:
                cor.shaft = False
                plain[name] = why
                continue
            picked.append(cor.id)
            spec.regions.append(shafts.shaft_region(f"shaft_{cor.id}", lay))
            # Its feed (step 125): a stream down the level run at its top has its own water.
            feed = shafts.feed_region(f"feed_{cor.id}", lay, cor.width / 2, cor.height)
            if feed is not None:
                spec.regions.append(feed)
        # A tagged edge a pass after the grow split, swapped or dropped has no corridor.
        for pair in sorted(tagged - seen, key=sorted):
            plain["-".join(sorted(pair))] = "no corridor"
        if picked and FLOOD_MATERIAL not in spec.materials:
            spec.add_material(FLOOD_MATERIAL, f"{FLOOD_MATERIAL}.dds", shader=SHADER_ALPHA,
                              color=FLOOD_COLOR, description="still dark cave water surface")
        if tagged and getattr(self, "layout_record", None) is not None:
            self.layout_record["swim"] = {"built": list(picked), "plain": plain}
        return picked

    def _stairwell_clear(self, spec: ZoneSpec, cor: CorridorSpec, lay) -> bool:
        """Is ``lay``'s stairwell (``cor``'s) inside the Envelope and clear of every
        room (the Slab over or under it, ``_z_clear``) and of every corridor's legs
        and stairwell, its own other legs included (``_pieces_clash``)? For a water
        column's Switchback where the layout planned a spiral's square (step 126)."""
        well = tuple(lay.stairwell)
        if self._envelope is not None and not self._envelope.covers(*well):
            return False
        by_id = {r.id: r for r in spec.rooms}
        zlo, zhi = min(cor.from_z, cor.to_z), max(cor.from_z, cor.to_z) + cor.height
        for r in spec.rooms:
            (x0, y0, _), (x1, y1, _) = r.bounds
            if (min(x1, well[2]) - max(x0, well[0]) > _TOUCH
                    and min(y1, well[3]) - max(y0, well[1]) > _TOUCH
                    and not self._z_clear(zlo, zhi, r)):
                return False
        mine = [(well, zlo, zhi, None)]
        ends = {cor.from_room, cor.to_room}
        for c in spec.corridors:
            if c.from_room not in by_id or c.to_room not in by_id:
                continue
            if c is cor:
                # Its own legs but the carry leg the stairwell stands beside.
                route = corridor_route(c, by_id)
                carry = (route.carry if route.carry >= 0 else
                         max(range(len(route.waypoints) - 1),
                             key=lambda k: MeshBuilder._seg_len(route.waypoints, k)))
                legs = [r for k, r in enumerate(route_footprint(route, c.width / 2))
                        if k != carry]
                if self._pieces_clash(mine, [(tuple(r), zlo, zhi, None) for r in legs], ends):
                    return False
                continue
            clo, chi = min(c.from_z, c.to_z), max(c.from_z, c.to_z) + c.height
            pieces = [(tuple(r), clo, chi, None)
                      for r in route_footprint(corridor_route(c, by_id), c.width / 2)]
            other = stair_layout(c, by_id)
            if other is not None and other.stairwell is not None:
                pieces.append((tuple(other.stairwell), clo, chi, None))
            shared = {cor.from_room, cor.to_room} & {c.from_room, c.to_room}
            if self._pieces_clash(mine, pieces, shared):
                return False
        return True

    def _clash_3d(self, rooms: List[RoomSpec], ea: Tuple[int, int],
                  eb: Tuple[int, int]) -> bool:
        """Do the planned corridors of edges ea and eb overlap without the
        clearance between them? Two from the same room may share its doorway
        stub and bend (``_resolve_conflicts``); stairwells count as floor.

        The clearance between two tubes is the Slab, from the lower tube's
        top to the upper's floor (pieces run floor to top). The gate
        (``analyzer.traverse.corridor_conflicts``, design decision 16) wants
        a corridor height + 1 between the two floors, which that gives: it
        reads floors only (task 18)."""
        shared = set(ea) & set(eb)
        sa, sb = self._shape(rooms, *ea), self._shape(rooms, *eb)
        # Two doors on one wall of a room both leave keep a width and a pier apart: the
        # pieces may touch there, and two stairs' doors abutting on one wall left the floor
        # an edge across both (S-38 task 2: seed 1752055716, room_24's east wall, open seam).
        if any(self._doors_clash(sa.cor, sb.cor, rooms[m]) for m in shared):
            return True
        if not self._pieces_clash(sa.pieces, sb.pieces, shared):
            return False
        # Two links crossing square through each other on one floor are a junction (S-430),
        # built as one joint, not a clash; the gate lets them meet (``routing.junction``).
        return bool(shared) or junction(sa.cor, sb.cor, {r.id: r for r in rooms}) is None

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _match_corridors_to_rooms(spec: ZoneSpec, shared: Dict[str, str]) -> None:
        """Hallways match the rooms they join (interesting textures task 9):
        each corridor takes its floor and wall material from the room it
        leaves, or the room it enters when that one is themed and the first
        isn't. A corridor is its digger's (S-327): where its race
        (``semantics.corridor_race``, the smaller of its rooms') scales
        textures otherwise than the room's, it takes that look under its own
        race (``semantics.race_material``), so a goblin breach into a giant
        hall is goblin-scaled (floor, wall and ceiling); and where its two rooms' races differ in size, it
        takes the smaller race's room's look (S-389-Req-1), not the room it leaves.
        Rooms the layout inserted at crossings (no theme
        of their own) then take their corridors' material, but never a look a
        room's own tags gave it (``materials.apply_tag_materials``): a flooded
        wing's water-stained walls stay on the wing's rooms and their links, not
        the dry room next door. Shared materials
        nothing uses any more are dropped, so no unused texture is packed."""
        from generators.materials import own_tags
        rooms = {r.id: r for r in spec.rooms}
        tagged = {r.id for r in spec.rooms if getattr(r, "tags", None) and own_tags(spec, r)}
        from_tags = set()

        def themed(part) -> bool:
            return part.floor_material != shared.get("floor")

        for cor in spec.corridors:
            ends = [rooms.get(cor.from_room), rooms.get(cor.to_room)]
            race = semantics.corridor_race(spec, cor, rooms)
            # A link between two races of different sizes is the smaller race's look end to
            # end (S-389-Req-1): its room leads, as its race sizes the link.
            ends.sort(key=lambda r: r is None or semantics.room_race(spec, r) != race)
            src = next((r for r in ends if r is not None and themed(r)), None)
            if src is not None:
                cor.floor_material = semantics.race_material(spec, src.floor_material, race)
                cor.wall_material = semantics.race_material(spec, src.wall_material, race)
                if src.ceiling_material in spec.materials:
                    # Its roof too (S-453): a passage out of a vaulted hall is roofed as the
                    # hall is, not in the shared rough cave rock, so the doorway's view
                    # through is the room's own stone.
                    cor.ceiling_material = semantics.race_material(spec, src.ceiling_material, race)
                if src.id in tagged:
                    from_tags.add(id(cor))
        for room in spec.rooms:
            if themed(room):
                continue
            src = next((c for c in spec.corridors if themed(c) and id(c) not in from_tags
                        and room.id in (c.from_room, c.to_room)), None)
            if src is not None:
                room.floor_material = src.floor_material
                room.wall_material = src.wall_material

        used = {m for part in (*spec.rooms, *spec.corridors)
                for m in (part.floor_material, part.wall_material, part.ceiling_material)}
        for name in list(shared.values()):
            if name not in used:
                spec.materials.pop(name, None)

    def _add_default_materials(self, spec: ZoneSpec, race: str = "") -> Dict[str, str]:
        """Register the shared floor/wall/ceiling materials under their
        Material_Names (``<race>_dungeon_wall``, ``city_floor``…) and return
        the map from bare surface to that name."""
        theme_palettes = {
            "dungeon": {
                "floor":   ((95, 88, 80),  "worn dungeon flagstone, dark grime in joints"),
                "wall":    ((110, 100, 92),"rough hewn stone blocks, medieval, faint moss"),
                "ceiling": ((60, 56, 52),  "dark rough rock cave ceiling"),
            },
            "wilderness": {
                "floor":   ((90, 110, 70), "grassy dirt ground, scattered pebbles"),
                "wall":    ((120, 115, 100),"weathered rock cliff face"),
                "ceiling": ((120, 140, 170),"overcast sky"),
            },
            "city": {
                "floor":   ((130, 125, 118),"paved stone street"),
                "wall":    ((150, 140, 125),"cut sandstone building wall"),
                "ceiling": ((120, 140, 170),"open sky"),
            },
        }
        palette = theme_palettes.get(self.zone_type, theme_palettes["dungeon"])
        # The measured profiles list "<fixed-function>" (the pre-shader .s3d
        # era), which isn't a shader the client knows (Req 2.1).
        shaders = self.profile.get("materials", {}).get("shaders", [])
        default_shader = (shaders[0] if shaders and shaders[0].endswith(".fx")
                          else SHADER_OPAQUE)

        tex_set = semantics.texture_set(self.zone_type, race)
        shared: Dict[str, str] = {}
        for surface, (color, desc) in palette.items():
            name = semantics.material_name(tex_set, surface)
            spec.add_material(name, f"{name}.dds", shader=default_shader,
                              color=color, description=desc)
            shared[surface] = name
        return shared

    def _add_room_lights(self, spec: ZoneSpec, room: RoomSpec, idx: int) -> None:
        r, g, b = self._room_light_rgb(room)
        spec.lights.append(LightSpec(
            id=f"light_{idx}_{room.role}",
            x=room.center_x, y=room.center_y, z=room.floor_z + room.height * 0.75,
            r=r, g=g, b=b,
            radius=max(room.width, room.depth) * 0.9,
        ))

    def _room_light_rgb(self, room: RoomSpec) -> Tuple[float, float, float]:
        """A room's light colour by zone type, its depth and its role. A dungeon's has less
        colour (``semantics.soften_lamp``)."""
        # Theme-appropriate base light colour
        colors = {
            "dungeon": (1.0, 0.55, 0.15),   # torch orange
            "wilderness": (1.0, 0.95, 0.85),   # daylight
            "city":    (1.0, 0.85, 0.6),    # warm lantern
        }
        r, g, b = colors.get(self.zone_type, (1.0, 0.6, 0.2))

        # Pacing-driven mood: deeper rooms are dimmer and cooler (more
        # ominous), the entrance is brightest, the climax gets a slightly
        # intensified/charged light. Wilderness zones keep daylight (depth
        # doesn't darken the sky).
        intensity = 1.0
        if self.zone_type != "wilderness":
            # Fade brightness with graph depth, floored so it never goes black.
            fade = max(0.45, 1.0 - room.graph_depth * 0.08)
            intensity = fade
            if room.role == "entrance":
                intensity = 1.0
            elif room.role == "climax":
                # Climax: restore brightness and push the colour toward a
                # charged/eerie tint so it reads as "the place".
                intensity = 0.9
                r, g, b = (min(1.0, r * 1.1), g * 0.8, min(1.0, b * 1.3))
        lamp = (r * intensity, g * intensity, b * intensity)
        if self.zone_type == "dungeon":
            return semantics.soften_lamp(lamp)
        return lamp

    def _detour_cor(self, a: RoomSpec, b: RoomSpec) -> Optional[CorridorSpec]:
        """The a-b corridor as a detour (step 150): a flat U-route out of another wall
        of each room (:meth:`_u_cor`, ``steps`` 0), from *a* to *b*; None when the edge
        has none."""
        d = self._detours.get((a.id, b.id))
        if d is not None:
            cor = self._u_cor(a, b, *d) if d[0] else self._shift_cor(a, b, d[1], d[2])
        else:
            d = self._detours.get((b.id, a.id))
            if d is None:
                return None
            cor = self._u_cor(b, a, *d) if d[0] else self._shift_cor(b, a, d[1], d[2])
            if cor is not None:
                cor = dataclasses.replace(
                    cor, from_x=cor.to_x, from_y=cor.to_y, to_x=cor.from_x, to_y=cor.from_y,
                    from_z=cor.to_z, to_z=cor.from_z, from_room=a.id, to_room=b.id)
        return None if cor is None else dataclasses.replace(cor, steps=0)

    def _shift_cor(self, a: RoomSpec, b: RoomSpec, a_across: float,
                   b_across: float) -> CorridorSpec:
        """The a-b corridor between the facing walls (:meth:`_facing_cor`, flat) with its
        doors moved along those walls to *a_across* and *b_across* (S-413,
        :meth:`_shift_ways`)."""
        def at(room: RoomSpec, toward: RoomSpec, across: float) -> Tuple[float, float]:
            inset = 2.0                      # as _wall_point
            if self._exit_axis_x(room, toward):
                sign = 1 if toward.center_x - room.center_x >= 0 else -1
                return room.center_x + (room.width / 2 - inset) * sign, across
            sign = 1 if toward.center_y - room.center_y >= 0 else -1
            return across, room.center_y + (room.depth / 2 - inset) * sign

        (fx, fy), (tx, ty) = at(a, b, a_across), at(b, a, b_across)
        width, height = self._corridor_dims(a, b)
        return CorridorSpec(id="", from_x=fx, from_y=fy, to_x=tx, to_y=ty,
                            from_z=a.floor_z, to_z=b.floor_z, width=width, height=height,
                            steps=0, from_room=a.id, to_room=b.id)

    def _shift_ways(self, rooms: List[RoomSpec], i: int, j: int, inline: bool = False):
        """The doors an i-j link between its facing walls may move to (S-413), as
        ``_detours`` keeps them (``("", a_across, b_across)``): each door where it is or
        at one of ``U_DOOR_STOPS`` along its wall (kept off the wall's ends as a U-route's
        door is, :meth:`_u_cor`), the least moved first. Empty for a stair or a pair
        whose facing walls aren't apart. With *inline* (S-416: a straight corridor
        stays straight), only the ways with both doors on one line."""
        if self._is_stair(i, j):
            return []
        a, b = rooms[i], rooms[j]
        ex = self._exit_axis_x(a, b)
        if ex != self._exit_axis_x(b, a):
            return []
        sep = (abs(b.center_x - a.center_x) - (a.width + b.width) / 2 if ex
               else abs(b.center_y - a.center_y) - (a.depth + b.depth) / 2)
        if sep <= 0:
            return []
        hw = self._cw(a, b) / 2
        margin = U_CORNER_MARGIN if self._straight_doors else U_DOOR_MARGIN

        if self._bearing_doors:
            from .topology.embed import door_span
        else:
            door_span = None

        def span(r: RoomSpec) -> Tuple[float, float]:
            c, half = (r.center_y, r.depth / 2) if ex else (r.center_x, r.width / 2)
            reach = half - hw - corner_margin(2 * half, margin)
            if door_span is not None:
                # A bearing placement's doors keep ``embed.door_span`` in from the wall's
                # ends, as its own doors do (S-416: cave seed 77's room_11 door moved 3 u
                # from the wall's end, its rough mouth past it, "door without a throat").
                lo, hi = door_span(c - half, c + half, 2 * hw)
                reach = min(reach, (hi - lo) / 2)
            return c, reach

        def stops(r: RoomSpec, now: float) -> List[float]:
            c, reach = span(r)
            out = [now]
            if reach >= 0:
                out += [c + reach * t for t in U_DOOR_STOPS
                        if abs(c + reach * t - now) > hw]
            return out

        def holds(r: RoomSpec, v: float) -> bool:
            c, reach = span(r)
            return reach >= 0 and abs(v - c) <= reach + 1e-6

        k = 1 if ex else 0
        pa, pb = self._wall_point(a, b)[k], self._wall_point(b, a)[k]
        # Doors offset by no more than plan_route's straight slack are built as one
        # straight leg on the from-door's line, so the to-door would open off its throat
        # (the gate's "door without a throat"): such a pair is put in line, the other door
        # moved to the one that moved most, else the other way; dropped if neither wall
        # holds it.
        slack = max(2.0, hw * 0.5)
        ways = set()
        for x in stops(a, pa):
            for y in stops(b, pb):
                if 1e-6 < abs(x - y) <= slack:
                    if abs(x - pa) >= abs(y - pb) and holds(b, x):
                        y = x
                    elif holds(a, y):
                        x = y
                    elif holds(b, x):
                        y = x
                    else:
                        continue
                if (x, y) != (pa, pb) and not (inline and abs(x - y) > 1e-6):
                    ways.add((abs(x - pa) + abs(y - pb), x, y))
        return [("", x, y) for _d, x, y in sorted(ways)]

    def _flat_route(self, a: RoomSpec, b: RoomSpec, hw: float):
        """The route a corridor within a Level from *a* to *b* is planned on: its
        detour's U-route (:meth:`_detour_cor`), else between the facing walls."""
        cor = self._detour_cor(a, b)
        if cor is not None and cor.side:
            return plan_u_route((cor.from_x, cor.from_y), (cor.to_x, cor.to_y),
                                cor.side, cor.width)
        if cor is not None:
            return plan_route((cor.from_x, cor.from_y), (cor.to_x, cor.to_y),
                              self._exit_axis_x(a, b), self._exit_axis_x(b, a), hw, steps=0)
        return plan_route(self._wall_point(a, b), self._wall_point(b, a),
                          self._exit_axis_x(a, b), self._exit_axis_x(b, a), hw, steps=0)

    def _exit_axis_x(self, room: RoomSpec, toward: RoomSpec) -> bool:
        """True when *room*'s corridor to *toward* exits an E/W wall (runs X).

        Delegates to `routing.exit_axis_x` so the wall this cuts and the leg
        `corridor_route`/`plan_route` plan agree on the same footprint-
        separation basis.
        """
        return exit_axis_x(
            room.center_x, room.center_y, room.width / 2, room.depth / 2,
            toward.center_x, toward.center_y, toward.width / 2, toward.depth / 2)

    def _wall_point(self, room: RoomSpec, toward: RoomSpec) -> Tuple[float, float]:
        """
        Return the (x, y) point on *room*'s wall that faces *toward*, where the
        corridor should connect. This is the midpoint of the facing wall (or, in a raced
        zone, a place off it the race's door places draw: ``_race_door_across``), so
        the corridor meets the wall opening cleanly instead of driving to the
        room centre. A small inset keeps the corridor flush with the wall plane.

        The wall AXIS is chosen by the gap between the two footprints, not by
        the centre delta: whichever axis the rooms are cleanly SEPARATED on
        (positive gap) is the axis a corridor can exit along without the facing
        walls crossing. When the centre delta picked the axis instead, a pair
        that overlaps on that axis but is separated on the other produced an
        INVERTED stub — the from-opening ended up past the to-opening and the
        corridor had to run backwards to reach the jog (the `fx past tx` class,
        design suspect table). Picking by separation keeps both stubs pointing
        out of their rooms toward the real gap. `corridor_route` /
        `_exit_axis_x` mirror this basis so the routed legs match these walls.
        """
        exit_x = self._exit_axis_x(room, toward)
        dx = toward.center_x - room.center_x
        dy = toward.center_y - room.center_y
        hw, hd = room.width / 2, room.depth / 2
        # Small inset so the corridor overlaps the wall slightly (clean join).
        inset = 2.0
        across = self._straight_across(room, toward, exit_x)
        if across is None:
            across = self._bearing_across(room, toward, exit_x)
        if across is None:
            across = self._race_door_across(room, toward, exit_x)
        if exit_x:
            # East/West wall
            x = room.center_x + (hw - inset) * (1 if dx >= 0 else -1)
            return x, room.center_y if across is None else across
        else:
            # North/South wall
            y = room.center_y + (hd - inset) * (1 if dy >= 0 else -1)
            return room.center_x if across is None else across, y

    def _straight_across(self, room: RoomSpec, toward: RoomSpec,
                         exit_x: bool) -> Optional[float]:
        """A jittered placement's door across the wall (winding control task
        8): the middle of the span two facing rooms share, when it holds the
        corridor and a quarter-width pier each side
        (``embed.STRAIGHT_NEED``), so the corridor runs straight; None (the
        wall's midpoint) otherwise, and always without jitter. The same for
        both ends, so both doors land on one line. A throat (a theme's adjoining
        rooms, S-459-Req-2, as a cave's) takes it with or without jitter: its
        far room may stand slid along the wall (``embed.throat_slack``)."""
        if (not (self._straight_doors or self._races_differ(room, toward)
                 or self._floods(room) or self._floods(toward)
                 or (self._throats and frozenset((room.id, toward.id)) in self._throats))
                or exit_x != self._exit_axis_x(toward, room)):
            return None
        from .topology.embed import STRAIGHT_NEED
        # Only rooms apart across the wall (a stair's rooms overlap in plan:
        # its doors are planned with the stair).
        if exit_x:
            apart = abs(toward.center_x - room.center_x) - (room.width + toward.width) / 2
        else:
            apart = abs(toward.center_y - room.center_y) - (room.depth + toward.depth) / 2
        if apart <= 0:
            return None
        if exit_x:
            a0, a1 = room.center_y - room.depth / 2, room.center_y + room.depth / 2
            b0, b1 = toward.center_y - toward.depth / 2, toward.center_y + toward.depth / 2
        else:
            a0, a1 = room.center_x - room.width / 2, room.center_x + room.width / 2
            b0, b1 = toward.center_x - toward.width / 2, toward.center_x + toward.width / 2
        lo, hi = max(a0, b0), min(a1, b1)
        cw = self._cw(room, toward)
        if hi - lo < STRAIGHT_NEED * cw:
            return None
        if self._bearing_doors:
            # A bearing placement's doors keep off the walls' ends as its
            # bearing doors do (``embed.door_span``), or the stubs of two
            # corridors round a corner meet.
            from .topology.embed import door_span
            lo, hi = max(lo, door_span(a0, a1, cw)[0],
                         door_span(b0, b1, cw)[0]), \
                min(hi, door_span(a0, a1, cw)[1],
                    door_span(b0, b1, cw)[1])
            if hi < lo:
                return None
        # The door keeps a share of each wall to its corners (step 391): the span it may
        # stand on, its centre half a corridor further in.
        lo = max(lo, a0 + corner_margin(a1 - a0) + cw / 2, b0 + corner_margin(b1 - b0) + cw / 2)
        hi = min(hi, a1 - corner_margin(a1 - a0) - cw / 2, b1 - corner_margin(b1 - b0) - cw / 2)
        if hi < lo:
            return None
        return (lo + hi) / 2

    @staticmethod
    def _floods(room: RoomSpec) -> bool:
        """Whether *room* is a flooded Room_Type (its region water): its links run straight
        across the span they share (:meth:`_straight_across`, step 318), so a short Z jog
        never holds it level with its neighbour and it can sink under its doors within the
        grade (:meth:`_keep_flood_sinks`)."""
        rt = semantics.ROOM_TYPES.get(room.semantic_type)
        return rt is not None and rt.region == "water"

    def _races_differ(self, a: RoomSpec, b: RoomSpec) -> bool:
        """Whether *a* and *b* are sized by races of different H (a goblin room and a
        giant one): their link runs straight across the span they share
        (:meth:`_straight_across`; task 17, archive decision 21), not to the big
        room's wall middle, a jog of up to half a giant wall."""
        if self._room_race is None:
            return False
        return (semantics.body_height(self._race_of(a))
                != semantics.body_height(self._race_of(b)))

    def _bearing_across(self, room: RoomSpec, toward: RoomSpec,
                        exit_x: bool) -> Optional[float]:
        """A bearing placement's door off a shared span (random placement task
        10): where the line between the two rooms' centres crosses the wall,
        kept ``embed.door_span`` in from the wall's ends, so a
        room met at an angle is met there and not at the wall's middle. None
        (the middle) without a bearing placement, or when the rooms aren't
        apart across the wall (a stair's are: its doors are planned with it)."""
        if not self._bearing_doors:
            return None
        if exit_x:
            apart = abs(toward.center_x - room.center_x) - (room.width + toward.width) / 2
        else:
            apart = abs(toward.center_y - room.center_y) - (room.depth + toward.depth) / 2
        if apart <= 0:
            return None
        from .topology.embed import bearing_door
        return bearing_door((room.center_x, room.center_y), (room.width / 2, room.depth / 2),
                            (toward.center_x, toward.center_y), exit_x, self._cw(room, toward))

    def _race_door_across(self, room: RoomSpec, toward: RoomSpec,
                          exit_x: bool) -> Optional[float]:
        """A raced zone's door off its wall's middle (size mix and door places step 401,
        S-401-Req-2): with the chance ``1 - semantics.door_middle_chance`` of the race that
        builds the pair, the door moves along the span the two facing walls share, at least
        ``DOOR_OFF_MIDDLE`` of each wall's half off that wall's middle and ``corner_margin``
        plus half a corridor off its ends (step 391), the same place for both ends, so the
        corridor runs straight. None (the wall's middle, as before) for a race with no
        profile row (an un-raced zone, a dragon), when the draw keeps the middle, when the
        rooms aren't apart across the wall (a stair's are: its doors are planned with it),
        or when the shared span leaves no such place. The draw is a hash of the two rooms (ids
        and footprints, to 0.1 u), so either end reads the same place, any generator reading
        the spec's rooms reads it too, and the layout's rng is untouched."""
        race = self._pair_race(room, toward)
        if (semantics.body_height(self._race_of(room))
                != semantics.body_height(self._race_of(toward))):
            return None
        keep = semantics.door_middle_chance(race)
        if keep >= 1.0 or exit_x != self._exit_axis_x(toward, room):
            return None
        ax = 0 if exit_x else 1
        cr = 1 - ax
        ca, cb = ((room.center_x, room.center_y)[cr], (toward.center_x, toward.center_y)[cr])
        ha = (room.width / 2, room.depth / 2)
        hb = (toward.width / 2, toward.depth / 2)
        apart = (abs((toward.center_x, toward.center_y)[ax] - (room.center_x, room.center_y)[ax])
                 - ha[ax] - hb[ax])
        if apart <= 0:
            return None
        key = "|".join(f"{r.id}:{r.center_x:.1f},{r.center_y:.1f},{r.width:.1f},{r.depth:.1f}"
                       for r in sorted((room, toward), key=lambda r: r.id))
        h = hashlib.blake2b(f"door|{key}".encode(), digest_size=8).digest()
        u1 = int.from_bytes(h[:4], "little") / 2 ** 32
        u2 = int.from_bytes(h[4:], "little") / 2 ** 32
        if u1 < keep:
            return None
        cw = self._cw(room, toward)
        a0, a1, b0, b1 = ca - ha[cr], ca + ha[cr], cb - hb[cr], cb + hb[cr]
        lo = max(a0 + corner_margin(a1 - a0) + cw / 2, b0 + corner_margin(b1 - b0) + cw / 2)
        hi = min(a1 - corner_margin(a1 - a0) - cw / 2, b1 - corner_margin(b1 - b0) - cw / 2)
        # The span with each wall's middle cut out of it.
        parts = [(lo, hi)]
        for c, half in ((ca, ha[cr]), (cb, hb[cr])):
            cut0, cut1 = c - DOOR_OFF_MIDDLE * half, c + DOOR_OFF_MIDDLE * half
            parts = [p for s, e in parts
                     for p in ((s, min(e, cut0)), (max(s, cut1), e)) if p[1] - p[0] > 1e-6]
        total = sum(e - s for s, e in parts)
        if total <= 0:
            return None
        at = u2 * total
        for s, e in parts:
            if at <= e - s:
                return s + at
            at -= e - s
        return parts[-1][1]

    def _open_facing_walls(self, room: RoomSpec, toward: RoomSpec) -> None:
        """Open the wall of *room* that faces *toward* so a corridor connects."""
        exit_x = self._exit_axis_x(room, toward)
        dx = toward.center_x - room.center_x
        dy = toward.center_y - room.center_y
        if exit_x:
            wall = "E" if dx >= 0 else "W"
        else:
            wall = "N" if dy >= 0 else "S"
        if wall not in room.open_walls:
            room.open_walls.append(wall)


def move_shaft_regions(before: ZoneSpec, after: ZoneSpec) -> List[str]:
    """``after``'s water columns' regions (``shaft_<corridor id>``, which ``_choose_shafts``
    sets once) moved to where their stairwells now stand (P-2-23): an edit that moves a shaft
    corridor's end (a resize) moves its stairwell, and its water goes with it. A corridor whose
    stairwell gives the region it gave in ``before`` (the spec the edit started from) keeps its
    region as it is, so a spec nothing moved is unchanged. A stairwell that no longer holds a
    water column (``shafts.shaft_fits``) builds as a stair: the corridor loses ``shaft`` and
    the region goes. Its stream's channel (``feed_<corridor id>``, step 125) is moved with it,
    added or taken out as the level run at its new top allows one. Changes ``after`` in place;
    returns the shaft region ids moved or taken out."""
    from . import shafts
    rooms0 = {r.id: r for r in before.rooms}
    cors0 = {c.id: c for c in before.corridors}
    rooms1 = {r.id: r for r in after.rooms}

    def region(rid: str, lay) -> Optional[RegionSpec]:
        return shafts.shaft_region(rid, lay) if shafts.shaft_fits(lay) else None

    def feed(rid: str, cor, lay) -> Optional[RegionSpec]:
        return shafts.feed_region(rid, lay, cor.width / 2, cor.height) if shafts.shaft_fits(lay) else None

    changed: List[str] = []
    for cor in after.corridors:
        rid, fid = f"shaft_{cor.id}", f"feed_{cor.id}"
        k = next((i for i, r in enumerate(after.regions) if r.id == rid), None)
        if not getattr(cor, "shaft", False) or k is None:
            continue
        old = cors0.get(cor.id)
        lay0 = stair_layout(old, rooms0) if old is not None else None
        lay1 = stair_layout(cor, rooms1)
        was = region(rid, lay0) if old is not None else None
        now = region(rid, lay1)
        # Its stream's channel (step 125) goes with it, or comes or goes as the run at its
        # top allows one.
        was_f = feed(fid, old, lay0) if old is not None else None
        now_f = feed(fid, cor, lay1)
        if now == was and now_f == was_f:
            continue
        if now is None:
            cor.shaft = False
            del after.regions[k]
        else:
            after.regions[k] = now
        after.regions = [r for r in after.regions if r.id != fid]
        if now is not None and now_f is not None:
            after.regions.append(now_f)
        changed.append(rid)
    return changed
