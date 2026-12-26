"""Room walls task 3 (Requirements 2 and 4; design W1, W2, W5, W6, W9): Outlines and
their meshes, with no layout producing one yet.

The properties draw Outlines over any Box and door set. The meshes go through the
real walk surface and the gate's own check (task 2), between two rooms and a
corridor as a build would have them.
"""

import math
import random

import numpy as np
import pytest
from hypothesis import example, given, settings, strategies as st

from tests.pbt_helpers import scaled

from analyzer.traverse import AgentModel, build_walk_surface, check_outline
from generators.geometry import _ensure_materials, build_mesh, room_doors
from generators.outline import (COMPLEXES, EDGE_MAX, SHAPES, _blunt_spikes, _drop_final_fingers,
                                Outline, _fans_sound, _in_fan, _shave_fingers, contains_many,
                                draw_outline)
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec
from generators.shape_templates import template as shape_template

AGENT = AgentModel()
BOX_SIDE = st.floats(48.0, 200.0)
CELL = {"voronoi": 24.0, "grid": 24.0, "facet": 0.0}
WOBBLE = {"voronoi": 8.0, "grid": 0.0, "facet": 0.0}
ROOM_POLYGON_CAP = 3000     # task 3 measured the biggest human room: see the commit


def _doors(w, d, picks):
    """Doors on a Box of size ``w`` x ``d`` centred on the origin, 18 u wide, no two
    on one side."""
    doors = {}
    for side, t in picks:
        span = (w if side in "NS" else d) - 18.0
        lo = -span / 2 + span * t - 9.0
        doors[side] = (side, lo, lo + 18.0)
    return sorted(doors.values())


# At least 60 under any profile, 300 under thorough (step 95: test-speed task 2 held it at 60
# while thorough's 300 drew the two pinned Voronoi blobs below; the second wall loop is gone
# since 34597c4e and the folded fan since ab4f5cc3).
@settings(max_examples=max(60, scaled(60)), deadline=None)
@given(w=BOX_SIDE, d=BOX_SIDE, complex=st.sampled_from(COMPLEXES), shape=st.sampled_from(SHAPES),
       fill=st.floats(0.65, 0.98), seed=st.integers(0, 10 ** 6),
       picks=st.lists(st.tuples(st.sampled_from("NSEW"), st.floats(0.0, 1.0)), max_size=4))
@example(w=70.0, d=61.0, complex="voronoi", shape="blob", fill=0.75, seed=0,
         picks=[("N", 0.846), ("W", 0.0)]).via("P-2-8: two wall loops")
@example(w=70.0, d=50.0, complex="voronoi", shape="blob", fill=0.75, seed=1,
         picks=[("N", 0.846), ("W", 0.0)]).via("P-2-8: a folded fan")
# Step 95's thorough runs: a small full room's wander took 15% of its floor; a corner cut
# split a neighbour's edge, and the next round cut into the floor behind it (a Cell cut
# off, then 17% of the floor gone); a weld kept a Cell's out-and-back spike, its fan folded;
# a corner cut's sliver left a pinhole; a door 0.011 u in from the corner left a sliver Cell.
@example(w=48.0, d=48.0, complex="voronoi", shape="blob", fill=0.84375, seed=33168, picks=[])
@example(w=86.0, d=87.0, complex="voronoi", shape="cut", fill=0.6875, seed=256, picks=[])
@example(w=162.0, d=134.0, complex="voronoi", shape="blob", fill=0.75, seed=169978,
         picks=[("N", 0.4375), ("E", 0.6875)])
@example(w=164.0, d=194.5, complex="voronoi", shape="blob", fill=0.75, seed=97712, picks=[])
@example(w=104.5, d=104.5, complex="voronoi", shape="blob", fill=0.75, seed=1244,
         picks=[("E", 0.8172089075768041)])
@example(w=61.0, d=48.0, complex="grid", shape="long", fill=0.75, seed=0,
         picks=[("N", 0.0002536451361307979)])
def test_w1_outline_is_inside_connected_and_reaches_every_door(w, d, complex, shape, fill, seed, picks):
    box = (-w / 2, -d / 2, w / 2, d / 2)
    doors = _doors(w, d, picks)
    o = draw_outline(box, doors, [], complex=complex, cell_size=CELL[complex], fill=fill,
                     shape=shape, rng=random.Random(seed), wobble=WOBBLE[complex])
    pts = np.array(o.verts)
    assert pts[:, 0].min() >= box[0] - 1e-3 and pts[:, 0].max() <= box[2] + 1e-3
    assert pts[:, 1].min() >= box[1] - 1e-3 and pts[:, 1].max() <= box[3] + 1e-3
    assert o.contains(np.array([[0.0, 0.0]]))[0], "the centre is floor"

    # Connected across shared edges.
    owners = {}
    for k, c in enumerate(o.cells):
        for a, b in zip(c, c[1:] + c[:1]):
            owners.setdefault((min(a, b), max(a, b)), []).append(k)
    seen, stack = {0}, [0]
    links = {k: set() for k in range(len(o.cells))}
    for own in owners.values():
        for a in own:
            links[a].update(own)
    while stack:
        for n in links[stack.pop()]:
            if n not in seen:
                seen.add(n)
                stack.append(n)
    assert len(seen) == len(o.cells), "one connected floor"

    # Every door's strip on its wall is floor, right across.
    planes = {"S": box[1], "N": box[3], "W": box[0], "E": box[2]}
    for side, c0, c1 in doors:
        at = np.linspace(c0 + 0.5, c1 - 0.5, 7)
        inset = 0.5 if side in "SW" else -0.5
        probe = (np.c_[at, np.full(7, planes[side] + inset)] if side in "NS"
                 else np.c_[np.full(7, planes[side] + inset), at])
        assert o.contains(probe).all(), (side, c0, c1)

    # A facet room is its middle polygon, whatever that holds; a shape that must read (S-433)
    # laid on its parts takes their floor, not the style's fill (the contract's own floor holds).
    if complex != "facet" and not shape_template(shape).reads:
        assert o.fill(box) >= fill - 0.12, "doors only add floor; wandering walls take a little"
    assert o.fill(box) >= 0.45
    assert len(o.wall_loops()) == 1, "one wall round one floor, no pinholes"
    for c in o.cells:
        assert _fans_sound(o.verts, c), "no Cell's fan folds over"


