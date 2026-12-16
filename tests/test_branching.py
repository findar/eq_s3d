"""`branching` makes branches (S-432-Req-3, step 390 design proposal 8).

Step 390's review found the `branching` topology drew the same graph as "as drawn" in every one
of its Draws. It now asks for more dead ends and hubs: the graph engine takes its base rule set's
branch rules (side rooms, dens, crossroads) at ``layout_engine.BRANCH_WEIGHT`` times their weight
(``scale_branching``), and the classic layout forks a branch's rooms in line into dead ends off a
neighbour (``layout.shape_topology``), toward Sebilis's 0.39 dead ends. Measured here over step
390's Draws (its "base" set: six themes, both layouts, 5, 16 and 30 rooms, seeds 1-8, moderate),
spec only, as a controls generate plans them.
"""
from __future__ import annotations

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.layout_engine import GraphEngine, scale_branching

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


def test_branching_scales_the_branch_rules_only():
    # The base set's branch rules weigh BRANCH_WEIGHT times more; the loop rules, the vertical
    # rules, a raced zone's first-drawn great hall and a layer's wing keep their weights.
    rs = GraphEngine().rules_for("fortress")
    scaled = scale_branching(rs, 4.0)
    changed = {k for st, st0 in zip(scaled.recipe, rs.recipe) for k in st.apply
               if st.apply[k] != st0.apply[k]}
    assert changed == {"branch", "side_wing", "crossroads", "great_hall", "annex"}
    for st, st0 in zip(scaled.recipe, rs.recipe):
        for k in changed & set(st.apply):
            assert st.apply[k] == 4.0 * st0.apply[k]
    warren = GraphEngine().rules_for("warren")
    changed = {k for st, st0 in zip(scale_branching(warren, 4.0).recipe, warren.recipe)
               for k in st.apply if st.apply[k] != st0.apply[k]}
    assert changed == {"hub", "den", "annex"}
