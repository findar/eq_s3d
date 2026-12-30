"""Room layouts task 4 (Requirement 4; design F4, F5): placement keeps the way through clear, a
misfit drops and never fails, and arrangements look like themselves. Over plain and shaped rooms.
"""

import copy
import random

import numpy as np
import pytest
from hypothesis import example, given, settings, strategies as st

from tests.pbt_helpers import scaled

from generators.outline import draw_outline
from generators.room_features import CUT, DAIS, PILLAR, PLINTH, ROUGH, SQUARE, SUNKEN, Feature
from generators.room_layouts import ARRANGEMENTS, CELL, DAIS_LOW_H, MIN_HEAD_H, WALL_MARGIN_H, Ask, RoomGrid, place
from generators.zone_spec import RoomSpec

H = 6.0
SHAPES = st.sampled_from([None, "voronoi", "grid", "facet"])


def _room(w, d, complex=None, doors=(), seed=1, height=40.0):
    r = RoomSpec("r", 0.0, 0.0, width=w, depth=d, height=height)
    if complex:
        size = {"voronoi": 24.0, "grid": 24.0, "facet": 0.0}[complex]
        r.outline = draw_outline((-w / 2, -d / 2, w / 2, d / 2), list(doors), [], complex=complex, cell_size=size,
                                 fill=0.8, shape="blob", rng=random.Random(seed), wobble=6.0 if complex == "voronoi" else 0.0)
    return r


def _doors(w, d, picks):
    out = {}
    for side, t in picks:
        span = (w if side in "NS" else d) - 18.0
        lo = -span / 2 + span * t - 9.0
        out[side] = (side, lo, lo + 18.0)
    return sorted(out.values())


ASKS = [Ask(DAIS, "far_end", poi="boss"), Ask(PLINTH, "centre", height_h=1.0), Ask(PILLAR, "ring", count=(4, 8)),
        Ask(PILLAR, "rows"), Ask(PILLAR, "corners", count=(4, 4)), Ask(PILLAR, "along_wall"),
        Ask(PLINTH, "scatter", count=(1, 4), height_h=1.0), Ask(DAIS, "far_end", stage=1.0)]


@settings(max_examples=scaled(60), deadline=None)
@given(w=st.floats(48.0, 200.0), d=st.floats(48.0, 200.0), complex=SHAPES, seed=st.integers(0, 10 ** 6),
       picks=st.lists(st.tuples(st.sampled_from("NSEW"), st.floats(0.0, 1.0)), min_size=1, max_size=4),
       asks=st.lists(st.sampled_from(ASKS), min_size=1, max_size=4))
# A voronoi room whose own outline cuts off a thin finger: that pocket isn't the dais's doing.
@example(w=112.0, d=118.0, complex="voronoi", seed=33757, picks=[("E", 0.0)], asks=[ASKS[0]])
def test_f4_placement_keeps_the_way_clear_and_never_fails(w, d, complex, seed, picks, asks):
    doors = _doors(w, d, picks)
    room = _room(w, d, complex, doors, seed)
    placed = place(room, doors, [], asks, H, SQUARE, random.Random(seed))
    grid = RoomGrid(room, doors, [], H)
    solid = np.zeros(grid.floor.shape, bool)
    from generators.geometry import spans_walls
    for f in placed.features:
        cells = grid.footprint(f.plan)
        if spans_walls(f, room) and room.outline is not None:
            # A stage follows its walls: its plan is on the floor, its box's corners needn't be.
            assert room.outline.contains(np.array(f.plan), tol=1e-3).all(), "on the floor"
            cells &= grid.floor
        assert not (cells & grid.spine).any(), "off the Spine"
        assert (cells <= grid.floor).all(), "on the floor"
        solid |= cells
        if f.kind == DAIS:
            grid.raised |= cells
    assert grid.doors_stay_joined(solid), "doors joined, no pocket"