@settings(max_examples=scaled(25), deadline=None)
@given(w=BOX_SIDE, d=BOX_SIDE, complex=st.sampled_from(COMPLEXES), shape=st.sampled_from(SHAPES),
       seed=st.integers(0, 10 ** 6))
def test_w2_same_inputs_same_outline(w, d, complex, shape, seed):
    box = (-w / 2, -d / 2, w / 2, d / 2)
    kw = dict(complex=complex, cell_size=CELL[complex], fill=0.85, shape=shape, wobble=WOBBLE[complex])
    assert (draw_outline(box, [("E", -9.0, 9.0)], [], rng=random.Random(seed), **kw)
            == draw_outline(box, [("E", -9.0, 9.0)], [], rng=random.Random(seed), **kw))


@pytest.mark.parametrize("shape", ["cut", "blob"])
def test_rounded_shapes_lose_their_corners_first(shape):
    box = (-60.0, -60.0, 60.0, 60.0)
    o = draw_outline(box, [], [], complex="grid", cell_size=24.0, fill=0.8, shape=shape,
                     rng=random.Random(1))
    corners = np.array([[-55.0, -55.0], [55.0, 55.0], [-55.0, 55.0], [55.0, -55.0]])
    assert not o.contains(corners).any()


def test_a_cut_leaving_a_piece_with_no_area_keeps_the_walls_closed():
    """A Throat edge running through a Cell's corner left a zero-area piece (a hewn
    room, found drawing samples), whose edges read as walls and broke the loop."""
    box = (-60.0, -45.0, 60.0, 45.0)
    o = draw_outline(box, [("E", -20.0, -2.0), ("N", 15.0, 33.0)], [], complex="voronoi",
                     cell_size=48.0, relax=3, fill=0.85, shape="blob", rng=random.Random(13))
    assert o.wall_loops()


@pytest.mark.parametrize("complex", COMPLEXES)
def test_a_door_walls_floor_edge_is_the_box_side_to_the_bit(complex):
    """S-403-Req-1: a vertex on a Box side is that side, not its rounding to ``PLACES``. The
    corridor ends its floor on the side itself, so a rounded room edge left a gap of up to half
    a thousandth at the door, which the walk gate's line through a Transition could land in
    (ogre 9 corr_8: room edge -274.874, corridor -274.87433125278386, "no floor through the
    frame"). This Box is ogre 9 room_6's."""
    box = (-274.87433125278386, 144.33474597645096, -122.52703344416402, 220.50839488076087)
    doors = [("W", 170.0, 188.0), ("E", 160.0, 178.0), ("N", -230.0, -212.0), ("S", -180.0, -162.0)]
    o = draw_outline(box, doors, [], complex=complex, cell_size=CELL[complex], fill=0.8,
                     shape="blob", rng=random.Random(9), wobble=WOBBLE[complex])
    pts = np.array(o.verts)
    for axis, side in ((0, box[0]), (1, box[1]), (0, box[2]), (1, box[3])):
        near = np.abs(pts[:, axis] - side) < 1e-2
        assert near.any(), ("a door wall keeps vertices on its side", side)
        assert (pts[near, axis] == side).all(), (side, sorted(set(pts[near, axis].tolist())))

def _spec(complex, shape, seed, doors_at=(0.0,), width=100.0, depth=100.0, height=40.0):
    """Room a (shaped), with a corridor east to room b for each offset in ``doors_at``."""
    a = RoomSpec("a", 0.0, 0.0, width=width, depth=depth, height=height, open_walls=["E"])
    spec = ZoneSpec(name="o", zone_type="dungeon", safe_point=(0.0, 0.0, 1.0))
    spec.rooms = [a]
    for k, y in enumerate(doors_at):
        b = RoomSpec(f"b{k}", width / 2 + 150.0, y, width=100.0, depth=30.0, height=height,
                     open_walls=["W"])
        spec.rooms.append(b)
        spec.corridors.append(CorridorSpec(f"c{k}", width / 2, y, width / 2 + 100.0, y, width=18.0,
                                           height=height - 10.0, from_room="a", to_room=b.id))
    _ensure_materials(spec)
    box = (-width / 2, -depth / 2, width / 2, depth / 2)
    a.outline = draw_outline(box, room_doors(a, spec), [], complex=complex, cell_size=CELL[complex],
                             fill=0.8, shape=shape, rng=random.Random(seed), wobble=WOBBLE[complex])
    return spec


@pytest.mark.parametrize("complex", COMPLEXES)
@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("seed", [1, 2, 3])
def test_w5_w6_built_room_passes_the_gate(complex, shape, seed):
    """Closed apart from its doors, doors flush with the corridor, all walkable."""
    spec = _spec(complex, shape, seed, doors_at=(-25.0, 25.0))
    surf = build_walk_surface(build_mesh(spec).to_ter("o"), AGENT)
    v = check_outline(surf, spec.rooms[0], spec, AGENT)
    assert v.ok, v.reason
    from analyzer.traverse import corridor_continuity, flood_reachable, seed_face_for
    assert all(c.connected for c in corridor_continuity(surf, spec, AGENT))
    reached = flood_reachable(surf, seed_face_for(surf, spec.safe_point))
    assert any(surf.centroids[f, 0] > 100 for f in reached), "the far room is walked to"


@pytest.mark.parametrize("complex", COMPLEXES)
def test_faces_look_inward(complex):
    """Every wall's normal points at floor, every floor up, every ceiling down."""
    spec = _spec(complex, "blob", 4)
    mb = build_mesh(spec)
    room = spec.rooms[0]
    v = mb.vertices
    (x0, y0, z0), (x1, y1, z1) = room.bounds
    for p in mb.polygons:
        tri = [v[p.v1], v[p.v2], v[p.v3]]
        if max(t.x for t in tri) > x1 + 0.01:
            continue
        a, b, c = (np.array([t.x, t.y, t.z]) for t in tri)
        n = np.cross(b - a, c - a)
        assert np.dot(n, [tri[0].nx, tri[0].ny, tri[0].nz]) > 0, "winding matches the normal"


