"""
generators/layout_engine.py
---------------------------
The Layout_Engine seam (graph-layout design "The seam"): the room-and-graph
step ("Job A") behind one interface, so a new engine can be added without
touching what comes after it ("Job B": pacing, themes, elevation, crossings,
conflicts, Envelope fit, corridors, gating; all in ``generators/layout.py``).

An engine gets a ``LayoutContext`` (the generator's rng, the room band, a
``separate`` callback and the build's description) and returns an
``EngineResult``: rooms in the plane, the graph's edges, and optionally an
entry point, a climax room and a record for the sidecar. Engines never see the
``LayoutGenerator``, so they can be tested alone.

``GraphEngine`` grows the graph by a rule set (``generators/topology``) and
places it with the set's placement (``generators/topology/embed.py``).

``ClassicEngine`` is the TinyKeep scheme that used to live in ``layout.py``
(scatter in an ellipse, separate, Delaunay, MST + ~12 % loop edges). It draws
from ``ctx.rng`` in exactly the order it did there; ``tests/test_layout_engine.py``
pins that byte for byte.
"""

from __future__ import annotations

import functools
import math
import random
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import (TYPE_CHECKING, Callable, Dict, FrozenSet, List, NamedTuple, Optional,
                    Protocol, Tuple, Type, Union)

from .envelope import Envelope
from .zone_spec import RoomSpec

if TYPE_CHECKING:
    from .topology.rewrite import BuildContext
    from .topology.ruleset import RuleSet


def __getattr__(name: str):
    """``BuildContext`` is the topology package's (one class for the seam and
    the rule sets' ``when`` conditions; it has ``.get`` for them). Imported on
    first use: ``generators.topology`` reads ``ai.schema``, and ``ai`` imports
    ``generators.layout``, which imports this module."""
    if name == "BuildContext":
        from .topology.rewrite import BuildContext
        return BuildContext
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

Point = Tuple[float, float]

# Vertical relations an edge may carry (design "Vertical relations"). The
# relation says where the edge's SECOND room sits relative to its first:
# ``Edge(i, j, "above")`` puts room j's floor above room i's.
RELATIONS = ("any", "above", "below", "level")


class Edge(NamedTuple):
    """A graph edge between rooms ``i`` and ``j``, with a vertical relation.

    Job B works on plain ``(i, j)`` pairs (it splits and swaps edges, and
    keys corridors by pair); ``LayoutGenerator`` takes the relations off at
    the seam and hands them to the elevation pass alone."""
    i: int
    j: int
    rel: str = "any"


@dataclass
class LayoutContext:
    """Everything an engine may use from the generator."""
    rng: random.Random
    room_min: float                      # classic room side spread (after _apply_room_scale)
    room_max: float
    ceiling: float                       # classic room height
    corridor_width: float
    # LayoutGenerator._separate_rooms (``throats=``: room id pairs it holds
    # ``embed.THROAT_GAP`` apart, a bearing placement's throats)
    separate: Callable[..., None]
    build: BuildContext
    # The plan's Size control as a shift of the rooms' position in the race's
    # bands (``semantics.SIZE_SHIFT``); the graph engine sizes its classes
    # with it, the classic band (room_min/room_max/ceiling) already has it.
    size_shift: float = 0.0
    # The shift room heights use (``size_shift`` less a style profile's
    # shift, which sizes footprints only); None: ``size_shift``.
    height_shift: Optional[float] = None
    # One corridor run in corridor widths for the graph engine's placement
    # (``embed.spring``); a style profile sets its own (winding tunnels task 9:
    # a cave's corridors run as long as stock tunnels). None: ``embed.RUN_FACTOR``.
    run_factor: Optional[float] = None
    # The zone's corridors are rough (a cave profile, ``layout.JITTER_PROFILES``):
    # the graph engine's placement offsets and spaces each edge so rooms leave
    # the lattice (winding control task 8). A warren without the cave profile
    # keeps its rooms centred.
    jitter: bool = False
    # The build's seed, which salts each edge's offset and spacing
    # (``embed.jitter_salt``; random placement task 1, Requirement 5); None:
    # the rooms' sizes salt it.
    seed: Optional[int] = None
    # A cave places by bearing (random placement task 10, Requirement 7): its
    # jitter draws each neighbour at an angle off its wall side and a wide
    # spacing (``embed.BEARING_SPACING``), so rooms clump and spread. An
    # Envelope build (an outdoor dungeon) ignores it and keeps its own jitter.
    bearing: bool = False
    # A room-graph zone's classic footprints: the spread ``semantics.room_footprint``
    # draws round the medium side ``room_min`` (``layout.CLASSIC_SPREAD``;
    # random placement task 11). None (a heightfield zone): the gaussian
    # between ``room_min`` and ``room_max``.
    footprint_spread: Optional[Tuple[float, float, float]] = None
    # The semantic layer will theme the rooms (``LayoutGenerator``): which recipes a room may
    # take once typed, so the graph engine draws its dais rooms before their sizes (S-426,
    # ``room_layouts.dais_odds``). None: no dais room is drawn (a heightfield zone, a caller
    # that sets nothing), and a room's dais lines roll their own chance as before.
    themed: Optional[bool] = None
    # Districts were asked for: a room's Purpose (its theme) is drawn after the layout.
    districted: bool = False
    # Its relationship, which shapes the District cut (S-456-Req-2, ``climax_groups``).
    district_relationship: str = ""
    # The plan's Features control's scale on a dais line's chance (``room_layouts.DENSITIES``):
    # a room is drawn a dais room at its odds times this, at most always; 0 (no Features) draws
    # none.
    dais_scale: float = 1.0
    # The plan's Hidden walls control's scale on the rules' ``hidden`` chances
    # (``layout.HIDDEN_SCALE``; step 454): ``none`` 0 (no edge is tagged), ``few`` 1 (the rules'
    # chances as written), ``many`` more. A hidden chance never moves the grow
    # (``rewrite.settle_hidden``), so every level grows the same graph.
    hidden_scale: float = 0.0
    # The classic scatter ellipse's spread is multiplied by this (a plan's Hall length,
    # ``layout.hall_spread_scale``; hall length step 30). 1: as before.
    hall_spread: float = 1.0
    # The plan's topology (step 73): a ``branching`` zone's graph engine forks its grown graph's
    # side ways into dead ends (``fork_branches``, S-432-Req-3). "" and the others: as grown.
    topology: str = ""


