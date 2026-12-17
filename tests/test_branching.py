"""`branching` makes branches (S-432-Req-3, step 390 design proposal 8).

Step 390's review found the `branching` topology drew the same graph as "as drawn" in every one
of its Draws. It now asks for more dead ends and hubs, toward Sebilis's 0.39 dead ends: the graph
engine forks its grown graph's side ways into dead ends before placing it
(``layout_engine.fork_branches``), and the classic layout forks a branch's rooms in line into dead
ends off a neighbour (``layout.shape_topology``). Both move only links no loop runs through. Measured here over step
390's Draws (its "base" set: six themes, both layouts, 5, 16 and 30 rooms, seeds 1-8, moderate),
spec only, as a controls generate plans them.
"""
from __future__ import annotations

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.layout_engine import fork_branches
from generators.topology.graph import Edge, Node, TopologyGraph

THEMES = ("fortress", "warren", "temple", "cave", "mine_delve", "sunken_ruin")
SIZES = (5, 16, 30)
SEEDS = range(1, 9)


def _graph(layout, theme, rooms, seed, topology):
    """The room graph's links per room (the way in from outside is no link)."""
    ctl = {"zone_type": "dungeon", "room_count": rooms, "dungeon_theme": theme,
           "layout": layout, "verticality": "moderate"}
    if topology:
        ctl["topology"] = topology
    plan = ZonePlan.from_controls(ctl, [])
    plan.name = f"branch_{seed}"
    spec = plan_to_spec(plan, seed=seed, warnings=[])
    ids = {r.id: k for k, r in enumerate(spec.rooms)}
    degree = [0] * len(ids)
    for c in spec.corridors:
        a, b = ids.get(c.from_room), ids.get(c.to_room)
        if a is None or b is None or a == b or c.entryway:
            continue
        degree[a] += 1
        degree[b] += 1
    return degree


def _measure(layout, theme, topology):
    """Dead ends (rooms with one link) and hubs (four or more) over the Draws of one layout and
    theme, summed over its sizes and seeds, and the rooms counted."""
    dead = hubs = rooms = 0
    for n in SIZES:
        for seed in SEEDS:
            degree = _graph(layout, theme, n, seed, topology)
            dead += sum(d == 1 for d in degree)
            hubs += sum(d >= 4 for d in degree)
            rooms += len(degree)
    return dead, hubs, rooms


@pytest.mark.slow
@pytest.mark.parametrize("layout", ["classic", "graph"])
@pytest.mark.parametrize("theme", THEMES)
def test_branching_draws_more_dead_ends_and_hubs(layout, theme):
    # Over each layout and theme's Draws, branching has more dead ends and more hubs than as
    # drawn, in rooms that are the same in number (S-432-Req-3, "measurably different").
    dead0, hubs0, n0 = _measure(layout, theme, "")
    dead1, hubs1, n1 = _measure(layout, theme, "branching")
    assert n1 == n0
    assert dead1 > dead0 and hubs1 > hubs0, (dead0, dead1, hubs0, hubs1)


def test_fork_branches_forks_side_ways_and_keeps_the_main_way():
    # e - a - b - d is the main way (entrance to the deep end); a - s1 - s2 - s3 - s4, then a
    # stair down to s5, a side way off it. 3 of 9 rooms are dead ends; the smallest side forks
    # first: s5 hangs off s3 (down the same stair, so on its Level), and s4 is a dead end.
    rooms = [("e", "entrance", "medium"), ("a", "chamber", "large"), ("b", "chamber", "medium"),
             ("d", "deep", "huge"), ("s1", "chamber", "medium"), ("s2", "chamber", "small"),
             ("s3", "chamber", "small"), ("s4", "chamber", "small"), ("s5", "lair", "small")]
    links = [("e", "a"), ("a", "b"), ("b", "d"), ("a", "s1"), ("s1", "s2"), ("s2", "s3"),
             ("s3", "s4")]
    g = TopologyGraph([Node(*r) for r in rooms], [Edge(*e) for e in links])
    g.add_edge("s4", "s5", "below")
    assert g.dead_end_share() == 3 / 9
    assert fork_branches(g) == [("s4", "s3", "s5")]
    assert g.dead_end_share() == 4 / 9
    assert g.edge("s3", "s5").rel == "below" and not g.has_edge("s4", "s5")
    assert g.cycle_rank() == 0 and g.connected() and len(g.edges()) == 8
    assert all(g.has_edge(*e) for e in (("e", "a"), ("a", "b"), ("b", "d")))   # the main way
    # Already at the share: nothing forks; at a higher one it forks on, never the main way.
    assert fork_branches(g) == []
    more = fork_branches(g, share=0.6)
    assert more and all(m not in ("e", "a", "b", "d") for m, _a, _b in more)
    assert max(g.degree(n) for n in g.node_ids()) <= 4 and g.cycle_rank() == 0


def test_a_zone_at_the_share_re_hangs_a_side_way_onto_a_hub():
    # e - a - d is the main way; m hangs off a with two leaves, b and c. 4 of 6 rooms are dead
    # ends, over the share, so nothing forks; with no hub made, m's link to b moves to a: a has
    # four links (a hub), m two, and the dead ends stay 4 of 6 (step 439, temple graphs).
    rooms = [("e", "entrance", "medium"), ("a", "chamber", "large"), ("d", "deep", "huge"),
             ("m", "chamber", "medium"), ("b", "chamber", "small"), ("c", "chamber", "small")]
    links = [("e", "a"), ("a", "d"), ("a", "m"), ("m", "b"), ("m", "c")]
    g = TopologyGraph([Node(*r) for r in rooms], [Edge(*e) for e in links])
    assert fork_branches(g) == [("m", "a", "b")]
    assert g.degree("a") == 4 and g.degree("m") == 2 and g.dead_end_share() == 4 / 6
    assert g.connected() and g.cycle_rank() == 0


@pytest.mark.slow
@pytest.mark.parametrize("theme,rooms,seed", [("fortress", 16, 6), ("fortress", 30, 6),
                                              ("fortress", 30, 25), ("", 22, 25)])
def test_classic_branching_judges_its_share_as_built(theme, rooms, seed):
    # The classic fork counts on the room graph before Job B, whose passes can leave a dead end
    # or two more (a dropped loop): these Draws built 0.5, 0.43, 0.43 and 0.455, over their
    # bands. The share is judged on the zone as built and the draw forked less, so it builds at
    # or under BRANCHING_DEAD and inside its band (S-438-Req-2).
    from generators import quality
    from generators.layout import BRANCHING_DEAD
    ctl = {"zone_type": "dungeon", "room_count": rooms, "layout": "classic",
           "verticality": "moderate", "topology": "branching"}
    if theme:
        ctl["dungeon_theme"] = theme
    spec = plan_to_spec(ZonePlan.from_controls(ctl, []), seed=seed, warnings=[])
    share = quality.compute_metrics(spec)["dead_end_ratio"]
    assert share <= BRANCHING_DEAD + 1e-9
    assert share <= quality.bands_for_spec(spec, "moderate")["dead_end_ratio"][1]