def test_f5_same_inputs_same_placement_and_the_room_is_untouched():
    doors = [("E", -9.0, 9.0), ("W", -9.0, 9.0)]
    room = _room(120.0, 90.0, "voronoi", doors)
    before = copy.deepcopy(room)
    a = place(room, doors, [], ASKS, H, ROUGH, random.Random(5))
    b = place(room, doors, [], ASKS, H, ROUGH, random.Random(5))
    assert a == b
    assert room == before


def test_a_room_too_small_drops_and_records():
    doors = [("E", -9.0, 9.0), ("W", -9.0, 9.0), ("N", -9.0, 9.0), ("S", -9.0, 9.0)]
    placed = place(_room(48.0, 48.0), doors, [], [Ask(DAIS, "far_end", share=0.5), Ask(PLINTH, "centre")], H,
                   SQUARE, random.Random(1))
    assert not any(f.kind == PLINTH for f in placed.features)
    assert placed.dropped


def test_a_slot_stays_clear():
    doors = [("E", -9.0, 9.0)]
    slot = (-20.0, -20.0, 20.0, 20.0)
    placed = place(_room(160.0, 160.0), doors, [slot], [Ask(PLINTH, "centre", height_h=1.0)], H, SQUARE,
                   random.Random(1))
    assert not placed.features and placed.dropped


def test_a_ring_is_a_ring():
    placed = place(_room(160.0, 160.0), [("E", -9.0, 9.0)], [], [Ask(PILLAR, "ring", count=(6, 6), radius=0.35)], H,
                   CUT, random.Random(1))
    assert len(placed.features) >= 4
    mids = np.array([np.mean(f.plan, axis=0) for f in placed.features])
    assert np.ptp(np.hypot(mids[:, 0], mids[:, 1])) < 1.0, "the same distance from the middle"


def test_rows_run_along_the_long_side_in_two_lines():
    placed = place(_room(200.0, 100.0), [("E", -9.0, 9.0), ("W", -9.0, 9.0)], [], [Ask(PILLAR, "rows", count=(6, 6))], H,
                   SQUARE, random.Random(1))
    mids = np.array([np.mean(f.plan, axis=0) for f in placed.features])
    assert len(mids) >= 4
    assert len(set(np.round(mids[:, 1], 1))) == 2, "two lines"


def test_a_dais_stands_at_the_far_end_with_steps_toward_the_room():
    placed = place(_room(120.0, 120.0), [("S", -9.0, 9.0)], [], [Ask(DAIS, "far_end", poi="boss")], H, SQUARE,
                   random.Random(1))
    (dais,) = placed.features
    assert np.mean(dais.plan, axis=0)[1] > 20.0, "away from the door"
    assert dais.steps_side == "S" and dais.height == pytest.approx(5.1)
    assert np.array(dais.plan)[:, 1].max() <= 60.0 - H + 1e-6, "a body's margin from the wall"
    (poi,) = placed.pois
    assert poi.purpose == "boss" and poi.z == pytest.approx(5.1) and poi.feature == 0


def test_a_dais_takes_the_side_furthest_from_the_doors_that_fits():
    doors = [("E", -20.0, -2.0), ("W", 5.0, 23.0)]
    placed = place(_room(130.0, 100.0), doors, [], [Ask(DAIS, "far_end")], H, SQUARE, random.Random(1))
    (dais,) = placed.features
    assert dais.steps_side in ("N", "S"), "not the walls the doors are in"


