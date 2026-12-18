"""
generators/topology/rewrite.py
------------------------------
Growing a Topology_Graph by rewrite rules (roadmap step 6, Requirement 4;
design "Growing the graph").

Three parts, each usable on its own:

- :func:`find_matches` lists every placement of a rule's match in a graph.
- :func:`apply_rule` rewrites one placement in place.
- :func:`grow` runs a rule set's recipe from its start graph to exactly n
  rooms, checking the invariants after every application, and records every
  application.

Same discipline as the wilderness rewrite (apply, check, commit, capped), but
no code is shared with ``generators/wilderness/rewrite.py`` (design).

Decisions the design leaves open (task 4):

- **Context.** ``when`` conditions read a :class:`BuildContext` (or any
  mapping with the same keys). :func:`grow` fills ``room_count`` with n when
  the context leaves it unset. With no context, a rule with a ``when`` never
  matches (a missing key fails its condition).
- **Matching.** A placement maps each match node, in match order, to a
  distinct graph node of the same kind. The placement is *induced*: the graph
  edges among the matched nodes are exactly the match edges, so no edge
  between two matched nodes is left for reattach to guess about. A match edge
  with ``rel = "any"`` (the default) accepts any graph relation; any other
  ``rel`` must equal the graph edge's relation read in the same direction
  (``{a = "x", b = "y", rel = "above"}`` needs y's node above x's). A match
  edge's tags must all be on the graph edge. ``match_hops`` distances are
  hop counts over the whole graph, Areas included. Placements come back
  sorted, so a symmetric match (two chambers) is listed once per order.
- **Applying.** A replacement node whose id is a match id keeps that graph
  node's id; if its kind is unchanged it also keeps the graph node's size,
  shape and district (a rule that joins two chambers doesn't resize them), and
  a kind change takes the replacement's attributes. Other replacement nodes
  get fresh ids (``n000``, ``n001``, ... from a counter, skipping ids in use).
  A node with no wing of its own takes the matched nodes' (a wing grows as one).
- **Reattach.** A removed node's outside edges (to nodes outside the match),
  sorted by the outside neighbour's id, are cut into contiguous chunks, one per
  target in the listed order, earlier targets taking the larger chunks: edge i
  of E goes to target ``i * k // E`` of k. Each moved edge keeps its relation
  and tags, read from the new end (``rel`` still says where the outside node
  sits). If two moved edges would land on one node pair, the application is
  illegal and rejected.
- **Degree.** Every node, Areas included, has at most 4 neighbours, and Areas
  count toward a room's degree: an Area ends as at least one room that keeps
  every edge it has (``finish`` moves them all to one room).
- **Loops.** Every edge that lies on some cycle lies on a cycle of 4 to 5
  nodes (shortest cycle through the edge = BFS distance between its ends
  without it, plus one). Areas count as nodes: each becomes at least one
  room, so a loop through an Area can only grow, and the check rejects the
  application that would take it past 5. A ring of three is rejected even
  through an Area (task 18): corridors leave a room through the wall facing
  the other room, so a triangle puts two corridors on one wall and the build
  drops one of them. On the finished graph (no Areas) it reads in rooms.
  Checked over the whole graph after each application.
- **Levels agree** (step 7, task 4). Every ``above`` / ``below`` / ``level``
  edge must agree with the others round every loop
  (``ruleset.relative_levels``): an application that makes a loop go down
  twice and up once is rejected, like one that breaks the invariants above.
  ``any`` edges constrain nothing. Areas count as nodes, as for loops: an
  Area's edges keep their relations when it is rewritten, so the check is the
  safe side of a reattach that might have split such a loop between rooms.
  Placement reads the Levels off the finished graph (``embed.assign_levels``).
- **Tags are safe** (step 454, :func:`tag_violation`). ``swim`` and ``hidden`` are never the
  only way to the deep end, and ``hidden`` never the only way to any room but a secret one;
  ``breach`` sits where the loader allows after a reattach too. An application that breaks
  one is rejected like the rest. (``way_in`` is the entrance node's field, task 4: a node
  keeps it as it keeps its kind, so there is nothing to recheck.)
- **Tags by chance** (step 454 task 2). A rule's edge may take a tag by chance
  (``chance = { swim = 0.12 }``, ``Rule.chances``). Each placement tried draws its tags from a
  stream of its own seeded off the rng's state (:func:`chance_draw`), never from the rng, and
  is tried with them first, then without: a result the tags make illegal applies untagged. So
  the tags never change which rule or placement applies, nor any later draw; only a later
  application the tags in the graph make illegal can (the check is doing its job there).
  A ``hidden`` won by chance (task 3) is held on its edge as :data:`PENDING_HIDDEN`, which no
  check reads, and settled on the finished graph (:func:`settle_hidden`): kept where
  :func:`tag_violation` allows it, dropped where not. So a hidden chance never moves the grow
  at all, and the Hidden walls control (which scales the chances) grows the same graph at
  every level.
- **Budgets.** A stage's budget is round-half-up(share x n) plus what earlier
  stages left unspent when they ran out of matches. It is spent by growth in
  rooms + Areas (an Area is a room to come), so ``lengthen`` spends 1 and
  ``finish`` spends 0. The rest stage runs until the graph has n rooms and no
  Area; if no rule applies before that it raises :class:`TopologyError`.
- **Reaching n.** A result is rejected when rooms + Areas would pass n (each
  Area still needs a room), and when it takes away the last Area while short
  of n rooms if every growth rule left in the recipe needs an Area to match.
- **Picking.** Each step picks a rule by its ``apply`` weight among the
  stage's rules that have a legal placement, then a placement uniformly among
  that rule's legal ones. Done lazily and exactly: rules in name order, a
  weighted draw, the rule's sorted placements shuffled by the rng and tried
  in turn; a rule with no legal placement drops out and the draw repeats.
- **First.** A rule written ``first = true`` (step 415) is drawn before the rest of its
  stage: each step first draws among the stage's ``first`` rules that have not applied yet
  (by weight, as below), and only when none of them has a legal placement among all the
  stage's rules. Once applied, a ``first`` rule is drawn with the rest (and a ``once``
  rule not at all).
- **Step cap.** ``cap_factor x n`` applications per stage; needing another
  step past it raises :class:`TopologyError` naming the set, stage and cap.
- **Small n.** When the start graph has more nodes than n, it shrinks: the
  entrance, then the other nodes with rooms before Areas, farthest from the
  entrance first (ties by id), up to n. Edges among kept nodes stay; each
  other component joins the entrance by a new ``any`` edge to its node
  nearest the entrance. n = 1 is the entrance alone; for a start graph
  ``e - Area - deep`` n = 2 is ``e - deep``.
"""