@dataclass
class EngineResult:
    rooms: List[RoomSpec]
    edges: List[Edge]
    entry: Optional[Point] = None        # the graph's entrance room centre
    climax: Optional[int] = None         # the room the engine names the climax
                                         # (an index into rooms); None: deepest by hops
    record: Optional[dict] = None        # what the sidecar's layout block reports
    # Step 7 (task 4): each room's Level (index-aligned with ``rooms``; 0 is the
    # entrance's) and the floor-to-floor height between Levels, from an engine
    # that stacks. None: one Level, Job B places every floor as in step 6.
    levels: Optional[List[int]] = None
    level_height: Optional[float] = None
    # The placement jittered its edges (``LayoutContext.jitter``): Job B then
    # puts a facing pair's doors across their shared span, so the corridor
    # runs straight where one fits (winding control task 8).
    jittered: bool = False
    # The placement placed by bearing (``LayoutContext.bearing``): Job B then
    # cuts a door off the shared span where the line to the other room leaves
    # the wall, not at the wall's middle (task 10).
    bearing: bool = False
    # A bearing placement's throats (cave clumps step 29, task 3): room index
    # pairs whose rooms the placement rests ``embed.THROAT_GAP`` wall to wall,
    # doors in line (``embed.THROAT_SHARE``). Job B's separation holds them
    # there (``LayoutGenerator._separate_rooms``). Empty: none.
    throats: List[Tuple[int, int]] = field(default_factory=list)
    # A raced zone's great hall (``embed.crown_hall``), as an index into rooms: its draw is
    # its own, the zone's biggest, whichever room is the climax (S-440). None: no hall.
    hall: Optional[int] = None
    # The placement ran a theme's links shorter than the plain run (``hall`` under 1, no
    # Envelope; S-459 task 7): Job B moves a link whose corridor crosses a third room round
    # it before it splits the link (``LayoutGenerator._short_halls``).
    short_halls: bool = False
    # The graph-layer tags the rules wrote on its edges (step 454: ``swim``, ``hidden``,
    # ``breach``; step 457: ``drop``), by the edge's room index pair. Job B keys them by room id, so a pass that
    # splits, swaps or drops the edge leaves its tag behind: a misfit only removes a tag.
    # Empty: no edge carries one.
    edge_tags: Dict[FrozenSet[int], FrozenSet[str]] = field(default_factory=dict)
    # The engine grew a rule graph (step 454): its tags and its ``way_in`` are the rules'
    # word, even when there are none. False (the classic engine): the layout draws its water
    # columns, hidden walls and entryway shape as it did before step 454.
    ruled: bool = False
    # The entrance's ``way_in`` (``Node.way_in``: each shape's weight) and the shape drawn at
    # them (``way_in_shape``). Empty and None: the rules asked for no entryway.
    way_in: Tuple[Tuple[str, float], ...] = ()
    way_in_shape: Optional[str] = None
    # The District cut the graph was shaped by before placement (S-456 task 6,
    # ``districts.shape_graph``): each room's District, index-aligned with ``rooms``. Job B
    # cuts the same (``partition_districts``' ``given``). None: the graph was not shaped.
    district_cut: Optional[List[int]] = None


class LayoutEngine(Protocol):
    name: str
    sizes_rooms: bool                    # True: Job B's role bias leaves sizes alone

    def generate(self, ctx: LayoutContext, room_count: int,
                 envelope: Optional[Envelope]) -> EngineResult: ...


class ClassicEngine:
    """TinyKeep: scatter → separate → Delaunay → MST + a few loop edges."""

    name = "classic"
    sizes_rooms = False

    def generate(self, ctx: LayoutContext, room_count: int,
                 envelope: Optional[Envelope]) -> EngineResult:
        rooms = self._scatter_rooms(ctx, room_count, envelope)
        ctx.separate(rooms)
        edges = [Edge(i, j) for i, j in self._connect_rooms(ctx, rooms)]
        return EngineResult(rooms=rooms, edges=edges)

    def _scatter_rooms(self, ctx: LayoutContext, room_count: int,
                       envelope: Optional[Envelope] = None) -> List[RoomSpec]:
        """
        Scatter rooms inside an ellipse. Sizes drawn from a normal
        distribution around the theme's room scale so a few rooms are large
        (hubs) and most are smaller (connective), à la TinyKeep; a room-graph
        zone (``ctx.footprint_spread``) draws them in stock's proportions
        round the medium side instead (``semantics.room_footprint``; random
        placement task 11). With an Envelope the ellipse is centred on its
        footprint and no wider than it.
        """
        mean_side = (ctx.room_min + ctx.room_max) / 2
        std_side = (ctx.room_max - ctx.room_min) / 3
        # Ellipse radius grows with room count so rooms have space to separate.
        spread = mean_side * (0.8 + 0.5 * room_count)
        if ctx.hall_spread != 1.0:
            # A plan's Hall length (step 30): wider apart, longer halls.
            spread *= ctx.hall_spread
        ox = oy = 0.0
        if envelope is not None:
            spread = min(spread, 2.0 * max(0.0, envelope.inradius - mean_side / 2))
            ox, oy = envelope.centre

        rooms: List[RoomSpec] = []
        for i in range(room_count):
            # Random point in an ellipse (slightly wider than tall for a
            # natural footprint ratio).
            px, py = self._rand_in_ellipse(ctx.rng, spread, spread * 0.75)
            if ctx.footprint_spread is not None:
                from . import semantics
                w, d = semantics.room_footprint(ctx.room_min, ctx.build.race, ctx.rng,
                                                ctx.footprint_spread)
            else:
                w = max(ctx.room_min * 0.6, ctx.rng.gauss(mean_side, std_side))
                d = max(ctx.room_min * 0.6, ctx.rng.gauss(mean_side, std_side))
            rooms.append(RoomSpec(
                id=f"room_{i}",
                center_x=px + ox, center_y=py + oy, floor_z=0.0,
                width=w, depth=d, height=ctx.ceiling,
            ))
        return rooms

    @staticmethod
    def _rand_in_ellipse(rng: random.Random, rx: float, ry: float) -> Point:
        t = 2 * math.pi * rng.random()
        u = rng.random() + rng.random()
        r = (2 - u) if u > 1 else u
        return rx * r * math.cos(t) / 2, ry * r * math.sin(t) / 2

    def _connect_rooms(self, ctx: LayoutContext,
                       rooms: List[RoomSpec]) -> List[Tuple[int, int]]:
        """
        Build a connection graph via Delaunay triangulation, reduce it to a
        minimum spanning tree (guarantees reachability, mostly tree-shaped),
        then add back a few edges to create loops/alternate paths. Returns a
        list of (i, j) room-index edges.
        """
        n = len(rooms)
        if n <= 1:
            return []
        if n == 2:
            return [(0, 1)]

        pts = [(r.center_x, r.center_y) for r in rooms]

        # Candidate edges from Delaunay triangulation (fall back to a chain if
        # scipy/Delaunay is unavailable or degenerate — e.g. collinear points).
        candidate = self._delaunay_edges(pts)
        if not candidate:
            return [(i, i + 1) for i in range(n - 1)]

        # Minimum spanning tree over candidate edges (Kruskal).
        weighted = sorted(
            candidate,
            key=lambda e: (pts[e[0]][0] - pts[e[1]][0]) ** 2
                          + (pts[e[0]][1] - pts[e[1]][1]) ** 2,
        )
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        mst: List[Tuple[int, int]] = []
        extra: List[Tuple[int, int]] = []
        for i, j in weighted:
            ri, rj = find(i), find(j)
            if ri != rj:
                parent[ri] = rj
                mst.append((i, j))
            else:
                extra.append((i, j))

        # Add back ~12% of the non-tree edges for loops/alternate routes.
        ctx.rng.shuffle(extra)
        n_add = max(0, int(len(extra) * 0.12))
        mst.extend(extra[:n_add])
        return mst

    @staticmethod
    def _delaunay_edges(pts: List[Point]) -> List[Tuple[int, int]]:
        """Delaunay triangulation edges via scipy; empty list on failure."""
        try:
            import numpy as np
            from scipy.spatial import Delaunay
            tri = Delaunay(np.array(pts))
            edges = set()
            for simplex in tri.simplices:
                for a in range(3):
                    for b in range(a + 1, 3):
                        i, j = int(simplex[a]), int(simplex[b])
                        edges.add((min(i, j), max(i, j)))
            return list(edges)
        except Exception:
            return []


# Rule sets ship here (rules/topology/: base sets, layers/, themes.toml).
RULES_DIR = Path(__file__).resolve().parent.parent / "rules" / "topology"


