"""Graph tags from rules (step 454, S-454-Req-1, S-454-Req-3).

A topology rule's edges may carry ``swim``, ``hidden`` and ``breach``, and its entrance node a
``way_in`` (the S-372 design's graph layer,
``docs/pillars/P-7-engaging/slices/S-372-rule-features/design.md`` section 3; ``way_in`` is
the node's field, not an edge tag: S-454 decision 9). The loader refuses a tag where the
design's table says it can't go, and growing refuses an application whose result leaves the
deep end reachable only through a ``swim`` or ``hidden`` edge (``rewrite.tag_violation``).
Small rule sets are written to ``tmp_path``.

The spread bands hold each theme's rate of water columns, hidden walls, breaches and
entryway shapes inside today's, measured with ``scripts/rule_feature_survey.py`` over seeds
1-40 at 16 rooms (task 1, commit body). All run in the gate tier but ``breach``'s, which waits
for the graph to grow its own Districts (decision 5). An engine with no rule graph (a city, a
dungeon on the classic layout) keeps its pre-rules draws, as on master ``d167552e`` (task 4).
"""

from __future__ import annotations

import random

import pytest

from generators.topology.graph import Edge, Node, TopologyGraph
from generators.topology.rewrite import (
    apply_rule, find_matches, grow, invariant_violation, tag_violation,
)
from generators.topology.ruleset import RuleSetError, load_layer, load_rule_set

# ---------------------------------------------------------------------------
# Hand-made sets
# ---------------------------------------------------------------------------

HEAD = '''
[set]
name = "tags"
description = "Test set"
placement = "spring"
start_nodes = [ {id = "e", kind = "entrance", size = "medium"},
                {id = "a", kind = "Area"},
                {id = "d", kind = "deep", size = "huge"} ]
start_edges = [ {a = "e", b = "a"}, {a = "a", b = "d"} ]
'''

FINISH = '''
[rules.finish]
description = "Finish"
match = [ {id = "x", kind = "Area"} ]
replace = [ {id = "x", kind = "chamber", size = "medium"} ]
reattach = { x = ["x"] }

[rules.plain]
description = "A plain room on the way"
match = [ {id = "x", kind = "Area"} ]
replace = [ {id = "m", kind = "chamber", size = "small"}, {id = "x", kind = "Area"} ]
edges = [ {a = "m", b = "x"} ]
reattach = { x = ["m", "x"] }
'''


def _set(rules: str, apply: str = "cut = 1", head: str = HEAD) -> str:
    return head + rules + FINISH + f'''
[[recipe]]
stage = "Main"
apply = {{ {apply} }}
share = 0.5

[[recipe]]
stage = "Finish"
apply = {{ finish = 1, plain = 1 }}
share = "rest"
'''


def _rule(name: str, edges: str, replace: str = "", reattach: str = 'x = ["p", "x"]',
          match: str = '{id = "x", kind = "Area"}') -> str:
    replace = replace or '{id = "p", kind = "passage", size = "small"}, {id = "x", kind = "Area"}'
    return f'''
[rules.{name}]
description = "{name}"
match = [ {match} ]
replace = [ {replace} ]
edges = [ {edges} ]
reattach = {{ {reattach} }}
'''


def _write(tmp_path, text, name="tags.toml"):
    p = tmp_path / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def _refused(tmp_path, text, field, found_has, load=load_rule_set, name="tags.toml"):
    with pytest.raises(RuleSetError) as exc:
        load(_write(tmp_path, text, name))
    hits = [e for e in exc.value.errors if e.field == field and found_has in e.found]
    assert hits, f"no {field} failure with {found_has!r} in:\n{exc.value}"
    return hits[0]


# ---------------------------------------------------------------------------
# The loader: where each tag may go (S-454-Req-1)
# ---------------------------------------------------------------------------

def test_swim_only_on_a_vertical_edge(tmp_path):
    e = _refused(tmp_path, _set(_rule("cut", '{a = "p", b = "x", tags = ["swim"]}')),
                 "edges[0].tags", "swim")
    assert e.where == "rules.cut" and "vertical" in e.expected
    for rel in ("above", "below"):
        s = load_rule_set(_write(tmp_path, _set(_rule(
            "cut", f'{{a = "p", b = "x", rel = "{rel}", tags = ["swim"]}}'))))
        assert s.rules["cut"].edges[0].tags == frozenset({"swim"})


def test_swim_on_a_start_edge_is_checked_too(tmp_path):
    head = HEAD.replace('{a = "a", b = "d"}', '{a = "a", b = "d", tags = ["swim"]}')
    e = _refused(tmp_path, _set(_rule("cut", '{a = "p", b = "x"}'), head=head),
                 "start_edges[1].tags", "swim")
    assert e.where == "set"


def test_breach_only_across_a_district_boundary(tmp_path):
    same = _rule("cut", '{a = "p", b = "q", tags = ["breach"]}, {a = "p", b = "x"}',
                 replace='{id = "p", kind = "passage", size = "small"}, '
                         '{id = "q", kind = "chamber", size = "small"}, {id = "x", kind = "Area"}')
    e = _refused(tmp_path, _set(same), "edges[0].tags", "inside district 0")
    assert "District boundary" in e.expected
    across = same.replace('{id = "q", kind = "chamber", size = "small"}',
                          '{id = "q", kind = "chamber", size = "small", district = 1}')
    s = load_rule_set(_write(tmp_path, _set(across)))
    assert "breach" in s.rules["cut"].edges[0].tags


def test_breach_is_never_the_threshold(tmp_path):
    text = _set(_rule("cut", '{a = "p", b = "x", tags = ["breach", "threshold"]}',
                      replace='{id = "p", kind = "passage", size = "small", district = 1}, '
                              '{id = "x", kind = "Area"}'))
    e = _refused(tmp_path, text, "edges[0].tags", "threshold")
    assert "Threshold" in e.expected


