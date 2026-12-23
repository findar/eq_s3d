"""A grammar per theme (step 455, S-455-Req-2 and S-455-Req-3): the bands each theme's grammar
is held to, and what every dungeon base set shares.

Like ``tests/test_ruleset_warren.py``, a dry-run: per theme, ``load_for_theme``, ``grow`` over
seeds 0-39 at 16 and 30 rooms, then ``layout_engine.deep_to_far_end`` as the engine does; no
spec and no build, so it stays in the quick tier. The measures are
``scripts/topology_rules.py``'s ``band_measures``, which its ``dry-run`` prints, so an author
tunes a grammar against the numbers read here (the S-455 design, "The bands, and how they are
held").

- **Today's ``classic_eq``** is the comparison every motif's direction is read against; its
  means are pinned, so a change to ``classic_eq`` shows here and the bands are read again.
- **Each theme's band and motif direction** (the S-455 design, "The three motifs in graph
  terms"): at 30 rooms each mean inside the band set against stock; at 16 and 30 the motif's
  direction against ``classic_eq``. Each is skipped until its theme's grammar lands
  (``PENDING`` names the task).
- **Every graph** passes ``invariant_violation`` and ``tag_violation`` as grown, and stays
  inside the quality gate's graph bands (``generators/quality.py`` ``_GRAPH``) in all but one
  graph in 40.
- **What every dungeon base set shares**: the big-race rules, the ``swim`` and ``hidden``
  chances and the entrance's ``way_in``, so a grammar copied from ``classic_eq`` can't drift.
- **The built zone** (gate tier): the climax is the deepest room or one link short in at least
  97 % of each theme's zones (seeds 1-20, 16 and 30 rooms; 1-40 until the sweeps were halved). Built here, through
  ``shared_results``: no other test draws these themes' specs at both sizes on the default
  controls (``test_graph_tags`` draws 16 rooms with the survey's own rows, not the graph).
"""

from __future__ import annotations

import importlib.util
import statistics
from collections import deque
from pathlib import Path

import pytest

from generators.layout_engine import deep_to_far_end
from generators.topology.graph import ENTRANCE
from generators.topology.rewrite import BuildContext, grow, invariant_violation
from generators.topology.ruleset import CHANCE_TAGS, load_for_theme, load_rule_set

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "rules" / "topology"
_spec = importlib.util.spec_from_file_location("topology_rules", ROOT / "scripts" / "topology_rules.py")
topology_rules = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(topology_rules)
band_measures = topology_rules.band_measures

SEEDS = range(40)
SIZES = (16, 30)
#: ``None`` is the default theme: ``classic_eq`` alone, the comparison.
THEMES = ("tomb", "mine_delve", "fortress")

#: Each theme's band task: its band and direction tests are skipped until it lands.
PENDING = {}

#: ``classic_eq``'s dry-run means today (master 22f41093, the design's "Today, measured"): the
#: comparison. Every ``classic_eq`` theme grew these before step 455.
CLASSIC = {
    16: {"loops_per_room": 0.117, "dead_ends": 0.283, "hubs": 2.025, "depth": 6.675,
         "depth_per_room": 0.417, "on_loop": 0.425, "route_share": 0.480, "route_levels": 1.025,
         "off_route": 2.550, "first_hub": 2.026, "entrance_on_loop": 0.0},
    30: {"loops_per_room": 0.134, "dead_ends": 0.233, "hubs": 3.825, "depth": 8.700,
         "depth_per_room": 0.290, "on_loop": 0.472, "route_share": 0.323, "route_levels": 2.200,
         "off_route": 4.200, "first_hub": 2.575, "entrance_on_loop": 0.0},
}

#: Each theme's band at 30 rooms, for the dry-run mean (design, "The three motifs in graph
#: terms"; the stock zones each is read from are step 390's).
BANDS = {
    "tomb": {"loops_per_room": (0.03, 0.08), "dead_ends": (0.27, 0.39),
             "depth_per_room": (0.28, 0.39), "route_share": (0.30, 0.42),
             "route_levels": (2.0, 4.0), "off_route": (0.0, 3.0)},
    "mine_delve": {"loops_per_room": (0.03, 0.10), "dead_ends": (0.25, 0.39),
                   "depth_per_room": (0.28, 0.40), "route_share": (0.28, 0.42),
                   "route_levels": (3.0, 5.0), "off_route": (3.0, 5.0)},
    "fortress": {"loops_per_room": (0.13, 0.25), "dead_ends": (0.09, 0.20), "hubs": (4.0, 6.0),
                 "depth_per_room": (0.22, 0.32), "route_share": (0.25, 0.34)},
}

