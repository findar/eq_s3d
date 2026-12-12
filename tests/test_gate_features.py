"""Room layouts task 2 (Requirement 2; design F1): the gate judges Features before any generator
places one. The walk surface can't see a solid on an unbroken floor, so the gate reads walls
from the mesh. Rooms and solids here are built by hand, so each break is the one named.
"""

import json

import numpy as np

import analyzer.traverse as T
from analyzer.traverse import AgentModel, build_walk_surface, check_features, outline_checks
from generators.room_features import POI, Feature
from generators.geometry import MeshBuilder, _ensure_materials
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec

AGENT = AgentModel()
H = 40.0


def _spec(features=(), pois=(), doors=("E", "W")):
    a = RoomSpec("a", 0.0, 0.0, width=100.0, depth=60.0, height=H, open_walls=list(doors),
                 features=list(features), pois=list(pois))
    rooms, cors = [a], []
    for side, sign in (("E", 1), ("W", -1)):
        if side in doors:
            b = RoomSpec(f"b{side}", sign * 200.0, 0.0, width=100.0, depth=60.0, height=H,
                         open_walls=["W" if side == "E" else "E"])
            rooms.append(b)
            cors.append(CorridorSpec(f"c{side}", sign * 50.0, 0.0, sign * 150.0, 0.0, width=18.0, height=30.0,
                                     from_room="a", to_room=b.id))
    spec = ZoneSpec(name="f", zone_type="dungeon", safe_point=(0.0, 0.0, 1.0))
    spec.rooms, spec.corridors = rooms, cors
    _ensure_materials(spec)
    return spec


def _solid(mb, mat, x0, y0, x1, y1, top=H):
    """A closed block by hand."""
    for a, b, n in (((x0, y0), (x1, y0), (0, -1, 0)), ((x1, y0), (x1, y1), (1, 0, 0)),
                    ((x1, y1), (x0, y1), (0, 1, 0)), ((x0, y1), (x0, y0), (-1, 0, 0))):
        mb.add_quad((*b, 0), (*b, top), (*a, top), (*a, 0), normal=n, material=mat)
    mb.add_quad((x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top), normal=(0, 0, 1), material=mat)


def _verdict(spec, solids=(), extra=None):
    mb = MeshBuilder()
    held, spec.rooms[0].features = spec.rooms[0].features, []    # these solids are by hand
    for r in spec.rooms:
        mb.add_room(r, spec)
    spec.rooms[0].features = held
    for c in spec.corridors:
        mb.add_corridor(c, spec)
    mat = mb.material_id(spec.materials[spec.rooms[0].wall_material])
    for s in solids:
        _solid(mb, mat, *s)
    if extra:
        extra(mb, mat)
    surf = build_walk_surface(mb.to_ter("f"), AGENT)
    return check_features(surf, spec.rooms[0], spec, AGENT)


PILLAR = Feature("pillar", [(10.0, 10.0), (14.0, 10.0), (14.0, 14.0), (10.0, 14.0)])


def test_a_room_with_a_pillar_clear_of_the_way_passes():
    v = _verdict(_spec([PILLAR]), solids=[(10.0, 10.0, 14.0, 14.0)])
    assert v.ok, v.reason


def test_a_wall_of_solids_between_two_doors_fails():
    v = _verdict(_spec([PILLAR]), solids=[(-2.0, -30.0, 2.0, 30.0)])
    assert not v.ok and "are cut off from each other" in v.reason, v.reason


def test_a_gap_a_player_cannot_fit_through_fails():
    """Two solids 3 u apart: the floor's unbroken, and a walk surface would pass it."""
    v = _verdict(_spec([PILLAR]), solids=[(-2.0, -30.0, 2.0, -1.5), (-2.0, 1.5, 2.0, 30.0)])
    assert not v.ok and "are cut off from each other" in v.reason, v.reason


def test_a_gap_a_player_fits_through_passes():
    v = _verdict(_spec([PILLAR]), solids=[(-2.0, -30.0, 2.0, -6.0), (-2.0, 6.0, 2.0, 30.0)])
    assert v.ok, v.reason


