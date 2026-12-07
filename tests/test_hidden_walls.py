"""Hidden walls (step 329, the S-325 design): a panel in a corridor's doorway, in the room's wall
texture, that a player walks through (``CorridorSpec.hidden``, ``geometry.add_hidden_wall``,
``layout._place_hidden_walls``)."""

import pytest

from analyzer.rof2check import _check_collision_policy
from analyzer.traverse import AgentModel, shell_report
from core.ter import FLAG_PASSABLE
from generators import layout as L
from generators.geometry import HIDDEN_DEPTH, build_mesh, hidden_door
from generators.edits import solvable
from generators.zone_spec import CorridorSpec, GateSpec, HiddenWall, RoomSpec, ZoneSpec


def _pair(end: str = "to", way: str = "both", drop: float = 0.0):
    """Rooms ``a`` (the entrance) and ``b`` side by side, joined by ``corr_0`` with a hidden
    wall at its ``end``."""
    a = RoomSpec("a", 50.0, 50.0, width=100.0, depth=100.0, height=60.0, floor_z=0.0)
    b = RoomSpec("b", 210.0, 50.0, width=100.0, depth=100.0, height=60.0, floor_z=0.0)
    a.role, b.role = "entrance", "deadend"
    a.open_walls, b.open_walls = ["E"], ["W"]
    cor = CorridorSpec("corr_0", 100.0, 50.0, 160.0, 50.0, to_z=drop, width=14.0, height=20.0,
                       from_room="a", to_room="b", drop=drop,
                       hidden=HiddenWall(end=end, way=way, place="drop" if drop else "secret"))
    spec = ZoneSpec(name="hidden", zone_type="dungeon", rooms=[a, b], corridors=[cor])
    spec.safe_point = (50.0, 50.0, 5.0)
    return spec


def _panel(ter):
    mats = {m.index: m.name for m in ter.materials}
    return [p for p in ter.polygons if mats[p.material].startswith("hidden_")]


def test_hidden_written_only_when_set():
    spec = _pair()
    doc = spec.to_dict()
    assert doc["corridors"][0]["hidden"] == {"end": "to", "way": "both", "place": "secret"}
    assert ZoneSpec.from_dict(doc).corridors[0].hidden == spec.corridors[0].hidden
    spec.corridors[0].hidden = None
    assert "hidden" not in spec.to_dict()["corridors"][0]


def test_the_panel_fills_the_doorway_in_the_walls_texture():
    """Two planes HIDDEN_DEPTH apart: one in b's west wall facing b, the doorway's size, one in
    the corridor facing down it; every face passable, in ``hidden_<b's wall>``."""
    spec = _pair()
    room, side, c0, c1, floor, top = hidden_door(spec.corridors[0], spec)
    assert (room.id, side, c0, c1, floor, top) == ("b", "W", 43.0, 57.0, 0.0, 20.0)
    ter = build_mesh(spec).to_ter("hidden")
    panel = _panel(ter)
    assert len(panel) == 4 and all(p.flags & FLAG_PASSABLE for p in panel)
    assert {m.name for m in ter.materials if m.name.startswith("hidden_")} == {"hidden_" + room.wall_material}
    xs = sorted({round(ter.vertices[i].x, 6) for p in panel for i in (p.v1, p.v2, p.v3)})
    assert xs == [160.0 - HIDDEN_DEPTH, 160.0]
    front = [p for p in panel if ter.vertices[p.v1].x == 160.0]
    assert all(ter.vertices[i].nx == 1.0 for p in front for i in (p.v1, p.v2, p.v3))   # faces b
    ys = [ter.vertices[i].y for p in front for i in (p.v1, p.v2, p.v3)]
    zs = [ter.vertices[i].z for p in front for i in (p.v1, p.v2, p.v3)]
    assert (min(ys), max(ys), min(zs), max(zs)) == (43.0, 57.0, 0.0, 20.0)
    assert _check_collision_policy(ter).passed