#: The quality gate's graph-layout bands a grown graph can be read against (``quality._GRAPH``:
#: 16-22 rooms dead ends at most 0.55; 23-30 at least one loop, dead ends at most 0.45). The
#: gate fails a few percent of Draws; here at most one graph in 40 may fall outside each.
QUALITY = {16: {"dead_ends": (None, 0.55)},
           30: {"dead_ends": (None, 0.45), "loops_per_room": (1 / 30, None)}}

#: The big-race rules every grammar copied from ``classic_eq`` carries (step 411).
RACED = ("great_hall", "deep_hub", "deep_hub_large", "cave_hub")
#: The base sets that are ``classic_eq``'s grammars: each carries its raced rules and its chances.
GRAMMARS = {"classic_eq": None, "tomb": "S-455 task 2", "delve": "S-455 task 3",
            "fortress": "S-455 task 4"}


def _sweep(theme):
    rule_set = load_for_theme(RULES, theme)
    out = {}
    for n in SIZES:
        rows = []
        for seed in SEEDS:
            g = grow(rule_set, n, seed * 1000 + n, BuildContext(race_scale=1.0, theme=theme)).graph
            assert len(g.rooms()) == n and not g.areas()
            # Legal as grown: the climax's move below may leave a tagged edge the only way to
            # it, which the layout's own guards answer (``layout._choose_shafts``).
            g.grown_violation = invariant_violation(g)
            deep_to_far_end(g)
            rows.append((g, band_measures(g)))
        out[n] = rows
    return out


@pytest.fixture(scope="module")
def sweeps():
    return {t: _sweep(t) for t in (None,) + THEMES}


def _mean(rows, key):
    return statistics.fmean(m[key] for _g, m in rows if m[key] is not None)


def _means(rows):
    return {k: _mean(rows, k) for k, _label in topology_rules.BAND_MEASURES}


# ---------------------------------------------------------------------------
# The comparison, and what every graph keeps
# ---------------------------------------------------------------------------

def test_classic_eq_reads_as_today(sweeps):
    """The comparison: ``classic_eq``'s means as the design measured them."""
    for n in SIZES:
        got = _means(sweeps[None][n])
        off = {k: (round(got[k], 3), v) for k, v in CLASSIC[n].items() if abs(got[k] - v) > 0.001}
        assert not off, (n, off)


@pytest.mark.parametrize("theme", (None,) + THEMES)
def test_every_graph_is_legal_and_inside_the_quality_bands(sweeps, theme):
    """Every graph as grown keeps the invariants and the graph tags' safety
    (``invariant_violation``, which reads ``tag_violation``); at most one in 40 falls outside
    each of the quality gate's graph bands."""
    for n in SIZES:
        rows = sweeps[theme][n]
        bad = [(seed, g.grown_violation) for seed, (g, _m) in zip(SEEDS, rows) if g.grown_violation]
        assert not bad, (theme, n, bad)
        for key, (lo, hi) in QUALITY[n].items():
            out = [m[key] for _g, m in rows
                   if (lo is not None and m[key] < lo - 1e-9) or (hi is not None and m[key] > hi + 1e-9)]
            assert len(out) <= 1, (theme, n, key, out)


# ---------------------------------------------------------------------------
# Each theme's band, and its motif's direction
# ---------------------------------------------------------------------------

def _pending(theme):
    if theme in PENDING:
        pytest.skip(PENDING[theme])