def test_a_solid_on_a_door_blocks_it():
    v = _verdict(_spec([PILLAR]), solids=[(35.0, -14.0, 50.0, 14.0)])
    assert not v.ok and "E -9.0..9.0" in v.reason, v.reason


def test_floor_walled_off_from_the_doors_fails():
    v = _verdict(_spec([PILLAR]), solids=[(-30.0, 8.0, 30.0, 12.0), (-30.0, 8.0, -26.0, 30.0), (26.0, 8.0, 30.0, 30.0)])
    assert not v.ok and v.reason.startswith("floor walled off"), v.reason


def _neck(gap):
    """Two solids meeting corner to corner across a diagonal neck ``gap`` u wide, shutting the
    room's north-east corner off from the doors but for it (step 97)."""
    g = gap / 2 ** 0.5
    return [(10.0, 20.0, 14.0, 30.0), (14.0 + g, 16.0 - g, 50.0, 20.0 - g)]


def test_a_diagonal_neck_a_body_fits_through_joins():
    """6.1 u, as on step 91's pocket: the cells either side of it meet only corner to corner."""
    v = _verdict(_spec([PILLAR]), solids=_neck(6.1))
    assert v.ok, v.reason


def test_a_diagonal_neck_under_a_body_stays_walled_off():
    v = _verdict(_spec([PILLAR]), solids=_neck(3.5))
    assert not v.ok and v.reason.startswith("floor walled off"), v.reason


def test_step_91s_pocket_joins_across_its_diagonal_neck():
    """P-2-6's old s313486578 layout (cave_first:sunken_ruin graph moderate 24, from 151f63a1)
    redressed with master's walls and Features read "room_10: floor walled off at (665.1, 11.1)":
    the neck to that pocket is 6.1 u wide, diagonal to the 2 u grid. The fixture is room_10, its
    corridors' rooms and the mesh in its Box."""
    from pathlib import Path

    import numpy as np
    from scipy.ndimage import label

    from core.ter import Polygon, TerFile, Vertex
    d = json.loads((Path(__file__).parent / "fixtures" / "walled_off_neck.json").read_text())
    spec = ZoneSpec.from_dict(d["spec"])
    ter = TerFile(name="neck")
    ter.vertices = [Vertex(*p) for p in d["verts"]]
    ter.polygons = [Polygon(*f, flags=fl) for f, fl in zip(d["faces"], d["flags"])]
    surf = build_walk_surface(ter, AGENT)
    room = next(r for r in spec.rooms if r.id == "room_10")
    _xs, _ys, free, _over, corner = T._free_cells(surf, room, AGENT)
    assert label(free)[1] > int(T._label_free(free, corner).max()), "no diagonal neck left to read"
    v = check_features(surf, room, spec, AGENT)
    assert v.ok, v.reason


DAIS =Feature("dais", [(-20.0, 10.0), (20.0, 10.0), (20.0, 26.0), (-20.0, 26.0)], height=8.0, steps_side="S")


def test_a_dais_with_no_way_up_fails():
    v = _verdict(_spec([DAIS]), solids=[(-20.0, 10.0, 20.0, 26.0, 8.0)])
    assert not v.ok and v.reason == "dais 0 can't be walked onto", v.reason


def _steps(mb, mat):
    """Risers of 2 u up the dais's south side, each tread welded onto nothing: seam contact."""
    for k in range(4):
        y0, y1 = 2.0 + 2 * k, 4.0 + 2 * k
        z = 2.0 * (k + 1)
        mb.add_quad((-6.0, y0, z), (6.0, y0, z), (6.0, y1, z), (-6.0, y1, z), normal=(0, 0, 1), material=mat)


def test_a_dais_with_steps_passes():
    v = _verdict(_spec([DAIS]), solids=[(-20.0, 10.0, 20.0, 26.0, 8.0)], extra=_steps)
    assert v.ok, v.reason


