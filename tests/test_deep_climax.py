"""The climax at the deep end (S-432-Req-1, step 390 design proposal 1).

The user, 2026-12-12: "climax should almost always be the deepest but it should be the deepest in
a district." The graph engine moves the rules' ``deep`` room to the room farthest from the
entrance (``layout_engine.deep_to_far_end``), so the climax it names is the deepest room of the
graph it hands Job B; a District's climax is already its own deepest room
(``districts.district_climaxes``), as is the classic layout's (pacing's deepest by hops). Job B's
passes can still move a room's depth by a link after that; keeping the climax deepest through
them is step 432's task 8.
"""
from __future__ import annotations

from collections import deque

import pytest

from generators.layout import LayoutGenerator
from generators.layout_engine import GraphEngine, deep_to_far_end
from generators.topology.graph import Edge, Node, TopologyGraph

SEEDS = range(1, 41)

#: (theme, race) per case: each graph rule set, and raced zones (whose deep end the hub
#: rules grow ways past).
CASES = [("fortress", ""), ("warren", ""), ("temple", ""), ("cave", ""), ("warren", "goblin"),
         ("fortress", "giant")]


def _hops(n, edges, start):
    adj = {i: [] for i in range(n)}
    for e in edges:
        adj[e.i].append(e.j)
        adj[e.j].append(e.i)
    hops = {start: 0}
    todo = deque([start])
    while todo:
        cur = todo.popleft()
        for nxt in adj[cur]:
            if nxt not in hops:
                hops[nxt] = hops[cur] + 1
                todo.append(nxt)
    return hops


@pytest.mark.slow
@pytest.mark.parametrize("theme, race", CASES)
def test_the_engines_climax_is_the_deepest_room(theme, race):
    # Every seed and size: the climax the engine names is as far from the entrance as any room
    # of the graph it hands Job B.
    for n in (16, 30):
        for seed in SEEDS:
            gen = LayoutGenerator("dungeon", seed=seed,
                                  engine=GraphEngine(theme=theme, stacking=True))
            gen._apply_room_scale(n)
            res = gen.engine.generate(gen._layout_context(n, theme, race), n, None)
            entrance = next(k for k, r in enumerate(res.rooms)
                            if (r.center_x, r.center_y) == res.entry)
            hops = _hops(len(res.rooms), res.edges, entrance)
            assert res.climax is not None, (n, seed)
            assert hops[res.climax] == max(hops.values()), (n, seed, hops[res.climax])


def test_the_deep_room_moves_to_the_far_end():
    # e - a - d, and a branch a - b - c past it: the deep end swaps with c (kind, size and shape),
    # so the size mix and every edge stay as grown.
    g = TopologyGraph([Node("e", "entrance", "medium"), Node("a", "chamber", "large"),
                       Node("d", "deep", "huge"), Node("b", "chamber", "medium"),
                       Node("c", "lair", "small")],
                      [Edge("e", "a"), Edge("a", "d"), Edge("a", "b"), Edge("b", "c")])
    edges = g.edges()
    assert deep_to_far_end(g) == "c"
    assert (g.node("c").kind, g.node("c").size) == ("deep", "huge")
    assert (g.node("d").kind, g.node("d").size) == ("lair", "small")
    assert g.edges() == edges
    # Already at the far end: nothing moves.
    assert deep_to_far_end(g) is None