def _wall_faces(spec):
    mb = build_mesh(spec)
    (x0, y0, z0), (x1, y1, z1) = spec.rooms[0].bounds
    return mb, [p for p in mb.polygons
                if abs(mb.vertices[p.v1].nz) < 0.5
                and max(mb.vertices[i].x for i in (p.v1, p.v2, p.v3)) <= x1 + 0.01]


def test_median_edge_is_in_the_era_band():
    spec = _spec("voronoi", "blob", 5)
    mb, walls = _wall_faces(spec)
    edges = []
    for p in walls:
        pts = [np.array([mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z]) for i in (p.v1, p.v2, p.v3)]
        edges += [np.linalg.norm(pts[k] - pts[(k + 1) % 3]) for k in range(3)]
    assert 5.0 <= np.median(edges) <= EDGE_MAX + 1, np.median(edges)


def test_polygon_cap_holds_for_a_big_room():
    """The cap at a measured margin: the biggest human room, finest Cells, tallest."""
    spec = _spec("voronoi", "blob", 6, width=120.0, depth=120.0, height=60.0)
    assert len(build_mesh(spec).polygons) <= ROOM_POLYGON_CAP


@pytest.mark.parametrize("complex", COMPLEXES)
def test_w9_wall_texture_runs_on_round_a_bend(complex):
    """At each wall vertex the two walls meeting there agree on U (and on V)."""
    spec = _spec(complex, "blob", 7)
    mb, walls = _wall_faces(spec)
    seen = {}
    for p in walls:
        for i in (p.v1, p.v2, p.v3):
            v = mb.vertices[i]
            key = (round(v.x, 2), round(v.y, 2), round(v.z, 2))
            seen.setdefault(key, set()).add(round(v.u, 3))
    # The whole run joins except where a loop closes: one seam per loop.
    forked = sum(len(u) > 1 for u in seen.values())
    loops = len(spec.rooms[0].outline.wall_loops())
    rows = math.ceil(40.0 / 14.0)
    assert forked <= loops * (rows + 1), (forked, loops)


def test_a_slot_stays_floor_and_its_ceiling_stays_open():
    box = (-60.0, -60.0, 60.0, 60.0)
    slot = (30.0, -40.0, 50.0, -20.0)
    o = draw_outline(box, [], [slot], complex="voronoi", cell_size=30.0, fill=0.75, shape="blob",
                     rng=random.Random(8))
    probe = np.array([[31.0, -39.0], [49.0, -21.0], [40.0, -30.0]])
    assert o.contains(probe).all()
    assert slot in o.throats


def test_a_wandering_wall_stays_out_of_every_throat():
    """Step 9 found one on a rough room with doors N and S: an edge between two moved vertices
    cut across a Throat, a retry in a real build."""
    from generators.outline import _segment_enters
    box = (-60.0, -59.4, 60.0, 59.4)
    for seed in range(60):
        o = draw_outline(box, [("N", 4.0, 22.0), ("S", 4.0, 22.0)], [], complex="voronoi", cell_size=24.0, fill=0.72,
                         shape="ell", rng=random.Random(seed), wobble=7.8)
        for loop in o.wall_loops():
            pts = [o.verts[i] for i in loop]
            for a, b in zip(pts, pts[1:] + pts[:1]):
                for t in o.throats:
                    assert not _segment_enters(a, b, t, inset=0.5), (seed, a, b, t)