def test_a_dais_with_a_plinth_on_its_centre_passes():
    """Step 103 (S-103-Req-2): a plinth stands on the dais's centre, its top 3 u over the dais
    top, so no floor is there; the dais is still walked onto, round the plinth. Built as the
    builder builds them: the dais's top a fan from its centre, the plinth's top a lid."""
    plan = [(-20.0, 10.0), (20.0, 10.0), (20.0, 26.0), (-20.0, 26.0)]
    plinth = [(-4.0, 14.0), (4.0, 14.0), (4.0, 22.0), (-4.0, 22.0)]

    def dais(mb, mat):
        mb._add_solid(plan, 0.0, 8.0, mat, mat, walkable=True)
        mb._add_solid(plinth, 0.0, 11.0, mat, mat)
        _steps(mb, mat)

    v = _verdict(_spec([DAIS]), extra=dais)
    assert v.ok, v.reason


def test_no_floor_stands_inside_a_hollow_solid():
    """Step 103 (S-103-Req-3, P-2-3): a pillar to the ceiling is hollow, the room's floor
    running on inside it, and no low ceiling is over that floor. With the spec, the walk
    surface has no floor inside the pillar's plan, and the floor round it stands."""
    from generators.geometry import build_mesh
    spec = _spec([Feature("pillar", [(-10.0, -10.0), (10.0, -10.0), (10.0, 10.0), (-10.0, 10.0)])])
    ter = build_mesh(spec).to_ter("f")

    def floor_at(surf, x, y):
        return [f for f in np.nonzero(surf.standable)[0]
                if abs(surf.centroids[f, 2]) < 1e-6 and T._point_in_tri_xy(x, y, surf.verts[surf.faces[f]])]

    assert floor_at(build_walk_surface(ter, AGENT), 0.0, 0.0)        # the hollow, read as floor
    surf = build_walk_surface(ter, AGENT, spec=spec)
    for x, y in ((0.0, 0.0), (9.0, 9.0), (-9.0, 5.0)):
        assert not floor_at(surf, x, y), (x, y)
    for x, y in ((11.0, 0.0), (0.0, -11.0), (30.0, 20.0)):
        assert floor_at(surf, x, y), (x, y)
    assert check_features(surf, spec.rooms[0], spec, AGENT).ok


def test_a_poi_on_a_cut_off_dais_is_unreachable():
    poi = POI("boss", 0.0, 18.0, 8.0)
    v = _verdict(_spec([], [poi]), solids=[(-20.0, 10.0, 20.0, 26.0, 8.0)])
    assert not v.ok and v.reason == "POI boss can't be reached", v.reason


def test_a_poi_on_the_floor_passes():
    v = _verdict(_spec([], [POI("treasure", 0.0, -20.0, 0.0)]))
    assert v.ok, v.reason


def test_the_verdict_reaches_the_report(monkeypatch):
    spec = _spec([PILLAR])
    mb = MeshBuilder()
    for r in spec.rooms:
        mb.add_room(r, spec)
    for c in spec.corridors:
        mb.add_corridor(c, spec)
    _solid(mb, mb.material_id(spec.materials[spec.rooms[0].wall_material]), -2.0, -30.0, 2.0, 30.0)
    ter = mb.to_ter("f")
    monkeypatch.setattr(T, "load_ter_from_eqg", lambda _p: (ter, "f"))
    report = T.validate("f.eqg", spec=spec, agent=AGENT)
    assert not report.passed and "cut off" in report.summary()


def test_an_empty_plain_room_is_not_judged():
    spec = _spec()
    mb = MeshBuilder()
    for r in spec.rooms:
        mb.add_room(r, spec)
    assert outline_checks(build_walk_surface(mb.to_ter("f"), AGENT), spec, AGENT) == []


def test_features_round_trip_and_are_absent_when_empty():
    spec = _spec([PILLAR], [POI("boss", 1.0, 2.0, 3.0, feature=0)])
    d = spec.to_dict()
    assert "features" not in d["rooms"][1] and "pois" not in d["rooms"][1]
    again = ZoneSpec.from_dict(json.loads(json.dumps(d)))
    assert again.rooms[0].features == spec.rooms[0].features and again.rooms[0].pois == spec.rooms[0].pois


def _report(seed, **fields):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.geometry import build_mesh
    spec = plan_to_spec(ZonePlan(name="gf", zone_type="dungeon", layout="graph", verticality="moderate",
                                 **fields).validate(), seed=seed)
    agent = AgentModel()
    surf = build_walk_surface(build_mesh(spec).to_ter("gf"), agent, floors_up=True, spec=spec)
    return [v for v in outline_checks(surf, spec, agent) if not v.ok]


