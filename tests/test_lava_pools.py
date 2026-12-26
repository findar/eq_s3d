"""Lava pools sunk below the floor (step 246, S-246-Req-1..3).

A lava room's lava is a pool or channel sunk under its floor: the ``lava`` regions fill
the pit from its bed to the lava's surface, under the floor and inside the pool's rim; the
floor over the pit is cut away (no floor under a region); the lava sheet is passable, so
the walk gate never counts it as floor; and the room still passes the gate round it.
"""
from __future__ import annotations

import random

import numpy as np
import pytest

from ai.schema import ZonePlan
from ai.expand import plan_to_spec
from analyzer.traverse import _on_rims
from core.ter import FLAG_PASSABLE
from generators.geometry import _clip, _plan_area, _tri_less_rim, build_mesh, vent_plan
from generators.pipeline import GenerationFailed, generate_validated
from generators.semantics import LAVA_MATERIAL, _hull, body_height, lava_pools, lava_stem, room_race
from tests.test_floor_cuts import floor_pictures_on_upright_faces, picture_breaks

#: The seeds of the card's sweep (S-246 task 2): every one seats its forge rooms' pools.
SEEDS = list(range(1, 21))


def _plan() -> ZonePlan:
    return ZonePlan(name="lava", zone_type="dungeon", dungeon_theme="lava_forge",
                    room_count=10, layout="graph").validate()


def _area(tri) -> float:
    (ax, ay, *_), (bx, by, *_), (cx, cy, *_) = tri
    return ((bx - ax) * (cy - ay) - (by - ay) * (cx - ax)) / 2


def _inside(rim, x, y, tol=1e-6) -> bool:
    n = len(rim)
    return all((rim[(i + 1) % n][0] - rim[i][0]) * (y - rim[i][1])
               - (rim[(i + 1) % n][1] - rim[i][1]) * (x - rim[i][0]) > tol for i in range(n))


#: The floor triangle that once fell back to the half-plane cut and left a seam (seed 6).
RIM = [(64.84, -21.711), (76.764, -21.711), (77.009, -19.245), (77.009, -16.779),
       (75.152, -14.313), (66.006, -14.313), (64.889, -16.779), (64.84, -19.245)]
TRI = [(63.393, -21.451, 0.572), (71.78, -19.845, 0.382), (68.798, -11.375, 0.978)]


def _tris() -> list:
    rng = random.Random(246)
    out = [TRI]
    while len(out) < 200:
        tri = [(rng.uniform(55, 85), rng.uniform(-30, -5), rng.uniform(0, 1)) for _ in range(3)]
        if _area(tri) < 0:
            tri = [tri[0], tri[2], tri[1]]
        if _area(tri) > 1.0:
            out.append(tri)
    return out


@pytest.mark.parametrize("k", range(200))
def test_a_floor_triangle_less_the_rim_keeps_the_rest_of_its_area(k):
    """``_tri_less_rim`` leaves the triangle's area less what the rim covers, every piece
    outside the rim and wound up, and its corners on the triangle's edges are its own
    corners or where the rim crosses them (a neighbour meets it corner to corner)."""
    tri = _tris()[k]
    pieces = _tri_less_rim(tri, RIM)
    inner = list(tri)
    for i in range(len(RIM)):
        if len(inner) >= 3:
            inner = _clip(inner, RIM[i], RIM[(i + 1) % len(RIM)], True)
    want = _area(tri) - (_plan_area(inner) if len(inner) >= 3 else 0.0)
    assert sum(_area(p) for p in pieces) == pytest.approx(want, abs=1e-6)
    for p in pieces:
        assert _area(p) > 0
        cx, cy = sum(q[0] for q in p) / 3, sum(q[1] for q in p) / 3
        assert not _inside(RIM, cx, cy, tol=1e-6)
    if k == 0:
        corners = {(round(q[0], 3), round(q[1], 3)) for p in pieces for q in p}
        assert (64.84, -21.174) in corners and not any(abs(x - 64.802) < 1e-3 for x, _y in corners)


def test_the_gate_holds_edges_on_and_inside_a_rim():
    """``_on_rims``: a point on the rim or inside it is the pit's; one outside isn't."""
    pts = np.array([[64.84, -20.0], [70.0, -18.0], [60.0, -18.0], [70.0, -10.0]])
    assert _on_rims(pts, [RIM], 0.05).tolist() == [True, True, False, False]


@pytest.fixture(scope="module")
def specs():
    return {s: plan_to_spec(_plan(), seed=s) for s in SEEDS}