@pytest.mark.parametrize("theme", THEMES)
def test_the_theme_grows_inside_its_band(sweeps, theme):
    _pending(theme)
    got = _means(sweeps[theme][30])
    off = {k: (round(got[k], 3), band) for k, band in BANDS[theme].items()
           if not band[0] <= got[k] <= band[1]}
    assert not off, off


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("n", SIZES)
def test_the_theme_reads_as_its_motif(sweeps, theme, n):
    """The motif's direction against ``classic_eq`` over the same seeds (the design's "The
    bands"): a tomb fewer loops, more dead ends and shorter side branches; a mine delve more
    Level changes on the route than the tomb (and at 30 rooms farther side branches); a fortress
    more loops and fewer dead ends, the courtyard hub next to the entrance and the entrance on no
    loop in every graph."""
    _pending(theme)
    got, classic = _means(sweeps[theme][n]), _means(sweeps[None][n])
    report = {k: (round(got[k], 3), round(classic[k], 3)) for k in got}
    if theme == "tomb":
        assert got["loops_per_room"] < classic["loops_per_room"], report
        assert got["dead_ends"] > classic["dead_ends"], report
        assert got["off_route"] < classic["off_route"], report
    elif theme == "mine_delve":
        tomb = _means(sweeps["tomb"][n])
        assert got["route_levels"] > tomb["route_levels"], (report, tomb["route_levels"])
        if n == 30:
            assert got["off_route"] > tomb["off_route"], (report, tomb["off_route"])
    else:
        assert got["loops_per_room"] > classic["loops_per_room"], report
        assert got["dead_ends"] < classic["dead_ends"], report
        rows = sweeps[theme][n]
        assert all(m["first_hub"] == 1 for _g, m in rows), [m["first_hub"] for _g, m in rows]
        assert all(len(g.neighbours(_entrance(g))) == 1 for g, _m in rows)
        assert not any(m["entrance_on_loop"] for _g, m in rows)
        # The courtyard is the entrance's neighbour and the only room tagged so: a rule that
        # matched it would hand its tag to every room it grew (and keep them from the wings).
        assert all([r.id for r in g.rooms() if "courtyard" in r.tags] == g.neighbours(_entrance(g))
                   for g, _m in rows)


def _entrance(g):
    return next(r.id for r in g.rooms() if r.kind == ENTRANCE)


def _route(adj, start, end):
    """The way from *start* to *end*: the rooms of the shortest path over *adj* (room ->
    neighbours), neighbours read in sorted order."""
    prev, todo = {start: None}, deque([start])
    while todo:
        cur = todo.popleft()
        for nxt in sorted(adj[cur]):
            if nxt not in prev:
                prev[nxt] = cur
                todo.append(nxt)
    way = [end]
    while prev[way[-1]] is not None:
        way.append(prev[way[-1]])
    return way[::-1]


@pytest.mark.parametrize("n", SIZES)
def test_the_tomb_goes_down_to_its_vault_on_the_lowest_level(sweeps, n):
    """S-455-Req-1 (task 9): in every tomb graph the vault is on the lowest Level, and the way
    from the entrance to it never climbs a Level. Before task 9, over seeds 0-39: the vault
    above another room in 2 graphs at 16 rooms (a crypt sunk under the trunk's last chamber)
    and 1 at 30, and the way climbed in 3 at 30 (a stair down set in backwards after a
    second placeholder on the trunk)."""
    from generators.topology.embed import assign_levels
    bad = {}
    for seed, (g, _m) in zip(SEEDS, sweeps["tomb"][n]):
        levels = assign_levels(g)
        vault = next(r.id for r in g.rooms() if r.kind == "deep")
        adj = {v: g.neighbours(v) for v in g.node_ids()}
        way = _route(adj, _entrance(g), vault)
        climbs = [(a, b) for a, b in zip(way, way[1:]) if levels[b] > levels[a]]
        if levels[vault] != min(levels.values()) or climbs:
            bad[seed] = (levels[vault], min(levels.values()), climbs)
    assert not bad, bad


def _on_loop(adj, room):
    """Whether *room* lies on a loop: two of its neighbours still joined without it."""
    near = sorted(adj[room])
    for k, start in enumerate(near):
        seen, todo = {room, start}, [start]
        while todo:
            for nxt in adj[todo.pop()]:
                if nxt not in seen:
                    seen.add(nxt)
                    todo.append(nxt)
        if any(other in seen for other in near[k + 1:]):
            return True
    return False


