"""The climax at the deep end (S-432-Req-1, step 390 design proposal 1).

The user, 2026-12-12: "climax should almost always be the deepest but it should be the deepest in
a district." The graph engine moves the rules' ``deep`` room to the room farthest from the
entrance (``layout_engine.deep_to_far_end``), so the climax it names is the deepest room of the
graph it hands Job B; a District's climax is already its own deepest room
(``districts.district_climaxes``), as is the classic layout's (pacing's deepest by hops). Job B's
passes can still move a room's depth by a link after that, so once the corridors are built the
climax moves to the farthest room as built (``LayoutGenerator._climax_to_far_end``, task 8), per
District where there are Districts.

Step 438 task 1 (S-438-Req-1): the crossing and conflict passes and an intrusion's seats keep the
way to pacing's climax as long as they can (``LayoutGenerator._climax_short``); where the climax
still moves, the pass is laid out again with the room it moved to as the climax, so that room is
drawn and typed as the climax and the room it left as its own type (``_generate_once``).

Step 440 task 1 (S-440-Req-1): the graph engine reads which rooms Job B will name the climaxes
(each District's deepest, cut as Job B cuts it) and a climax a room of its District outgrows past
the climax's size bias is drawn up to that room's floor before placement
(``layout_engine.climaxes_drawn_big``; task 7: it traded draws, which left that room small).
"""
from __future__ import annotations

from collections import deque

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.layout import CLIMAX_FOOTPRINT, LayoutGenerator
from generators.layout_engine import GraphEngine, climax_grown, climaxes_drawn_big, deep_to_far_end
from generators.quality import climax_depth
from generators.topology.graph import Edge, Node, TopologyGraph
from generators.zone_spec import CorridorSpec, LightSpec, RoomSpec, ZoneSpec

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


def test_the_climax_takes_a_big_draw():
    # Step 440 task 1 (S-440-Req-1): e - a - d (the deep end, the climax) and a - b. The hall a
    # outgrows d past the climax's size bias, so d is drawn up to the hall's lead of a's floor
    # (``HALL_LEAD``) and a's ceiling before placement, keeping its shape, and a keeps its draw
    # (task 7: traded, the hall was left small); each keeps its kind. A room within the bias,
    # or one kept (an Envelope's way in, a great hall), keeps its draw.
    from generators.topology.embed import HALL_LEAD
    import random
    from types import SimpleNamespace
    g = TopologyGraph([Node("e", "entrance", "medium"), Node("a", "chamber", "huge"),
                       Node("d", "deep", "small"), Node("b", "chamber", "medium")],
                      [Edge("e", "a"), Edge("a", "d"), Edge("a", "b")])
    order = ["e", "a", "d", "b"]
    ctx = SimpleNamespace(districted=False, topology="", rng=random.Random(1))
    draws = {"e": (100.0, 100.0, 30.0), "a": (300.0, 300.0, 60.0), "d": (100.0, 100.0, 30.0),
             "b": (150.0, 150.0, 40.0)}
    sizes = dict(draws)
    assert climaxes_drawn_big(g, order, sizes, ctx, 4) == [("d", "a")]
    assert sizes["d"] == pytest.approx((300.0 * HALL_LEAD ** 0.5, 300.0 * HALL_LEAD ** 0.5, 60.0))
    assert {r: s for r, s in sizes.items() if r != "d"} == {r: s for r, s in draws.items() if r != "d"}
    assert (g.node("d").kind, g.node("a").kind) == ("deep", "chamber")
    # The climax keeps its shape at the big room's floor, no side past the big room's longer
    # side (a long one is then cut to it, the rest of the floor on its other side).
    w, d, h = climax_grown((60.0, 80.0, 30.0), (240.0, 150.0, 50.0))
    assert (w * d, d / w, h) == pytest.approx((36000.0, 80.0 / 60.0, 50.0))
    assert climax_grown((60.0, 120.0, 30.0), (200.0, 180.0, 50.0)) == pytest.approx((180.0, 200.0, 50.0))
    sizes = dict(draws)
    assert climaxes_drawn_big(g, order, sizes, ctx, 4, keep={"a"}) == []   # b is within 1.6
    assert sizes == draws
    assert ctx.rng.getstate() == random.Random(1).getstate()        # no rng