def test_breach_on_a_kept_node_waits_for_the_rewrite(tmp_path):
    """A replacement node that keeps a matched node (same id and kind) keeps its District,
    which the file can't know: the loader lets it by, the rewrite checks it."""
    text = _set(_rule("cut", '{a = "p", b = "c", tags = ["breach"]}',
                      match='{id = "c", kind = "chamber"}',
                      replace='{id = "c", kind = "chamber", size = "small"}, '
                              '{id = "p", kind = "lair", size = "small"}',
                      reattach='c = ["c"]'), apply="cut = 1")
    s = load_rule_set(_write(tmp_path, text))
    g = TopologyGraph([Node("e", "entrance", "medium"), Node("c", "chamber", "small"),
                       Node("d", "deep", "huge")], [Edge("e", "c"), Edge("c", "d")])
    apply_rule(g, s.rules["cut"], ("c",))
    assert "inside district 0" in tag_violation(g)


ENTRANCE_NODE = '{id = "e", kind = "entrance", size = "medium"}'


def _way_in(weights: str) -> str:
    return HEAD.replace(ENTRANCE_NODE, ENTRANCE_NODE[:-1] + f", way_in = {weights}}}")


def test_way_in_is_the_entrance_nodes_weights(tmp_path):
    """Task 4 (decision 9): ``way_in`` is the entrance node's shape weights, in
    ``WAY_IN_SHAPES`` order with the 0s left out; on any other node, as an edge tag, with an
    unknown shape, a weight under 0 or every weight 0 it is refused."""
    from generators.topology.graph import WAY_IN_SHAPES
    from generators.layout import ENTRY_SHAPES
    assert WAY_IN_SHAPES == ENTRY_SHAPES
    cut = _rule("cut", '{a = "p", b = "x"}')
    s = load_rule_set(_write(tmp_path, _set(cut, head=_way_in("{ l = 2, z = 1, u = 0 }"))))
    assert s.start_graph().node("e").way_in == (("z", 1.0), ("l", 2.0))
    assert load_rule_set(_write(tmp_path, _set(cut))).start_graph().node("e").way_in == ()
    for weights, fld, found in (("{ zig = 1 }", "start_nodes[0].way_in.zig", "unknown shape"),
                                ("{ z = -1 }", "start_nodes[0].way_in.z", "-1"),
                                ("{ z = 0 }", "start_nodes[0].way_in", "every weight 0")):
        _refused(tmp_path, _set(cut, head=_way_in(weights)), fld, found)
    deep = HEAD.replace('{id = "d", kind = "deep", size = "huge"}',
                        '{id = "d", kind = "deep", size = "huge", way_in = { z = 1 }}')
    e = _refused(tmp_path, _set(cut, head=deep), "start_nodes[2].way_in", "way_in on a deep")
    assert "entrance" in e.expected
    e = _refused(tmp_path, _set(_rule("cut", '{a = "p", b = "x", tags = ["way_in"]}')),
                 "edges[0].tags[0]", "way_in")
    assert "entrance node's field" in e.expected
    room = _rule("cut", '{a = "p", b = "x"}',
                 replace='{id = "p", kind = "passage", size = "small", way_in = { z = 1 }}, '
                         '{id = "x", kind = "Area"}')
    _refused(tmp_path, _set(room), "replace[0].way_in", "way_in on a passage")


def test_a_layer_rule_is_checked_the_same(tmp_path):
    layer = '''
[layer]
name = "wet"
description = "Test layer"
fits = ["tags"]
''' + _rule("cut", '{a = "p", b = "x", tags = ["swim"]}') + '''
[stages."Main"]
cut = 1
'''
    _refused(tmp_path, layer, "edges[0].tags", "swim", load=load_layer, name="layers/wet.toml")


def test_an_unknown_tag_names_the_new_ones(tmp_path):
    e = _refused(tmp_path, _set(_rule("cut", '{a = "p", b = "x", tags = ["secret"]}')),
                 "edges[0].tags[0]", "secret")
    for t in ("swim", "hidden", "breach"):
        assert t in e.expected


# ---------------------------------------------------------------------------
# The rewrite: never the only way to the deep end (S-454-Req-1)
# ---------------------------------------------------------------------------

#: Puts a passage between the Area and the deep end behind a hidden wall: the Area's outside
#: edges sorted by neighbour are d then e, so d's moves to p and e's stays on x, leaving
#: e - x -hidden- p - d. The only way to the deep end is through the panel.
SEAL = _rule("cut", '{a = "p", b = "x", tags = ["hidden"]}')


def test_a_hidden_tag_cutting_the_only_way_to_the_deep_end_is_refused(tmp_path):
    s = load_rule_set(_write(tmp_path, _set(SEAL)))
    g = s.start_graph()
    (placement,) = find_matches(g, s.rules["cut"])
    apply_rule(g, s.rules["cut"], placement)
    assert [x for x in g.edges() if "hidden" in x.tags]
    assert "deep end d" in invariant_violation(g)
    # Grown, the rule never applies: the Area finishes plain every time.
    for seed in range(20):
        r = grow(s, 4, random.Random(seed))
        assert all(a.rule != "cut" for a in r.applied)
        assert not any(x.tags for x in r.graph.edges())


def test_a_swim_tag_cutting_the_only_way_to_the_deep_end_is_refused(tmp_path):
    s = load_rule_set(_write(tmp_path, _set(_rule(
        "cut", '{a = "p", b = "x", rel = "above", tags = ["swim"]}'))))
    g = s.start_graph()
    apply_rule(g, s.rules["cut"], find_matches(g, s.rules["cut"])[0])
    assert "only through a swim or hidden edge" in tag_violation(g)


def test_a_hidden_secret_room_and_a_swim_side_room_are_allowed(tmp_path):
    """A hidden wall may hide the only way into a secret room (a dead end), and a water
    column may be the only way to a side room: neither cuts the deep end."""
    secret = _rule("cut", '{a = "x", b = "s", tags = ["hidden"]}',
                   replace='{id = "x", kind = "Area"}, {id = "s", kind = "lair", size = "small"}',
                   reattach='x = ["x"]')
    swim = _rule("dive", '{a = "x", b = "w", rel = "below", tags = ["swim"]}',
                 replace='{id = "x", kind = "Area"}, {id = "w", kind = "lair", size = "small"}',
                 reattach='x = ["x"]')
    s = load_rule_set(_write(tmp_path, _set(secret + swim, apply="cut = 1, dive = 1")))
    seen = set()
    for seed in range(30):
        r = grow(s, 6, random.Random(seed))
        assert tag_violation(r.graph) is None
        seen |= {t for x in r.graph.edges() for t in x.tags}
    assert {"hidden", "swim"} <= seen