@pytest.mark.parametrize("n", SIZES)
def test_the_fortress_throne_is_up_in_the_keep_and_its_courtyard_on_a_loop(sweeps, n):
    """S-455-Req-1 (task 10): in every fortress graph the throne is at least a Level over the
    courtyard, and the courtyard lies on a loop (its one link to the entrance and one to the
    way on leave a loop through a wing: you can walk round it). Before task 10, over seeds
    0-39: the throne on or under the courtyard's Level in 15 graphs at 16 rooms and 12 at 30
    (under it in 4 and 10), and the courtyard on no loop in 34 and 37."""
    from generators.topology.embed import assign_levels
    bad = {}
    for seed, (g, _m) in zip(SEEDS, sweeps["fortress"][n]):
        levels = assign_levels(g)
        court = next(r.id for r in g.rooms() if "courtyard" in r.tags)
        throne = next(r.id for r in g.rooms() if r.kind == "deep")
        adj = {v: g.neighbours(v) for v in g.node_ids()}
        if levels[throne] <= levels[court] or not _on_loop(adj, court):
            bad[seed] = (levels[court], levels[throne], _on_loop(adj, court))
    assert not bad, bad


# ---------------------------------------------------------------------------
# What every dungeon base set shares
# ---------------------------------------------------------------------------

#: Base sets made for looking at, not for real zones: they skip the race rules and chances.
#: ``tag_showcase`` grows one wing per room tag so a build shows them all.
VIEWING_SETS = {"tag_showcase"}


def _base_sets():
    return {p.stem: load_rule_set(p) for p in sorted(RULES.glob("*.toml"))
            if p.stem != "themes" and p.stem not in VIEWING_SETS}


def _chances(rule_set):
    """Each chance tag -> the set of chances the set's rules give it."""
    out = {t: set() for t in CHANCE_TAGS}
    for rule in rule_set.rules.values():
        for _i, tag, p in rule.chances:
            out[tag].add(p)
    return out


def _way_in(rule_set):
    return next(n.way_in for n in rule_set.start_nodes if n.kind == ENTRANCE)


def _staged(rule_set):
    return {r for s in rule_set.recipe for r, w in s.apply.items() if w > 0}


def test_every_dungeon_base_set_shares_the_race_rules_chances_and_way_in():
    """Every base set grows a raced zone its own way (a rule on ``race`` or ``race_scale``, in a
    stage), gives each chance tag one chance throughout, and weighs the entrance's way in as
    ``classic_eq`` does (stock's 34 passages, step 454)."""
    sets = _base_sets()
    classic = sets["classic_eq"]
    for name, rs in sets.items():
        raced = [r for r, rule in rs.rules.items()
                 if any(c.key in ("race", "race_scale") for c in rule.when)]
        assert set(raced) & _staged(rs), f"{name}: no raced rule in a stage"
        assert all(len(v) <= 1 for v in _chances(rs).values()), (name, _chances(rs))
        assert _way_in(rs) == _way_in(classic), name


@pytest.mark.parametrize("name", sorted(GRAMMARS))
def test_each_grammar_carries_classic_eqs_race_rules_and_chances(name):
    """A grammar grown from ``classic_eq`` (``tomb``, ``delve``, ``fortress``) carries its
    big-race rules, on the same conditions and in a stage, and its ``swim`` and ``hidden``
    chances (the design, "A base set per motif, not a layer"). The ``drop`` chance is each
    set's own (step 457: tuned to the share of links a built zone drops), one throughout."""
    path = RULES / f"{name}.toml"
    if not path.is_file():
        pytest.skip(f"{name}.toml comes with {GRAMMARS[name]}")
    classic, rs = load_rule_set(RULES / "classic_eq.toml"), load_rule_set(path)
    for rule in RACED:
        assert rule in rs.rules, f"{name}: no {rule}"
        assert rs.rules[rule].when == classic.rules[rule].when, (name, rule)
        assert rule in _staged(rs), f"{name}: {rule} in no stage"
    mine, theirs = _chances(rs), _chances(classic)
    assert len(mine.pop("drop")) == 1 and len(theirs.pop("drop")) == 1, name
    assert mine == theirs, (name, mine, theirs)