#: (layout, theme, race, District relationship) per built case: both layouts, the graph rule set
#: Job B left shortest (cave) and a raced one, and Districts both ways (Job B's Thresholds and
#: breaches).
BUILT = [("classic", "fortress", "", ""), ("graph", "cave", "", ""),
         ("graph", "warren", "goblin", ""), ("graph", "fortress", "", "sequential"),
         ("graph", "fortress", "", "intrusion"), ("classic", "fortress", "", "intrusion")]


def _short_with_cause(spec):
    """The Districts (or the zone) whose climax is short of the farthest room as built, each
    with whether every farthest room but the entrance holds water or lava (a room the climax
    never trades with, ``_climax_to_far_end``)."""
    from generators import semantics
    by_id = {r.id: r for r in spec.rooms}
    adj = {r.id: [] for r in spec.rooms}
    for c in spec.corridors:
        if c.from_room in adj and c.to_room in adj and c.from_room != c.to_room:
            adj[c.from_room].append(c.to_room)
            adj[c.to_room].append(c.from_room)
    if spec.districts:
        parts = [(d.entrance_room, d.climax_room, set(d.room_ids)) for d in spec.districts]
    else:
        parts = [(next(r.id for r in spec.rooms if r.role == "entrance"),
                  next(r.id for r in spec.rooms if r.role == "climax"), set(adj))]
    out = []
    for start, peak, members in parts:
        hops, todo = {start: 0}, deque([start])
        while todo:
            cur = todo.popleft()
            for nxt in adj[cur]:
                if nxt in members and nxt not in hops:
                    hops[nxt] = hops[cur] + 1
                    todo.append(nxt)
        far = max(hops.values())
        if hops.get(peak, -1) < far:
            ends = [k for k, h in hops.items() if h == far and by_id[k].role != "entrance"]
            wet = all(getattr(semantics.ROOM_TYPES.get(by_id[k].semantic_type), "region", "")
                      for k in ends)
            out.append((peak, wet))
    return out


def _off_bias(spec):
    """The climax rooms of *spec* that a room of their District (or zone) outgrows by more than
    the climax's size bias: a floor over ``CLIMAX_FOOTPRINT`` squared times the climax's
    (S-438-Req-1)."""
    groups = ([set(d.room_ids) for d in spec.districts] if spec.districts
              else [{r.id for r in spec.rooms}])
    out = []
    for g in groups:
        rs = [r for r in spec.rooms if r.id in g]
        for c in (r for r in rs if r.role == "climax"):
            if max(r.width * r.depth for r in rs) > CLIMAX_FOOTPRINT ** 2 * c.width * c.depth + 1e-6:
                out.append(c.id)
    return out