def test_a_hidden_tag_is_never_the_only_way_to_a_room_but_a_secret_one():
    """A hidden edge cutting off two rooms (not one dead end) is refused even with the deep
    end safe: a hidden wall is never the only way, but behind a secret room's panel."""
    g = TopologyGraph([Node("e", "entrance", "medium"), Node("d", "deep", "huge"),
                       Node("p", "chamber", "small"), Node("q", "lair", "small")],
                      [Edge("e", "d"), Edge("e", "p", tags=frozenset({"hidden"})), Edge("p", "q")])
    assert "reached only through a hidden edge" in tag_violation(g)
    g.remove_node("q")
    assert tag_violation(g) is None


def test_reattached_tags_are_rechecked():
    """A reattach can move a tagged edge; the placement rules hold on the graph too."""
    g = TopologyGraph([Node("e", "entrance", "medium"), Node("c", "chamber", "small"),
                       Node("d", "deep", "huge")],
                      [Edge("e", "c"), Edge("c", "d", "level", frozenset({"swim"}))])
    assert "not vertical" in tag_violation(g)


def test_shipped_sets_grow_as_before():
    """The shipped rules write only ``swim`` (task 2) and ``hidden`` (task 3), by chance, and
    that never moves the grow: each set grows the graph it grows with its chances taken out,
    tags aside, and every pending ``hidden`` is settled by the end."""
    import dataclasses
    from generators.topology.ruleset import load_for_theme
    from pathlib import Path
    rules = Path(__file__).resolve().parents[1] / "rules" / "topology"
    from generators.layout import ENTRY_SHAPES, ENTRY_WEIGHTS
    stock = tuple((s, float(w)) for s, w in zip(ENTRY_SHAPES, ENTRY_WEIGHTS))
    for theme in (None, "cave", "temple", "warren", "fortress"):
        s = load_for_theme(rules, theme)
        bare = dataclasses.replace(s, rules={k: dataclasses.replace(r, chances=())
                                             for k, r in s.rules.items()})
        for seed in range(5):
            g = grow(s, 16, random.Random(seed)).graph
            # Every shipped set's entrance asks for stock's entryway spread (task 4).
            assert [n.way_in for n in g.rooms() if n.kind == "entrance"] == [stock]
            assert not any("breach" in x.tags for x in g.edges())
            assert not any("hidden?" in x.tags for x in g.edges())
            assert tag_violation(g) is None
            h = grow(bare, 16, random.Random(seed)).graph
            assert [(e.a, e.b, e.rel) for e in g.edges()] == [(e.a, e.b, e.rel) for e in h.edges()]


# ---------------------------------------------------------------------------
# The spread bands (S-454-Req-3)
# ---------------------------------------------------------------------------

# Measured on master 6202a761 (task 1) with ``scripts/rule_feature_survey.py --seeds 1-40``: a
# dungeon of 16 rooms at Verticality ``moderate``, Features ``normal``; each band the rate
# ± 3 standard errors (``rule_feature_survey.graph_rates``: binomial for a share, the mean's
# for a count per zone or per boundary, either held one count off 0 so a rate measured at 0
# still has a band). The draws are salted per feature (``:shafts``, ``:hidden``, ``:entry``),
# so the entryway's shape is the seed's in every theme where it fits.
SEEDS = range(1, 21)
ROOMS = 16