@pytest.mark.slow
def test_every_forge_room_gets_a_sunk_pool(specs):
    """Over the sweep's seeds every forge room seats a pool (no ``lava_no_room`` note),
    each region inside its pool's rim, from its bed to its surface, under the floor. Step
    328's glowing fissures (``fissure_<n>``, a step deep) are the forge's and the lava
    galleries' floor features, not its pool: test_floor_pools reads them."""
    for seed, spec in specs.items():
        notes = [n for n in (spec.layout or {}).get("notes", []) if n.startswith("lava_no_room")]
        assert not notes, (seed, notes)
        pools = [p for p in lava_pools(spec) if p.form == "lava"]
        forge = {r.id for r in spec.rooms if r.semantic_type == "forge"}
        assert forge and {p.room for p in pools} == forge, (seed, forge)
        assert LAVA_MATERIAL in spec.materials
        rooms = {r.id: r for r in spec.rooms}
        for p in pools:
            floor = rooms[p.room].floor_z
            assert p.bed < p.surface < floor - 1.0, (seed, p.stem)
            assert _hull(p.rim) == list(p.rim)
            for rg in spec.regions:
                if rg.kind != "lava" or not (rg.id == p.stem or rg.id.startswith(p.stem + "_")):
                    continue
                assert rg.center_z + rg.extent_z == pytest.approx(p.surface)
                assert rg.center_z - rg.extent_z == pytest.approx(p.bed)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        x, y = rg.center_x + sx * rg.extent_x, rg.center_y + sy * rg.extent_y
                        assert _inside(p.rim, x, y, tol=-1e-3), (seed, rg.id, x, y)


@pytest.mark.slow
def test_no_floor_under_a_lava_region_and_the_lava_is_passable(specs):
    """The mesh over each region is the pit's: no standable solid face from its bed up to
    its room's floor, and the lava sheet over it is passable ``liquid_lava``: at the region's
    top, or for a crack just under the floor, above its region (step 500, S-500-Req-15)."""
    for seed in (1, 6, 11):
        spec = specs[seed]
        mb = build_mesh(spec)
        V = np.array([(v.x, v.y, v.z) for v in mb.vertices])
        F = np.array([(p.v1, p.v2, p.v3) for p in mb.polygons])
        flags = np.array([p.flags for p in mb.polygons])
        mats = np.array([p.material for p in mb.polygons])
        T = V[F]
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        up = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-12)
        c = T.mean(axis=1)
        lava = next(i for i, m in enumerate(mb.materials) if m.name == LAVA_MATERIAL)
        host = {p.stem: next(r for r in spec.rooms if r.id == p.room) for p in lava_pools(spec)}
        for rg in (r for r in spec.regions if r.kind == "lava"):
            top = host[lava_stem(rg.id)].floor_z + 0.5
            over = ((np.abs(c[:, 0] - rg.center_x) < rg.extent_x)
                    & (np.abs(c[:, 1] - rg.center_y) < rg.extent_y))
            bottom = rg.center_z - rg.extent_z
            floor = over & (up > 0.7) & (c[:, 2] > bottom + 0.1) & (c[:, 2] < top) & ((flags & FLAG_PASSABLE) == 0)
            assert not floor.any(), (seed, rg.id, c[floor][:3])
            # The lava sheet lies over the region's middle, passable: at its top, or a
            # crack's brim above it, at the floor.
            surface = rg.center_z + rg.extent_z
            if rg.id.startswith("fissure_"):
                level = (T[:, :, 2].min(axis=1) > surface) & (T[:, :, 2].max(axis=1) < top)
            else:
                level = np.abs(T[:, :, 2] - surface).max(axis=1) < 1e-3
            hits = [f for f in np.flatnonzero(level & (mats == lava))
                    if _inside([tuple(q[:2]) for q in T[f]], rg.center_x, rg.center_y, tol=-1e-6)]
            assert hits, (seed, rg.id)
            assert all(flags[f] & FLAG_PASSABLE for f in hits)