def is_vertical(rule) -> bool:
    """A vertical rule (design "Rule format"): its replacement has an
    ``above`` / ``below`` edge."""
    return any(e.rel in ("above", "below") for e in rule.edges)


def opens_level(rule) -> bool:
    """A vertical rule whose ``above`` / ``below`` edge reaches an Area: rooms go on
    growing on the other Level (``descent``, ``passage``, ``stair_hall``, ``undercroft``,
    ``tunnel``, ``sunken_burrow``). The rest (``gallery``, ``bridge_hall``, ``crypt``)
    hang finished rooms on the other Level, a dead end of one or two rooms."""
    from .topology.graph import AREA
    kinds = {n.id: n.kind for n in rule.replace}
    return any(e.rel in ("above", "below") and AREA in (kinds.get(e.a), kinds.get(e.b))
               for e in rule.edges)


def scale_vertical(rule_set: "RuleSet", factor: float) -> "RuleSet":
    """*rule_set* with its vertical rules' recipe weights times *factor*. Factor 0
    takes every vertical rule out of its stages (``flat``); factor 1 is the set as is.
    Any other factor scales only the rules that open a Level (``opens_level``): a
    dead-end room over a hall (``gallery``) puts a Level change in but never a tenth
    of the floor on that Level, and each one spends a link of the Area it hangs off.
    Doubled, they filled the Areas' four links before a ``stair_hall`` (which needs
    its Area at two) could open a wing below, so ``dramatic`` counted fewer Levels
    than ``moderate`` (S-432 task 7, ``tests/test_topology_levels.py`` V7)."""
    if factor == 1.0:
        return rule_set
    vertical = {name for name, r in rule_set.rules.items() if is_vertical(r)}
    scaled = vertical if factor <= 0 else {n for n in vertical
                                           if opens_level(rule_set.rules[n])}
    recipe = tuple(
        replace(stage, apply={k: w * factor if k in scaled else w
                              for k, w in stage.apply.items()
                              if not (k in scaled and w * factor <= 0)})
        for stage in rule_set.recipe)
    return replace(rule_set, recipe=recipe)


#: A ``branching`` zone's dead-end share (S-432-Req-3): stock's branchiest, Sebilis, 0.39 (step
#: 390 design, "Stock bands"). ``fork_branches`` forks rooms in line until this many are dead ends.
BRANCHING_DEAD = 0.39
#: No fork gives a room more links than this (the grammar's degree cap, ``layout.LOOP_DEGREE``).
FORK_DEGREE = 4
#: The edge tags a fork moves with its link (step 457: ``drop`` says only "this link may drop",
#: so a link carrying it forks as a plain one would); any other tag keeps its link in place.
_MAY_MOVE = frozenset(("drop",))


def fork_branches(graph, share: float = BRANCHING_DEAD) -> List[Tuple[str, str, str]]:
    """A ``branching`` zone's grown graph with its side ways forked into dead ends
    (S-432-Req-3, step 390 design proposal 8), before it is placed. A room ``m`` in line off
    the main way (two links, to ``a`` and ``b``), where the link to ``b`` is the only way to
    ``b``'s side, hands that side to ``a``: ``m`` is a dead end off ``a``, and ``a`` gains a
    way, often to a hub. Only a room on ``a``'s Level forks (the ``a``-``m`` link is ``level``
    or ``any``), and ``a``-``b`` takes ``m``-``b``'s relation, so every room keeps its Level;
    the link moved is a bridge, so no loop moves. ``a`` is no dead end itself (each fork adds
    one) and has under ``FORK_DEGREE`` links; a tagged link (a bridge hall's) stays, but a
    ``drop`` one forks with its tag (``_MAY_MOVE``). The main
    way (a shortest path from the entrance to the ``deep`` room) is left as grown, so the deep
    end stays as deep. The smallest side first, until ``share`` of the rooms are dead ends or
    no room forks; a zone already there is left alone. No rng. Changes ``graph`` in place and
    returns the forks, ``(m, a, b)`` each."""
    from collections import deque
    from .topology.graph import _FLIP
    rooms = [n.id for n in graph.rooms()]
    kind = {n.id: n.kind for n in graph.rooms()}
    entrance = next((r for r in rooms if kind[r] == "entrance"), None)
    deep = next((r for r in rooms if kind[r] == "deep"), None)
    if entrance is None or len(rooms) < 4:
        return []
    way = {entrance}
    if deep is not None:
        prev = {entrance: None}
        todo = deque([entrance])
        while todo:
            cur = todo.popleft()
            for nxt in graph.neighbours(cur):
                if nxt not in prev:
                    prev[nxt] = cur
                    todo.append(nxt)
        cur = deep if deep in prev else None
        while cur is not None:
            way.add(cur)
            cur = prev[cur]

    def side(start: str, cut: str) -> set:
        """The rooms reached from ``start`` without crossing to ``cut``."""
        seen, todo = {start}, [start]
        for cur in todo:
            for nxt in graph.neighbours(cur):
                if nxt not in seen and not (cur == start and nxt == cut):
                    seen.add(nxt)
                    todo.append(nxt)
        return seen

    forks: List[Tuple[str, str, str]] = []
    while graph.dead_end_share() < share - 1e-9:
        best = None
        for m in rooms:
            if m in way or graph.degree(m) != 2:
                continue
            for a, b in (graph.neighbours(m), graph.neighbours(m)[::-1]):
                to_b, to_m = graph.edge(m, b), graph.edge(a, m)
                if (to_b.tags - _MAY_MOVE or to_m.rel not in ("level", "any") or graph.has_edge(a, b)
                        or not 2 <= graph.degree(a) < FORK_DEGREE):
                    continue
                beyond = side(b, m)
                if m in beyond:                      # m-b on a loop: not a bridge
                    continue
                key = (len(beyond), m, b)
                if best is None or key < best[0]:
                    best = (key, m, a, b, to_b.rel)
        if best is None:
            break
        _key, m, a, b, rel = best
        moved = graph.edge(m, b).tags & _MAY_MOVE
        graph.remove_edge(m, b)
        graph.add_edge(a, b, rel, moved)
        forks.append((m, a, b))
    if forks and any(graph.degree(a) >= FORK_DEGREE for _m, a, _b in forks):
        return forks
    # No fork made a hub (a zone grown at or near the share forks once or not at all): one
    # side way re-hangs instead. ``m`` has three links; its link to ``b``, a bridge off the
    # main way, moves to ``a``, another of ``m``'s neighbours with three links, so ``a`` is a
    # hub and no room is a dead end that wasn't. The same Level and tag rules as a fork.
    best = None
    for m in rooms:
        if graph.degree(m) != 3:
            continue
        for a in graph.neighbours(m):
            if graph.degree(a) != FORK_DEGREE - 1 or graph.edge(a, m).rel not in ("level", "any"):
                continue
            for b in graph.neighbours(m):
                if b == a or b in way or graph.has_edge(a, b) or graph.edge(m, b).tags - _MAY_MOVE:
                    continue
                beyond = side(b, m)
                if m in beyond or a in beyond:
                    continue
                key = (len(beyond), m, a, b)
                if best is None or key < best[0]:
                    best = (key, m, a, b, graph.edge(m, b).rel)
    if best is not None:
        _key, m, a, b, rel = best
        moved = graph.edge(m, b).tags & _MAY_MOVE
        graph.remove_edge(m, b)
        graph.add_edge(a, b, rel, moved)
        forks.append((m, a, b))
    return forks


