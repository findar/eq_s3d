"""Room tags (rule design change 2): rules/tags/tags.toml, tags on graph nodes, what a room
gathers, and how its tags filter the decor catalogue's models."""

from __future__ import annotations

import pytest

from generators.decor.looks import room_looks
from generators.tags import Looks, load_tags, looks_for, parse_tags
from generators.topology.graph import Edge, Node, TopologyGraph
from generators.topology.rewrite import apply_rule, find_matches
from generators.topology.ruleset import RuleSetError, load_rule_set


def _write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


def _rule_set(tmp_path, rules):
    return load_rule_set(_write(tmp_path, "t.toml", f'''
[set]
name = "t"
description = "tags"
placement = "spring"
start_nodes = [ {{id = "e", kind = "entrance", size = "medium"}} ]
{rules}
[rules.finish]
description = "Finish"
match = [ {{id = "x", kind = "Area"}} ]
replace = [ {{id = "x", kind = "chamber", size = "medium"}} ]
reattach = {{ x = ["x"] }}

[[recipe]]
stage = "Finish"
apply = {{ finish = 1 }}
share = "rest"
'''))


FLOOD = '''
[rules.flood]
description = "A flooded wing off a chamber"
match = [ {id = "c", kind = "chamber"} ]
replace = [ {id = "c", kind = "chamber", size = "medium"},
            {id = "w", kind = "Area", tags = ["flooded"]} ]
edges = [ {a = "c", b = "w"} ]
reattach = { c = ["c"] }

[rules.grow_wet]
description = "Only grows on in a flooded part"
match = [ {id = "x", kind = "Area", tags = ["flooded"]} ]
replace = [ {id = "x", kind = "lair", size = "large"}, {id = "y", kind = "Area"} ]
edges = [ {a = "x", b = "y"} ]
reattach = { x = ["x"] }
'''


# --- the vocabulary ---------------------------------------------------------

def test_the_shipped_tags_load_and_imply():
    tags = load_tags()
    assert {"ice", "fire", "water", "flooded"} <= set(tags.names)
    assert tags.gather(theme="ice_keep") >= {"ice"}
    assert tags.gather(own=["flooded"]) == {"flooded", "water"}
    assert tags.gather(element="lava") >= {"fire"}
    # A District's Purpose counts as much as the zone's theme.
    assert "fire" in tags.gather(theme="fortress", district_theme="lava_forge")


@pytest.mark.parametrize("data, field", [
    ({"tags": {"a": {"about": "x", "filter": "always"}}}, "filter"),
    ({"tags": {"a": {"about": "x", "implies": ["nope"]}}}, "implies"),
    ({"tags": {"a": {"about": "x", "implied_by": {"themes": ["moon"]}}}}, "implied_by.themes"),
    ({"tags": {"a": {"about": "x", "share": 2}}}, "share"),
    ({"tags": {"a": {}}}, "about"),
    ({"tags": {"Bad Name": {"about": "x"}}}, "name"),
    ({"tags": {"a": {"about": "x"}}, "models": {"M": ["b"]}}, "M"),
])
def test_bad_tag_files_name_the_field(data, field):
    with pytest.raises(RuleSetError) as e:
        parse_tags(data)
    assert any(err.field == field for err in e.value.errors), e.value.errors


def test_a_models_looks_come_from_its_zones_or_its_own_line():
    tags = parse_tags({"tags": {"ice": {"about": "cold", "filter": "prefer", "zones": ["permafrost"]}},
                       "models": {"TABLE": []}})
    assert tags.looks_of("CHAIR", {"permafrost": {"n": 3}, "qeynos": {"n": 1}}) == {"ice"}
    assert tags.looks_of("CHAIR", {"permafrost": {"n": 1}, "qeynos": {"n": 3}}) == frozenset()
    assert tags.looks_of("TABLE@permafrost", {"permafrost": {"n": 5}}) == frozenset()


# --- filtering --------------------------------------------------------------

def test_looks_prefer_exclude_and_require():
    tags = parse_tags({"tags": {
        "ice": {"about": "cold", "filter": "prefer", "excludes": ["fire"]},
        "fire": {"about": "hot", "filter": "prefer"},
        "bone": {"about": "dead", "filter": "require"},
    }})
    ice = looks_for(tags, ["ice"])
    assert ice.ok(frozenset()) and ice.ok(frozenset({"ice"})) and not ice.ok(frozenset({"fire"}))
    looks = {"a": frozenset(), "b": frozenset({"ice"}), "c": frozenset({"ice"})}
    assert ice.preferred_of(["a", "b", "c"], looks.get) == ["b", "c"]
    assert ice.preferred_of(["a"], looks.get) == ["a"]           # a preference never empties a need
    bone = looks_for(tags, ["bone"])
    assert not bone.ok(frozenset()) and bone.ok(frozenset({"bone"}))


def test_a_room_with_no_tags_filters_nothing():
    assert room_looks(()) == Looks()
    assert not room_looks(()).active
    assert room_looks(("ice",)).active


# --- tags on graph nodes ----------------------------------------------------

def test_a_rule_tags_a_node_and_what_grows_from_it_inherits(tmp_path):
    s = _rule_set(tmp_path, FLOOD)
    g = TopologyGraph([Node("e", "entrance", "medium"), Node("c", "chamber", "medium")], [Edge("e", "c")])
    # Before the flood, nothing is flooded: the wet rule finds no node.
    assert find_matches(g, s.rules["grow_wet"]) == []
    (place,) = find_matches(g, s.rules["flood"])
    apply_rule(g, s.rules["flood"], place)
    wet = [n for n in g.node_ids() if g.node(n).tags]
    assert [g.node(n).kind for n in wet] == ["Area"]
    assert g.node("c").tags == frozenset()                      # a kept node keeps its own
    (place,) = find_matches(g, s.rules["grow_wet"])
    apply_rule(g, s.rules["grow_wet"], place)
    flooded = {g.node(n).kind for n in g.node_ids() if "flooded" in g.node(n).tags}
    assert flooded == {"lair", "Area"}                          # the lair and what it grew


def test_an_undeclared_node_tag_is_an_error(tmp_path):
    with pytest.raises(RuleSetError) as e:
        _rule_set(tmp_path, FLOOD.replace('tags = ["flooded"]}', 'tags = ["floded"]}', 1))
    assert any(err.field.endswith("tags[0]") and "flooded" in err.expected for err in e.value.errors)