from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass, field, replace as dc_replace
from typing import (
    Any, Callable, Dict, List, Mapping, NamedTuple, Optional, Sequence, Tuple, Union,
)

from generators.topology.graph import (
    BREACH, DEEP, DROP, ENTRANCE, HIDDEN, NO_DROP, SWIM, UNSURE_WAYS, VERTICAL, Node,
    TopologyGraph,
)
from generators.topology.ruleset import (
    WHEN_KEYS, Rule, RuleSet, Stage, relative_levels, tagged_by_chance,
)

MAX_DEGREE = 4
LOOP_MIN = 4
LOOP_MAX = 5
CAP_FACTOR = 8


class TopologyError(RuntimeError):
    """Growing stopped: the step cap was reached, or the rest stage got stuck."""

    def __init__(self, set_name: str, stage: str, message: str, cap: Optional[int] = None):
        self.set_name = set_name
        self.stage = stage
        self.cap = cap
        super().__init__(f"rule set {set_name!r}, stage {stage!r}: {message}")


class RewriteConflict(ValueError):
    """Applying a placement would put two edges on one node pair."""


@dataclass(frozen=True)
class BuildContext:
    """What ``when`` conditions read. Unset keys fail every condition on them."""

    theme: Optional[str] = None
    race: Optional[str] = None
    race_scale: Optional[float] = None
    zone_type: Optional[str] = None
    room_count: Optional[int] = None

    def get(self, key: str, default: Any = None) -> Any:
        if key not in WHEN_KEYS:
            return default
        v = getattr(self, key)
        return default if v is None else v


Context = Union[BuildContext, Mapping[str, Any]]


class Application(NamedTuple):
    """One applied rule: the stage, the rule, the graph nodes it touched
    (matched nodes in match order, then new nodes in replacement order)."""

    stage: str
    rule: str
    nodes: Tuple[str, ...]