def test_the_walk_gate_walks_through_a_panel():
    """The flood and corridor continuity pass through the panel (b reached, corr_0
    connected); the same panel made solid shuts b off, so it does fill the doorway."""
    agent = AgentModel()
    spec = _pair()
    ter = build_mesh(spec).to_ter("hidden")
    shell = shell_report(ter, spec, agent, True)
    assert all(r.reachable for r in shell.rooms)
    assert all(c.connected for c in shell.corridors)
    for p in _panel(ter):
        p.flags &= ~FLAG_PASSABLE
    rooms = {r.room_id: r for r in shell_report(ter, spec, agent).rooms}
    assert rooms["a"].reachable and not rooms["b"].reachable


def test_none_places_no_panel_and_keeps_the_spec():
    """The control at ``none`` (the default) draws nothing: the spec is the one it was."""
    gen = L.LayoutGenerator("dungeon", seed=4, engine="graph")
    assert gen.hidden_walls == "none"
    spec = gen.generate("t", room_count=12)
    assert not any(c.hidden for c in spec.corridors)


@pytest.mark.parametrize("seed", [6, 10, 11])
def test_a_panel_is_never_the_only_way(seed):
    """At ``many`` on graph 12-room layouts: every panel is on an eligible corridor at the end
    its place names, no entrance corridor holds one, and with every panel's corridor taken
    out every room but the secret rooms still reaches and is reached from the entrance."""
    gen = L.LayoutGenerator("dungeon", seed=seed, engine="graph")
    gen.hidden_walls = "many"
    spec = gen.generate("t", room_count=12)
    rooms = spec.rooms
    entrance = next(i for i, r in enumerate(rooms) if r.role == "entrance")
    cands = {cid: (place, end, secret) for place, cid, end, secret in
             L.hidden_candidates(spec, rooms, entrance)}
    hidden = {c.id: c.hidden for c in spec.corridors if c.hidden is not None}
    assert hidden, "no panel placed: the case proves nothing"
    behind = set()
    for cid, h in hidden.items():
        place, end, secret = cands[cid]
        assert h.place == place
        if h.way == "both":
            assert h.end == end
        else:                           # one way: drawn from the room nearer the entrance
            assert place in L.ONE_WAY_PLACES
        if secret:
            behind.add(secret)
    assert L.hidden_ways(spec, rooms, entrance, {k: (h.end, h.way) for k, h in hidden.items()}, behind)
    assert not L.hidden_ways(spec, rooms, entrance, {k: (h.end, h.way) for k, h in hidden.items()},
                             set()) or not behind


# ---------------------------------------------------------------------------
# One way (task 2, the S-325 design section 4)
# ---------------------------------------------------------------------------

def test_a_one_way_panel_on_a_flat_corridor_is_drawn_from_its_room_only():
    """Kind 2: the room's plane alone, facing b; from the corridor the client culls its back."""
    ter = build_mesh(_pair(way="one_way")).to_ter("hidden")
    panel = _panel(ter)
    assert len(panel) == 2 and all(p.flags & FLAG_PASSABLE for p in panel)
    assert all(ter.vertices[i].x == 160.0 and ter.vertices[i].nx == 1.0
               for p in panel for i in (p.v1, p.v2, p.v3))


def test_a_one_way_panel_over_a_drop_stands_in_its_upper_end_both_ways():
    """Kind 1: a drops 20 u into b; the panel fills a's door (the drop's upper end), drawn
    both ways, and the gate still walks a -> b one way only."""
    spec = _pair(end="from", way="one_way", drop=20.0)
    room, side, *_ = hidden_door(spec.corridors[0], spec)
    assert (room.id, side) == ("a", "E")
    ter = build_mesh(spec).to_ter("hidden")
    panel = _panel(ter)
    assert len(panel) == 4
    assert {round(ter.vertices[i].x, 6) for p in panel for i in (p.v1, p.v2, p.v3)} == {100.0, 100.0 + HIDDEN_DEPTH}
    rooms = {r.room_id: r for r in shell_report(ter, spec, AgentModel()).rooms}
    assert rooms["a"].reachable and rooms["b"].reachable is False      # dropped into, stranded


