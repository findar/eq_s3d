"""The entryway (step 346, the S-346 design "How the layout should place one"): the zone-in at the
dead end of a short passage out of the entrance room (``CorridorSpec.entryway``,
``layout.LayoutGenerator._add_entryway``, ``geometry.MeshBuilder.add_end_wall``), its shape and
bends drawn at stock's spread (step 369: Z, L, straight, U or winding, ``CorridorSpec.turns``)."""

import math

import pytest

from analyzer.traverse import AgentModel, build_walk_surface, corridor_continuity
from generators import layout as L
from generators import semantics
from generators.geometry import build_mesh
from generators import routing
from generators.routing import corridor_route, entry_wall, entryway_line, route_footprint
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


#: Each shape's legs from the wall (150 u in all) and turn ways, as ``_entry_cor`` takes them.
_SHAPES = {"z": ([50.0, 50.0, 50.0], (1, -1)), "l": ([80.0, 70.0], (1,)), "straight": ([150.0], ()),
           "u": ([70.0, 40.0, 40.0], (1, 1)), "winding": ([40.0, 40.0, 40.0, 30.0], (1, -1, 1))}
#: The kind of route each makes, and whether its dead end leaves along the wall's axis.
_KINDS = {"z": ("z", True), "l": ("l", False), "straight": ("straight", True), "u": ("u", True),
          "winding": ("winding", False)}


def _room_with(shape: str, wall: str = "E", bend: float = 90.0, sharp_first: bool = True):
    """An entrance room ``a`` with an entryway of ``shape`` out of its ``wall``, every bend
    drawn ``bend`` degrees (90: square)."""
    a = RoomSpec("a", 0.0, 0.0, width=100.0, depth=100.0, height=40.0, floor_z=0.0)
    a.role = "entrance"
    a.open_walls = [wall]
    legs, ways = _SHAPES[shape]
    cor = L.LayoutGenerator._entry_cor(a, wall, shape, legs, ways,
                                       [(bend, sharp_first, 0.8)] * len(ways),
                                       sign=1.0, width=18.0, height=15.0, keep=21.0)
    spec = ZoneSpec(name="entry", zone_type="dungeon", rooms=[a], corridors=[cor])
    spec.safe_point = L.entryway_landing(spec, cor)
    return spec, cor


def _turns(line):
    """A line's turns, degrees, signed counter-clockwise."""
    heads = [math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) for p, q in zip(line, line[1:])]
    return [(b - a + 180.0) % 360.0 - 180.0 for a, b in zip(heads, heads[1:])]


@pytest.mark.parametrize("shape", list(_SHAPES))
def test_the_route_leaves_square_and_turns_as_drawn(shape):
    """Its first leg runs out of the wall's axis, its dead end along it (a Z, a straight one,
    a U) or across it (an L, this winding one), its legs square between its corners
    (``corridor_route`` reads the ``turns`` field: two rooms' exits always share one axis)."""
    spec, cor = _room_with(shape)
    route = corridor_route(cor, {"a": spec.rooms[0]})
    kind, along = _KINDS[shape]
    assert route.kind == kind
    assert entry_wall(cor, spec.rooms[0]) == "E"
    assert route.axes[0] is True
    assert route.axes[-1] is along
    assert len(route.waypoints) == len(_SHAPES[shape][1]) + 2
    legs = [math.dist(p, q) for p, q in zip(route.waypoints, route.waypoints[1:])]
    assert sum(legs) == pytest.approx(152.0)        # 150 from the wall, 2 inside the room
    assert entryway_line(cor) is None               # square bends: built along its legs
    assert [abs(t) for t in L.entryway_record(spec, cor)["turns"]] == [90.0] * len(_SHAPES[shape][1])


@pytest.mark.parametrize("bend,sharp_first", [(60.0, True), (60.0, False), (45.0, True), (80.0, False)])
def test_a_bend_is_cut_at_its_drawn_angle(bend, sharp_first):
    """A bend under ``ENTRY_SQUARE`` is cut across (``routing.entryway_line``): the passage turns
    by the drawn angle at one end of the cut and the rest of the square turn at the other, the
    sharp turn first or last as drawn; the line keeps a corridor width straight out of the
    wall and the zone line's depth into the dead end, and is the line the corridor is built on."""
    spec, cor = _room_with("l", bend=bend, sharp_first=sharp_first)
    line = entryway_line(cor)
    assert line is not None and len(line) == 4
    want = [bend, 90.0 - bend] if sharp_first else [90.0 - bend, bend]
    assert [abs(t) for t in _turns(line)] == pytest.approx(want, abs=1e-6)
    assert [abs(t) for t in L.entryway_record(spec, cor)["turns"]] == pytest.approx(want, abs=0.1)
    assert line[0] == (cor.from_x, cor.from_y) and line[-1] == (cor.to_x, cor.to_y)
    assert math.dist(line[0], line[1]) >= 2.0 + 18.0 - 1e-6
    assert math.dist(line[-2], line[-1]) >= 21.0 - 1e-6
    assert routing.built_line(cor, {"a": spec.rooms[0]}) == line


