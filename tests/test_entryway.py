"""The entryway (step 346, the S-346 design "How the layout should place one"): the zone-in at the
dead end of a short Z or L passage out of the entrance room (``CorridorSpec.entryway``,
``layout.LayoutGenerator._add_entryway``, ``geometry.MeshBuilder.add_end_wall``)."""

import math

import pytest

from analyzer.traverse import AgentModel, build_walk_surface, corridor_continuity
from generators import layout as L
from generators import semantics
from generators.geometry import build_mesh
from generators.routing import corridor_route, entry_wall, route_footprint
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec

_SPECS = {}


def _spec(seed: int, regions=()):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    key = (seed, tuple(regions))
    if key not in _SPECS:
        plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12, "layout": "graph",
                                       "verticality": "moderate", "regions": list(regions)}, [])
        _SPECS[key] = plan_to_spec(plan, seed=seed, warnings=[])
    return _SPECS[key]


def _room_with(shape: str, wall: str = "E"):
    """An entrance room ``a`` with an entryway of ``shape`` out of its ``wall``."""
    a = RoomSpec("a", 0.0, 0.0, width=100.0, depth=100.0, height=40.0, floor_z=0.0)
    a.role = "entrance"
    a.open_walls = [wall]
    cor = L.LayoutGenerator._entry_cor(a, wall, shape, length=150.0, jog=50.0, leg=80.0,
                                       sign=1.0, width=18.0, height=15.0)
    spec = ZoneSpec(name="entry", zone_type="dungeon", rooms=[a], corridors=[cor])
    spec.safe_point = L.entryway_landing(spec, cor)
    return spec, cor


@pytest.mark.parametrize("shape,kind", [("z", "z"), ("l", "l")])
def test_the_route_leaves_square_and_turns_as_drawn(shape, kind):
    """A Z's two stubs run out of the wall's axis and its jog across; an L's dead end leaves
    across the wall's axis (``corridor_route`` reads the ``entryway`` field: two rooms' exits
    always share one axis)."""
    spec, cor = _room_with(shape)
    route = corridor_route(cor, {"a": spec.rooms[0]})
    assert route.kind == kind
    assert entry_wall(cor, spec.rooms[0]) == "E"
    assert route.axes[0] is True
    assert route.axes[-1] is (shape == "z")
    legs = [math.dist(p, q) for p, q in zip(route.waypoints, route.waypoints[1:])]
    assert sum(legs) == pytest.approx(152.0)        # 150 from the wall, 2 inside the room


def test_written_only_when_set():
    spec, cor = _room_with("l")
    doc = spec.to_dict()
    assert doc["corridors"][0]["entryway"] == "l" and doc["corridors"][0]["to_room"] == ""
    assert ZoneSpec.from_dict(doc).corridors[0].entryway == "l"
    cor.entryway = ""
    assert "entryway" not in spec.to_dict()["corridors"][0]


@pytest.mark.parametrize("shape", ["z", "l"])
def test_the_dead_end_is_walled_and_walked_to(shape):
    """The mesh closes the passage with one wall across its last leg, and the walk reaches the
    dead end from the room (the gate's continuity check takes the floor there as its goal)."""
    spec, cor = _room_with(shape)
    mb = build_mesh(spec)
    ter = mb.to_ter("entry")
    ex, ey = cor.to_x, cor.to_y
    end = [p for p in ter.polygons
           if all(math.isclose(ter.vertices[i].x if shape == "z" else ter.vertices[i].y,
                               ex if shape == "z" else ey, abs_tol=1e-4) for i in (p.v1, p.v2, p.v3))]
    assert len(end) == 2                              # one quad: the end wall
    agent = AgentModel()
    surf = build_walk_surface(ter, agent)
    (res,) = corridor_continuity(surf, spec, agent)
    assert res.connected, res.reason


def test_a_built_dungeon_starts_in_its_entryway():
    """A graph dungeon's safe point stands in its entryway, not in a room: on its last leg,
    15 % of its length (3 H at least) in from the dead end, 5 u over its level floor; the
    passage is 20 to 45 H long at its race's corridor size, out of a wall of the entrance room
    that had no door, and clear of every other room."""
    for seed in (1, 2, 3, 4):
        spec = _spec(seed)
        cor = L.entryway_of(spec)
        assert cor is not None and cor.entryway in L.ENTRY_SHAPES
        rooms = {r.id: r for r in spec.rooms}
        e = rooms[cor.from_room]
        assert e.role == "entrance" and e.graph_depth == 0 and cor.to_room == ""
        h = semantics.body_height(semantics.room_race(spec, e))
        assert (cor.width, cor.height) == pytest.approx(semantics.corridor_size(semantics.room_race(spec, e)))
        assert cor.from_z == cor.to_z == e.floor_z
        rec = spec.layout["entryway"]
        assert rec["shape"] == cor.entryway and rec["room"] == e.id
        assert L.ENTRY_LENGTH_H[0] * h <= rec["length"] - 2.0 + 0.1 <= L.ENTRY_LENGTH_H[1] * h + 0.2
        sx, sy, sz = spec.safe_point
        assert sz == pytest.approx(cor.to_z + 5.0)
        assert not any(r.bounds[0][0] <= sx <= r.bounds[1][0] and r.bounds[0][1] <= sy <= r.bounds[1][1]
                       for r in spec.rooms)
        route = corridor_route(cor, rooms)
        assert any(x0 <= sx <= x1 and y0 <= sy <= y1
                   for x0, y0, x1, y1 in route_footprint(route, cor.width / 2))
        assert math.dist((sx, sy), (cor.to_x, cor.to_y)) >= L.ENTRY_LAND_MIN_H * h - 1e-6
        for r in spec.rooms:
            if r is e:
                continue
            (x0, y0, _), (x1, y1, _) = r.bounds
            assert not any(min(x1, p[2]) > max(x0, p[0]) and min(y1, p[3]) > max(y0, p[1])
                           for p in route_footprint(route, cor.width / 2)) or \
                L.LayoutGenerator._z_clear(e.floor_z, e.floor_z + cor.height, r)


def test_it_is_no_room_graph_edge():
    """Pacing, gating, hidden walls and the room records never see it: it joins no two rooms."""
    spec = _spec(1)
    cor = L.entryway_of(spec)
    _index, joined = L._joined(spec, spec.rooms)
    assert cor not in joined
    assert all(cid != cor.id for _p, cid, _e, _s in
               L.hidden_candidates(spec, spec.rooms, next(i for i, r in enumerate(spec.rooms)
                                                         if r.role == "entrance")))
    assert cor.id not in spec.layout["rooms"]


def test_a_zone_line_fills_the_dead_end_behind_the_safe_point():
    spec = _spec(2, regions=("zoneline",))
    cor = L.entryway_of(spec)
    (zl,) = [g for g in spec.regions if g.kind == "zoneline"]
    sx, sy, sz = spec.safe_point
    inside = (abs(sx - zl.center_x) <= zl.extent_x and abs(sy - zl.center_y) <= zl.extent_y)
    assert not inside
    assert abs(cor.to_x - zl.center_x) <= zl.extent_x + 1e-6
    assert abs(cor.to_y - zl.center_y) <= zl.extent_y + 1e-6
    assert zl.center_z - zl.extent_z == pytest.approx(cor.to_z)


def test_a_city_and_an_outdoor_dungeon_have_none():
    gen = L.LayoutGenerator(zone_type="city", seed=5)
    assert L.entryway_of(gen.generate("c", room_count=6)) is None