#: Water columns per planned stair (``shaft``), hidden ``few``.
SWIM = {
    "fortress": (0.000, 0.098),  # 0.032 of 186: the fortress grammar (S-455 task 4; 0.046 of 151 before)
    "war_city": (0.000, 0.088),  # 0.040 of 150
    "warren": (0.016, 0.114),  # 0.065 of 230
    "temple": (0.000, 0.102),  # 0.048 of 145
    "tomb": (0.000, 0.095),  # 0.038 of 104: the tomb grammar (S-455 task 2; 0.045 of 156 before)
    "wizard_lair": (0.000, 0.099),  # 0.047 of 149
    "corrupted_sanctum": (0.000, 0.096),  # 0.045 of 154
    "mine_delve": (0.000, 0.085),  # 0.034 of 116: the mine delve grammar (S-455 task 3; 0.045 of 155 before)
    "sunken_ruin": (0.000, 0.084),  # 0.038 of 157
    "lava_forge": (0.000, 0.096),  # 0.046 of 153
    "ice_keep": (0.000, 0.086),  # 0.039 of 153
    "cave": (0.014, 0.108),  # 0.061 of 231
}
#: Hidden walls per zone, Hidden walls ``few``. Re-measured for S-455 tasks 9 and 10 (the grammar
#: changed, no tag or guard did): the tomb's vault stair hall takes a trunk room, so fewer crypts
#: end in a secret room; at 16 rooms the fortress's round-the-court hall leaves no room for a wing
#: ring, and the one room left is a side room, a secret room's dead end (seeds 1-40).
HIDDEN_FEW = {
    "fortress": (0.042, 0.458),  # 0.250: the fortress grammar (S-455 task 4; 0.600 before)
    "war_city": (0.255, 0.895),  # 0.575
    "warren": (0.167, 0.733),  # 0.450
    "temple": (0.269, 1.031),  # 0.650
    "tomb": (0.242, 1.008),  # 0.625: the tomb's way down (S-455 task 9, 51bd7ea1; 1.100 before)
    "wizard_lair": (0.264, 0.936),  # 0.600
    "corrupted_sanctum": (0.237, 0.913),  # 0.575
    "mine_delve": (0.141, 0.659),  # 0.400: the mine delve grammar (S-455 task 3; 0.550 before)
    "sunken_ruin": (0.269, 1.031),  # 0.650
    "lava_forge": (0.346, 1.004),  # 0.675
    "ice_keep": (0.308, 0.942),  # 0.625
    "cave": (0.186, 0.864),  # 0.525
}
#: Hidden walls per zone, Hidden walls ``many``.
HIDDEN_MANY = {
    "fortress": (0.630, 1.120),  # 0.875: the round-the-court hall (S-455 task 10, b8726d0b; 0.450 before)
    "war_city": (1.160, 2.040),  # 1.600
    "warren": (1.173, 2.027),  # 1.600
    "temple": (1.140, 2.260),  # 1.700
    "tomb": (1.858, 2.992),  # 2.425: the tomb's way down (S-455 task 9, 51bd7ea1; 3.125 before)
    "wizard_lair": (1.177, 2.273),  # 1.725
    "corrupted_sanctum": (1.190, 2.160),  # 1.675
    "mine_delve": (1.121, 1.979),  # 1.550: the mine delve grammar (S-455 task 3; 1.550 before)
    "sunken_ruin": (1.346, 2.304),  # 1.825
    "lava_forge": (1.277, 2.273),  # 1.775
    "ice_keep": (1.297, 2.203),  # 1.750
    "cave": (1.084, 2.066),  # 1.575
}
#: Breaches per District boundary (per Threshold), intrusion zones.
BREACH = {
    "fortress": (1.741, 1.921),  # 1.831 over 77
    "war_city": (1.826, 1.966),  # 1.896 over 77
    "warren": (1.847, 1.976),  # 1.911 over 79
    "temple": (1.759, 1.952),  # 1.855 over 76
    "tomb": (1.816, 1.976),  # 1.896 over 77
    "wizard_lair": (1.755, 1.933),  # 1.844 over 77
    "corrupted_sanctum": (1.779, 1.935),  # 1.857 over 77
    "mine_delve": (1.810, 1.956),  # 1.883 over 77
    "sunken_ruin": (1.776, 1.964),  # 1.870 over 77
    "lava_forge": (1.792, 1.975),  # 1.883 over 77
    "ice_keep": (1.727, 1.910),  # 1.818 over 77
    "cave": (1.962, 2.038),  # 2.000 over 79
}
#: Each entryway shape's share of zones (``none``: no entryway fitted).
WAY_IN = {
    "fortress": {"z": (0.000, 0.282), "l": (0.124, 0.576), "straight": (0.103, 0.547), "u": (0.000, 0.074), "winding": (0.010, 0.390), "none": (0.000, 0.074)},  # the fortress grammar (S-455 task 4)
    "war_city": {"z": (0.000, 0.282), "l": (0.124, 0.576), "straight": (0.103, 0.547), "u": (0.000, 0.099), "winding": (0.000, 0.319), "none": (0.000, 0.099)},
    "warren": {"z": (0.000, 0.282), "l": (0.124, 0.576), "straight": (0.124, 0.576), "u": (0.000, 0.074), "winding": (0.000, 0.200), "none": (0.000, 0.242)},
    "temple": {"z": (0.000, 0.282), "l": (0.124, 0.576), "straight": (0.124, 0.576), "u": (0.000, 0.074), "winding": (0.000, 0.355), "none": (0.000, 0.074)},
    "tomb": {"z": (0.000, 0.282), "l": (0.124, 0.576), "straight": (0.103, 0.547), "u": (0.000, 0.099), "winding": (0.000, 0.355), "none": (0.000, 0.074)},  # the tomb grammar (S-455 task 2)
    "wizard_lair": {"z": (0.000, 0.282), "l": (0.145, 0.605), "straight": (0.103, 0.547), "u": (0.000, 0.074), "winding": (0.000, 0.355), "none": (0.000, 0.074)},
    "corrupted_sanctum": {"z": (0.000, 0.282), "l": (0.124, 0.576), "straight": (0.103, 0.547), "u": (0.000, 0.074), "winding": (0.010, 0.390), "none": (0.000, 0.074)},
    "mine_delve": {"z": (0.000, 0.282), "l": (0.168, 0.632), "straight": (0.103, 0.547), "u": (0.000, 0.074), "winding": (0.000, 0.319), "none": (0.000, 0.074)},  # the mine delve grammar (S-455 task 3)
    "sunken_ruin": {"z": (0.000, 0.282), "l": (0.124, 0.576), "straight": (0.103, 0.547), "u": (0.000, 0.074), "winding": (0.010, 0.390), "none": (0.000, 0.074)},
    "lava_forge": {"z": (0.000, 0.282), "l": (0.124, 0.576), "straight": (0.103, 0.547), "u": (0.000, 0.074), "winding": (0.010, 0.390), "none": (0.000, 0.074)},
    "ice_keep": {"z": (0.000, 0.282), "l": (0.145, 0.605), "straight": (0.103, 0.547), "u": (0.000, 0.099), "winding": (0.000, 0.319), "none": (0.000, 0.074)},
    "cave": {"z": (0.000, 0.282), "l": (0.063, 0.487), "straight": (0.103, 0.547), "u": (0.000, 0.099), "winding": (0.000, 0.242), "none": (0.000, 0.319)},
}

THEMES = tuple(SWIM)


def _zone(key):
    """``("graph_tags", theme, seed, hidden, districts)`` -> one zone's survey rows (its
    corridors and its zone row), shared across the workers (``conftest.shared_results``)."""
    from scripts.rule_feature_survey import survey_one
    _tag, theme, seed, hidden, districts = key
    _rooms, cors, zone = survey_one((theme, seed, ROOMS, "moderate", hidden, districts))
    return cors, zone


def _rates(shared_results, themes, hidden: str = "few", districts: str = "off"):
    """``graph_rates`` over ``themes``, seeds 1-20 (1-40 until the sweeps were halved), each zone drawn once in the session."""
    from scripts.rule_feature_survey import graph_rates
    keys = [("graph_tags", t, s, hidden, districts) for t in themes for s in SEEDS]
    cors, zones = [], []
    for cc, z in shared_results.get_many(keys, _zone):
        cors += cc
        zones.append(z)
    return graph_rates(cors, zones)


@pytest.fixture(scope="module")
def survey(shared_results):
    """The passes the bands were measured on, every theme, each zone drawn once."""
    return lambda hidden="few", districts="off": _rates(shared_results, THEMES, hidden, districts)


def _outside(rates, key, bands):
    return {t: (round(rates[t][key]["rate"], 3), bands[t]) for t in bands
             if not bands[t][0] <= rates[t][key]["rate"] <= bands[t][1]}