@pytest.mark.parametrize("complex, seed", [("facet", 1), ("facet", 3), ("voronoi", 1)])
def test_a_shaped_rooms_dais_keeps_its_share_against_its_own_wall(complex, seed):
    """A shaped room's wall stands inside its Box: the dais is laid against the wall, not the
    Box, so it keeps the quarter of the floor it asks (S-407; it shrank to 0.10-0.21 before)."""
    doors = [("S", -9.0, 9.0)]
    room = _room(120.0, 120.0, complex, doors, seed)
    placed = place(room, doors, [], [Ask(DAIS, "far_end")], H, SQUARE, random.Random(1))
    (dais,) = placed.features
    grid = RoomGrid(room, doors, [], H)
    p = np.array(dais.plan)
    area = 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) - np.dot(p[:, 1], np.roll(p[:, 0], 1)))
    assert area >= 0.245 * grid.floor.sum() * 4.0, "a quarter of the room's floor"
    assert dais.steps_side == "S", "against the wall furthest from the door"
    # Its back meets the wall somewhere along it (a curved wall, at its corners), a body's
    # margin off: the floor's edge behind it, column by column, comes that close at least once.
    cols = [i for i, x in enumerate(grid.xs) if p[:, 0].min() <= x <= p[:, 0].max()]
    edge = min(grid.ys[np.flatnonzero(grid.floor[i])].max() for i in cols)
    assert edge - p[:, 1].max() <= H + 2 * 2.0 + 1e-6, "against the floor's own edge, a body's margin off"


def test_a_centre_piece_finds_the_middle_when_the_way_through_leaves_it():
    doors = [("E", -30.0, -12.0), ("W", -30.0, -12.0)]
    placed = place(_room(130.0, 120.0), doors, [], [Ask(PLINTH, "centre", height_h=1.0)], H, SQUARE, random.Random(1))
    (plinth,) = placed.features
    assert np.allclose(np.mean(plinth.plan, axis=0), (0.0, 0.0), atol=12.0)


def test_only_the_entrance_keeps_its_middle_clear():
    doors = [("E", -30.0, -12.0), ("W", -30.0, -12.0)]
    plain, entrance = _room(130.0, 120.0), _room(130.0, 120.0)
    entrance.role = "entrance"
    g0, g1 = RoomGrid(plain, doors, [], H), RoomGrid(entrance, doors, [], H)
    at = np.argmin(np.hypot(g0.gx, g0.gy))
    at = np.unravel_index(at, g0.gx.shape)
    assert not g0.spine[at] and g1.spine[at]


def test_a_low_ceiling_lowers_a_dais_then_drops_it():
    """A low room keeps its dais, lower, with a body and half a body over it (S-397); a ceiling
    too low for even a low dais drops it."""
    placed = place(_room(120.0, 120.0, height=15.0), [("S", -9.0, 9.0)], [], [Ask(DAIS, "far_end", height_h=2.0)], H,
                   SQUARE, random.Random(1))
    (dais,) = placed.features
    assert dais.height == pytest.approx(15.0 - MIN_HEAD_H * H)
    placed = place(_room(120.0, 120.0, height=(MIN_HEAD_H + DAIS_LOW_H) * H - 0.5), [("S", -9.0, 9.0)], [],
                   [Ask(DAIS, "far_end", height_h=2.0)], H, SQUARE, random.Random(1))
    assert not placed.features and placed.dropped


def test_a_low_rooms_wall_dais_reads_the_head_room_over_itself():
    """A low room whose floor rises and ceiling falls at its walls keeps its dais against a wall:
    the head room is read over the dais and a player's reach round it, not the wall's own fall
    beside it, and a body and half a body stand clear over every point of its top (S-410)."""
    doors = [("S", -9.0, 9.0)]
    room = _room(120.0, 120.0, "grid", doors, seed=3, height=15.0)
    o = room.outline
    edges = {}
    for c in o.cells:
        for a, b in zip(c, c[1:] + c[:1]):
            edges[(min(a, b), max(a, b))] = edges.get((min(a, b), max(a, b)), 0) + 1
    wall = {i for e, n in edges.items() if n == 1 for i in e}
    o.drop = [3.0 if i in wall else 0.0 for i in range(len(o.verts))]
    o.lift = [1.0 if i in wall else 0.0 for i in range(len(o.verts))]
    placed = place(room, doors, [], [Ask(DAIS, "far_end")], H, SQUARE, random.Random(1))
    (dais,) = placed.features
    ceiling = copy.copy(o)
    ceiling.lift = o.drop                       # rise_at reads the fans of whatever ``lift`` holds
    p = np.array(dais.plan)
    xs = np.linspace(p[:, 0].min(), p[:, 0].max(), 25)
    ys = np.linspace(p[:, 1].min(), p[:, 1].max(), 25)
    on = [(x, y) for x in xs for y in ys if o.contains(np.array([[x, y]]))[0]]
    assert min(15.0 - ceiling.rise_at(x, y) - dais.height for x, y in on) >= MIN_HEAD_H * H - 1e-6
    assert dais.height >= max(o.rise_at(x, y) for x, y in on) + DAIS_LOW_H * H - 1e-6