def test_gate_oneway_takes_a_one_way_panel():
    """``panel_arc``: found from the corridor's other room into its end's; a drop wins."""
    spec = _pair(end="to", way="one_way")
    assert L.panel_arc(spec.corridors[0], 0, 1) == (0, 1)
    assert L.panel_arc(spec.to_dict()["corridors"][0], 0, 1) == (0, 1)
    assert L.gate_oneway([(0, 1)], [0.0], [0.0, 0.0], [(1, 0)]) == {0: (1, 0)}
    assert L.gate_oneway([(0, 1)], [12.0], [0.0, 0.0], [(1, 0)]) == {0: (0, 1)}
    assert L.panel_arc(_pair().corridors[0], 0, 1) is None


def test_solvable_refuses_a_key_fetched_only_through_a_wall_seen_from_the_wrong_side():
    """e and k joined twice: corr_0 a one-way panel drawn from e's side (seen as wall from
    e), corr_1 locked with its key in k. With the panel two-way the key is walked to; one way,
    from e the player sees only wall and a locked door."""
    e = RoomSpec("e", 50.0, 50.0, width=100.0, depth=100.0, height=60.0)
    k = RoomSpec("k", 210.0, 50.0, width=100.0, depth=100.0, height=60.0)
    e.role = "entrance"
    cors = [CorridorSpec("corr_0", 100.0, 30.0, 160.0, 30.0, from_room="e", to_room="k",
                         hidden=HiddenWall(end="from", way="one_way", place="shortcut")),
            CorridorSpec("corr_1", 100.0, 70.0, 160.0, 70.0, from_room="e", to_room="k")]
    gate = GateSpec("gate_0", "corr_1", 100.0, 70.0, 0.0, "k", 210.0, 50.0, 0.0)
    spec = ZoneSpec(name="g", zone_type="dungeon", rooms=[e, k], corridors=cors, gates=[gate])
    assert not solvable(spec.to_dict())
    cors[0].hidden.way = "both"
    assert solvable(spec.to_dict())


@pytest.mark.parametrize("seed,raced", [(10, False), (13, False), (2003, True), (2007, True)])
def test_every_one_way_panel_has_a_way_back(seed, raced):
    """At ``many``: each one-way panel's corridor taken out of the graph the player finds
    (``hidden_ways``' graph, the other panels as placed), whoever went through it still walks
    back: its ``to`` room reaches its ``from`` room. Never a trap."""
    from collections import deque
    from generators.districts import INTRUSION
    gen = L.LayoutGenerator("dungeon", seed=seed, engine="graph")
    gen.hidden_walls = "many"
    kw = dict(districts=True, district_plan=[{"purpose": "fortress", "race": "giant"},
                                              {"purpose": "warren", "race": "goblin"}],
              district_relationship=INTRUSION, elevation=True) if raced else {}
    spec = gen.generate("t", room_count=12, **kw)
    rooms = spec.rooms
    index = {r.id: i for i, r in enumerate(rooms)}
    by = {r.id: r for r in rooms}
    ones = []
    for c in spec.corridors:
        if c.hidden is None or c.hidden.way != "one_way":
            continue
        mine = c.to_room if c.hidden.end == "to" else c.from_room
        other = c.from_room if mine == c.to_room else c.to_room
        if c.drop:                                   # walked down, as the drop is
            lo = c.to_room if by[c.from_room].floor_z >= by[c.to_room].floor_z else c.from_room
            ones.append({"corridor": c.id, "from": other if lo == mine else mine, "to": lo})
        else:                                        # found from the other side
            ones.append({"corridor": c.id, "from": other, "to": mine})
    assert ones, "no one-way panel placed: the case proves nothing"
    for rec in ones:
        fwd = {}
        for c in spec.corridors:
            i, j = index[c.from_room], index[c.to_room]
            if c.id == rec["corridor"]:
                continue
            if c.hidden is not None:
                if c.hidden.way != "one_way" or c.drop:
                    continue
                arcs = [(i, j) if c.hidden.end == "to" else (j, i)]
            elif c.drop:
                arcs = [L.drop_arc(c.drop, i, j, rooms[i].floor_z, rooms[j].floor_z)]
            else:
                arcs = [(i, j), (j, i)]
            for u, v in arcs:
                fwd.setdefault(u, []).append(v)
        start, goal = index[rec["to"]], index[rec["from"]]
        seen, q = {start}, deque([start])
        while q:
            for v in fwd.get(q.popleft(), ()):
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        assert goal in seen, rec