# The gate tier (and the full run): 40 specs a theme at about 2 s each, a piece per theme so
# the workers share them (``spread``); the later tasks' passes read the same zones.
@pytest.mark.gate
@pytest.mark.spread
@pytest.mark.parametrize("theme", THEMES)
def test_swim_rate_per_theme_holds(shared_results, theme):
    """Task 2: the rules tag the stairs off the way ``swim`` by chance and the layout builds
    the columns; each theme's water columns per planned stair stay in today's band."""
    assert not _outside(_rates(shared_results, [theme]), "shaft", {theme: SWIM[theme]})


# ---------------------------------------------------------------------------
# Water columns from rules (task 2, S-454-Req-2)
# ---------------------------------------------------------------------------

def test_a_chance_tag_is_checked_where_the_tag_goes(tmp_path):
    """An edge's ``chance`` names a tag it takes that often when its rule applies: ``swim``
    or ``hidden``, above 0 and at most 1, not also in ``tags``, and the tag goes where it
    would go always (``swim`` on a vertical edge). Start and match edges take none."""
    ok = load_rule_set(_write(tmp_path, _set(_rule(
        "cut", '{a = "p", b = "x", rel = "below", chance = { swim = 0.25 }}'))))
    r = ok.rules["cut"]
    assert r.chances == ((0, "swim", 0.25),) and r.edges[0].tags == frozenset()
    _refused(tmp_path, _set(_rule("cut", '{a = "p", b = "x", chance = { swim = 0.25 }}')),
             "edges[0].tags", "swim")
    for bad, found in (("{ swim = 0 }", "0"), ("{ swim = 1.5 }", "1.5"),
                       ("{ breach = 0.5 }", "unknown tag")):
        _refused(tmp_path, _set(_rule("cut", f'{{a = "p", b = "x", rel = "below", chance = {bad}}}')),
                 f"edges[0].chance.{bad.split()[1]}", found)
    _refused(tmp_path, _set(_rule(
        "cut", '{a = "p", b = "x", rel = "below", tags = ["swim"], chance = { swim = 0.5 }}')),
        "edges[0].chance.swim", "in tags too")
    head = HEAD.replace('{a = "a", b = "d"}', '{a = "a", b = "d", chance = { swim = 0.5 }}')
    _refused(tmp_path, _set(_rule("cut", '{a = "p", b = "x"}'), head=head),
             "start_edges[1].chance", "unknown field")


def test_a_chance_tag_never_moves_the_grow(tmp_path):
    """The chance is drawn off the grow's stream, never from it, and an application its tag
    makes illegal applies without it: the same seed grows the same graph at any chance, the
    tag on about that share of the stairs. A swim that would cut the way to the deep end (the
    stair in line) never lands, and the rule still applies."""
    side = _rule("dive", '{a = "x", b = "w", rel = "below"}',
                 replace='{id = "x", kind = "Area"}, {id = "w", kind = "lair", size = "small"}',
                 reattach='x = ["x"]')
    line = _rule("cut", '{a = "p", b = "x", rel = "below"}')
    plain = load_rule_set(_write(tmp_path, _set(side + line, apply="cut = 1, dive = 2"),
                                 "a/tags.toml"))
    tagged = load_rule_set(_write(tmp_path, _set(
        side.replace('rel = "below"}', 'rel = "below", chance = { swim = 0.5 }}')
        + line.replace('rel = "below"}', 'rel = "below", chance = { swim = 1 }}'),
        apply="cut = 1, dive = 2"), "b/tags.toml"))
    swum = dives = 0
    for seed in range(60):
        a = grow(plain, 10, random.Random(seed))
        b = grow(tagged, 10, random.Random(seed))
        assert [x.rule for x in a.applied] == [x.rule for x in b.applied]
        assert [(e.a, e.b, e.rel) for e in a.graph.edges()] == [(e.a, e.b, e.rel) for e in b.graph.edges()]
        assert tag_violation(b.graph) is None
        dives += sum(1 for x in b.applied if x.rule == "dive")
        # A dive's stair hangs off a lair dead end: tagged about half the time.
        swum += sum(1 for e in b.graph.edges() if "swim" in e.tags and any(
            b.graph.node(x).kind == "lair" and b.graph.degree(x) == 1 for x in (e.a, e.b)))
    assert dives > 40 and 0.3 < swum / dives < 0.7


def test_drop_never_on_a_threshold_swim_or_bridge(tmp_path):
    """Step 457 (S-457-Req-1): ``drop`` goes in ``tags`` or ``chance`` on any edge but a
    ``threshold``, ``swim`` or ``bridge`` one; a ``swim`` it could win by chance counts too."""
    for edge in ('{a = "p", b = "x", tags = ["drop"]}', '{a = "p", b = "x", chance = { drop = 0.3 }}',
                 '{a = "p", b = "x", tags = ["hidden"], chance = { drop = 0.3 }}'):
        load_rule_set(_write(tmp_path, _set(_rule("cut", edge))))
    for edge, other in (('{a = "p", b = "x", tags = ["threshold", "drop"]}', "threshold"),
                        ('{a = "p", b = "x", tags = ["bridge"], chance = { drop = 0.3 }}', "bridge"),
                        ('{a = "p", b = "x", rel = "below", tags = ["swim", "drop"]}', "swim"),
                        ('{a = "p", b = "x", rel = "below", chance = { swim = 0.1, drop = 0.3 }}',
                         "swim")):
        e = _refused(tmp_path, _set(_rule("cut", edge)), "edges[0].tags", f'"drop" with "{other}"')
        assert "plain link" in e.expected
    head = HEAD.replace('{a = "a", b = "d"}', '{a = "a", b = "d", tags = ["threshold", "drop"]}')
    _refused(tmp_path, _set(_rule("cut", '{a = "p", b = "x"}'), head=head),
             "start_edges[1].tags", '"drop" with "threshold"')