@pytest.mark.slow
@pytest.mark.parametrize("layout, theme, race, rel", BUILT)
def test_the_built_climax_is_the_deepest_room(layout, theme, race, rel, monkeypatch):
    # Through Job B (task 8): the built zone's climax is as far from the entrance as any room,
    # and each District's as far from its entrance as any of its rooms (climax depth 1.0), in
    # 0.9 of zones at least; a climax short of the far end is one whose farthest rooms all hold
    # water or lava. Step 438 task 1: on the classic layout, whose rooms pacing sizes, every
    # climax that stands where pacing put it is drawn within the climax's size bias of its
    # District's rooms (``_off_bias``); only one moved to the far end once built
    # (``_climax_to_far_end``, after the relays) may not be. (The graph layout's rules size its
    # rooms, the climax's among them.) Step 440 task 1: on the graph layout, whose engine trades
    # a climax's draw with its District's biggest room before placement
    # (``layout_engine.climaxes_drawn_big``), fewer than 1 climax in 20 is off its bias (453 of
    # 1262 over seeds 1-160 before, 32 after: rooms resized after the draw, and climaxes moved
    # once built).
    moved: list = []
    off = climaxes = 0
    once = LayoutGenerator._climax_to_far_end

    def spy(self, *a, **k):
        out = once(self, *a, **k)
        moved[:] = out          # the last pass's, the one the spec is
        return out

    monkeypatch.setattr(LayoutGenerator, "_climax_to_far_end", spy)
    deepest = 0
    for seed in SEEDS:
        ctl = {"zone_type": "dungeon", "room_count": 30 if seed % 2 else 16, "layout": layout,
               "dungeon_theme": theme, "verticality": "moderate"}
        if race:
            ctl["dungeon_race"] = race
        if rel:
            ctl["districts"] = True
            if rel != "sequential":
                ctl["district_relationship"] = rel
        plan = ZonePlan.from_controls(ctl, [])
        plan.name = f"deep_{seed}"
        spec = plan_to_spec(plan, seed=seed, warnings=[])
        short = _short_with_cause(spec)
        assert all(wet for _peak, wet in short), (seed, short)
        deepest += climax_depth(spec) == 1.0 and not short
        assert sum(r.role == "climax" for r in spec.rooms) == max(1, len(spec.districts))
        assert all(r.boss == (r.role == "climax") for r in spec.rooms if r.semantic_type)
        if layout == "classic":
            assert set(_off_bias(spec)) <= set(moved), (seed, _off_bias(spec), moved)
        off += len(_off_bias(spec))
        climaxes += sum(r.role == "climax" for r in spec.rooms)
    assert deepest >= 0.9 * len(SEEDS)
    if layout == "graph":
        assert off <= climaxes / 20, (off, climaxes)


@pytest.mark.slow
def test_a_relaid_climax_keeps_its_draw():
    # Step 440 (P-7-190): goblin warren 16 seed 24. The engine draws the great hall (room_15,
    # 140.5 u square) as the climax; Job B leaves it a link short and the climax moved to room_10
    # (56.2 u square, a sixth of its floor), and laid out again the two traded draws and the
    # climax back. Laid out again, the room the climax moves to takes the hall's draw at the
    # hall's lead and the hall keeps its own (``_climax_room``), so the climax is big where it
    # lands. Step 440 task 7: copied whole, the hall's draw left a storeroom (room_10, 156 x
    # 154.6) bigger than the throne; now the throne is the zone's biggest room.
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 16, "layout": "graph",
                                   "verticality": "moderate", "dungeon_race": "goblin",
                                   "dungeon_theme": "warren"}, [])
    spec = plan_to_spec(plan, seed=24, warnings=[])
    (climax,) = [r for r in spec.rooms if r.role == "climax"]
    assert not _off_bias(spec) and not _short_with_cause(spec)
    assert climax.width * climax.depth >= max(r.width * r.depth for r in spec.rooms) - 1e-6