def test_a_bend_drawn_near_square_is_built_square():
    _spec, cor = _room_with("z", bend=L.ENTRY_SQUARE + 1.0)
    assert all(t[2] == t[3] == 0.0 for t in cor.turns) and entryway_line(cor) is None


def test_the_shapes_come_at_stock_weights():
    """The drawn shape (the first of the ``:entry`` rng's draws) comes at stock's weights, and
    a winding one has a bend of 45 to 60 degrees."""
    import random
    from collections import Counter
    n = 3400
    got = Counter(random.Random(f"{s}:entry").choices(L.ENTRY_SHAPES, weights=L.ENTRY_WEIGHTS)[0]
                  for s in range(n))
    for shape, w in zip(L.ENTRY_SHAPES, L.ENTRY_WEIGHTS):
        assert abs(got[shape] / n - w / sum(L.ENTRY_WEIGHTS)) < 0.03, (shape, got)
    rng = random.Random(7)
    for _ in range(50):
        plan = L.LayoutGenerator._entry_plan(rng, "winding", 6.0, 18.0)
        assert len(plan[2]) == 4 and any(45.0 <= b[0] <= 60.0 for b in plan[5])


def test_written_only_when_set():
    spec, cor = _room_with("l", bend=60.0)
    doc = spec.to_dict()
    assert doc["corridors"][0]["entryway"] == "l" and doc["corridors"][0]["to_room"] == ""
    back = ZoneSpec.from_dict(doc).corridors[0]
    assert back.entryway == "l" and back.turns == cor.turns
    cor.entryway, cor.turns = "", []
    assert "entryway" not in spec.to_dict()["corridors"][0]
    assert "turns" not in spec.to_dict()["corridors"][0]


@pytest.mark.parametrize("shape,bend", [(s, 90.0) for s in _SHAPES] + [(s, 60.0) for s in ("z", "l", "winding")])
def test_the_dead_end_is_walled_and_walked_to(shape, bend):
    """The mesh closes the passage with one wall across its last leg, and the walk reaches the
    dead end from the room (the gate's continuity check takes the floor there as its goal),
    its bends square or cut."""
    spec, cor = _room_with(shape, bend=bend)
    mb = build_mesh(spec)
    ter = mb.to_ter("entry")
    ex, ey = cor.to_x, cor.to_y
    along = corridor_route(cor, {"a": spec.rooms[0]}).axes[-1]
    end = [p for p in ter.polygons
           if all(math.isclose(ter.vertices[i].x if along else ter.vertices[i].y,
                               ex if along else ey, abs_tol=1e-4) for i in (p.v1, p.v2, p.v3))]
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
        band = L.ENTRY_STRAIGHT_H if cor.entryway == "straight" else L.ENTRY_LENGTH_H
        assert band[0] * h <= rec["length"] - 2.0 + 0.1 <= band[1] * h + 0.2
        sx, sy, sz = spec.safe_point
        assert sz == pytest.approx(cor.to_z + 5.0)
        assert not any(r.bounds[0][0] <= sx <= r.bounds[1][0] and r.bounds[0][1] <= sy <= r.bounds[1][1]
                       for r in spec.rooms)
        route = corridor_route(cor, rooms)
        line = L._entry_line(spec, cor)
        assert min(_seg_dist((sx, sy), p, q) for p, q in zip(line, line[1:])) < 1e-3
        # The landing is rounded to 4 places (``entryway_landing``): up to 7.1e-5 u off the line.
        assert math.dist((sx, sy), (cor.to_x, cor.to_y)) >= L.ENTRY_LAND_MIN_H * h - 1e-4
        for r in spec.rooms:
            if r is e:
                continue
            (x0, y0, _), (x1, y1, _) = r.bounds
            assert not any(min(x1, p[2]) > max(x0, p[0]) and min(y1, p[3]) > max(y0, p[1])
                           for p in route_footprint(route, cor.width / 2)) or \
                L.LayoutGenerator._z_clear(e.floor_z, e.floor_z + cor.height, r)


def _seg_dist(pt, p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    t = max(0.0, min(1.0, ((pt[0] - p[0]) * dx + (pt[1] - p[1]) * dy) / (dx * dx + dy * dy or 1.0)))
    return math.hypot(pt[0] - p[0] - t * dx, pt[1] - p[1] - t * dy)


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