def test_shipped_drop_chances_ride_to_the_layout(monkeypatch):
    """Every shipped base set and the temple layer ask for drops by chance, never on a stair or
    a bridge (S-457-Req-1); the grown graph carries the tag and the engine hands it to the layout
    with the other graph-layer tags (``EngineResult.edge_tags``)."""
    from pathlib import Path
    from generators.layout_engine import GraphEngine
    from generators.topology.ruleset import load_for_theme, load_rule_set
    rules = Path(__file__).resolve().parents[1] / "rules" / "topology"
    for name in ("classic_eq", "warren", "linear", "tomb", "delve", "fortress"):
        s = load_rule_set(rules / f"{name}.toml")
        drops = [(r, s.rules[r].edges[i]) for r in s.rules for i, t, _p in s.rules[r].chances
                 if t == "drop"]
        assert drops, name
        assert all(e.rel not in ("above", "below") and "bridge" not in e.tags for _r, e in drops)
        assert any("drop" in e.tags for seed in range(5)
                   for e in grow(s, 16, random.Random(seed)).graph.edges()), name
    temple = load_for_theme(rules, "temple")
    assert any(t == "drop" for r in temple.rules.values() for _i, t, _p in r.chances
               if r.name in ("nave", "mine_wing"))
    gen = GraphEngine.generate
    seen = []

    def spy(self, ctx, n, envelope):
        res = gen(self, ctx, n, envelope)
        seen.append([tags for tags in res.edge_tags.values() if "drop" in tags])
        return res

    monkeypatch.setattr(GraphEngine, "generate", spy)
    _zone_spec("temple", 3)
    assert seen and seen[-1]


def test_shipped_swim_chances_are_on_stairs_off_the_way():
    """The shipped sets tag only stairs (a vertical edge), at one chance per set: classic_eq
    and its layers 0.12, warren 0.1."""
    from generators.topology.ruleset import load_for_theme
    from pathlib import Path
    rules = Path(__file__).resolve().parents[1] / "rules" / "topology"
    want = {"classic_eq": 0.12, "warren": 0.1}
    seen = {}
    for theme in (None, "temple", "warren"):
        s = load_for_theme(rules, theme)
        for name, r in s.rules.items():
            for i, tag, p in r.chances:
                if tag != "swim":
                    continue
                assert r.edges[i].rel in ("above", "below"), (s.name, name)
                assert p == want[s.name], (s.name, name)
                seen.setdefault(s.name, set()).add(name)
    assert seen["classic_eq"] >= {"stair_hall", "gallery", "bridge_hall", "undercroft", "crypt"}
    assert seen["warren"] >= {"stair_hall", "gallery", "sunken_burrow"}
def _zone_spec(theme: str, seed: int):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": ROOMS,
                                   "verticality": "moderate", "dungeon_theme": theme}, [])
    plan.name = f"swim_{theme}_{seed}"
    return plan_to_spec(plan, seed=seed, warnings=[])


#: A zone with a water column: temple seed 3 (``corr_0``), the first temple seed with one. Seed
#: 16 (``corr_3``) since step 459 (themes set their hall length): 3 lost its column, and 16 is the
#: first temple seed from 3 with one.
COLUMN = ("temple", 16)


def test_a_column_stands_only_on_a_swim_edge(monkeypatch):
    """Every water column stands on an edge the grown graph tagged ``swim`` (read off the
    engine's result as the layout gets it), and the sidecar's layout block lists it as built.
    With the tags taken off the engine's result the same zone has no column at all, and is
    otherwise the zone with its column: nothing else draws for it."""
    import dataclasses
    from generators.layout_engine import GraphEngine
    gen = GraphEngine.generate
    grown = []

    def spy(self, ctx, n, envelope):
        res = gen(self, ctx, n, envelope)
        grown.append({frozenset(res.rooms[i].id for i in pair)
                      for pair, tags in res.edge_tags.items() if "swim" in tags})
        return res

    monkeypatch.setattr(GraphEngine, "generate", spy)
    spec = _zone_spec(*COLUMN)
    columns = [c for c in spec.corridors if c.shaft]
    assert columns and grown
    for c in columns:
        assert frozenset((c.from_room, c.to_room)) in grown[-1], c.id
    assert sorted(spec.layout["swim"]["built"]) == sorted(c.id for c in columns)
    with_columns = spec.to_dict()

    def untagged(self, ctx, n, envelope):
        return dataclasses.replace(gen(self, ctx, n, envelope), edge_tags={})

    monkeypatch.setattr(GraphEngine, "generate", untagged)
    dry = _zone_spec(*COLUMN)
    assert not any(c.shaft for c in dry.corridors)
    assert "swim" not in (dry.layout or {})
    ids = {c.id for c in columns}
    for c in with_columns["corridors"]:
        c.pop("shaft", None)
    with_columns["regions"] = [r for r in with_columns["regions"]
                               if r["id"] not in {f"{k}_{i}" for i in ids for k in ("shaft", "feed")}]
    with_columns["layout"].pop("swim")
    dry = dry.to_dict()
    for m in set(with_columns["materials"]) - set(dry["materials"]):
        del with_columns["materials"][m]
    assert with_columns == dry


# The gate tier, as the swim band: task 3's ``few`` pass is the zones the swim band reads.
@pytest.mark.gate
@pytest.mark.spread
@pytest.mark.parametrize("hidden", ["few", "many"])
@pytest.mark.parametrize("theme", THEMES)
def test_hidden_rate_per_theme_holds(shared_results, theme, hidden):
    """Task 3: the rules tag edges ``hidden`` by chance (the Hidden walls control scales the
    chances) and the layout builds the panels; each theme's hidden walls per zone stay in
    today's band at ``few`` and at ``many``."""
    bands = HIDDEN_FEW if hidden == "few" else HIDDEN_MANY
    assert not _outside(_rates(shared_results, [theme], hidden), "hidden", {theme: bands[theme]})


@pytest.mark.slow
@pytest.mark.skip(reason="breach waits for the graph to grow its own Districts (S-454 archive "
                         "decision 5): no rule can tag a District boundary yet")
def test_breach_rate_per_theme_holds(survey):
    assert not _outside(survey("few", "intrusion"), "breach", BREACH)


# The gate tier, as the swim band: the ``few`` pass's zones.
@pytest.mark.gate
@pytest.mark.spread
@pytest.mark.parametrize("theme", THEMES)
def test_way_in_shares_per_theme_hold(shared_results, theme):
    """Task 4: the entrance's ``way_in`` weighs the shapes and the layout builds the drawn
    one where it fits; each theme's share of zones per shape (and of none fitted) stays in
    today's band."""
    rates = _rates(shared_results, [theme])
    bad = {}
    for shape in ("z", "l", "straight", "u", "winding", "none"):
        bad.update({(t, shape): v for t, v in
                    _outside(rates, "entry:" + shape, {theme: WAY_IN[theme][shape]}).items()})
    assert not bad