def test_a_pinhole_never_pulls_a_throat_corner_in():
    """Step 91: a cave+sunken_ruin pair zone (graph, moderate, 24 rooms, seed 11) welded away a
    sliver at a Throat's corner; the pinhole it left collapsed onto its first vertex, 0.58 u
    inside the Throat, and pulled the corner's wall in after it: "room_2: wall across throat".
    The check is the gate's own, off the plan's Outlines."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from analyzer.traverse import THROAT_CLEAR, _segment_hits_rect
    from generators.outline import _wall_edges
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 24, "verticality": "moderate",
                                   "layout": "graph", "decor": "none", "districts": True,
                                   "district_plan": ["cave", "sunken_ruin"]}, [])
    plan.name = "t"
    spec = plan_to_spec(plan, seed=11, warnings=[])
    for room in spec.rooms:
        o = room.outline
        if o is None:
            continue
        for t in o.throats:
            shrunk = (t[0] + THROAT_CLEAR, t[1] + THROAT_CLEAR, t[2] - THROAT_CLEAR, t[3] - THROAT_CLEAR)
            for a, b in _wall_edges(o.cells):
                p, q = np.array(o.verts[a], float), np.array(o.verts[b], float)
                assert not _segment_hits_rect(p, q, shrunk), (room.id, t, o.verts[a], o.verts[b])


# ---------------------------------------------------------------------------
# Slivers (zone-generator-cave task 6): two gate failures in the cave sweep
# ---------------------------------------------------------------------------

def test_a_sliver_of_shared_range_links_by_an_l_not_a_hairline():
    # A door's strip sharing 0.006 u of the Core's range drew a 0.006 u "straight" link
    # the gate couldn't walk ("no walkable path from the core to throat").
    from generators.outline import LINK_MIN, _link
    core = (-133.0, -70.1, -91.9, -22.103)
    stem = (-83.36, -22.109, -61.05, 9.4)
    rects = _link(stem, core, 31.5)
    assert rects and all(min(r[2] - r[0], r[3] - r[1]) >= LINK_MIN for r in rects), rects


def test_a_hairline_gap_to_the_core_is_touching():
    # Cave graph moderate 24 rooms s937463091 room_9 (winding control task 10): a stair
    # door's strip stopped 0.0022 u short of the Core and got a 0.0022 u wide link the
    # gate read as unreached ("no walkable path from the core to throat").
    from generators.outline import _link
    core = (-20.317493554609584, -181.63826028722718, 7.685465781917159, -152.15163259962287)
    stem = (7.6876852843122165, -203.7532310529304, 25.687685284312217, -157.89494644342503)
    assert _link(stem, core, 18.0) == []


def _spec_for(verticality, rooms, seed):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": rooms, "layout": "graph",
                                   "verticality": verticality, "dungeon_theme": "cave"}, [])
    plan.name = "sliver"
    return plan_to_spec(plan, seed=seed, warnings=[])


@pytest.mark.slow
def test_no_floor_hangs_off_the_core_by_a_sliver():
    # Growth reached a Cell through a 1.9 u edge, floor the gate called walled off. Every
    # pocket the Throats and Core don't reach through passable edges is now under the
    # gate's size. Seed from the cave gate sweep (graph, moderate, 21 rooms).
    from generators.outline import LINK_MIN, STRANDED_POCKET, _area
    spec = _spec_for("moderate", 21, 1978770946)
    o = next(r for r in spec.rooms if r.id == "room_14").outline
    owners = {}
    for k, c in enumerate(o.cells):
        for a, b in zip(c, c[1:] + c[:1]):
            owners.setdefault((min(a, b), max(a, b)), []).append(k)
    shared = {}
    for (a, b), own in owners.items():
        if len(own) == 2:
            shared[tuple(sorted(own))] = shared.get(tuple(sorted(own)), 0.0) + math.dist(o.verts[a], o.verts[b])
    wide = {k: set() for k in range(len(o.cells))}
    for (a, b), length in shared.items():
        if length >= LINK_MIN:
            wide[a].add(b)
            wide[b].add(a)
    forced = [o.core] + list(o.throats)
    cen = [np.mean([o.verts[i] for i in c], axis=0) for c in o.cells]
    seen = {k for k, (x, y) in enumerate(cen)
            if any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in forced)}
    stack = list(seen)
    while stack:
        for n in wide[stack.pop()]:
            if n not in seen:
                seen.add(n)
                stack.append(n)
    cut_off = sum(_area([o.verts[i] for i in c]) for k, c in enumerate(o.cells) if k not in seen)
    assert cut_off < STRANDED_POCKET, cut_off

@pytest.mark.parametrize("seed", [335, 1443])
def test_a_wander_never_closes_a_way_growth_left_open(seed, monkeypatch):
    """District races task 10 (seed 1309416488, room_16, "floor walled off"): growth joined a
    Cell by a 7.4 u neck, then the wall wander moved both sides in to 5.7 u, under PASS_MIN,
    and the gate's body couldn't pass. The wander now backs off rather than close a way that
    was open. Seeds 54 and 275 pinched the same room's box at full wander (54 was 163 until
    step 39 task 2: its fingers left out, 163's full wander pinches nothing; 275 was 283 until
    S-355: the door's Cells join whole, and 283's full wander pinches nothing; 277 was 275 until
    S-385: a corner's cut adds a Cell, which moves the draws after it; 335 was 277 until S-433:
    the wander folds no Cell, and 277's full wander pinches nothing; 1443 was 54 until a
    hair-thin wall notch was closed, which left 54's full wander pinching nothing: the first seed
    from 0 whose wander backs off for a pinch)."""
    import generators.outline as O
    calls = []
    real = O._wander

    def wander(verts, cells, keep, wobble, rng, *rest):
        out = real(verts, cells, keep, wobble, rng, *rest)
        calls.append((list(verts), out, cells))
        return out
    monkeypatch.setattr(O, "_wander", wander)
    box = (-281.09, 326.38, -205.40, 396.10)
    draw_outline(box, [("N", -225.40, -207.40)], [], complex="voronoi", cell_size=24.0,
                 shape="ell", fill=0.721, wobble=7.15, rng=random.Random(seed))
    before, after, cells = calls[-1]
    assert len(calls) > 1, "full wander pinches nothing here: re-pin"
    assert not O._pinches(before, after, cells)


@pytest.mark.slow
@settings(max_examples=scaled(40), deadline=None)
@given(w=BOX_SIDE, d=BOX_SIDE, shape=st.sampled_from(SHAPES), seed=st.integers(0, 10 ** 6),
       picks=st.lists(st.tuples(st.sampled_from("NSEW"), st.floats(0.0, 1.0)), max_size=4))
def test_no_finger_of_floor_no_body_fits_in(w, d, shape, seed, picks):
    """Step 39 task 2: a rough (Voronoi) Outline keeps no dead-end finger of floor under
    ``LINK_MIN`` wide, nor a wall corner sharper than ``SPIKE_ANGLE`` it could cut: one
    more pass of either changes nothing. Step 79 task 1: nor a finger the shave could cut.
    Cells at a rough room's scale (8 u)."""
    box = (-w / 2, -d / 2, w / 2, d / 2)
    doors = _doors(w, d, picks)
    o = draw_outline(box, doors, [], complex="voronoi", cell_size=8.0, fill=0.75,
                     shape=shape, rng=random.Random(seed), wobble=3.0)
    keep = [o.core] + list(o.throats)
    assert _drop_final_fingers(o.verts, o.cells, keep) == o.cells
    verts, cells = _blunt_spikes(o.verts, o.cells, keep)
    assert (verts, cells) == (o.verts, o.cells)
    verts, cells = _shave_fingers(o.verts, o.cells, keep)
    assert (verts, cells) == (o.verts, o.cells)


@pytest.mark.parametrize("n, verticality, seed", [(30, "moderate", 142), (20, "dramatic", 175)])
def test_no_zero_area_cell_adds_a_depth_band(n, verticality, seed):
    """P-4-4 (step 78 task 2): ``_weld`` kept a thin piece whose tip lay within ``SNAP`` of its
    own base, and taking the tip into the base left a Cell with no area, (a, c, b, c). The mesh
    fanned it into two facing triangles, one at the ceiling read as floor: a depth band too
    many. Those two dungeons had 4 bands on 3 Levels; the piece is dropped, as a cut's piece
    with no area is."""
    from tests.test_corridor_clearance import _bands, _bands_ok, _level_count, _plan_spec
    spec = _plan_spec("dungeon", n, verticality, seed)
    bands = _bands(spec)
    assert _bands_ok(spec, bands), f"{len(bands)} depth bands, {_level_count(spec)} Levels"


