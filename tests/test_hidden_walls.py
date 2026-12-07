"""Hidden walls (step 329, the S-325 design): a panel in a corridor's doorway, in the room's wall
texture, that a player walks through (``CorridorSpec.hidden``, ``geometry.add_hidden_wall``,
``layout._place_hidden_walls``)."""

import pytest

from analyzer.rof2check import _check_collision_policy
from analyzer.traverse import AgentModel, shell_report
from core.ter import FLAG_PASSABLE
from generators import layout as L
from generators.geometry import HIDDEN_DEPTH, build_mesh, hidden_door
from generators.zone_spec import CorridorSpec, HiddenWall, RoomSpec, ZoneSpec


def _pair(end: str = "to", way: str = "both"):
    """Rooms ``a`` (the entrance) and ``b`` side by side, joined by ``corr_0`` with a hidden
    wall at its ``end``."""
    a = RoomSpec("a", 50.0, 50.0, width=100.0, depth=100.0, height=60.0, floor_z=0.0)
    b = RoomSpec("b", 210.0, 50.0, width=100.0, depth=100.0, height=60.0, floor_z=0.0)
    a.role, b.role = "entrance", "deadend"
    a.open_walls, b.open_walls = ["E"], ["W"]
    cor = CorridorSpec("corr_0", 100.0, 50.0, 160.0, 50.0, width=14.0, height=20.0,
                       from_room="a", to_room="b", hidden=HiddenWall(end=end, way=way, place="secret"))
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
        assert (h.place, h.end, h.way) == (place, end, "both")
        if secret:
            behind.add(secret)
    assert L.hidden_ways(spec, rooms, entrance, {k: (h.end, h.way) for k, h in hidden.items()}, behind)
    assert not L.hidden_ways(spec, rooms, entrance, {k: (h.end, h.way) for k, h in hidden.items()},
                             set()) or not behind