def test_bands_cover_every_theme():
    """Every theme the survey draws has a band for each tag (runs now: the bands are data)."""
    from scripts.rule_feature_survey import ENTRY_SHAPES, THEMES as SURVEYED
    for bands in (SWIM, HIDDEN_FEW, HIDDEN_MANY, BREACH, WAY_IN):
        assert tuple(bands) == SURVEYED
    for t in SURVEYED:
        assert set(WAY_IN[t]) == set(ENTRY_SHAPES) | {"none"}
        for lo, hi in [SWIM[t], HIDDEN_FEW[t], HIDDEN_MANY[t], BREACH[t], *WAY_IN[t].values()]:
            assert 0 <= lo < hi


# ---------------------------------------------------------------------------
# Hidden walls from rules (task 3, S-454-Req-2)
# ---------------------------------------------------------------------------

def test_a_hidden_chance_is_settled_on_the_finished_graph(tmp_path):
    """A ``hidden`` won by chance rides its edge through the grow and is settled at the end
    (``rewrite.settle_hidden``): kept on a dead end's only edge, dropped where the finished
    graph would be cut by it. It never moves the grow, though the dead end it was drawn on
    may grow on past it."""
    side = _rule("annex", '{a = "x", b = "l", chance = { hidden = 1 }}',
                 replace='{id = "x", kind = "Area"}, {id = "l", kind = "lair", size = "small"}',
                 reattach='x = ["x"]')
    grow_on = _rule("deepen", '{a = "l", b = "m"}', match='{id = "l", kind = "lair"}',
                    replace='{id = "l", kind = "lair", size = "small"}, '
                            '{id = "m", kind = "chamber", size = "small"}',
                    reattach='l = ["l"]')
    plain = load_rule_set(_write(tmp_path, _set(side.replace(", chance = { hidden = 1 }", "")
                                                + grow_on, apply="annex = 2, deepen = 1"), "a/tags.toml"))
    tagged = load_rule_set(_write(tmp_path, _set(side + grow_on, apply="annex = 2, deepen = 1"),
                                  "b/tags.toml"))
    kept = dropped = 0
    for seed in range(40):
        a = grow(plain, 10, random.Random(seed))
        b = grow(tagged, 10, random.Random(seed))
        assert [(e.a, e.b, e.rel) for e in a.graph.edges()] == [(e.a, e.b, e.rel) for e in b.graph.edges()]
        assert tag_violation(b.graph) is None
        assert not any("hidden?" in e.tags for e in b.graph.edges())
        for e in b.graph.edges():
            if "hidden" in e.tags:
                assert any(b.graph.degree(x) == 1 for x in (e.a, e.b))
        got = b.stats.get("hidden", {})
        kept += got.get("kept", 0)
        dropped += got.get("dropped", 0)
    assert kept and dropped


def test_the_hidden_walls_control_scales_the_chances():
    """``none`` takes every hidden chance out, ``few`` keeps them as written, ``many`` scales
    them (at most 1); the swim and drop chances stay as they are."""
    from pathlib import Path
    from generators.layout import HIDDEN_SCALE
    from generators.layout_engine import scale_chances
    from generators.topology.ruleset import load_for_theme
    s = load_for_theme(Path(__file__).resolve().parents[1] / "rules" / "topology", None)
    assert HIDDEN_SCALE["none"] == 0 and HIDDEN_SCALE["few"] == 1 < HIDDEN_SCALE["many"]
    none = scale_chances(s, "hidden", 0.0)
    many = scale_chances(s, "hidden", HIDDEN_SCALE["many"])
    assert scale_chances(s, "hidden", 1.0) is s
    for name, r in s.rules.items():
        assert [c for c in none.rules[name].chances if c[1] == "hidden"] == []
        assert [c for c in none.rules[name].chances if c[1] != "hidden"] == \
            [c for c in r.chances if c[1] != "hidden"]
        for (i, t, p), (i2, t2, p2) in zip(r.chances, many.rules[name].chances):
            assert (i, t) == (i2, t2)
            assert p2 == (p if t != "hidden" else min(1.0, p * HIDDEN_SCALE["many"]))
    assert any(t == "hidden" for r in s.rules.values() for _i, t, _p in r.chances)


#: A zone with a hidden wall at ``few``: fortress seed 1 (the first fortress seed with one). Seed
#: 8 (``corr_8``) since step 459 (themes set their hall length): 1 lost its wall, and 8 is the
#: first fortress seed from 1 with one. Seed 9 (``corr_14``) since S-459 task 7 (short halls keep
#: their links and the way in): 8 lost its wall, and 9 is the first fortress seed from 8 with one.
#: Seed 10 (``corr_15``) since S-455 task 8 (the courtyard takes the biggest draw): 9 lost its
#: wall, and 10 is the first fortress seed from 9 with one.
PANEL = ("fortress", 10)


def test_a_hidden_wall_stands_only_on_a_hidden_edge(monkeypatch):
    """Every hidden wall stands on an edge the grown graph tagged ``hidden``, and the sidecar's
    layout block lists it as built. With the tags taken off the engine's result the zone has
    no hidden wall, and is otherwise the same zone; at ``none`` it is that zone too (the
    control never moves the grow)."""
    import dataclasses
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.layout_engine import GraphEngine
    gen = GraphEngine.generate
    grown = []

    def spy(self, ctx, n, envelope):
        res = gen(self, ctx, n, envelope)
        grown.append({frozenset(res.rooms[i].id for i in pair)
                      for pair, tags in res.edge_tags.items() if "hidden" in tags})
        return res

    def build(level):
        plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": ROOMS,
                                       "verticality": "moderate", "dungeon_theme": PANEL[0],
                                       "hidden_walls": level}, [])
        plan.name = "hidden_t"
        return plan_to_spec(plan, seed=PANEL[1], warnings=[])

    monkeypatch.setattr(GraphEngine, "generate", spy)
    spec = build("few")
    walls = [c for c in spec.corridors if c.hidden]
    assert walls and grown
    for c in walls:
        assert frozenset((c.from_room, c.to_room)) in grown[-1], c.id
    assert sorted(spec.layout["hidden"]["built"]) == sorted(c.id for c in walls)
    with_walls = spec.to_dict()
    for c in with_walls["corridors"]:
        c.pop("hidden", None)
    with_walls["layout"].pop("hidden")

    def untagged(self, ctx, n, envelope):
        res = gen(self, ctx, n, envelope)
        return dataclasses.replace(res, edge_tags={k: v - {"hidden"} for k, v in
                                                   res.edge_tags.items() if v - {"hidden"}})

    monkeypatch.setattr(GraphEngine, "generate", untagged)
    dry = build("few")
    assert not any(c.hidden for c in dry.corridors) and "hidden" not in (dry.layout or {})
    assert with_walls == dry.to_dict()
    monkeypatch.setattr(GraphEngine, "generate", gen)
    assert build("none").to_dict() == dry.to_dict()