def test_a_nook_of_the_rooms_own_walls_is_not_walled_off():
    """First seen on this temple's climax: a thin spur of a rough Outline, no Feature near it."""
    assert not _report(1022050301, walls="rough", dungeon_theme="temple", room_count=12)


def test_a_poi_stands_at_the_floors_own_height():
    """First seen on this giant's gatehouse: floors rise across Cells 88 u wide, so a Cell
    corner's rise can sit more than a step off the floor at the POI."""
    assert not _report(242886303, walls="hewn", rule_set="classic_eq", dungeon_race="giant", room_count=8)


def test_the_grid_clear_test_judges_every_wall_and_cell_pair():
    """Step 234: the grid's clear test reads only the cells in a wall's box grown by a body's
    radius (and a hair). It must still answer as if every (wall, cell) pair were judged:
    walls end on grid points or a hair off them, so many cells sit right at a body's radius."""
    from types import SimpleNamespace as NS
    rng = np.random.default_rng(234)
    for n in range(200):
        x0, y0 = float(rng.choice([0.0, 13.37, -250.5])), float(rng.choice([0.0, 7.1, -999.25]))
        w, h = rng.integers(4, 30) * 2.0, rng.integers(4, 30) * 2.0
        room = NS(bounds=((x0, y0, 0.0), (x0 + w, y0 + h, 30.0)), outline=None)
        xs, ys = T._room_grid(room)
        nw = int(rng.integers(0, 30))
        nudge = [0.0, 0.0, 2.0, -2.0, 1.0, 2.0 + 1e-9, -2.0 - 1e-12, 1e-7, 0.5]
        ends = [np.c_[rng.choice(xs, nw), rng.choice(ys, nw)] + rng.choice(nudge, (nw, 2)) for _ in range(2)]
        tri = np.zeros((nw, 3, 3))
        tri[:, 0, :2], tri[:, 1, :2], tri[:, 2, :2] = ends[0], ends[1], ends[0]
        tri[:, 2, 2] = 10.0
        nrm = np.zeros((nw, 3))
        nrm[:, 0] = 1.0
        inside = rng.random((len(xs), len(ys))) < 0.9
        got, _ = T._clear_at(NS(normals=nrm), room, np.arange(nw), tri, np.zeros(nw), np.ones(nw, bool),
                             xs, ys, inside=inside.copy())
        want = inside.copy()
        for a, b in zip(*ends):            # every pair, one wall at a time
            ab = b - a
            sx, sy = xs[:, None], ys[None, :]
            t = np.clip(((sx - a[0]) * ab[0] + (sy - a[1]) * ab[1]) / max(float(ab @ ab), 1e-9), 0.0, 1.0)
            want &= ~(np.hypot(sx - (a[0] + t * ab[0]), sy - (a[1] + t * ab[1])) < T.BODY_RADIUS)
        assert np.array_equal(got, want), n

def test_a_point_on_a_shared_floor_diagonal_is_in_a_triangle():
    """Step 415 (lizardman seed 67, room_10): the floor round a plinth is two triangles that
    share the diagonal from the plinth's corner to the room's, their vertices float32, and the
    treasure POI lay exactly on it. At a fixed 1e-9 slack neither triangle claimed it (-3.6e-7
    and -4.7e-9 short), so the gate found the POI unreachable; at float32's precision one does."""
    a = np.array([[52.198287987703225, 709.925537109375, 0.0], [52.19831848144531, 794.2254943609247, 0.0],
                  [16.048318862915064, 758.0755004882812, 0.0]])
    b = np.array([[16.04831356163181, 758.0755248900507, 0.0], [52.19831795269753, 794.2255249023438, 0.0],
                  [-32.101680755615234, 794.2255249023438, 0.0]])
    px, py = np.array([48.898317940404446] * 2), np.array([790.9255248900506] * 2)
    assert T._in_tri_xy_batch(px, py, np.stack([a, b]), f32=True).any()
    # And a point a hundredth of a unit past the room's wall (both triangles' top edge) is in neither.
    assert not T._in_tri_xy_batch(np.array([40.0] * 2), np.array([794.2355] * 2), np.stack([a, b]), f32=True).any()