@pytest.mark.parametrize("complex", COMPLEXES)
@pytest.mark.parametrize("npts", [40, 900, 6000])
def test_contains_is_each_cells_fan(complex, npts):
    """Step 204: ``Outline.contains`` (Cells in a corner cycle, pairs by box columns, small
    and big runs tested two ways) is each Cell's own ``_in_fan`` over the point, any of them,
    for points on and a hair off the corners and a NaN point (on no floor)."""
    rng = np.random.default_rng(204 + npts)
    o = draw_outline((-80.0, -60.0, 80.0, 60.0), [("N", -9.0, 9.0)], [], complex=complex,
                     cell_size=CELL[complex], fill=0.8, shape="blob", rng=random.Random(npts),
                     wobble=WOBBLE[complex])
    v = np.asarray(o.verts)
    pts = rng.uniform((-84.0, -64.0), (84.0, 64.0), (npts, 2))
    k = npts // 4
    pts[:k] = v[rng.integers(0, len(v), k)] + rng.choice([0.0, 1e-7, -1e-7, 2e-6], (k, 2))
    pts[k] = np.nan
    want = np.zeros(npts, bool)
    for cell in o.cells:
        want |= _in_fan(v[cell], pts)
    want[k] = False
    assert np.array_equal(o.contains(pts), want)


def test_contains_many_is_each_outlines_contains():
    """Step 215: ``contains_many`` over several Outlines of different corner counts (one
    with no Cells, one with no points, NaN points, big and small point sets) answers each
    as each of its Cells' own ``_in_fan`` does: a point is tested only against its own
    Outline's Cells."""
    rng = np.random.default_rng(215)
    outs, pts = [], []
    for i, (complex, npts) in enumerate([(c, n) for c in COMPLEXES for n in (0, 40, 2000)]):
        x0 = (i % 3) * 60.0          # Boxes overlap, so a box pairs other Outlines' points
        o = draw_outline((x0 - 80.0, -60.0, x0 + 80.0, 60.0), [("N", x0 - 9.0, x0 + 9.0)], [],
                         complex=complex, cell_size=CELL[complex], fill=0.8, shape="blob",
                         rng=random.Random(i), wobble=WOBBLE[complex])
        v = np.asarray(o.verts)
        p = rng.uniform((x0 - 84.0, -64.0), (x0 + 84.0, 64.0), (npts, 2))
        k = npts // 4
        p[:k] = v[rng.integers(0, len(v), k)] + rng.choice([0.0, 1e-7, -1e-7, 2e-6], (k, 2))
        if npts:
            p[k] = np.nan
        outs.append(o)
        pts.append(p)
    outs.append(Outline(verts=[], cells=[], core=(0.0, 0.0, 0.0, 0.0)))
    pts.append(rng.uniform(-10.0, 10.0, (5, 2)))
    got = contains_many(outs, pts)
    assert len(got) == len(outs)
    for o, p, g in zip(outs, pts, got):
        want = np.zeros(len(p), bool)
        v = np.asarray(o.verts)
        for cell in o.cells:
            want |= _in_fan(v[cell], p)
        want &= np.isfinite(p).all(axis=1)
        assert g.dtype == bool and np.array_equal(g, want)


@pytest.mark.parametrize("complex", COMPLEXES)
def test_contains_grid_is_contains(complex):
    """Step 230: ``Outline.contains_grid`` (row spans, ``contains`` only a hair off an edge)
    answers ``contains`` on every point of a grid: the gate's 2u grid, a grid through every
    corner's x and y and one nudged off them, unsorted, empty and one-point grids."""
    rng = np.random.default_rng(230)
    o = draw_outline((-80.0, -60.0, 80.0, 60.0), [("N", -9.0, 9.0)], [], complex=complex,
                     cell_size=CELL[complex], fill=0.8, shape="blob", rng=random.Random(230),
                     wobble=WOBBLE[complex])
    v = np.asarray(o.verts)
    vx, vy = np.unique(v[:, 0]), np.unique(v[:, 1])
    xs, ys = np.arange(-79.0, 80.0, 2.0), np.arange(-59.0, 60.0, 2.0)
    nudge = [0.0, 1e-7, -1e-7, 2e-6, -1e-4]
    for gx, gy in [(xs, ys), (vx, vy), (np.r_[xs, vx], np.r_[ys, vy]),
                   (vx + rng.choice(nudge, len(vx)), vy + rng.choice(nudge, len(vy))),
                   (rng.permutation(xs), ys[::-1]), (xs[:0], ys), (np.r_[0.0], np.r_[0.0])]:
        want = o.contains(np.c_[np.repeat(gx, len(gy)), np.tile(gy, len(gx))])
        got = o.contains_grid(gx, gy)
        assert got.dtype == bool and got.shape == (len(gx), len(gy))
        assert np.array_equal(got.ravel(), want)


def _strip_depths(o, box, door, step=1.0):
    """Depths (u) from a door's wall, to half the Box, at which the floor round the door's
    middle is no wider than the door (+1 u): a door-wide strip there."""
    x0, y0, x1, y1 = box
    side, c0, c1 = door
    along = np.arange((x0 if side in "NS" else y0) + 0.05, (x1 if side in "NS" else y1) - 0.05, 0.25)
    k = int(np.argmin(np.abs(along - (c0 + c1) / 2)))
    half = ((y1 - y0) if side in "NS" else (x1 - x0)) / 2
    out = []
    for d in np.arange(step, half, step):
        at = {"N": y1 - d, "S": y0 + d, "E": x1 - d, "W": x0 + d}[side]
        pts = np.c_[along, np.full_like(along, at)] if side in "NS" else np.c_[np.full_like(along, at), along]
        inside = o.contains(pts)
        if not inside[k]:
            out.append(float(d))
            continue
        lo, hi = k, k
        while lo > 0 and inside[lo - 1]:
            lo -= 1
        while hi < len(along) - 1 and inside[hi + 1]:
            hi += 1
        if along[hi] - along[lo] <= c1 - c0 + 1.0:
            out.append(float(d))
    return out


def _lip_beside(o, box, door) -> bool:
    """Does the wall step in beside the door: floor 2.5 u in but none 0.5 u in, along 4 u or
    more of the wall within 22 u of either end (step 355's sweep's lip)?"""
    x0, y0, x1, y1 = box
    side, c0, c1 = door
    lo, hi = (x0, x1) if side in "NS" else (y0, y1)
    at = {"N": (y1, -1), "S": (y0, 1), "E": (x1, -1), "W": (x0, 1)}[side]
    for a0, a1 in ((c0 - 22, c0 - 0.5), (c1 + 0.5, c1 + 22)):
        along = np.arange(max(a0, lo + 0.5), min(a1, hi - 0.5), 0.5)

        def pts(depth):
            off = np.full_like(along, at[0] + at[1] * depth)
            return np.c_[along, off] if side in "NS" else np.c_[off, along]
        lip = (o.contains(pts(2.5)) & ~o.contains(pts(0.5))).astype(int)
        if (np.convolve(lip, np.ones(8, int), "valid") == 8).any():
            return True
    return False