# ---------------------------------------------------------------------------
# The built zone (gate tier): the climax at the deep end
# ---------------------------------------------------------------------------

BUILT_SEEDS = range(1, 21)
#: The seeds the courtyard's size is read over (S-455 task 8); 1-39 are the climax test's builds.
COURT_SEEDS = range(20)
#: The seeds a built tomb's way down (S-455 task 9) and a built fortress's throne and courtyard
#: (task 10) are read over.
WAY_SEEDS = range(40)
#: The most a link on a built tomb's way down falls: one Level's floor-to-floor height plus
#: the floor variation within a Level (``layout.LEVEL_VARIATION``), so a stair of one Level.
#: Before task 9 the conflict pass's stand-in for a lost stair could join rooms two or three
#: Levels apart (seed 3 at 30 rooms: a 277 u tower).
WAY_FALL_LEVELS = 1


def _floor_area(spec, rid):
    """A built room's floor: its Outline's area where it has one, else width by depth."""
    loops = spec.layout["rooms"][rid].get("outline")
    if not loops:
        room = next(r for r in spec.rooms if r.id == rid)
        return room.width * room.depth
    return sum(abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]))) / 2
               for loop in loops)


def _built(key):
    """``("theme_grammar_built", theme, rooms, seed)`` -> ``(gap, court, way, yard)``: the
    links between the built zone's climax and its farthest room from the entrance, the
    courtyard's rank by floor area among the zone's rooms (1 the biggest; None with no
    courtyard), :func:`_way_down` of the way from the entrance to the vault (the deep room),
    and the courtyard's floor, the deep room's floor and whether the courtyard is on a loop
    (None with no courtyard). Spec only, the controls' defaults on the graph layout at
    ``moderate``, as step 390 measured."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    _tag, theme, rooms, seed = key
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": rooms,
                                   "dungeon_theme": theme, "layout": "graph",
                                   "verticality": "moderate"}, [])
    plan.name = f"s455_{seed}"
    spec = plan_to_spec(plan, seed=seed, warnings=[])
    adj = {r.id: set() for r in spec.rooms}
    for c in spec.corridors:
        if c.from_room in adj and c.to_room in adj and c.from_room != c.to_room and not c.entryway:
            adj[c.from_room].add(c.to_room)
            adj[c.to_room].add(c.from_room)
    entrance = next(r.id for r in spec.rooms if r.role == "entrance")
    climax = next(r.id for r in spec.rooms if r.role == "climax")
    hops, todo = {entrance: 0}, deque([entrance])
    while todo:
        cur = todo.popleft()
        for nxt in sorted(adj[cur]):
            if nxt not in hops:
                hops[nxt] = hops[cur] + 1
                todo.append(nxt)
    records = spec.layout["rooms"]
    court = [rid for rid, rec in records.items() if "courtyard" in (rec.get("tags") or ())]
    rank = None
    if court:
        area = {r.id: _floor_area(spec, r.id) for r in spec.rooms}
        rank = 1 + sum(a > area[court[0]] for a in area.values())
    vault = next((r.id for r in spec.rooms if r.kind == "deep"), climax)
    floor = {r.id: r.floor_z for r in spec.rooms}
    yard = (floor[court[0]], floor[vault], _on_loop(adj, court[0])) if court else None
    return (max(hops.values()) - hops[climax], rank, _way_down(spec, adj, entrance, vault),
            yard)


def _way_down(spec, adj, entrance, vault):
    """``(vault Level, lowest Level, [(from, to, Levels apart, fall in u)] on the way, most a
    link may fall)``: the vault is the grammar's deep room (where the layout leaves the climax
    unless a lost link moved the far end, ``test_the_built_climax_is_at_the_deep_end``); the
    way is the shortest path from the entrance to it over the built links; a Level is the
    stacked build's (``layout["levels"]``, all 0 on one Level)."""
    from generators.layout import LEVEL_VARIATION
    levels = spec.layout.get("levels") or {r.id: 0 for r in spec.rooms}
    floor = {r.id: r.floor_z for r in spec.rooms}
    way = _route(adj, entrance, vault)
    links = [(a, b, abs(levels[a] - levels[b]), round(floor[a] - floor[b], 1))
             for a, b in zip(way, way[1:])]
    most = WAY_FALL_LEVELS * (spec.layout.get("level_height") or 0.0) + LEVEL_VARIATION
    return levels[vault], min(levels.values()), links, most