def scale_chances(rule_set: "RuleSet", tag: str, factor: float) -> "RuleSet":
    """*rule_set* with every rule's chance of *tag* (``Rule.chances``) times *factor*, at most
    1; factor 0 takes those chances out (step 454: the Hidden walls control on ``hidden``, as
    the Verticality control scales the vertical rules' weights). Factor 1 is the set as is. The
    draws stay where they are (``rewrite.chance_draw``), so a larger factor tags the edges a
    smaller one tags and more."""
    if factor == 1.0:
        return rule_set
    rules = {}
    for name, r in rule_set.rules.items():
        if not any(t == tag for _i, t, _p in r.chances):
            rules[name] = r
            continue
        rules[name] = replace(r, chances=tuple(
            (i, t, min(1.0, p * factor) if t == tag else p) for i, t, p in r.chances
            if t != tag or factor > 0))
    return replace(rule_set, rules=rules)


def entry_stream(seed: Optional[int]) -> random.Random:
    """The entryway's stream (step 346), salted off the build seed (``:entry``), so no other
    draw moves: its first value is the shape (``way_in_shape``), the rest the passage's
    lengths, legs and turns (``LayoutGenerator._add_entryway``)."""
    return random.Random(f"{seed}:entry")


def way_in_shape(weights: Tuple[Tuple[str, float], ...], seed: Optional[int]) -> Optional[str]:
    """The entryway's shape at the entrance's ``way_in`` weights (step 454, S-454 decision
    9): the first value of the build's entry stream, so at stock's weights it is the shape
    the layout drew there before the rules did. None for no weights (no entryway)."""
    if not weights:
        return None
    shapes, w = zip(*weights)
    return entry_stream(seed).choices(shapes, weights=w)[0]


def without_bridges(rule_set: "RuleSet") -> "RuleSet":
    """*rule_set* without the rules that lay a ``bridge``-tagged edge: with
    stacking off there are no Levels to bridge (step 7 task 11)."""
    bridges = {name for name, r in rule_set.rules.items()
               if any("bridge" in e.tags for e in r.edges)}
    recipe = tuple(
        replace(stage, apply={k: w for k, w in stage.apply.items() if k not in bridges})
        for stage in rule_set.recipe)
    return replace(rule_set, recipe=recipe)


def deep_to_far_end(graph) -> Optional[str]:
    """The rules' ``deep`` room (the climax) moved to the room farthest from the entrance
    (S-432-Req-1, step 390 design proposal 1): the rules grow side ways past it (a raced
    deep end's hub, a crossroads' wing), so a 30-room warren's deep end sat 1-2 links in
    against a deepest room 6-11 in. When the deep room is short of the farthest, it swaps
    kind, size and shape with the farthest room (the biggest size class of those, then the
    most links, then the id), so the zone's size mix and every edge stay as grown. No rng.
    Changes ``graph`` in place; returns the room that became the deep end, or None."""
    from collections import deque
    from .topology.graph import SIZE_CLASSES
    entrance = next((n.id for n in graph.rooms() if n.kind == "entrance"), None)
    deep = next((n.id for n in graph.rooms() if n.kind == "deep"), None)
    if entrance is None or deep is None:
        return None
    hops = {entrance: 0}
    todo = deque([entrance])
    while todo:
        cur = todo.popleft()
        for nxt in graph.neighbours(cur):
            if nxt not in hops:
                hops[nxt] = hops[cur] + 1
                todo.append(nxt)
    far = max(hops.values())
    if hops.get(deep, -1) >= far:
        return None
    rank = {c: k for k, c in enumerate(SIZE_CLASSES)}
    target = max((r for r, h in hops.items() if h == far),
                 key=lambda r: (rank.get(graph.node(r).size, -1), graph.degree(r),
                                [-ord(c) for c in r]))
    a, b = graph.node(deep), graph.node(target)
    graph.replace_node(replace(a, kind=b.kind, size=b.size, shape=b.shape))
    graph.replace_node(replace(b, kind=a.kind, size=a.size, shape=a.shape))
    return target


def shape_districts(graph, ctx: "LayoutContext", room_count: int):
    """The grown graph with its District relationship laid in before placement (S-456
    task 6, ``districts.shape_graph``), and the cut it was shaped by (node id -> District);
    the graph itself and None where nothing is shaped. Draws on a copy of the rng."""
    from . import districts as _districts
    from .topology import embed
    k = _districts.district_count(room_count, True) if ctx.districted else 1
    entrance = next((n.id for n in graph.rooms() if n.kind == "entrance"), None)
    if k < 2 or entrance is None or ctx.topology in ("linear", "looped"):
        return graph, None
    order = embed.bfs_order(graph)
    idx = {r: i for i, r in enumerate(order)}
    edges = [(idx[e.a], idx[e.b]) for e in graph.edges() if e.a in idx and e.b in idx]
    rng = random.Random()
    rng.setstate(ctx.rng.getstate())
    shaped = _districts.shape_graph(len(order), edges, idx[entrance], k,
                                    ctx.district_relationship, rng)
    if shaped is None:
        return graph, None
    out = graph.copy()
    for a, b in shaped.dropped:
        out.remove_edge(order[a], order[b])
    # Each new Threshold takes the relation and tags of the link its District was entered by
    # (a `drop` tag lets an abandoned District's Threshold drop, step 457).
    for (a, b), (p, c) in zip(shaped.added, shaped.was):
        if not out.has_edge(order[a], order[b]):
            old = graph.edge(order[p], order[c])
            out.add_edge(order[a], order[b], old.rel, old.tags)
    return out, {order[i]: d for i, d in enumerate(shaped.assign)}


def climax_groups(graph, order: List[str], ctx: "LayoutContext",
                  room_count: int, cut: Optional[Dict[str, int]] = None
                  ) -> List[Tuple[str, List[str]]]:
    """Each climax Job B will name, with the rooms of its District (or of the zone), as
    node ids (S-440-Req-1). A zone with Districts is cut as Job B cuts it
    (``districts.partition_districts`` from the rules' entrance, on a copy of the rng as it
    stands once every room is drawn: nothing in the engine draws after that), and each
    District's climax is its deepest room (``districts.district_climaxes``). A zone without
    is one group, its climax the rules' deep end. A districted zone whose links Job B
    reshapes first (``linear``, ``looped``) has none: its cut can't be read here."""
    from . import districts as _districts
    deep = next((n.id for n in graph.rooms() if n.kind == "deep"), None)
    entrance = next((n.id for n in graph.rooms() if n.kind == "entrance"), None)
    k = _districts.district_count(room_count, True) if ctx.districted else 1
    if k < 2 or entrance is None:
        return [(deep, list(order))] if deep is not None else []
    if ctx.topology in ("linear", "looped"):
        return []
    idx = {r: i for i, r in enumerate(order)}
    edges = [(idx[e.a], idx[e.b]) for e in graph.edges()]
    rng = random.Random()
    rng.setstate(ctx.rng.getstate())
    part = _districts.partition_districts(
        order, edges, idx[entrance], k, rng, relationship=ctx.district_relationship,
        given=[cut[r] for r in order] if cut else None)
    if part.k < 2:
        return [(deep, list(order))] if deep is not None else []
    climaxes = _districts.district_climaxes(part, part.edges, idx[entrance])
    return [(order[c], [order[i] for i in range(len(order)) if part.assign[i] == d])
            for d, c in enumerate(climaxes)]