@pytest.mark.parametrize("complex", COMPLEXES)
@pytest.mark.parametrize("shape", SHAPES)
def test_a_door_meets_the_rooms_wall(complex, shape):
    """S-355-Req-1 (the user at 350.2: "one still has the problem with the thin giant strip
    connecting room 1 and room 11"; a breach's first, S-350-Req-1): every door, even one near
    a Box's corner where the room's floor need not reach, meets the room's own wall. No depth
    from the wall to half the Box has a door-wide strip of floor round it, and the floor
    stands along the wall past each of its ends, so the wall there stays on the door's plane."""
    from generators.outline import DOOR_COLLAR
    box = (-160.0, -110.0, 160.0, 110.0)
    doors = [("N", 110.0, 128.0), ("W", -95.0, -77.0), ("E", 20.0, 38.0)]
    for seed in range(8):
        o = draw_outline(box, doors, [], complex=complex, cell_size=CELL[complex], fill=0.7, shape=shape,
                         rng=random.Random(seed), wobble=WOBBLE[complex])
        for door in doors:
            assert not _strip_depths(o, box, door), (seed, door)
            side, c0, c1 = door
            for a in (c0 - DOOR_COLLAR + 0.5, c1 + DOOR_COLLAR - 0.5):
                at = {"N": (a, 109.5), "S": (a, -109.5), "E": (159.5, a), "W": (-159.5, a)}[side]
                assert o.contains(np.array([at])).all(), (seed, door, at)


@pytest.mark.parametrize("box, doors", [
    # 2001 raced room_6: a 92 by 103 blob, doors on three sides
    ((810.01, 161.11, 901.66, 263.94), [("E", 200.5, 218.5), ("N", 843.7, 861.7), ("S", 846.8, 864.8)]),
    # 2001 raced room_8: a 91 by 61 blob, doors near the corners
    ((951.9, 179.0, 1042.51, 239.91), [("N", 953.9, 971.9), ("S", 967.1, 985.1), ("W", 200.5, 218.5)])])
@pytest.mark.parametrize("shape", SHAPES)
def test_a_wandering_wall_leaves_a_door_straight(box, doors, shape):
    """S-386-Req-1, S-388-Req-1: a wall that wanders leaves a door straight and steps in
    nowhere beside it, a lip (116 of step 355's 1066 doors after step 385; these rooms' among
    them), and wanders again soon after: held 18 u past each end of the door (step 386), walls
    by corridors read boxy (the user, 386: "they look too boxy on walls that connect to
    corridors")."""
    runs = []
    for seed in range(8):
        o = draw_outline(box, doors, [], complex="voronoi", cell_size=24.0, fill=0.75, shape=shape,
                         rng=random.Random(seed), wobble=WOBBLE["voronoi"])
        for door in doors:
            assert not _lip_beside(o, box, door), (seed, door)
            runs += _straight_runs(o, box, door)
    # The mean straight run past a door's end, by room and shape: 18.7 to 26.1 u at step 386
    # (12.5 to 14.5 before it, with the lips), 14.1 to 17.5 u after step 388.
    assert np.mean(runs) < 18.0, np.mean(runs)


def _straight_runs(o, box, door) -> list:
    """How far (u) the wall stays on the door's plane past each end of the door (floor 0.5 u
    in), where the Box's side runs on 30 u or more."""
    x0, y0, x1, y1 = box
    side, c0, c1 = door
    lo, hi = (x0, x1) if side in "NS" else (y0, y1)
    at = {"N": (y1, -1), "S": (y0, 1), "E": (x1, -1), "W": (x0, 1)}[side]
    out = []
    for sign, start, stop in ((-1, c0, lo), (1, c1, hi)):
        along = np.arange(start + sign * 0.25, stop - sign * 0.25, sign * 0.25)
        if len(along) * 0.25 <= 30:
            continue
        off = np.full_like(along, at[0] + at[1] * 0.5)
        on = o.contains(np.c_[along, off] if side in "NS" else np.c_[off, along])
        out.append((int(np.argmin(on)) if not on.all() else len(on)) * 0.25)
    return out


@pytest.mark.parametrize("complex", ["voronoi", "grid"])
def test_a_core_side_a_hair_off_a_doors_jamb_lies_on_it(complex):
    """S-388-Req-2: the Core's side under ``SLIVER`` off a door's jamb moves onto it, so the
    two lines cut no hairline Cell between them. Lava seed 1 room_4's Core stood 0.046 u past
    its S door's jamb; a pool's rim crossed that Cell's near-parallel edges a hair apart and
    left two floor corners 0.00002 u apart (``test_lava_pools``' corner weld)."""
    from generators.outline import _width
    box = (100.24252485487688, 77.33848088890419, 156.44252485487686, 161.6384808889042)
    jamb = 139.53646890771725
    for seed in range(4):
        o = draw_outline(box, [("S", jamb - 18.0, jamb)], [], complex=complex, cell_size=24.0,
                         fill=0.75, shape="blob", rng=random.Random(seed), wobble=WOBBLE[complex])
        assert o.core[2] == jamb
        assert min(_width([o.verts[i] for i in c]) for c in o.cells) > 0.1, seed


@pytest.mark.parametrize("box, doors", [
    # 2002 raced room_11: a 52 by 76 hewn blob, its E door's corner cut slanting in at 26 degrees
    ((-284.26, 145.26, -232.21, 220.87), [("E", 174.1, 192.1), ("N", -267.2, -249.2)]),
    # 2006 raced room_11: an 80 by 48 hewn cut, doors on three sides
    ((-367.32, -239.07, -287.19, -191.07), [("E", -224.1, -206.1), ("N", -336.2, -318.2),
                                            ("S", -365.3, -347.3)])])