# ---------------------------------------------------------------------------
# The entryway from rules (task 4, S-454-Req-2)
# ---------------------------------------------------------------------------

def test_way_in_at_stocks_weights_is_the_old_draw():
    """The engine draws the shape at the entrance's ``way_in`` from the entry stream's first
    value (``layout_engine.way_in_shape``): at stock's weights, the shipped rules', it is the
    shape the layout drew there before the rules did, seed for seed, so no build moves."""
    from generators.layout import ENTRY_SHAPES, ENTRY_WEIGHTS
    from generators.layout_engine import way_in_shape
    stock = tuple((s, float(w)) for s, w in zip(ENTRY_SHAPES, ENTRY_WEIGHTS))
    for seed in range(300):
        old = random.Random(f"{seed}:entry").choices(ENTRY_SHAPES, weights=ENTRY_WEIGHTS)[0]
        assert way_in_shape(stock, seed) == old
    assert way_in_shape((), 1) is None
    assert {way_in_shape((("u", 1.0),), s) for s in range(20)} == {"u"}


#: Fortress seed 1 builds an L at the shipped weights and has no wall for a U; seed 2, the
#: first fortress seed that fits one, builds a U when only a U is asked.
ENTRY = ("fortress", 1)
U_FITS = ("fortress", 2)


def test_the_entryway_is_the_one_the_rules_ask(monkeypatch):
    """The layout builds the shape the engine drew at the rules' ``way_in``, or the others
    those weights allow, and nothing else: with no ``way_in`` the zone has no entryway (and
    is otherwise the zone with one but for the entrance's wall and safe point), and with only
    a U it has a U where one fits and none where none does (never another shape)."""
    import dataclasses
    from generators.layout_engine import GraphEngine
    gen = GraphEngine.generate

    def asking(way_in):
        def generate(self, ctx, n, envelope):
            res = gen(self, ctx, n, envelope)
            assert res.ruled and res.way_in
            return dataclasses.replace(res, way_in=way_in,
                                       way_in_shape=way_in[0][0] if way_in else None)
        return generate

    plain = _zone_spec(*ENTRY)
    assert [c.entryway for c in plain.corridors if c.entryway] == ["l"]
    monkeypatch.setattr(GraphEngine, "generate", asking(()))
    dry = _zone_spec(*ENTRY)
    assert not any(c.entryway for c in dry.corridors) and "entryway" not in (dry.layout or {})
    assert [dataclasses.asdict(r) for r in dry.rooms if r.role != "entrance"] == \
        [dataclasses.asdict(r) for r in plain.rooms if r.role != "entrance"]
    monkeypatch.setattr(GraphEngine, "generate", asking((("u", 1.0),)))
    assert not any(c.entryway for c in _zone_spec(*ENTRY).corridors)
    u = _zone_spec(*U_FITS)
    assert [c.entryway for c in u.corridors if c.entryway] == ["u"]
    assert u.layout["entryway"]["shape"] == "u"


# ---------------------------------------------------------------------------
# An engine with no rule graph keeps its old draws (task 4)
# ---------------------------------------------------------------------------

#: Specs captured on master d167552e (before tasks 2 and 3 moved the draws into rules) with
#: ``F:/Dev Projects/eq_s3d-scratch/s454d/capture.py``: sha256 of ``spec.to_dict()`` as sorted
#: JSON, its first 16 hex digits; at Hidden walls ``many``, each the first seeds (1-8) of its
#: case that build two hidden walls. ``(controls, seed): (hidden walls, entryways, hash)``.
OLD_DRAWS = {
    ("city", 2): (2, 0, "10b1a7e2c52d5dd3"),
    ("city", 4): (2, 0, "951dcf56f3c01e75"),
    # S-504/3: a dungeon room's lamp has half the colour; only the lights' r, g, b moved.
    ("classic", 4): (2, 1, "2155076e818f666f"),
    # S-504/3: a dungeon room's lamp has half the colour; only the lights' r, g, b moved.
    ("classic", 5): (2, 1, "ef4fa5c2819f2f75"),
}
OLD_CONTROLS = {
    "city": {"zone_type": "city", "room_count": 12},
    "classic": {"zone_type": "dungeon", "room_count": 16, "layout": "classic",
                "verticality": "moderate"},
}


@pytest.mark.parametrize("case", sorted(OLD_DRAWS))
def test_an_engine_with_no_rule_graph_keeps_its_old_draws(case):
    """A city and a classic-layout dungeon grow no rule graph, so no rule tags their edges:
    they draw their hidden walls at ``HIDDEN_SHARES``, their water columns at
    ``shafts.SHAFT_SHARE`` and their entryway's shape at ``ENTRY_WEIGHTS`` as before step 454,
    and build the spec master d167552e built. The classic engine plans no stair (it has no
    Levels), so it has no water column, then as now."""
    import hashlib
    import json
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.layout import AUTO_STAIRS
    name, seed = case
    plan = ZonePlan.from_controls({**OLD_CONTROLS[name], "hidden_walls": "many"}, [])
    plan.name = f"cap_{name}"
    spec = plan_to_spec(plan, seed=seed, warnings=[])
    walls, entries, want = OLD_DRAWS[case]
    assert sum(1 for c in spec.corridors if c.hidden) == walls
    assert sum(1 for c in spec.corridors if c.entryway) == entries
    assert not any(c.shaft or c.steps == AUTO_STAIRS for c in spec.corridors)
    got = hashlib.sha256(json.dumps(spec.to_dict(), sort_keys=True, default=str).encode())
    assert got.hexdigest()[:16] == want
