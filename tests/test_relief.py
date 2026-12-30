"""Room walls task 6 (Requirement 7; design W7): floors and ceilings move, and nothing
traps the player or breaks a stacked room's Slab.
"""

import random

import numpy as np
import pytest
from hypothesis import given, settings, strategies as st

from tests.pbt_helpers import scaled

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface, check_outline
from generators.geometry import build_mesh
from generators import outline as outline_module
from generators.outline import (FLOOR_PEAK, MAX_GRADE, ROOF_PEAK, _fan_grades, _pull_lone_points,
                                add_relief, draw_outline)
from generators.pipeline import generate_validated
from generators.wall_styles import MIN_HEAD, load_styles

AGENT = AgentModel()
AGENT_GRADE = float(np.tan(np.radians(AGENT.walkable_slope_deg)))


def _room(seed, rise, fall, height=40.0, min_head=8.0, complex="voronoi"):
    box = (-60.0, -50.0, 60.0, 50.0)
    o = draw_outline(box, [("E", -9.0, 9.0), ("N", 20.0, 38.0)], [(-40.0, -30.0, -20.0, -10.0)],
                     complex=complex, cell_size=24.0, fill=0.75, shape="blob", rng=random.Random(seed),
                     wobble=8.0 if complex == "voronoi" else 0.0)
    add_relief(o, height, rise, fall, min_head, 30.0, random.Random(seed + 1))
    return o


@settings(max_examples=scaled(40), deadline=None)
@given(seed=st.integers(0, 10 ** 6), rise=st.floats(0.0, 8.0), fall=st.floats(0.0, 30.0),
       height=st.floats(15.0, 60.0), complex=st.sampled_from(["voronoi", "grid"]))
def test_w7_floors_only_rise_and_ceilings_only_fall_within_bounds(seed, rise, fall, height, complex):
    o = _room(seed, rise, fall, height, complex=complex)
    if rise <= 0 and fall <= 0:
        return
    lift, drop, pts = np.array(o.lift), np.array(o.drop), np.array(o.verts)
    assert (lift >= 0).all() and (lift <= rise + 1e-3).all(), "a floor only rises"
    assert (drop >= 0).all() and (drop <= fall + 1e-3).all(), "a ceiling only falls"
    if height - rise >= 8.0:
        assert (height - lift - drop >= 8.0 - 1e-2).all(), "headroom holds"

    def inside(r):
        return (pts[:, 0] >= r[0] - 1e-3) & (pts[:, 0] <= r[2] + 1e-3) & \
               (pts[:, 1] >= r[1] - 1e-3) & (pts[:, 1] <= r[3] + 1e-3)
    for t in o.throats:
        assert (lift[inside(t)] == 0).all() and (drop[inside(t)] == 0).all(), "Throats stay flat"
    assert (lift[inside(o.core)] == 0).all(), "the spawn stands on the floor's own height"
    for c in o.cells:
        for a, b in zip(c, c[1:] + c[:1]):
            run = float(np.hypot(*(pts[a] - pts[b])))
            assert abs(lift[a] - lift[b]) <= run * MAX_GRADE + 2e-3, "no edge is too steep"
    # The mesh fans each Cell from its mean: a thin fan triangle must not climb past the
    # gate's walkable 40 degrees either (winding-tunnels task 5).
    assert (_fan_grades(o.cells, pts, lift) <= AGENT_GRADE).all(), "no fan triangle is too steep"


def _neighbours(o):
    """Each point's neighbours along the Cells' edges, and the points that stand on a wall (an
    edge of only one Cell)."""
    shared = {}
    for c in o.cells:
        for a, b in zip(c, c[1:] + c[:1]):
            shared[frozenset((a, b))] = shared.get(frozenset((a, b)), 0) + 1
    neighbours, on_wall = {}, set()
    for edge, count in shared.items():
        a, b = edge
        neighbours.setdefault(a, []).append(b)
        neighbours.setdefault(b, []).append(a)
        if count == 1:
            on_wall |= edge
    return neighbours, on_wall


def _over_plane(o, values, point, around):
    """How far *values* at *point* passes the plane that fits its neighbours best."""
    pts = np.array(o.verts)
    offsets = np.column_stack([pts[around] - pts[point], np.ones(len(around))])
    level, _, rank, _ = np.linalg.lstsq(offsets, values[around], rcond=None)
    return values[point] - (level[2] if rank == 3 else values[around].mean())


def _room_with_one_high_point(monkeypatch, on_wall):
    """A room whose noise is low everywhere but at one point, clear of its Core and Throats:
    of those inside the room, or on its walls, the one furthest from them. Returns the Outline
    and that point's place in ``verts``."""
    plain = _room(1, 0.0, 0.0)
    pts = np.array(plain.verts)
    neighbours, walls = _neighbours(plain)
    flat = np.array(plain.throats + [plain.core])

    def clearance(p):
        dx = np.maximum(np.maximum(flat[:, 0] - pts[p, 0], pts[p, 0] - flat[:, 2]), 0.0)
        dy = np.maximum(np.maximum(flat[:, 1] - pts[p, 1], pts[p, 1] - flat[:, 3]), 0.0)
        return float(np.hypot(dx, dy).min())

    high = max((p for p in neighbours if (p in walls) == on_wall), key=clearance)
    assert clearance(high) > 14.0

    def one_high_point(points, scale, seed):
        field = np.zeros(len(points))
        field[high] = 1.0
        return field

    monkeypatch.setattr(outline_module, "_noise_01", one_high_point)
    o = _room(1, 8.0, 12.0)
    assert o.verts == plain.verts
    return o, high