@dataclass
class GrowResult:
    graph: TopologyGraph
    applied: List[Application]
    stats: Dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Matching
# ---------------------------------------------------------------------------

def find_matches(graph: TopologyGraph, rule: Rule,
                 context: Optional[Context] = None) -> List[Tuple[str, ...]]:
    """Every placement of ``rule.match`` in ``graph``, sorted.

    A placement is a tuple of graph node ids in match order. Empty when the
    rule's ``when`` doesn't hold for ``context``.
    """
    if not rule.when_holds(context if context is not None else {}):
        return []
    match = rule.match
    ids = graph.node_ids()
    # A match node with a size matches only rooms of that Size_Class (step 411).
    candidates = [[g for g in ids if graph.node(g).kind == m.kind
                   and (m.size is None or graph.node(g).size == m.size)
                   and m.tags <= graph.node(g).tags] for m in match]
    pattern = {frozenset((e.a, e.b)): e for e in rule.match_edges}
    hops = {frozenset((h.a, h.b)): h for h in rule.match_hops}
    dist_cache: Dict[str, Dict[str, int]] = {}

    def fits(i: int, gid: str, partial: Sequence[str]) -> bool:
        mi = match[i].id
        for j, gj in enumerate(partial):
            mj = match[j].id
            pair = frozenset((mi, mj))
            pe = pattern.get(pair)
            ge = graph.edge(gj, gid)                     # read from gj
            if pe is None:
                if ge is not None:
                    return False                         # induced: no extra edges
            else:
                if ge is None:
                    return False
                want = pe if pe.a == mj else pe.reversed()   # read from mj
                if want.rel != "any" and ge.rel != want.rel:
                    return False
                if not want.tags <= ge.tags:
                    return False
            h = hops.get(pair)
            if h is not None:
                if gj not in dist_cache:
                    dist_cache[gj] = graph.distances(gj)
                d = dist_cache[gj].get(gid)
                if d is None or not h.lo <= d <= h.hi:
                    return False
        return True

    out: List[Tuple[str, ...]] = []

    def extend(partial: List[str]) -> None:
        i = len(partial)
        if i == len(match):
            out.append(tuple(partial))
            return
        for gid in candidates[i]:
            if gid in partial or not fits(i, gid, partial):
                continue
            partial.append(gid)
            extend(partial)
            partial.pop()

    extend([])
    return out


# ---------------------------------------------------------------------------
# Applying
# ---------------------------------------------------------------------------

def fresh_ids(graph: TopologyGraph, start: int = 0) -> Callable[[], str]:
    """An id source: ``n000``, ``n001``, ... skipping ids already in ``graph``."""
    state = [start]

    def nxt() -> str:
        while True:
            gid = f"n{state[0]:03d}"
            state[0] += 1
            if gid not in graph:
                return gid

    nxt.state = state          # type: ignore[attr-defined]  (the driver reads the counter)
    return nxt