def test_a_stage_runs_wall_to_wall_with_its_steps_across_its_front():
    """A stage (S-426-Req-2) is the whole far end of the room, wall to wall, its steps across its
    whole front: the mesh's steps read it so (``spans_walls``), a plain dais's don't."""
    from generators.geometry import dais_steps, spans_walls, step_plans
    room = _room(120.0, 90.0)
    placed = place(room, [("S", -9.0, 9.0)], [], [Ask(DAIS, "far_end", stage=1.0)], H, SQUARE, random.Random(1))
    (stage,) = placed.features
    p = np.array(stage.plan)
    assert stage.steps_side == "S"
    assert p[:, 0].min() == pytest.approx(-60.0) and p[:, 0].max() == pytest.approx(60.0), "wall to wall"
    assert p[:, 1].max() == pytest.approx(45.0), "against the end wall"
    assert spans_walls(stage, room)
    for step in step_plans(stage, dais_steps(stage.height), across=spans_walls(stage, room)):
        s = np.array(step)
        assert s[:, 0].min() == pytest.approx(-60.0) and s[:, 0].max() == pytest.approx(60.0)
    plain = place(room, [("S", -9.0, 9.0)], [], [Ask(DAIS, "far_end")], H, SQUARE, random.Random(1)).features[0]
    assert not spans_walls(plain, room)


def test_each_piece_of_an_aisles_side_has_steps_across_its_whole_front():
    """A side of a sunken aisle may stand in pieces (a wall's jog, a side door's way): each
    piece's steps run its whole front, so they meet its neighbour's, though floor lies past
    its end; a lone dais keeps its middle flight."""
    from generators.geometry import spans_walls
    room = _room(200.0, 120.0)
    pieces = [Feature(DAIS, [(x0, 20.0), (x1, 20.0), (x1, 60.0), (x0, 60.0)], height=6.0, steps_side="S")
              for x0, x1 in ((-100.0, 0.0), (0.0, 100.0))]
    other = Feature(DAIS, [(-100.0, -60.0), (100.0, -60.0), (100.0, -20.0), (-100.0, -20.0)],
                    height=6.0, steps_side="N")
    room.features = [*pieces, other]
    assert all(spans_walls(f, room) for f in room.features)
    room.features = [pieces[0]]
    assert not spans_walls(pieces[0], room)


@pytest.mark.parametrize("complex, seed", [("grid", s) for s in range(1, 9)] + [("facet", s) for s in range(1, 9)])
def test_a_shaped_rooms_stage_follows_its_walls(complex, seed):
    """In a shaped room a stage is the floor beyond its front: every corner on the floor's edge or
    in it, its front meeting the walls at both ends; where no end holds one, a dais as before."""
    from generators.geometry import spans_walls
    doors = [("S", -9.0, 9.0)]
    room = _room(130.0, 110.0, complex, doors, seed)
    placed = place(room, doors, [], [Ask(DAIS, "far_end", stage=1.0)], H, SQUARE, random.Random(seed))
    for f in placed.features:
        if spans_walls(f, room):
            assert room.outline.contains(np.array(f.plan), tol=1e-3).all()
            grid = RoomGrid(room, doors, [], H)
            cells = grid.footprint(f.plan) & grid.floor
            assert not (cells & grid.spine).any()