def test_no_point_inside_a_room_stands_alone(monkeypatch):
    """S-500-Req-3: no tent in a floor, no cone from a roof."""
    o, high = _room_with_one_high_point(monkeypatch, on_wall=False)
    neighbours, walls = _neighbours(o)
    lift, drop = np.array(o.lift), np.array(o.drop)
    assert lift[high] > 0 and drop[high] > 0
    for point, around in neighbours.items():
        if point not in walls:
            assert _over_plane(o, lift, point, around) <= FLOOR_PEAK + 2e-3, point
            assert _over_plane(o, drop, point, around) <= ROOF_PEAK + 2e-3, point


def test_no_roof_point_on_a_wall_hangs_alone(monkeypatch):
    o, high = _room_with_one_high_point(monkeypatch, on_wall=True)
    neighbours, walls = _neighbours(o)
    drop = np.array(o.drop)
    assert drop[high] > 0
    for point in walls:
        assert drop[point] <= drop[neighbours[point]].max() + ROOF_PEAK + 2e-3, point


@pytest.mark.parametrize("complex", ["voronoi", "grid"])
@pytest.mark.parametrize("way", [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.6, 0.8), (-0.8, -0.6)])
def test_a_plain_slope_keeps_its_shape(complex, way):
    """A ramp has no lone point, however steep it may be: every point inside the room stays where
    it is, floor and roof. On a wall a roof point moves only where the ramp hangs it more than
    ``ROOF_PEAK`` past its furthest-hanging neighbour, and it then stops at exactly that: such a
    corner is a room's low corner on a long edge."""
    for seed in range(4):
        o = _room(seed, 0.0, 0.0, complex=complex)
        pts = np.array(o.verts)
        neighbours, walls = _neighbours(o)
        along = pts @ np.array(way)
        for grade in np.linspace(0.05, MAX_GRADE, 9):
            ramp = (along - along.min()) * grade
            floor = _pull_lone_points(o.cells, pts, ramp, FLOOR_PEAK, False)
            assert np.abs(floor - ramp).max() <= 1e-6, (seed, float(grade), "floor")
            roof = _pull_lone_points(o.cells, pts, ramp, ROOF_PEAK, True)
            for point in neighbours:
                held = ramp[neighbours[point]].max() + ROOF_PEAK
                expected = min(ramp[point], held) if point in walls else ramp[point]
                assert abs(roof[point] - expected) <= 1e-6, (seed, float(grade), int(point))


def test_a_room_with_no_relief_stays_flat():
    o = _room(1, 0.0, 0.0)
    assert o.lift == [] and o.drop == []


def _plan(theme="warren", rooms=12, rule_set="", verticality="moderate"):
    walls = {"warren": "rough", "mine_delve": "hewn"}.get(theme, "built")
    return ZonePlan(name="w6", zone_type="dungeon", room_count=rooms, layout="graph", rule_set=rule_set, walls=walls,
                    dungeon_theme=theme, verticality=verticality).validate()


@pytest.mark.parametrize("theme", ["warren", "mine_delve"])
def test_rock_styles_move_and_built_does_not(theme):
    spec = plan_to_spec(_plan(theme), seed=4)
    assert any(max(r.outline.drop) > 1 for r in spec.rooms)
    plain = plan_to_spec(_plan(""), seed=4)
    assert all(not r.outline.lift and not r.outline.drop for r in plain.rooms if r.outline)


def test_built_mesh_has_the_relief_and_is_closed_and_walkable():
    spec = plan_to_spec(_plan("warren"), seed=4)
    ter = build_mesh(spec).to_ter("w6")
    surf = build_walk_surface(ter, AGENT)
    for room in spec.rooms:
        v = check_outline(surf, room, spec, AGENT)
        assert v.ok, (room.id, v.reason)


def test_headroom_holds_over_every_floor_vertex():
    for seed in range(5):
        for room in plan_to_spec(_plan("warren"), seed=seed).rooms:
            o = room.outline
            head = room.height - np.array(o.lift) - np.array(o.drop)
            assert head.min() >= min(MIN_HEAD, room.height - max(o.lift)) - 1e-2
            assert max(o.lift) <= room.height, "a floor never reaches its ceiling"


@pytest.mark.slow
@pytest.mark.parametrize("theme, rule_set, verticality, seed", [
    ("warren", "", "dramatic", 10),
    ("warren", "", "moderate", 15),
    ("mine_delve", "", "dramatic", 12),
    ("lava_forge", "", "moderate", 3),
    ("ice_keep", "classic_eq", "dramatic", 11),      # a hewn room under a bridge's slot
])
def test_relief_adds_no_retries(tmp_path, theme, rule_set, verticality, seed):
    plan = _plan(theme, rule_set=rule_set, verticality=verticality)
    vb = generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="dungeon", zone_id="w6",
                            rng=random.Random(seed), output_dir=tmp_path, write_glb=False,
                            failure_log=None, max_attempts=3, timeout_s=300.0)
    assert vb.validated and vb.attempts == 1


def test_style_relief_bands_reach_the_build():
    styles = load_styles()
    assert styles["built"].ceiling_spread == (0.0, 0.0)
    assert styles["rough"].ceiling_spread[1] > styles["hewn"].ceiling_spread[0]


def test_a_hewn_rooms_roof_comes_down_somewhere():
    """S-505-Req-1: ``hewn``'s roof levels spread each room's fall over its own noise, so no
    roof lies level where the plain noise hardly moves across the room."""
    hewn = load_styles()["hewn"]
    for seed in range(40):
        o = hewn.draw((-30.0, -25.0, 30.0, 25.0), [("E", -6.0, 6.0)], [], "blob", 6.0,
                      random.Random(seed), room_height=18.0)
        assert max(o.drop) >= 1.0, f"a level roof at seed {seed}"
        assert 18.0 - max(a + b for a, b in zip(o.lift, o.drop)) >= 12.0 - 1e-2, "headroom holds"