@pytest.mark.parametrize("shape", SHAPES)
def test_a_hewn_corner_turns_off_a_door_at_45_degrees(box, doors, shape):
    """S-387-Req-1: a hewn (facet) room's corner cut that reaches a door's run along its wall
    turns off that wall at 45 degrees or more, so no lip stands beside the door. Slanting off
    it at the cut's own shallow angle, the wall stood a body's width in beside the collar (13
    of step 355's 1066 doors after step 386, all hewn; these rooms' among them)."""
    for seed in range(8):
        o = draw_outline(box, doors, [], complex="facet", cell_size=0.0, fill=0.7, shape=shape,
                         rng=random.Random(seed), wobble=0.0)
        for door in doors:
            assert not _lip_beside(o, box, door), (seed, door)


@pytest.mark.parametrize("box, doors, cell", [
    # graph seed 2's room: two doors in a 2 by 3 grid's middle row (fill 0.88)
    ((-46.2, -49.6, 2.2, 24.4), [("E", -21.6, -3.6), ("W", -21.6, -3.6)], 24.0),
    # 2009 dramatic room_1: six doors round a 3 by 3 grid
    ((-301.7, -70.3, -78.3, 153.1), [("E", -68.3, -50.3), ("E", 8.4, 74.4), ("N", -98.3, -80.3),
                                     ("S", -299.7, -233.7), ("W", -17.9, 0.1), ("W", 8.4, 74.4)], 88.0)])
@pytest.mark.parametrize("shape", SHAPES)
def test_a_grid_room_keeps_its_notches_by_its_doors(box, doors, cell, shape):
    """S-383-Req-1: a grid room whose doors' floor reaches every corner Cell keeps its corner
    notches, stopped short of the doors' floor, and still has no door-wide strip at any door.
    Taken whole by the doors' collars and Throats, the corner triangles left these rooms a
    plain Box (32 of step 355's 490 shaped rooms)."""
    for seed in range(8):
        o = draw_outline(box, doors, [], complex="grid", cell_size=cell, fill=0.86, shape=shape,
                         rng=random.Random(seed), wobble=0.0)
        assert o.fill(box) < 0.99, (seed, o.fill(box))
        for door in doors:
            assert not _strip_depths(o, box, door), (seed, door)


@pytest.mark.parametrize("box, doors", [
    # raced 2010 room_5: a 48 by 83 blob, a door at the middle of each side
    ((-243.97, 284.71, -195.83, 367.46), [("E", 317.09, 335.09), ("N", -228.9, -210.9),
                                          ("S", -228.9, -210.9), ("W", 317.09, 335.09)]),
    # graph 39 room_2: a 55 by 52 blob, the same
    ((-45.73, 203.45, 9.56, 255.89), [("E", 220.67, 238.67), ("N", -27.09, -9.09),
                                      ("S", -27.09, -9.09), ("W", 220.67, 238.67)])])
@pytest.mark.parametrize("shape", SHAPES)
def test_a_voronoi_room_keeps_its_shape_by_its_doors(box, doors, shape):
    """S-385-Req-1: a voronoi room whose doors' floor reaches every corner Cell keeps its
    corners cut, stopped short of the doors' floor, with no door-wide strip at any door and no
    lip beside one. Taken whole by the doors' collars, the corner Cells left these rooms a plain
    Box (2 of step 355's 490 shaped rooms)."""
    for seed in range(8):
        o = draw_outline(box, doors, [], complex="voronoi", cell_size=24.0, fill=0.75, shape=shape,
                         rng=random.Random(seed), wobble=8.45)
        assert o.fill(box) < 0.99, (seed, o.fill(box))
        for door in doors:
            assert not _strip_depths(o, box, door), (seed, door)
            assert not _lip_beside(o, box, door), (seed, door)


@pytest.mark.parametrize("shape", SHAPES)
def test_a_door_by_a_corner_adds_no_lip(shape):
    """S-355-Req-1 (the user at 350.2: "a connection shouldn't modify the box shape of a
    room"): a door 2 u in from a Box's corner (2009 dramatic room_1's S door) leaves no
    sliver of wall between its floor and the Box's side, so the side wall doesn't step in
    by 2 u past the next door along it (it did, before S-355)."""
    box = (-110.0, -110.0, 110.0, 110.0)
    doors = [("S", -108.0, -42.0), ("W", -40.0, -22.0), ("W", -10.0, 56.0), ("N", 70.0, 108.0)]
    for seed in range(8):
        o = draw_outline(box, doors, [], complex="grid", cell_size=74.0, fill=0.88, shape=shape,
                         rng=random.Random(seed), wobble=0.0)
        along = np.arange(-109.0, 109.0, 0.5)
        for at_side, near in (("W", -109.5), ("E", 109.5)):
            edge = o.contains(np.c_[np.full_like(along, near), along])
            inner = o.contains(np.c_[np.full_like(along, near - np.sign(near) * 2.5), along])
            # A sliver: floor 2.5 u in but none 0.5 u in, along 4 u or more of the wall (a
            # corner cut at 45 degrees passes in under 2 u).
            sliver = np.convolve((inner & ~edge).astype(int), np.ones(8, int), "valid") == 8
            assert not sliver.any(), (seed, at_side, along[:len(sliver)][sliver][:4])


def test_a_doors_floor_is_the_contracts_narrow():
    """S-399-Req-1: the floor a door opens onto (``DOOR_CLEAR_SHARE`` of its width, a corridor's)
    is the contract's ``narrow``, the corridor's 3 H and 1 H more, read on its H / 6 grid."""
    from generators import outline as O
    from generators.outline_contract import CLEAR_H, NARROW_RES_H
    from generators.semantics import CORRIDOR_WIDTH_H
    assert O.DOOR_CLEAR_SHARE * CORRIDOR_WIDTH_H == pytest.approx(CORRIDOR_WIDTH_H + CLEAR_H)
    assert O.DOOR_CLEAR_RES * (CORRIDOR_WIDTH_H + CLEAR_H) == pytest.approx(NARROW_RES_H)


