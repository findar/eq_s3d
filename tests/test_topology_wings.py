"""Wings claim grown branches (step 439, S-439-Req-1): a wing layer adds no rooms, so the base
rules draw as they do with no wings, and each wing tags one side branch of 2-4 rooms."""

import random
from pathlib import Path

import pytest

from generators.layout_engine import deep_to_far_end
from generators.topology import ruleset as R
from generators.topology.graph import Node, TopologyGraph
from generators.topology.rewrite import BuildContext, grow
from generators.topology.wings import BRANCH_MAX, BRANCH_MIN, Wing, claim_wings

ROOT = Path(__file__).resolve().parents[1] / "rules" / "topology"


def _without_wings(theme):
    tm = R.load_theme_map(ROOT / "themes.toml")
    e = tm.entry_for(theme)
    layers = [R.load_layer(ROOT / "layers" / f"{n}.toml") for n in e.layers]
    return (R.merge(R.load_rule_set(ROOT / f"{e.base}.toml"), [l for l in layers if l.wing is None]),
            R.load_for_theme(ROOT, theme))


@pytest.mark.parametrize("theme,race,scale", [("fortress", "giant", 2.0), ("temple", None, 1.0),
                                              ("wizard_lair", None, 1.0)])
def test_wings_leave_the_draws_alone_and_claim_branches(theme, race, scale):
    plain, winged = _without_wings(theme)
    assert winged.wings and not plain.wings
    for seed in range(1, 9):
        for n in (8, 16, 24, 30):
            ctx = BuildContext(theme=theme, race=race, race_scale=scale, zone_type="dungeon",
                               room_count=n)
            a, b = random.Random(seed), random.Random(seed)
            ga, gb = grow(plain, n, a, ctx), grow(winged, n, b, ctx)
            assert ga.applied == gb.applied               # the same draws, rule for rule
            g = gb.graph
            deep_to_far_end(g)
            got = claim_wings(g, winged.wings, b)
            assert len(g.rooms()) == n
            entrance = next(x.id for x in g.rooms() if x.kind == "entrance")
            deep = next(x.id for x in g.rooms() if x.kind == "deep")
            claimed = [set(c) for c in got.values() if c]
            for c in claimed:
                assert BRANCH_MIN <= len(c) <= BRANCH_MAX
                assert entrance not in c and deep not in c
                gates = {y for x in c for y in g.neighbours(x) if y not in c}
                assert len(gates) == 1 and not gates & {entrance, deep}
            assert sum(map(len, claimed)) == len(set().union(*claimed))   # never shared
            for w in winged.wings:
                rooms = {x.id for x in g.rooms() if w.tag in x.tags}
                if got[w.layer]:
                    assert set(got[w.layer]) <= rooms


def test_no_free_branch_means_no_wing():
    g = TopologyGraph([Node("e", "entrance", "medium"), Node("a", "chamber", "medium"),
                       Node("d", "deep", "huge")])
    g.add_edge("e", "a")
    g.add_edge("a", "d")
    got = claim_wings(g, [Wing("garrison", "garrison", 4)], random.Random(1))
    assert got == {"garrison": None} and not any(x.tags for x in g.rooms())


def test_wing_prefers_its_size_then_its_end():
    # e - a - b - d, with a two-room branch off a and a three-room branch off b.
    g = TopologyGraph([Node(i, k, "medium") for i, k in
                       [("e", "entrance"), ("a", "chamber"), ("b", "chamber"), ("d", "deep"),
                        ("p1", "lair"), ("p2", "lair"), ("q1", "lair"), ("q2", "lair"),
                        ("q3", "lair")]])
    for x, y in [("e", "a"), ("a", "b"), ("b", "d"), ("a", "p1"), ("p1", "p2"),
                 ("b", "q1"), ("q1", "q2"), ("q2", "q3")]:
        g.add_edge(x, y)
    got = claim_wings(g, [Wing("treasury", "treasury", 3),
                          Wing("garrison", "garrison", 3, near="entrance")], random.Random(1))
    assert got["treasury"] == ("q1", "q2", "q3")
    assert got["garrison"] == ("p1", "p2")


@pytest.mark.parametrize("body,field", [('tag = "nope"', "tag"),
                                         ('tag = "crypt"\nrooms = 5', "rooms"),
                                         ('tag = "crypt"\nnear = "middle"', "near"),
                                         ('tag = "crypt"\nchance = 0', "chance")])
def test_loader_refuses_a_bad_wing(tmp_path, body, field):
    p = tmp_path / "bad.toml"
    p.write_text('[layer]\nname = "bad"\ndescription = "x"\nfits = ["classic_eq"]\n\n[wing]\n'
                 + body + "\n", encoding="utf-8")
    with pytest.raises(R.RuleSetError) as err:
        R.load_layer(p)
    assert field in str(err.value)