def apply_rule(graph: TopologyGraph, rule: Rule, placement: Sequence[str],
               fresh: Optional[Callable[[], str]] = None,
               won: Sequence[int] = ()) -> Tuple[str, ...]:
    """Rewrite ``placement`` (from :func:`find_matches`) in place.

    Returns the touched node ids: the matched ids in match order, then the
    new ids in replacement order. Raises :class:`RewriteConflict` if two
    moved edges would join the same pair (``graph`` is then half-rewritten;
    the driver works on a copy). ``won`` names the entries of ``rule.chances``
    whose tag the edges take this time (:func:`chance_draw`); none by default.
    """
    if fresh is None:
        fresh = fresh_ids(graph)
    m2g = {m.id: g for m, g in zip(rule.match, placement)}
    matched = set(placement)
    old = {g: graph.node(g) for g in placement}
    outside = {m.id: [e for e in graph.incident(m2g[m.id]) if e.b not in matched]
               for m in rule.match}
    for g in placement:
        graph.remove_node(g)

    r2g: Dict[str, str] = {}
    new_ids: List[str] = []
    inherited = next((old[g].wing for g in placement if old[g].wing), "")
    # Tags: a new node takes every matched node's, a kept one keeps its own; both add the rule's.
    inherited_tags = frozenset().union(*(old[g].tags for g in placement))
    for rn in rule.replace:
        if rn.id in m2g:
            gid = m2g[rn.id]
            prev = old[gid]
            node = prev if prev.kind == rn.kind else Node(gid, rn.kind, rn.size, rn.shape,
                                                          rn.district, rn.wing or prev.wing, prev.tags,
                                                          prev.look, rn.way_in)
            if rn.tags - node.tags:
                node = dc_replace(node, tags=node.tags | rn.tags)
            if rn.look and rn.look != node.look:
                node = dc_replace(node, look=rn.look)
        else:
            gid = fresh()
            new_ids.append(gid)
            node = Node(gid, rn.kind, rn.size, rn.shape, rn.district, rn.wing or inherited,
                        inherited_tags | rn.tags, rn.look, rn.way_in)
        graph.add_node(node)
        r2g[rn.id] = gid
    # A ``hidden`` won by chance waits on its edge until the grow settles it (``settle_hidden``).
    chances = tuple((i, PENDING_HIDDEN if t == HIDDEN else t, p) for i, t, p in rule.chances)
    for e in (tagged_by_chance(rule.edges, chances, won) if won else rule.edges):
        graph.add_edge(r2g[e.a], r2g[e.b], e.rel, e.tags)

    targets = rule.reattach_map()
    for m in rule.match:
        moved = outside[m.id]
        tl = targets[m.id]
        for i, e in enumerate(moved):
            t = r2g[tl[i * len(tl) // len(moved)]]
            if graph.has_edge(t, e.b):
                raise RewriteConflict(f"{rule.name}: two edges {t!r}-{e.b!r}")
            graph.add_edge(t, e.b, e.rel, e.tags)
    return tuple(placement) + tuple(new_ids)


# ---------------------------------------------------------------------------
# Invariants
# ---------------------------------------------------------------------------

def shortest_cycle_through(graph: TopologyGraph, a: str, b: str) -> Optional[int]:
    """Nodes on the shortest cycle through edge a-b, or None for a bridge."""
    dist = {a: 0}
    queue = deque([a])
    while queue:
        u = queue.popleft()
        for v in graph.neighbours(u):
            if v in dist or (u == a and v == b):
                continue
            dist[v] = dist[u] + 1
            if v == b:
                return dist[v] + 1
            queue.append(v)
    return None


def invariant_violation(graph: TopologyGraph) -> Optional[str]:
    """Why ``graph`` breaks Req 4.2 (connected, degree <= 4, loops of 4-5) or
    step 7's Levels (the vertical relations agree round every loop), or None."""
    if not graph.connected():
        return "not connected"
    for n in graph.node_ids():
        if graph.degree(n) > MAX_DEGREE:
            return f"{n} has {graph.degree(n)} connections (max {MAX_DEGREE})"
    for e in graph.edges():
        c = shortest_cycle_through(graph, e.a, e.b)
        if c is not None and c > LOOP_MAX:
            return f"edge {e.a}-{e.b} is on a loop of {c} (max {LOOP_MAX})"
        if c is not None and c < LOOP_MIN:
            return f"edge {e.a}-{e.b} is on a loop of {c} (min {LOOP_MIN})"
    return relative_levels(graph.edges())[1] or tag_violation(graph)


def _reach(graph: TopologyGraph, source: str, skip: frozenset) -> set:
    """Nodes ``source`` reaches over edges carrying none of ``skip``'s tags."""
    seen = {source}
    todo = deque([source])
    while todo:
        u = todo.popleft()
        for e in graph.incident(u):
            if e.b not in seen and not (e.tags & skip):
                seen.add(e.b)
                todo.append(e.b)
    return seen


def tag_violation(graph: TopologyGraph) -> Optional[str]:
    """Why ``graph``'s graph-layer edge tags (step 454, S-454-Req-1; the S-372 design's table)
    are unsafe, or None. Checked after every application, with the invariants, so a rule whose
    result breaks one is refused like any other illegal application:

    - a ``swim`` edge is vertical; a ``breach`` edge joins two District labels and is never the
      Threshold (a reattach can move a tagged edge, so the loader's checks are repeated here);
      a ``drop`` edge is never a ``threshold``, ``swim`` or ``bridge`` one (step 457; the loader
      refuses it, so this never fires on a loaded set and the tag never moves the grow);
    - with every ``swim`` and ``hidden`` edge taken out, the entrance still reaches every
      ``deep`` node: neither is ever the only way to the deep end;
    - with every ``hidden`` edge taken out, the entrance still reaches every node but a secret
      room (a room whose only edge is hidden): a hidden wall is never the only way, but to the
      room behind a secret panel.

    The graph is undirected, so a way there is a way back (the build's one-way drops come
    later, and its own checks, ``hidden_ways`` and the shafts' ``ways``, stay as the second
    guard). Which rooms a lock needs is not known until gating, after the layout, which keeps
    its locks and keys off shafts and hidden walls; at the graph the deep end stands for them.
    With no edge carrying these tags it returns None at once, so the shipped rules grow as
    before."""
    tagged = [e for e in graph.edges() if e.tags & _GRAPH_TAGS]
    if not tagged:
        return None
    entrances = [n.id for n in graph.rooms() if n.kind == ENTRANCE]
    for e in tagged:
        if SWIM in e.tags and e.rel not in VERTICAL:
            return f"swim edge {e.a}-{e.b} is not vertical (rel {e.rel})"
        if DROP in e.tags and e.tags & NO_DROP:
            return f"drop edge {e.a}-{e.b} is also {sorted(e.tags & NO_DROP)[0]}"
        if BREACH in e.tags:
            if "threshold" in e.tags:
                return f"breach edge {e.a}-{e.b} is the Threshold"
            if graph.node(e.a).district == graph.node(e.b).district:
                return f"breach edge {e.a}-{e.b} is inside district {graph.node(e.a).district}"
    if not entrances or not any(e.tags & UNSURE_WAYS for e in tagged):
        return None
    entrance = entrances[0]
    dry = _reach(graph, entrance, UNSURE_WAYS)
    for n in graph.rooms():
        if n.kind == DEEP and n.id not in dry:
            return f"the deep end {n.id} is reached only through a swim or hidden edge"
    if any(HIDDEN in e.tags for e in tagged):
        seen = _reach(graph, entrance, frozenset((HIDDEN,)))
        for n in graph.nodes():
            if n.id in seen:
                continue
            inc = graph.incident(n.id)
            if n.is_room and len(inc) == 1 and HIDDEN in inc[0].tags:
                continue                              # a secret room behind its panel
            return f"{n.id} is reached only through a hidden edge"
    return None


_GRAPH_TAGS = frozenset((SWIM, HIDDEN, BREACH, DROP))


# ---------------------------------------------------------------------------
# The driver
# ---------------------------------------------------------------------------

def start_graph_for(rule_set: RuleSet, n: int) -> TopologyGraph:
    """The set's start graph, shrunk to n nodes when it has more (module doc)."""
    g = rule_set.start_graph()
    if len(g) <= n:
        return g
    entrance = next(x.id for x in g.rooms() if x.kind == ENTRANCE)
    dist = g.distances(entrance)
    far = len(g) + 1
    others = sorted((x for x in g.nodes() if x.id != entrance),
                    key=lambda x: (not x.is_room, -dist.get(x.id, -1), x.id))
    keep = {entrance} | {x.id for x in others[:n - 1]}
    out = TopologyGraph([g.node(i) for i in sorted(keep)],
                        [e for e in g.edges() if e.a in keep and e.b in keep])
    for comp in out.components():
        if entrance not in comp:
            target = min(comp, key=lambda i: (dist.get(i, far), i))
            out.add_edge(entrance, target)
    return out


def _context(context: Optional[Context], n: int) -> Context:
    if context is None:
        return BuildContext(room_count=n)
    if isinstance(context, BuildContext):
        return context if context.room_count is not None else dc_replace(context, room_count=n)
    ctx = dict(context)
    ctx.setdefault("room_count", n)
    return ctx


def _growth(rule: Rule) -> int:
    """Change in rooms + Areas."""
    return len(rule.replace) - len(rule.match)


def _needs_area_from(rule_set: RuleSet, ctx: Context) -> List[bool]:
    """Per stage index: every growth rule of this stage and later ones needs an Area."""
    out = []
    for i in range(len(rule_set.recipe)):
        names = {r for s in rule_set.recipe[i:] for r in s.apply}
        free = any(_growth(rule_set.rules[r]) > 0 and rule_set.rules[r].when_holds(ctx)
                   and all(m.is_room for m in rule_set.rules[r].match) for r in names)
        out.append(not free)
    return out


def grow(rule_set: RuleSet, room_count: int, rng: Union[random.Random, int, None],
         context: Optional[Context] = None, *, cap_factor: int = CAP_FACTOR,
         observe: Optional[Callable[[TopologyGraph, Application, TopologyGraph], None]] = None
         ) -> GrowResult:
    """Grow a graph of exactly ``room_count`` rooms by ``rule_set``'s recipe.

    ``rng`` is a ``random.Random`` (or a seed for one). Raises
    :class:`TopologyError` when a stage reaches ``cap_factor x n`` steps or
    the rest stage can't finish. ``observe``, when given, is called after each
    step with the graph before it, the step and the graph after it (the rule
    editor's preview, ``preview.py``); neither graph is changed afterwards.
    """
    n = room_count
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError(f"room_count must be a whole number of at least 1, got {n!r}")
    if not isinstance(rng, random.Random):
        rng = random.Random(rng)
    ctx = _context(context, n)
    cap = cap_factor * n
    graph = start_graph_for(rule_set, n)
    counter = 0
    applied: List[Application] = []
    stage_stats: List[Dict[str, Any]] = []
    needs_area = _needs_area_from(rule_set, ctx)
    carry = 0
    done: set = set()                                   # ``once`` / ``first`` rules already applied

    for si, stage in enumerate(rule_set.recipe):
        rules = [(name, rule_set.rules[name], float(w)) for name, w in sorted(stage.apply.items())
                 if rule_set.rules[name].when_holds(ctx)]
        at_start = len(graph)
        budget = n - at_start if stage.is_rest else int(stage.share * n + 0.5) + carry
        steps = rejected = 0
        while True:
            spent = len(graph) - at_start
            if stage.is_rest:
                if len(graph) == n and not graph.areas():
                    ended = "done"
                    break
            elif spent >= budget:
                ended = "budget"
                break
            if steps >= cap:
                raise TopologyError(rule_set.name, stage.name,
                                    f"reached the step cap of {cap} ({cap_factor} x {n} rooms) "
                                    f"with {spent} of a budget of {budget} spent", cap)
            # A rule written ``once`` stops being offered after it applied (step 411).
            offered = [x for x in rules if not (x[1].once and x[0] in done)] if done else rules
            pick = None
            # The stage's ``first`` rules not yet applied are drawn before the rest (step 415).
            ahead = [x for x in offered if x[1].first and x[0] not in done]
            if ahead:
                pick, r = _pick(graph, ahead, rng, n, ctx, needs_area[si], counter)
                rejected += r
            if pick is None:
                pick, r = _pick(graph, offered, rng, n, ctx, needs_area[si], counter)
                rejected += r
            if pick is None:
                if stage.is_rest:
                    raise TopologyError(
                        rule_set.name, stage.name,
                        f"no rule applies with {len(graph.rooms())} rooms and "
                        f"{len(graph.areas())} Areas; {n} rooms and no Area needed")
                ended = "no match"
                break
            before = graph
            graph, name, touched, counter = pick
            applied.append(Application(stage.name, name, touched))
            if observe is not None:
                observe(before, applied[-1], graph)
            if rule_set.rules[name].once or rule_set.rules[name].first:
                done.add(name)
            steps += 1
        spent = len(graph) - at_start
        carry = 0 if stage.is_rest else max(0, budget - spent)
        stage_stats.append({"stage": stage.name, "budget": budget, "spent": spent,
                            "steps": steps, "rejected": rejected, "ended": ended})

    kept, dropped = settle_hidden(graph)
    stats = {"rooms": len(graph.rooms()), "stages": stage_stats,
             "rejected": sum(s["rejected"] for s in stage_stats),
             "steps": sum(s["steps"] for s in stage_stats)}
    if kept or dropped:
        stats["hidden"] = {"kept": kept, "dropped": dropped}
    return GrowResult(graph, applied, stats)


def _pick(graph: TopologyGraph, rules: Sequence[Tuple[str, Rule, float]], rng: random.Random,
          n: int, ctx: Context, needs_area: bool, counter: int):
    """One legal application, or None; also the number of rejected placements."""
    live = []
    for name, rule, w in rules:
        if len(graph) + _growth(rule) > n:
            continue                                   # can't reach exactly n any more
        ms = find_matches(graph, rule, ctx)
        if ms:
            live.append((name, rule, w, ms))
    rejected = 0
    had_area = bool(graph.areas())
    while live:
        x = rng.random() * sum(w for _, _, w, _ in live)
        idx = len(live) - 1
        for i, (_, _, w, _) in enumerate(live):
            if x < w:
                idx = i
                break
            x -= w
        name, rule, _, ms = live[idx]
        order = list(ms)
        rng.shuffle(order)
        for placement in order:
            won = chance_draw(rng, rule, placement)
            # With its chance tags first; a result the tags make illegal is tried without
            # them, so the tags never change which rule or placement applies.
            for tags in ((won, ()) if won else ((),)):
                g2 = graph.copy()
                fresh = fresh_ids(g2, counter)
                try:
                    touched = apply_rule(g2, rule, placement, fresh, tags)
                except RewriteConflict:
                    break
                if invariant_violation(g2) is not None or (
                        needs_area and had_area and not g2.areas() and len(g2) < n):
                    continue
                return (g2, name, touched, fresh.state[0]), rejected   # type: ignore[attr-defined]
            rejected += 1
        del live[idx]
    return None, rejected


def chance_draw(rng: random.Random, rule: Rule, placement: Sequence[str]) -> Tuple[int, ...]:
    """The entries of ``rule.chances`` whose tag the edges take when ``rule`` applies at
    ``placement`` (step 454): each drawn once from a stream of its own, seeded off ``rng``'s
    state without drawing from ``rng`` (as the layout engine's dais draw is), so a chance tag
    never moves the grow's own draws."""
    if not rule.chances:
        return ()
    fork = random.Random()
    fork.setstate(rng.getstate())
    base = f"{fork.random()!r}:chance:{rule.name}:{','.join(placement)}"
    # Each tag on a stream of its own (``swim`` keeps the one it had, task 2), so a tag added
    # to a rule's edges never moves another tag's draws.
    draws: Dict[str, random.Random] = {}
    won = []
    for k, (_i, t, p) in enumerate(rule.chances):
        draw = draws.get(t)
        if draw is None:
            draw = draws[t] = random.Random(base if t == SWIM else f"{base}:{t}")
        if draw.random() < p:
            won.append(k)
    return tuple(won)


#: A ``hidden`` tag an edge took by chance, until the grow settles it (:func:`settle_hidden`).
PENDING_HIDDEN = "hidden?"


def settle_hidden(graph: TopologyGraph) -> Tuple[int, int]:
    """Make each edge's pending ``hidden`` (:data:`PENDING_HIDDEN`) a ``hidden`` tag where the
    finished graph allows it (:func:`tag_violation`), in edge order, and drop the rest; returns
    (kept, dropped). A hidden tag drawn by chance rides its edge through the grow (a reattach
    moves it with the edge) and is settled once, on the finished graph: a dead end tagged
    while it was one may grow on, and a room joined by an edge into an Area is a secret room
    or on a loop only once the Area is rooms. Read while growing, it would refuse every later
    application that grows past a tagged edge and so move the grow; settled at the end it
    never does (a misfit only removes a tag)."""
    kept = dropped = 0
    for e in [e for e in graph.edges() if PENDING_HIDDEN in e.tags]:
        graph.remove_edge(e.a, e.b)
        graph.add_edge(e.a, e.b, e.rel, (e.tags - {PENDING_HIDDEN}) | {HIDDEN})
        if tag_violation(graph) is None:
            kept += 1
            continue
        graph.remove_edge(e.a, e.b)
        graph.add_edge(e.a, e.b, e.rel, e.tags - {PENDING_HIDDEN})
        dropped += 1
    return kept, dropped


__all__ = [
    "MAX_DEGREE", "LOOP_MIN", "LOOP_MAX", "CAP_FACTOR",
    "TopologyError", "RewriteConflict", "BuildContext", "Application", "GrowResult",
    "PENDING_HIDDEN", "find_matches", "apply_rule", "chance_draw", "settle_hidden", "fresh_ids",
    "shortest_cycle_through",
    "invariant_violation", "tag_violation", "start_graph_for", "grow",
]