def test_a_door_end_keeps_its_place_in_the_weld():
    """S-411: a hewn tee's stem corner 0.002 u off a door's end welded to the corner, so the
    floor's vertex and the door's jamb rounded to either side of a hundredth: an open seam
    (warren seed 6's huge hub). A cluster holding a door's end takes the door's end."""
    from generators.outline import _weld
    end = (-128.89372, 382.40197)
    polys = [[(-146.89560, 382.40197), (-128.89560, 382.40197), (-128.89560, 400.0)],
             [(-128.89560, 400.0), end, (-119.346, 382.40197)]]
    verts, _ = _weld(polys)
    assert (-128.894, 382.402) not in verts          # the template's corner won
    verts, _ = _weld(polys, [end])
    assert (-128.894, 382.402) in verts and (-128.896, 382.402) not in verts


def test_a_throat_corner_keeps_its_place_in_the_weld():
    """S-411: kobold seed 44's room_8. A voronoi Cell's corner 0.0097 u off the W Throat's
    corner took the weld cluster's place, so the sliver between the Throat's line and the Cell
    dropped as a piece with no area and left a slit of wall into the S Throat ("wall across
    throat"). ``draw_outline`` keeps the Core's and Throats' corners: the cluster takes the
    corner, and the pieces meet on it."""
    from generators.outline import Outline, _weld
    corner = (3.76104, 301.1)
    polys = [[(3.7513, 301.1), (3.76104, 301.1273), (3.76104, 303.834), (-3.941, 303.834), (-3.941, 301.1)],
             [(-3.941, 294.0908), (1.2469, 294.0908), (3.7513, 301.1), (-3.941, 301.1)],
             [corner, (3.76104, 301.1273), (3.7513, 301.1)],
             [(3.76104, 294.0908), (4.761, 294.0908), (4.761, 303.834), (3.76104, 303.834),
              (3.76104, 301.1273)],
             [(1.2469, 294.0908), (3.76104, 294.0908), corner, (3.7513, 301.1)]]
    verts, cells = _weld(polys, [corner])
    assert (3.761, 301.1) in verts and (3.751, 301.1) not in verts
    loops = Outline(verts=verts, cells=cells, core=(0, 0, 0, 0)).wall_loops()
    assert len(loops) == 1
    # No wall edge runs up from the Box's side into the floor (the slit's two sides).
    wall = [(verts[a], verts[b]) for loop in loops for a, b in zip(loop, loop[1:] + loop[:1])]
    assert not any(min(p[1], q[1]) < 300 < max(p[1], q[1]) and 1.3 < p[0] < 4.7 for p, q in wall)

def test_a_throat_side_a_hair_off_a_doors_end_lies_on_it():
    """Step 415 (gnoll seed 73's room_0): the W door's Throat ended 0.01005 u from the S door's
    end, a hair past ``SNAP``, so the two stayed two vertices and the sliver Cell between left
    an open seam in the wall. A Throat's side that near a door's end moves onto it."""
    from generators.outline import THROAT_SNAP, _snap_to_doors
    doors = [("E", -2.4504076283099057, 15.549592371690094), ("N", -31.922071418528134, -13.922071418528134),
             ("S", -19.865, 4.709), ("W", -25.079, -0.8730000000000002)]
    west = (-35.5040480897044, -25.079, 4.698951910295604, -0.8730000000000002)
    south = (-19.865, -35.60040762830991, 4.709, 18.836592371690095)
    got = _snap_to_doors([west, south], doors)
    assert got[0][2] == 4.709 and got[1] == south
    far = (-35.5, -25.079, 4.709 - 2 * THROAT_SNAP, -0.8730000000000002)     # clearly its own: kept
    assert _snap_to_doors([far], doors) == [far]


def test_two_doors_a_hair_apart_in_facing_walls_keep_their_own_ends():
    """S-489: a S and a N door's ends 0.0138 u apart are each near enough to the other's for the
    snap to move them, and they changed places, each Throat on the other door's line."""
    from generators.outline import _snap_to_doors
    doors = [("N", -8.9862, 9.0138), ("S", -9.0, 9.0)]
    south = (-9.0, -30.0, 9.0, 0.0)
    north = (-8.9862, 0.0, 9.0138, 30.0)
    assert _snap_to_doors([south, north], doors) == [south, north]


def _walled_doorways(spec):
    """(room, side, edge, doorway) of each edge of a room's wall that lies in a doorway but not
    wholly, to the 0.01 u the wall builder opens an edge by."""
    from generators.geometry import _merge_openings
    from generators.shapes.doors import _door_openings

    found = []
    for room in spec.rooms:
        if room.outline is None:
            continue
        (x0, y0, _z0), (x1, y1, _z1) = room.bounds
        doors = _door_openings(room, spec)
        verts = room.outline.verts
        for side, axis, plane, extent in (("S", 1, y0, (x0, x1)), ("N", 1, y1, (x0, x1)),
                                          ("W", 0, x0, (y0, y1)), ("E", 0, x1, (y0, y1))):
            for c0, c1, _top in _merge_openings(doors.get(side, []), *extent):
                for loop in room.outline.wall_loops():
                    for i, j in zip(loop, loop[1:] + loop[:1]):
                        a, b = verts[i], verts[j]
                        if abs(a[axis] - plane) > 0.01 or abs(b[axis] - plane) > 0.01:
                            continue
                        lo, hi = sorted((a[1 - axis], b[1 - axis]))
                        in_doorway = min(hi, c1) - max(lo, c0) > 0.5
                        if in_doorway and not (lo >= c0 - 0.01 and hi <= c1 + 0.01):
                            found.append((room.id, side, (lo, hi), (c0, c1)))
    return found


@pytest.mark.parametrize("theme,rooms,verticality,seed", [
    ("mine_delve", 20, "flat", 1765348383),     # room_1: two doors' lines changed places
    ("sunken_ruin", 16, "moderate", 5),         # room_1: a notch kept the corner past the door
    ("cave", 16, "moderate", 22),               # room_4: the same
])
def test_no_piece_of_a_rooms_wall_stands_in_its_doorway(theme, rooms, verticality, seed):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan

    plan = ZonePlan.from_controls(dict(zone_type="dungeon", layout="graph", dungeon_theme=theme,
                                       rooms=rooms, verticality=verticality))
    assert not _walled_doorways(plan_to_spec(plan, seed=seed))