@pytest.mark.gate
@pytest.mark.spread
@pytest.mark.parametrize("theme", THEMES)
def test_the_built_climax_is_at_the_deep_end(shared_results, theme):
    """S-455-Req-3: the climax is the deepest room or one link short in at least 97 % of the
    theme's built zones, as quality's ``climax_depth`` band asks, and two or more links short in
    no more than 3 of 80 (before step 455: mine delve 2, tomb and fortress none)."""
    keys = [("theme_grammar_built", theme, n, s) for n in SIZES for s in BUILT_SEEDS]
    gaps = {k: g for k, (g, _court, _way, _yard) in zip(keys, shared_results.get_many(keys, _built))}
    short = {k[2:]: g for k, g in gaps.items() if g}
    assert sum(g <= 1 for g in gaps.values()) >= 0.97 * len(gaps), short
    assert sum(g >= 2 for g in gaps.values()) <= 3 * len(gaps) / 80, short    # 3 of 80


@pytest.mark.gate
@pytest.mark.spread
def test_the_fortress_courtyard_is_among_its_biggest_rooms(shared_results):
    """S-455-Req-1 (task 8): the fortress's courtyard, just past the gatehouse, is among the
    zone's three biggest floors at every seed (``embed.crown_courtyard`` gives it the biggest
    draw, and it is drawn a plain box, so no shape cuts its corners). Before task 8, over seeds
    0-39: 13 of 40 at 30 rooms, 21 of 40 at 16."""
    keys = [("theme_grammar_built", "fortress", n, s) for n in SIZES for s in COURT_SEEDS]
    ranks = {k[2:]: court for k, (_g, court, _way, _yard) in zip(keys, shared_results.get_many(keys, _built))}
    assert all(r is not None for r in ranks.values()), ranks
    assert {k: r for k, r in ranks.items() if r > 3} == {}


@pytest.mark.gate
@pytest.mark.spread
def test_the_built_tomb_goes_down_a_level_at_a_time_to_its_vault(shared_results):
    """S-455-Req-1 (task 9): in the built tomb the vault is on the lowest Level, and no link on
    the way from the entrance to it joins rooms more than one Level apart or falls more than
    one Level's height and its floor variation (:data:`WAY_FALL_LEVELS`). Before task 9, over
    seeds 0-39: the vault above another room in 4 zones at 16 rooms and 4 at 30, and a link
    on the way two or three Levels deep in 1 and 9 (the conflict pass's stand-in for a lost
    stair, the nearest pair in plan whatever its Levels)."""
    keys = [("theme_grammar_built", "tomb", n, s) for n in SIZES for s in WAY_SEEDS]
    bad = {}
    for k, (_g, _court, way, _yard) in zip(keys, shared_results.get_many(keys, _built)):
        vault, lowest, links, most = way
        deep = [link for link in links if link[2] > WAY_FALL_LEVELS or link[3] > most]
        if vault != lowest or deep:
            bad[k[2:]] = (vault, lowest, deep)
    assert not bad, bad


@pytest.mark.gate
@pytest.mark.spread
def test_the_built_fortress_throne_is_over_its_courtyard_on_a_loop(shared_results):
    """S-455-Req-1 (task 10): in the built fortress the throne's floor is not under the
    courtyard's, and the courtyard is on a loop through a wing (a door out to one wing, a door
    back in from another). Before task 10, over seeds 0-39: the throne's floor under the
    courtyard's in 13 zones at 16 rooms and 7 at 30, and the courtyard on no loop in 36 and 37."""
    keys = [("theme_grammar_built", "fortress", n, s) for n in SIZES for s in WAY_SEEDS]
    bad = {}
    for k, (_g, _court, _way, yard) in zip(keys, shared_results.get_many(keys, _built)):
        court, throne, loop = yard
        if throne < court or not loop:
            bad[k[2:]] = yard
    assert not bad, bad
