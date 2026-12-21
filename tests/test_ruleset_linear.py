"""The shipped linear set (step 75, S-75-Req-2; P-7-52): one way through, few side rooms.

No stock zone was surveyed as linear, so its band is the request's own: over seeds 1-20 (1-40 until the sweeps were halved) and
5-30 rooms, every grown graph's longest path, counted in rooms, holds at least 0.8 of them, and
none has a loop. Each Verticality grows it (flat leaves the vertical rules out, so the line
must still grow without them). Then the built zones: seeds 1-20 through the pipeline's gate.
"""

from __future__ import annotations

import statistics
from pathlib import Path

import pytest

from generators.layout_engine import scale_vertical
from generators.topology.rewrite import BuildContext, grow, invariant_violation
from generators.topology.ruleset import load_for_theme, load_rule_set

RULES = Path(__file__).resolve().parents[1] / "rules" / "topology"
LINEAR = RULES / "linear.toml"

SEEDS = range(1, 21)
ROOMS = range(5, 31)
LONGEST = 0.8


def longest_path_share(graph) -> float:
    """Rooms on the graph's longest path over its rooms (a tree's: two sweeps of BFS)."""
    ids = [r.id for r in graph.rooms()]

    def farthest(start):
        dist = graph.distances(start, rooms_only=True)
        far = max(dist.values())
        return next(k for k, v in dist.items() if v == far), far

    end, _ = farthest(ids[0])
    _, hops = farthest(end)
    return (hops + 1) / len(ids)


@pytest.fixture(scope="module")
def linear():
    return load_rule_set(LINEAR)


def test_linear_loads_and_reads_as_specified(linear):
    assert linear.name == "linear" and linear.placement == "spring"
    assert sum(n.kind == "entrance" for n in linear.start_nodes) == 1
    used = {r for s in linear.recipe for r in s.apply}
    assert used == set(linear.rules), "every rule takes part in some stage"
    assert linear.recipe[-1].is_rest
    assert all(r.description for r in linear.rules.values())
    text = LINEAR.read_text(encoding="utf-8")
    for name in linear.rules:
        block = text.split(f"[rules.{name}]")[0].rstrip().splitlines()
        assert block and block[-1].lstrip().startswith("#"), f"rule {name} has no comment"


def test_a_theme_takes_the_linear_set_by_name():
    assert load_for_theme(RULES, None, "linear").rules == load_rule_set(LINEAR).rules


@pytest.mark.parametrize("vertical", [0.0, 1.0, 2.0], ids=["flat", "moderate", "dramatic"])
def test_linear_grows_one_way_through(linear, vertical):
    rule_set = scale_vertical(linear, vertical)
    shares, dead = [], []
    for seed in SEEDS:
        for n in ROOMS:
            g = grow(rule_set, n, seed * 1000 + n, BuildContext(race_scale=1.0)).graph
            assert len(g.rooms()) == n and not g.areas() and invariant_violation(g) is None
            assert g.cycle_rank() == 0, (seed, n)
            shares.append((longest_path_share(g), seed, n))
            dead.append(g.dead_end_share())
    low = [s for s in shares if s[0] < LONGEST]
    assert not low, f"longest path under {LONGEST}: {low[:10]}"
    # The line runs from the entrance to the deep end: few dead ends besides the deep end.
    assert statistics.fmean(dead) < 0.25


@pytest.mark.gate
@pytest.mark.slow
@pytest.mark.parametrize("seed", SEEDS)
def test_linear_builds_pass_the_gate(shared_results, seed):
    """Seeds 1-20 as dungeons, the room count and Verticality cycling, through the pipeline's
    build, gate and retries."""
    from generators.pipeline import DEFAULT_MAX_ATTEMPTS
    from tests.conftest import gated_attempts, gated_key
    fields = dict(zone_type="dungeon", room_count=(5, 10, 16, 30)[seed % 4], layout="graph",
                  rule_set="linear", verticality=("moderate", "flat", "dramatic")[seed % 3])
    got = shared_results.get_many([gated_key(fields, seed, DEFAULT_MAX_ATTEMPTS, 600.0)],
                                  gated_attempts)
    assert got[0] is not None, f"linear build out of retries: {fields}, seed {seed}"