@pytest.mark.slow
def test_a_pits_bed_meets_its_sides_edge_to_edge(specs):
    """Floor joins task 2 (S-252-Req-1): every edge round a pit's bed is the foot of one of its
    side faces and every side's foot an edge of the bed, end to end (no T-junction). A crack's
    pieces (step 339) overlap at their joints, open to each other there: each is judged where
    it lies under no other piece, round the stretch of its rim outside them."""
    from generators.geometry import MeshBuilder, _ensure_materials

    def key(v):
        return (round(v.x, 5), round(v.y, 5), round(v.z, 5))

    for seed, spec in specs.items():
        _ensure_materials(spec)
        pools = lava_pools(spec)
        for room in spec.rooms:
            mine = [p for p in pools if p.room == room.id]
            if not mine:
                continue
            mb = MeshBuilder()
            mb.add_room(room, spec)
            for pool in mine:
                kin = [q.rim for q in mine if q.stem == pool.stem and q is not pool]

                def under_kin(x, y, kin=kin):
                    return any(_inside(r, x, y, tol=1e-4) for r in kin)

                bed_edges, feet, every = {}, set(), set()
                for p in mb.polygons:
                    vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
                    at_bed = [abs(v.z - pool.bed) < 1e-6 for v in vs]
                    if all(at_bed):
                        cx, cy = sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3
                        if not _inside(pool.rim, cx, cy, tol=-1e-6):
                            continue
                        every |= {frozenset((key(a), key(b))) for a, b in zip(vs, vs[1:] + vs[:1])}
                        if under_kin(cx, cy):
                            continue
                        for a, b in zip(vs, vs[1:] + vs[:1]):
                            e = frozenset((key(a), key(b)))
                            bed_edges[e] = bed_edges.get(e, 0) + 1
                    elif sum(at_bed) == 2 and all(abs(v.nz) < 1e-9 for v in vs):
                        a, b = (v for v, on in zip(vs, at_bed) if on)
                        mx, my = (a.x + b.x) / 2, (a.y + b.y) / 2
                        if _inside(pool.rim, mx, my, tol=-1e-6) and not under_kin(mx, my):
                            feet.add(frozenset((key(a), key(b))))
                ring = {e for e, k in bed_edges.items() if k == 1}
                if kin:
                    # Round the rim only, outside the other pieces.
                    def exposed(e):
                        (ax, ay, _az), (bx, by, _bz) = tuple(e)
                        mx, my = (ax + bx) / 2, (ay + by) / 2
                        return not _inside(pool.rim, mx, my, tol=1e-4) and not under_kin(mx, my)
                    ring = {e for e in ring if exposed(e)}
                    # Every bed edge out in the open has its side, and every side stands on
                    # an edge of a bed (beside a joint, the bed's piece under the other).
                    assert ring <= feet <= every, (seed, pool.stem, len(ring - feet), len(feet - every))
                    continue
                assert ring and ring == feet, (seed, pool.stem, len(ring - feet), len(feet - ring))


@pytest.mark.slow
def test_a_lava_rooms_floor_keeps_its_corners_where_the_walls_have_them(specs):
    """A lava room's floor is welded on its corners rounded to 0.0001 u but placed at the
    corners' own positions: no two of the room's corners lie a hair apart. Rounded, they sat
    up to 0.00005 u off the walls' corners on the same spot, which the gate's 0.01 u edge
    key split into an open seam (the f10 hewn mine_delve case, seeds 1654615998, 577090037)."""
    from scipy.spatial import cKDTree

    from generators.geometry import MeshBuilder, _ensure_materials

    for seed in (1, 6):
        spec = specs[seed]
        _ensure_materials(spec)
        for room in (r for r in spec.rooms if r.id in {p.room for p in lava_pools(spec)}):
            mb = MeshBuilder()
            mb.add_room(room, spec)
            used = sorted({i for p in mb.polygons for i in (p.v1, p.v2, p.v3)})
            V = np.unique(np.array([(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z) for i in used]), axis=0)
            pairs = cKDTree(V).query_pairs(1e-4, output_type="ndarray").reshape(-1, 2)
            # The pit's sides recompute a rim crossing to the last bit or two (1e-14 u): one point.
            pairs = pairs[np.linalg.norm(V[pairs[:, 0]] - V[pairs[:, 1]], axis=1) > 1e-9]
            assert len(pairs) == 0, (seed, room.id, V[pairs[:3, 0]], V[pairs[:3, 1]])


@pytest.mark.slow
def test_a_pools_sides_are_stone_with_one_break_in_their_picture(specs):
    """S-494: the sides of a pool wear no floor's picture, and their picture runs on round
    the rim but at one corner."""
    from generators.geometry import MeshBuilder, _ensure_materials

    for seed in (1, 6, 11):
        spec = specs[seed]
        _ensure_materials(spec)
        pools = lava_pools(spec)
        for room in (r for r in spec.rooms if r.id in {p.room for p in pools}):
            mb = MeshBuilder()
            mb.add_room(room, spec)
            for pool in (p for p in pools if p.room == room.id):
                rim = list(pool.rim)
                assert not floor_pictures_on_upright_faces(mb, spec, room, rim), (seed, pool.stem)
                assert len(picture_breaks(mb, rim)) <= 1, (seed, pool.stem, picture_breaks(mb, rim))