def test_a_dais_rooms_draw_decides_the_dais():
    """A room the layout drew no dais room takes no dais; a dais room takes a dais line at its
    chance over the odds it was drawn at (S-426-Req-1)."""
    room = _room(120.0, 120.0)
    asks = [Ask(DAIS, "far_end", chance=0.25)]
    assert not place(room, [("S", -9.0, 9.0)], [], asks, H, SQUARE, random.Random(1), dais_room=(False, 0.25)).features
    # What stood on its dais (a shrine's altar) stands at the far end instead.
    shrine = [Ask(DAIS, "far_end"), Ask(PLINTH, "on_dais", height_h=0.7, poi="altar")]
    placed = place(room, [("S", -9.0, 9.0)], [], shrine, H, SQUARE, random.Random(1), dais_room=(False, 0.5))
    (altar,) = placed.features
    assert altar.kind == PLINTH and np.mean(altar.plan, axis=0)[1] > 20.0, "away from the door"
    assert [p.purpose for p in placed.pois] == ["altar"]
    for seed in range(20):
        placed = place(room, [("S", -9.0, 9.0)], [], asks, H, SQUARE, random.Random(seed), dais_room=(True, 0.25))
        assert [f.kind for f in placed.features] == [DAIS]


def test_on_dais_stands_on_it():
    placed = place(_room(120.0, 120.0), [("S", -9.0, 9.0)], [],
                   [Ask(DAIS, "far_end"), Ask(PLINTH, "on_dais", height_h=1.0)], H, SQUARE, random.Random(1))
    dais, plinth = placed.features
    assert plinth.height == pytest.approx(dais.height + H)
    assert np.allclose(np.mean(plinth.plan, axis=0), np.mean(dais.plan, axis=0))


def test_an_on_dais_plinth_gets_its_poi_on_the_dais_top():
    placed = place(_room(120.0, 120.0), [("S", -9.0, 9.0)], [],
                   [Ask(DAIS, "far_end"), Ask(PLINTH, "on_dais", height_h=0.7, poi="altar")], H, SQUARE,
                   random.Random(1))
    dais, plinth = placed.features
    (altar,) = placed.pois
    assert altar.purpose == "altar" and altar.feature == 1
    assert altar.z == pytest.approx(dais.height)
    top, solid = np.array(dais.plan), np.array(plinth.plan)
    assert top[:, 0].min() <= altar.x <= top[:, 0].max() and top[:, 1].min() <= altar.y <= top[:, 1].max()
    assert not (solid[:, 0].min() <= altar.x <= solid[:, 0].max() and solid[:, 1].min() <= altar.y <= solid[:, 1].max())


def test_a_poi_stands_beside_a_solid_not_on_it():
    placed = place(_room(160.0, 160.0), [("S", -9.0, 9.0)], [], [Ask(PLINTH, "along_wall", poi="altar", count=(1, 1))],
                   H, SQUARE, random.Random(1))
    (poi,) = placed.pois
    plan = np.array(placed.features[0].plan)
    assert not (plan[:, 0].min() <= poi.x <= plan[:, 0].max() and plan[:, 1].min() <= poi.y <= plan[:, 1].max())


def test_every_arrangement_is_exercised():
    assert set(ARRANGEMENTS) == {a.at for a in ASKS} | {"on_dais"}