def climaxes_drawn_big(graph, order: List[str], sizes: Dict[str, Tuple[float, float, float]],
                       ctx: "LayoutContext", room_count: int, keep=(),
                       cut: Optional[Dict[str, int]] = None) -> List[Tuple[str, str]]:
    """Each climax within the climax's size bias of its District's biggest room
    (S-440-Req-1): the rules size the rooms before pacing knows which one is deepest, so a
    District's deepest room (``climax_groups``) is often a small draw past a hall. Where a
    room of its group outgrows it by more than ``layout.CLIMAX_FOOTPRINT`` squared, the
    climax is drawn up to the lead a great hall keeps over every room
    (``embed.HALL_LEAD`` of the biggest such room's floor, ``climax_grown``), keeping its own
    shape, and that room keeps its draw; the record gives the climax the bigger of the two
    size classes after (``GraphEngine.generate``). Each room keeps its kind. Never a room in
    *keep* (an Envelope's way in, drawn to hold its Tunnel; a raced zone's great hall, the
    biggest room, ``embed.crown_hall``). Reads the graph and draws no rng; changes *sizes*
    in place and returns the (climax, room) pairs grown.

    Until step 440 task 7 the two traded draws, so the big room took the climax's small
    one. That room is most often a linked room mid-zone, and drawn small its links pack
    close (they lean to throats, ``embed.THROAT_LEAN``): the long corridors a cave winds at
    Winding 2 went short. Over cave seeds 0-159 Winding 2's mean stray over Winding 1's
    read 1.65 traded against 1.97 with no trade; the big room shrunk alone 1.62, the climax
    grown alone 1.81, placed at that size. Placed at its own draw and grown in place after
    (``GraphEngine._grow_in_place``), 1.93."""
    from .layout import CLIMAX_FOOTPRINT
    from .topology import embed
    bias = CLIMAX_FOOTPRINT ** 2
    pos = {r: k for k, r in enumerate(order)}
    area = lambda r: sizes[r][0] * sizes[r][1]  # noqa: E731
    grown = []
    for climax, members in climax_groups(graph, order, ctx, room_count, cut):
        if climax in keep:
            continue
        pool = [r for r in members if r != climax and r not in keep]
        if not pool:
            continue
        big = max(pool, key=lambda r: (area(r), -pos[r]))
        if area(big) <= bias * area(climax) + 1e-6:
            continue
        sizes[climax] = climax_grown(sizes[climax], sizes[big], embed.HALL_LEAD)
        grown.append((climax, big))
    return grown


def climax_grown(own: Tuple[float, float, float], big: Tuple[float, float, float],
                 share: float = 1.0) -> Tuple[float, float, float]:
    """A climax draw *own* (width, depth, ceiling) grown to *share* of the floor of draw
    *big*, its shape kept where it fits: both sides scaled alike, neither past *big*'s longer
    side (the band top the big room was drawn within), the other side taking up the rest of
    the floor to that side too; the ceiling the higher of the two. A draw already that big
    keeps its floor."""
    w, d, h = own
    bw, bd, bh = big
    cap = max(bw, bd)
    floor = share * bw * bd
    if w * d >= floor:
        return w, d, max(h, bh)
    f = math.sqrt(floor / (w * d))
    w, d = w * f, d * f
    if w > cap:
        w, d = cap, min(cap, floor / cap)
    elif d > cap:
        w, d = min(cap, floor / cap), cap
    return w, d, max(h, bh)