@pytest.mark.slow
def test_a_lava_vent_stands_low_in_its_pool(specs):
    """S-494-Req-5: a pool's vent reaches no higher than a third of the way from its lava up
    to the floor, so no glowing strip of it shows over the floor's edge."""
    for seed in (1, 6, 11):
        spec = specs[seed]
        mb = build_mesh(spec)
        T = np.array([[(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z)
                       for i in (p.v1, p.v2, p.v3)] for p in mb.polygons])
        middle = T.mean(axis=1)
        rooms = {r.id: r for r in spec.rooms}
        for pool in (p for p in lava_pools(spec) if p.form == "lava"):
            room = rooms[pool.room]
            plan = vent_plan(pool.rim, body_height(room_race(spec, room)))
            if plan is None:
                continue
            (x, y), base, _crater = plan
            # The faces at the vent's place that stand over the lava; higher ones are the roof's.
            top = T[:, :, 2].max(axis=1)
            here = ((np.hypot(middle[:, 0] - x, middle[:, 1] - y) < base)
                    & (top > pool.surface + 1e-3) & (top < room.floor_z + 3.0))
            assert here.any(), (seed, pool.stem)
            highest = top[here].max() - pool.surface
            assert highest <= (room.floor_z - pool.surface) / 3 + 1e-3, (seed, pool.stem, highest)


@pytest.mark.gate
@pytest.mark.slow
@pytest.mark.parametrize("seed", SEEDS)
def test_lava_forges_pass_the_gate_first_try(tmp_path, seed):
    """S-246 task 2's sweep: a lava forge on each seed passes the gate on its first build,
    its pools seated, the walk round them whole."""
    plan = _plan()
    try:
        vb = generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="dungeon",
                                zone_id=f"lava_{seed}", seed=seed, output_dir=tmp_path,
                                write_glb=False, max_attempts=1, failure_log=None)
    except GenerationFailed as e:
        pytest.fail(f"seed {seed}: {str(e)[:300]}")
    assert lava_pools(vb.spec), seed
    assert all(r.reachable for r in vb.report.rooms), seed
    assert all(o.ok for o in vb.report.outlines), [(o.room_id, o.reason) for o in vb.report.outlines if not o.ok]


def test_a_lava_pool_keeps_an_l_rooms_inner_throat_joined_to_its_core():
    """Step 330 (P-7-133): a lava pool keeps each Outline throat joined to its Core, as a
    water pool does (step 318). Mine_delve seed 30's room_6 is an L whose inner throat, a
    5 u neck between its leg and its Core, lay wholly under its pool: the gate read "no
    walkable path from the core to throat (191.2, 62.7, 211.4, 68.0)" on every build. Seed 13's
    room_2 since S-432 (the climax in the deepest room, descents on the main path): seed 30 holds
    no four-throat room with a pool now, and 13 is the first from 0 whose four-throat room has a
    throat over a third under its pool (49%). Seed 2's room_7 since the mine's wings (workings,
    drowned) were laid out whole: the first from 0 in the same way (67%). Seed 2's room_6 since
    step 439 (wings claim grown branches): seed 2's room_7 lost its four throats, and room_6 is
    seed 2's four-throat room now with a throat over a third under its pool (41%). Seed 2's room_4
    since S-440 (a climax trades draws with its District's biggest room before placement): room_6
    has three throats now, and room_4 is seed 2's four-throat room with a pool, a throat over a
    third under it (38%); seed 2 is still the first from 0 with one. Seed 2's room_6 again since
    S-440 task 7 (a climax grown in place, not traded): room_4 has no pool now, and room_6 is seed
    2's four-throat room with a pool again. Seed 3's room_3 since S-455 task 3 (the mine delve
    grows its own grammar): seed 2 has no four-throat room with a pool now, and 3 is the first
    seed from 2 whose four-throat room has a throat over a third under its pool (37%)."""
    from analyzer.traverse import AgentModel, build_walk_surface, check_outline

    plan = ZonePlan(name="p7133", zone_type="dungeon", room_count=12, layout="graph",
                    dungeon_theme="mine_delve", verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=3)
    room = next(r for r in spec.rooms if r.id == "room_3")      # seed 2's room_6 before S-455 task 3
    assert room.outline is not None and len(room.outline.throats) == 4
    assert any(p.room == room.id for p in lava_pools(spec))
    agent = AgentModel()
    v = check_outline(build_walk_surface(build_mesh(spec).to_ter("p7133"), agent), room, spec, agent)
    assert v.ok, v.reason