@pytest.mark.parametrize("complex", [None, "voronoi", "grid", "facet"])
@pytest.mark.parametrize("seed", [1, 2, 3])
def test_placements_pass_the_gate_on_built_meshes(complex, seed):
    from analyzer.traverse import AgentModel, build_walk_surface, check_features, check_outline
    from generators.geometry import _ensure_materials, build_mesh, room_doors
    from generators.zone_spec import CorridorSpec, ZoneSpec

    agent = AgentModel()
    a = RoomSpec("a", 0, 0, width=130.0, depth=100.0, height=40.0, open_walls=["E", "W"])
    spec = ZoneSpec(name="o", zone_type="dungeon", safe_point=(0, 0, 1))
    spec.rooms = [a, RoomSpec("e", 165.0, -11.0, width=100, depth=40, height=40, open_walls=["W"]),
                  RoomSpec("w", -165.0, 14.0, width=100, depth=40, height=40, open_walls=["E"])]
    spec.corridors = [CorridorSpec("ce", 65, -11, 115, -11, width=18, height=30, from_room="a", to_room="e"),
                      CorridorSpec("cw", -115, 14, -65, 14, width=18, height=30, from_room="w", to_room="a")]
    _ensure_materials(spec)
    doors = room_doors(a, spec)
    if complex:
        a.outline = draw_outline((-65.0, -50.0, 65.0, 50.0), doors, [], complex=complex, cell_size=24.0, fill=0.8,
                                 shape="blob", rng=random.Random(seed), wobble=7.8 if complex == "voronoi" else 0.0)
    asks = [Ask(DAIS, "far_end", poi="boss"), Ask(PILLAR, "ring", count=(4, 8)), Ask(PLINTH, "centre", height_h=1.0)]
    placed = place(a, doors, [], asks, H, SQUARE, random.Random(seed))
    a.features, a.pois = placed.features, placed.pois
    surf = build_walk_surface(build_mesh(spec).to_ter("o"), agent)
    v = check_features(surf, a, spec, agent)
    assert v.ok, v.reason
    if a.outline is not None:
        v = check_outline(surf, a, spec, agent)
        assert v.ok, v.reason



def test_a_box_rooms_corner_closed_by_two_solids_is_a_pocket():
    """Step 415 (froglok seed 30, room_11, a 56.2 u Box with no outline): a pillar 3.9 u off
    the west wall and a boulder 4.2 u off the north wall closed the north-west corner. The
    gate's reading took the Box's walls for none, joined the corner to the room by those
    strips, and placed the boulder; the gate found the corner walled off. Here centred on 0."""
    room = RoomSpec("r", 0.0, 0.0, width=56.2, depth=56.2, height=40.0)
    doors = [("N", 9.4, 24.4)]
    grid = RoomGrid(room, doors, [], 5.0)
    pillar = grid.footprint([(-24.2, 5.6), (-16.7, 5.6), (-16.7, 13.1), (-24.2, 13.1)])
    boulder = grid.footprint([(-18.1, 13.9), (-8.1, 13.9), (-8.1, 23.9), (-18.1, 23.9)])
    assert grid.doors_stay_joined(pillar)
    grid.taken |= pillar
    assert not grid.doors_stay_joined(boulder)

def test_a_cuts_way_in_stays_clear_of_what_stands_after_it():
    """Step 415 (lizardman seed 68, room_8): a sunken floor is carved before the dais, which
    then stood across the floor at the foot of its steps, 5 u high, and the gate couldn't walk
    into it. A wall margin of floor in front of a cut's steps is kept clear (to a cell)."""
    for seed in range(20):
        placed = place(_room(84.3, 84.3, height=23.0), [("S", -9.0, 9.0)], [],
                       [Ask(SUNKEN, "far_end"), Ask(DAIS, "far_end"), Ask(PLINTH, "corners")], H, SQUARE,
                       random.Random(seed))
        for cut in (f for f in placed.features if f.kind == SUNKEN):
            (x0, y0), (x1, y1) = np.min(cut.plan, axis=0), np.max(cut.plan, axis=0)
            r = WALL_MARGIN_H * H
            ax0, ay0, ax1, ay1 = {"N": (x0, y1, x1, y1 + r), "S": (x0, y0 - r, x1, y0),
                                  "E": (x1, y0, x1 + r, y1), "W": (x0 - r, y0, x0, y1)}[cut.steps_side[0]]
            for f in placed.features:
                if f is cut:
                    continue
                (fx0, fy0), (fx1, fy1) = np.min(f.plan, axis=0), np.max(f.plan, axis=0)
                into = min(min(ax1, fx1) - max(ax0, fx0), min(ay1, fy1) - max(ay0, fy0))
                assert into <= CELL, (seed, f.kind)