class GraphEngine:
    """Graph rewriting (design "Placement"): a rule set grows a Topology_Graph
    of exactly n rooms, its placement lays the rooms out, and each grammar
    edge becomes an edge with its vertical relation.

    ``rule_set`` is a loaded ``RuleSet`` (used as is) or a base set's name
    (the theme's layers still apply when they fit it); ``theme`` overrides
    the build's dungeon theme. With neither, the set comes from
    ``ctx.build.theme`` through ``rules/topology/themes.toml``.

    Two options for a placement inside an Envelope (the outdoor dungeon sets
    them per attempt; an Envelope-free layout ignores both):
    ``facing`` picks which of ``embed.face_entry``'s ranked turns/mirrors
    faces the entrance room toward the way in (0 the best; ``facings`` of
    them), and ``entrance_side`` is the least width and depth of the rules'
    entrance room (the wall facing the way in has to hold a Tunnel), whatever
    the zone's room scale.

    ``stacking`` (step 7, task 4; off by default) gives the rooms Levels from
    the rules' vertical relations (``embed.assign_levels``) and places them
    in 3D: rooms on different Levels may overlap in plan, stair edges pull
    together, and separation runs within each Level. The result then carries
    ``levels`` and ``level_height``. Vertical rules need Levels (task 6):
    with stacking off the set's vertical rules are left out
    (``scale_vertical`` x 0, the Verticality control's ``flat``), so every
    room is on one Level; with it on their weights are times
    ``vertical_weight`` (``moderate`` 1, ``dramatic`` 2; ``ai/expand.py``).
    An explicit ``vertical_weight`` applies with stacking off too (the
    outdoor dungeon keeps them as ramp hints at ``flat``).
    A build with one Level is the same with stacking on or off.

    ``descend`` (step 7 task 7, the outdoor dungeon: its Tunnel enters at the
    top Level, and it should use more than one) keeps every Level at or
    below the entrance's. The graph is grown again, up to
    ``DESCEND_TRIES`` times in all, until its Levels go one way only and
    there are at least two; one whose Levels all go up is turned over
    (every Level negated and every edge's relation flipped: towers become
    cellars). Out of tries, the first one-way graph is kept (else the last,
    turned the way most of it goes with the rest pulled up to the
    entrance's Level), and a graph on one Level puts its deep end (the
    ``deep`` room, else the last room placed) a Level down.
    """

    name = "graph"
    sizes_rooms = True
    facings = 8              # len(embed.FACINGS)
    facing: int = 0
    entrance_side: float = 0.0
    DESCEND_TRIES = 8
    # Levels a ``descend`` build asks for (step 40 task 1): the Verticality's, set by the
    # outdoor dungeon (``stages.attach_rooms``: ``moderate`` two, ``dramatic`` three).
    descend_levels: int = 2
    # Jitter draws a jittered Envelope build tries for its entrance room to
    # face the way in (``generate``).
    ENTRY_DRAWS = 8
    # Placements an engine keeps for an Envelope build to reuse (``generate``).
    PLACED_KEPT = 256
    # Grown graphs an engine keeps, by the rng state they were grown from (``generate``).
    GROWN_KEPT = 256

    def __init__(self, rule_set: Union[str, "RuleSet", None] = None,
                 theme: Optional[str] = None,
                 rules_dir: Union[str, Path, None] = None, stacking: bool = False,
                 vertical_weight: Optional[float] = None, descend: bool = False):
        self.rule_set = rule_set
        self.stacking = stacking
        self.vertical_weight = vertical_weight
        self.descend = descend
        self.theme = theme
        self.rules_dir = Path(rules_dir) if rules_dir is not None else RULES_DIR
        self._loaded: Dict[Tuple[Optional[str], Optional[str]], "RuleSet"] = {}
        self._placed: Dict[tuple, Dict[str, Tuple[float, float]]] = {}
        self._grown: Dict[tuple, tuple] = {}

    def rules_for(self, theme: Optional[str]) -> "RuleSet":
        from .topology.ruleset import RuleSet, load_for_theme
        if isinstance(self.rule_set, RuleSet):
            return self.rule_set
        theme = self.theme if self.theme is not None else theme
        key = (theme or None, self.rule_set or None)
        if key not in self._loaded:
            self._loaded[key] = load_for_theme(self.rules_dir, theme, self.rule_set or None)
        return self._loaded[key]

    def generate(self, ctx: LayoutContext, room_count: int,
                 envelope: Optional[Envelope]) -> EngineResult:
        from .topology import embed
        from .topology.rewrite import grow

        weight = self.vertical_weight
        if weight is None:
            weight = 1.0 if self.stacking else 0.0
        rs = scale_vertical(self.rules_for(ctx.build.theme), weight)
        from .topology.graph import HIDDEN
        rs = scale_chances(rs, HIDDEN, ctx.hidden_scale)
        if not self.stacking:
            rs = without_bridges(rs)
        branching = ctx.topology == "branching"
        if room_count < 1:
            return EngineResult(rooms=[], edges=[], record=self._record(rs, None, [], {}, []))
        # The graph is grown from the rng alone (with the rules and the build), so the same
        # rng state grows the same graph and leaves the rng where it left it. An Envelope
        # build grows the same draws again and again (``plan_dungeon`` lays each try out
        # with the same seed, and every move toward the way in again), so the engine keeps
        # what it grew and puts the rng where growing it left it (step 37 task 1).
        gkey = (id(self.rules_for(ctx.build.theme)), weight, ctx.hidden_scale, self.stacking,
                self.descend, self.descend_levels, room_count, ctx.build, branching,
                ctx.rng.getstate())
        kept = self._grown.get(gkey)
        if kept is not None:
            grown, after = kept
            ctx.rng.setstate(after)
        else:
            grown = grow(rs, room_count, rng=ctx.rng, context=ctx.build)
            if self.stacking and self.descend:
                grown = self._descending(rs, room_count, ctx, grown)
            if branching:
                # More dead ends and forks off the way (S-432-Req-3), as grown otherwise.
                fork_branches(grown.graph)
            # The climax at the deep end (S-432-Req-1): kept with the graph, so an Envelope
            # build's repeat draws see the same deep room.
            deep_to_far_end(grown.graph)
            # The theme's wings claim branches the rules grew (S-439-Req-1): after the
            # climax has moved, so no wing claims its branch.
            from .topology.wings import claim_wings
            grown.stats["wings"] = claim_wings(grown.graph, rs.wings, ctx.rng)
            if len(self._grown) >= self.GROWN_KEPT:
                self._grown.pop(next(iter(self._grown)))
            self._grown[gkey] = (grown, ctx.rng.getstate())
        flip = False
        if self.stacking and self.descend:
            lv = embed.assign_levels(grown.graph).values()
            flip = max(lv) > -min(lv)
        graph = grown.graph
        cut = None
        if envelope is None:
            # The District relationship laid in before placement (S-456 task 6).
            graph, cut = shape_districts(graph, ctx, room_count)
        order = embed.bfs_order(graph)
        # Rooms are placed at their final size: each class's point in the
        # race's bands (step 7 task 17), before placement, and nothing scales
        # them again (step 6 task 20: scaled after placement, the rooms pushed
        # into each other, re-separation moved them onto shared walls and Job
        # B split or dropped the loops).
        race = ctx.build.race or ""
        # A room with a dais is an important room, so the dais is drawn first (S-426-Req-1):
        # each room on one stream of its own (the rest of the build's draws are as before),
        # at the odds that any recipe it may take puts one up, and a dais room is drawn at
        # the top of its race's bands (``embed.dais_size``).
        dais = self._dais_rooms(graph, order, ctx)
        sizes = {r: (embed.dais_size if dais.get(r, (False,))[0] else embed.room_size)(
                     graph.node(r).size, race, ctx.rng, ctx.size_shift, ctx.height_shift)
                 for r in order}
        # A raced zone's great hall (its most-linked huge room) is its biggest (step 415).
        hall = embed.crown_hall(graph, sizes, race)
        # A courtyard takes the biggest draw left (S-455 task 8), any race.
        embed.crown_courtyard(graph, sizes, hall)
        entrance = next((n.id for n in graph.rooms() if n.kind == "entrance"), None)
        # Each climax drawn within the climax's size bias of its District's biggest room
        # (S-440-Req-1) is grown toward that room's floor. Outside an Envelope the rooms are
        # placed at the climax's own draw and it grows in place after (``_grow_in_place``).
        drawn = dict(sizes)
        big_climaxes = climaxes_drawn_big(
            graph, order, sizes, ctx, room_count,
            keep={r for r in (hall, entrance if envelope is not None else None) if r}, cut=cut)
        in_place = envelope is None and bool(big_climaxes)
        if envelope is not None and entrance is not None and self.entrance_side > 0:
            w, d, h = sizes[entrance]
            sizes[entrance] = (max(w, self.entrance_side), max(d, self.entrance_side), h)
        if envelope is not None:
            # A raced great hall under a hill is placed at the size Job B keeps
            # (``layout.ENVELOPE_SIDE_TOP``), not the band's top (step 401, ``embed.cap_halls``).
            from .layout import ENVELOPE_SIDE_TOP
            embed.cap_halls(sizes, race, ENVELOPE_SIDE_TOP)
        half = {r: (w / 2, d / 2) for r, (w, d, _h) in sizes.items()}
        place = embed.PLACEMENT_FUNCS[rs.placement]
        run_factor = ctx.run_factor
        short_halls = rs.hall < 1.0 and envelope is None
        if rs.hall != 1.0 and envelope is None:
            # The theme's hall length (S-459-Req-1) on the run; an Envelope build's fit to
            # the hill shrinks any run back, so it is left alone (step 30 decision 2).
            run_factor = (embed.RUN_FACTOR if run_factor is None else run_factor) * rs.hall
            if short_halls:
                # A short run packs the rooms round the entrance: its way in is held open
                # (S-459 task 7, ``embed.way_in_room``).
                place = functools.partial(place, way_in=True)
        if run_factor is not None:
            place = functools.partial(place, run_factor=run_factor)
        jittered = ctx.jitter
        bearing = jittered and ctx.bearing and envelope is None
        if jittered:
            # An Envelope build takes its own spacing and offset floor: the
            # fit to the hill shrinks the layout (``embed.ENVELOPE_JITTER``).
            # A cave without one places by bearing (task 10).
            extra = ({"ranges": embed.ENVELOPE_JITTER} if envelope is not None else
                     {"bearing": True} if bearing else {})
            place = functools.partial(place, jitter=True, seed=ctx.seed, **extra)
        # The theme's adjoining rooms (S-459-Req-2): a built placement (no jitter, no
        # Envelope: a hill's fit would pull them apart again) makes that share of its links
        # throats, as a cave's bearing placement does.
        adjoin = rs.adjoin if not jittered and envelope is None else 0.0
        if adjoin > 0:
            place = functools.partial(place, seed=ctx.seed, adjoin=adjoin)
        # A jittered Envelope build (an outdoor dungeon, random placement task
        # 3) draws its jitter again, up to ENTRY_DRAWS times, while no facing
        # puts the rules' entrance room nearest the way in (the pacing's
        # entrance, where the Tunnel goes; an offset neighbour can stand out
        # past it). Then once more with the entrance room's neighbours
        # centred on its walls, as on the lattice (case a of
        # tests/test_outdoor_levels.py, a hub entrance). The first draw is
        # kept if none faces it. A first draw whose entrance room is flanked
        # skips the other draws for the centred try (task 8).
        tries = [{}]
        if jittered and envelope is not None and entrance is not None:
            tries = ([{}] + [{"draw": d} for d in range(1, self.ENTRY_DRAWS)]
                     + [{"centred": entrance}])
        gap = ctx.corridor_width + 1.0
        # Levels go in before placement (step 7): heights as the rooms are
        # placed.
        levels = level_h = storeys = None
        if self.stacking:
            levels = embed.assign_levels(graph)
            if flip:
                levels = {r: -lv for r, lv in levels.items()}
            if self.descend:
                levels = {r: min(lv, 0) for r, lv in levels.items()}
                if len(set(levels.values())) == 1 and len(order) > 1:
                    deep = next((n.id for n in graph.rooms() if n.kind == "deep"), order[-1])
                    if deep == entrance:
                        deep = order[-1]
                    levels[deep] = -1
                self._deepen(graph, order, entrance, levels)
            heights = {r: sizes[r][2] for r in order}
            level_h = embed.level_height(list(heights.values()))
            storeys = embed.storeys(levels, heights, level_h)
            # A raced zone's stair lands in a room that holds it (step 401, ``embed.stair_floor``).
            if embed.stair_floor(graph, levels, sizes, race):
                half = {r: (w / 2, d / 2) for r, (w, d, _h) in sizes.items()}
        kw = {"storeys": storeys} if storeys is not None else {}
        grown_half = half
        if in_place:
            half = dict(half)
            for c, _b in big_climaxes:
                half[c] = (drawn[c][0] / 2, drawn[c][1] / 2)
        # The placement reads nothing from the rng, so the same graph, sizes
        # and options always give the same centres. An Envelope build lays
        # the same graph out again and again (``plan_dungeon`` tries each
        # facing at a size, with the same seed), so it keeps what it placed
        # (random placement task 8: the entry draws made that the bulk of a
        # big outdoor dungeon's time).
        key = None
        if envelope is not None:
            key = (rs.placement, tuple(graph.nodes()), tuple(graph.edges()), tuple(order),
                   tuple(half[r] for r in order), ctx.corridor_width, gap,
                   tuple(sorted(storeys.items())) if storeys is not None else None,
                   ctx.run_factor, jittered, ctx.seed, entrance,
                   envelope.inradius,
                   # The way in from the centre (step 35 task 13): the placement and its
                   # facing test (``embed.entry_faced``) read nothing else of the Envelope.
                   None if envelope.entry is None else
                   tuple(round(e - c, 6) for e, c in zip(envelope.entry, envelope.centre)))
        centres = self._placed.get(key) if key is not None else None
        if centres is None:
            k = 0
            while k < len(tries):
                extra = tries[k]
                placed = place(graph, order, half, ctx.corridor_width, gap, **kw, **extra)
                centres = centres or placed
                if len(tries) > 1 and embed.entry_faced(placed, half, envelope, entrance):
                    centres = placed
                    break
                # A first draw whose entrance room is flanked (neighbours on
                # two opposite walls) goes straight to the centred try:
                # hardly any jitter draw of such a graph faces the way in
                # (``embed.entry_flanked``; task 8), and centred a hub
                # entrance can (case a).
                k = (len(tries) - 1 if k == 0 and len(tries) > 1
                     and embed.entry_flanked(graph, placed, half, entrance) else k + 1)
            if key is not None:
                if len(self._placed) >= self.PLACED_KEPT:
                    self._placed.pop(next(iter(self._placed)))
                self._placed[key] = centres
        centres = dict(centres)
        place_half = half
        if in_place:
            self._grow_in_place(graph, [c for c, _b in big_climaxes], centres, half, grown_half)
            half = grown_half
        if envelope is not None:
            # Face the rules' entrance room toward the Envelope's way in (a
            # quarter turn / mirror of the whole layout), so the pacing's
            # entrance, the room nearest the way in, is that room.
            centres, half, swapped = embed.face_entry(centres, half, envelope, entrance,
                                                      rank=self.facing)
            if swapped:
                sizes = {r: (d, w, h) for r, (w, d, h) in sizes.items()}

        rooms: List[RoomSpec] = []
        for k, r in enumerate(order):
            w, d, h = sizes[r]
            x, y = centres[r]
            rooms.append(RoomSpec(id=f"room_{k}", center_x=x, center_y=y, floor_z=0.0,
                                  width=w, depth=d, height=h,
                                  district=graph.node(r).district,
                                  kind=graph.node(r).kind, tags=sorted(graph.node(r).tags),
                                  look=graph.node(r).look))
        # (Separation pushes pairs symmetrically, so an Envelope layout stays
        # centred on the footprint.) Stacked, each Level separates on its own:
        # ``ctx.separate`` (Job B's ``_separate_rooms``) is a plan test, and
        # rooms on different Levels may overlap. A bearing placement's throats
        # (cave clumps task 3), and a theme's adjoining rooms (S-459-Req-2), are held
        # THROAT_GAP apart, doors in line.
        idx = {r: k for k, r in enumerate(order)}
        throats: List[Tuple[int, int]] = []
        sep = {}
        if bearing or adjoin > 0:
            throats = sorted(tuple(sorted((idx[a], idx[b]))) for a, b in
                             (tuple(p) for p in embed.throat_pairs(
                                 graph, order, place_half, storeys, ctx.seed, ctx.corridor_width,
                                 adjoin=adjoin)))
            if throats:
                sep = {"throats": {frozenset((rooms[i].id, rooms[j].id)) for i, j in throats}}
        if levels is None:
            ctx.separate(rooms, **sep)
        else:
            for lv in sorted({levels[r] for r in order}):
                ctx.separate([rooms[k] for k, r in enumerate(order) if levels[r] == lv], **sep)

        from .topology.graph import BREACH, DROP, HIDDEN, SWIM
        layer_tags = frozenset((SWIM, HIDDEN, BREACH, DROP))
        edges: List[Edge] = []
        edge_tags: Dict[FrozenSet[int], FrozenSet[str]] = {}
        for e in graph.edges():
            i, j = idx[e.a], idx[e.b]
            # graph.edge(a, b).rel says where b sits relative to a, as Edge does.
            rel = graph.edge(e.a, e.b).rel
            if flip:
                rel = _FLIP_REL.get(rel, rel)
            edges.append(Edge(i, j, rel))
            if e.tags & layer_tags:
                edge_tags[frozenset((i, j))] = e.tags & layer_tags
        entrance = next((idx[n.id] for n in graph.rooms() if n.kind == "entrance"), 0)
        entry = (rooms[entrance].center_x, rooms[entrance].center_y)
        # The entrance's way in (step 454): its shapes' weights, and the shape drawn at them.
        way_in = next((n.way_in for n in graph.rooms() if n.kind == "entrance"), ())
        # The rules' deep end is the climax (None when the set grew none, as
        # for one room: pacing then takes the deepest by hops).
        climax = next((idx[n.id] for n in graph.rooms() if n.kind == "deep"), None)
        record = self._record(rs, grown, order, idx, edges, graph, rooms)
        for r, (flag, odds) in dais.items():
            rec = record["rooms"][rooms[idx[r]].id]
            rec["dais_room"], rec["dais_odds"] = flag, round(odds, 6)
            if flag:
                rec["drawn"] = embed.dais_class(graph.node(r).size)
        from .topology.graph import SIZE_CLASSES
        rank = {c: k for k, c in enumerate(SIZE_CLASSES)}
        for a, b in big_climaxes:
            # A climax grown to a big room's floor (``climaxes_drawn_big``) is recorded at the
            # bigger size class of the two (its dais class too), so it rounds to tiles as the
            # class it was grown to; its shape, kind and dais draw stay its own.
            ra, rb = (record["rooms"][rooms[idx[r]].id] for r in (a, b))
            to = rb.get("drawn") or rb.get("size")
            for key in ("size", "drawn"):
                if key in ra and rank.get(to, -1) > rank.get(ra[key], -1):
                    ra[key] = to
        room_levels = None
        if levels is not None:
            room_levels = [levels[r] for r in order]
            record["levels"] = {rooms[k].id: lv for k, lv in enumerate(room_levels)}
            record["level_height"] = level_h
        return EngineResult(rooms=rooms, edges=edges, entry=entry, climax=climax,
                            record=record, levels=room_levels, level_height=level_h,
                            jittered=jittered, bearing=bearing, throats=throats,
                            hall=idx[hall] if hall is not None else None,
                            short_halls=short_halls,
                            edge_tags=edge_tags, ruled=True, way_in=way_in,
                            way_in_shape=way_in_shape(way_in, ctx.seed),
                            district_cut=[cut[r] for r in order] if cut else None)

    @staticmethod
    def _grow_in_place(graph, climaxes: List[str], centres: Dict[str, Tuple[float, float]],
                       placed: Dict[str, Tuple[float, float]],
                       grown: Dict[str, Tuple[float, float]]) -> None:
        """Each of *climaxes* placed at its own draw (half-extents *placed*) grows to its
        grown draw (*grown*, ``climaxes_drawn_big``) where it stands, in place on *centres*:
        a climax with one link grows away from that room (its centre moves out along the
        axis it lies off its neighbour by, so the wall facing its way in stays), any other
        about its centre; the separation after makes room. Placed at the grown draw, a
        room's extent sets how far a placement throws its neighbours, so the climax's way in
        ran long and every room past it moved: over cave seeds 0-39 Winding 2's mean stray
        over Winding 1's read 1.49 placed grown, 1.67 grown in place (step 440 task 7)."""
        for c in climaxes:
            links = list(graph.neighbours(c))
            if len(links) != 1:
                continue
            (nx, ny), (cx, cy) = centres[links[0]], centres[c]
            if abs(cx - nx) >= abs(cy - ny):
                cx += math.copysign(grown[c][0] - placed[c][0], cx - nx)
            else:
                cy += math.copysign(grown[c][1] - placed[c][1], cy - ny)
            centres[c] = (cx, cy)

    @staticmethod
    def _dais_rooms(graph, order: List[str], ctx: LayoutContext) -> Dict[str, Tuple[bool, float]]:
        """Each room's dais draw before its size (S-426-Req-1): (drawn a dais room, the odds
        it was drawn at, ``room_layouts.dais_odds`` times ``ctx.dais_scale``), in BFS order, a room with no odds drawing
        nothing. Its stream is seeded from the room stream's state, which it doesn't draw from:
        the sizes stay the room stream's alone, as the build seed only salts the offsets
        (``test_jitter_salt_is_the_build_seed``). Empty where the context names no recipes
        (``ctx.themed`` None): those rooms' dais lines roll their own chance."""
        if ctx.themed is None:
            return {}
        from .room_layouts import dais_odds, load_layouts
        layouts = load_layouts()
        fork = random.Random()
        fork.setstate(ctx.rng.getstate())
        draw = random.Random(f"{fork.random()!r}:dais")
        out: Dict[str, Tuple[bool, float]] = {}
        for r in order:
            odds = min(1.0, ctx.dais_scale * dais_odds(graph.node(r).kind or "", ctx.build.theme or "",
                                                       ctx.themed, ctx.districted, layouts))
            out[r] = (odds > 0 and (odds >= 1.0 or draw.random() < odds), odds)
        return out

    def _descending(self, rs, room_count: int, ctx: LayoutContext, grown):
        """``grown``, or a graph grown again (``descend``): the first whose
        Levels go one way from the entrance and number at least
        ``descend_levels``, within ``DESCEND_TRIES`` graphs in all; else the
        first one-way graph with at least two; else the first one-way graph;
        else the last."""
        from .topology import embed
        from .topology.rewrite import grow

        want = max(2, int(self.descend_levels))
        fallback = two = None
        for k in range(self.DESCEND_TRIES):
            if k:
                grown = grow(rs, room_count, rng=ctx.rng, context=ctx.build)
            lv = list(embed.assign_levels(grown.graph).values())
            if min(lv) >= 0 or max(lv) <= 0:
                if max(lv) - min(lv) + 1 >= want:
                    return grown
                if min(lv) < max(lv):
                    two = two or grown
                fallback = fallback or grown
        return two or fallback or grown

    def _deepen(self, graph, order: List[str], entrance: Optional[str],
                levels: Dict[str, int]) -> None:
        """Give a ``descend`` build's ``levels`` (every room at or below the
        entrance's) the ``descend_levels`` it asks for, where its graph grew fewer
        (step 40 task 1): a part of the graph that hangs off the rest by one
        corridor between two rooms on one Level, with a room on the bottom Level
        in it, goes down a Level whole, so that corridor becomes a stair and
        every other keeps its rise. The part holding the rules' ``deep`` room
        first, the smallest, then the one entered from later in ``order``.
        Repeated until the Levels are asked for or no part goes. The rules grow
        three Levels from the entrance down hardly ever under 12 rooms (Dramatic
        5 rooms: 0 one-way graphs of 40 grown)."""
        want = max(2, int(self.descend_levels))
        nbrs: Dict[str, List[str]] = {r: [] for r in order}
        pairs = []
        for e in graph.edges():
            if e.a in nbrs and e.b in nbrs:
                nbrs[e.a].append(e.b)
                nbrs[e.b].append(e.a)
                pairs.append((e.a, e.b))
        start = entrance if entrance in nbrs else (order[0] if order else None)
        deep = next((n.id for n in graph.rooms() if n.kind == "deep"), None)
        rank = {r: k for k, r in enumerate(order)}
        while start is not None and len(set(levels.values())) < want:
            bottom = min(levels.values())
            best = None
            for a, b in pairs:
                if levels[a] != levels[b]:
                    continue
                seen = {start}
                queue = [start]
                while queue:
                    u = queue.pop()
                    for v in nbrs[u]:
                        if v not in seen and {u, v} != {a, b}:
                            seen.add(v)
                            queue.append(v)
                if a in seen and b in seen:
                    continue                    # on a loop: not one corridor
                far = [r for r in order if r not in seen]
                if not any(levels[r] == bottom for r in far):
                    continue
                inner = b if a in seen else a
                key = (deep not in far, len(far), -rank[inner])
                if best is None or key < best[0]:
                    best = (key, far)
            if best is None:
                return
            for r in best[1]:
                levels[r] -= 1

    @staticmethod
    def _record(rs, grown, order, idx, edges, graph=None, rooms=None) -> dict:
        rec = {
            "engine": "graph",
            "rule_set": rs.name,
            "layers": list(rs.layers),
            "placement": rs.placement,
            "coherence": dict(rs.coherence),
            "applied": [[a.stage, a.rule] for a in grown.applied] if grown else [],
            "rooms": {},
            "edges": [],
        }
        if graph is not None:
            for r in order:
                n = graph.node(r)
                rec["rooms"][rooms[idx[r]].id] = {
                    "kind": n.kind, "size": n.size, "shape": n.shape, "district": n.district, "wing": n.wing,
                    "node": r}
                if n.tags:
                    rec["rooms"][rooms[idx[r]].id]["tags"] = sorted(n.tags)
                if n.look:
                    rec["rooms"][rooms[idx[r]].id]["look"] = n.look
            rec["edges"] = [[rooms[e.i].id, rooms[e.j].id, e.rel] for e in edges]
        return rec


# A relation read the other way up (``GraphEngine.descend`` turning a graph over).
_FLIP_REL = {"above": "below", "below": "above"}


# The one place engine names map to engines.
ENGINES: Dict[str, Type[LayoutEngine]] = {"classic": ClassicEngine, "graph": GraphEngine}