def test_a_short_climax_moves_to_the_far_end():
    # e - a - c (the climax), and a - b - d past it: c gives its role, boss and light to d,
    # the farthest room, and takes a dead end's; sizes and corridors stay.
    rooms = [RoomSpec(rid, 0.0, 0.0, role=role) for rid, role in
             (("e", "entrance"), ("a", "hub"), ("c", "climax"), ("b", "standard"),
              ("d", "deadend"))]
    rooms[2].boss = True
    spec = ZoneSpec(name="t", rooms=rooms)
    spec.corridors = [CorridorSpec(f"corr_{k}", 0, 0, 0, 0, from_room=u, to_room=v)
                      for k, (u, v) in enumerate((("e", "a"), ("a", "c"), ("a", "b"),
                                                  ("b", "d")))]
    spec.lights = [LightSpec(f"light_{k}_{r.role}", 0, 0, 0, 1, 1, 1, 10)
                   for k, r in enumerate(rooms)]
    gen = LayoutGenerator("dungeon", seed=1)
    assert gen._climax_to_far_end(spec, rooms, 0) == ["d"]
    assert [r.role for r in rooms] == ["entrance", "hub", "deadend", "standard", "climax"]
    assert (rooms[4].boss, rooms[2].boss) == (True, False)
    assert [lt.id for lt in spec.lights][2:] == ["light_2_deadend", "light_3_standard",
                                                 "light_4_climax"]
    lt = spec.lights[4]
    assert (lt.r, lt.g, lt.b) == gen._room_light_rgb(rooms[4])     # the climax's charged tint
    assert climax_depth(spec) == 1.0
    # At the far end already: nothing moves.
    assert gen._climax_to_far_end(spec, rooms, 0) == []


def test_the_boss_room_type_goes_with_the_climax():
    # Themed: the far room d takes the boss room's type, hints and light mood with the climax;
    # the old climax takes d's. A far room whose type holds water (f) never trades.
    rooms = [RoomSpec(rid, 0.0, 0.0, role=role, semantic_type=t, width=w) for rid, role, t, w in
             (("e", "entrance", "gatehouse", 200), ("a", "hub", "barracks", 200),
              ("c", "climax", "throne", 300), ("b", "standard", "barracks", 200),
              ("d", "deadend", "armory", 100), ("f", "deadend", "flooded_gallery", 400))]
    rooms[2].boss = True
    rooms[2].prop_hints, rooms[4].prop_hints = ["dais"], ["racks"]
    spec = ZoneSpec(name="t", rooms=rooms)
    spec.corridors = [CorridorSpec(f"corr_{k}", 0, 0, 0, 0, from_room=u, to_room=v)
                      for k, (u, v) in enumerate((("e", "a"), ("a", "c"), ("a", "b"),
                                                  ("b", "d"), ("b", "f")))]
    spec.lights = [LightSpec(f"light_{k}_{r.semantic_type}", 0, 0, 0, k / 10, 0, 0, 10)
                   for k, r in enumerate(rooms)]
    gen = LayoutGenerator("dungeon", seed=1)
    assert gen._climax_to_far_end(spec, rooms, 0) == ["d"]
    assert (rooms[4].role, rooms[4].boss, rooms[4].semantic_type, rooms[4].prop_hints) ==         ("climax", True, "throne", ["dais"])
    assert (rooms[2].role, rooms[2].boss, rooms[2].semantic_type, rooms[2].prop_hints) ==         ("deadend", False, "armory", ["racks"])
    assert rooms[5].semantic_type == "flooded_gallery" and rooms[2].width == 300
    assert [(lt.id, lt.r) for lt in spec.lights][2:5] == [
        ("light_2_armory", 0.4), ("light_3_barracks", 0.3), ("light_4_throne", 0.2)]


def test_the_passes_count_how_short_the_climax_is():
    # e - a - c (pacing's climax) with a - b - d past it: d is a link deeper, so the graph
    # leaves the climax one short; the loop e - d brings d nearer, and the climax holds
    # (S-438-Req-1, what the crossing and conflict passes weigh before they split or drop).
    gen = LayoutGenerator("dungeon", seed=1)
    e, a, c, b, d = range(5)
    gen._peaks = (None, e, [c])
    assert gen._climax_short(5, [(e, a), (a, c), (a, b)]) == 0
    assert gen._climax_short(5, [(e, a), (a, c), (a, b), (b, d)]) == 1
    assert gen._climax_short(5, [(e, a), (a, c), (a, b), (b, d), (e, d)]) == 0
    gen._peaks = None                   # outside a layout pass: nothing to keep
    assert gen._climax_short(5, [(e, a), (a, c), (a, b), (b, d)]) == 0
