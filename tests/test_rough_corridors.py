"""Room walls task 9 (Requirement 8; design W8): corridors match their rooms. Walls and
ceilings come in, the floor and route stay, and the ends meet their rooms square.
"""

import numpy as np
import pytest
from hypothesis import given, settings, strategies as st

from tests.pbt_helpers import scaled

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface, corridor_continuity
from generators.geometry import (BREACH_SET_BACK, MeshBuilder, _corridor_openings, _ensure_materials,
                                 breach_rim_end, build_mesh, room_mouths)
from generators.mesh.passage import mouth as cave_mouth
from generators.semantics import body_height
from generators.wall_styles import load_styles
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec

AGENT = AgentModel()


def _spec(rough, length=120.0, rise=0.0, width=18.0, height=15.0):
    a = RoomSpec("a", 0.0, 0.0, width=60.0, depth=60.0, height=30.0, open_walls=["E"])
    b = RoomSpec("b", 60.0 + length, 0.0, floor_z=rise, width=60.0, depth=60.0, height=30.0, open_walls=["W"])
    cor = CorridorSpec("c", 30.0, 0.0, 30.0 + length, 0.0, from_z=0.0, to_z=rise, width=width, height=height,
                       from_room="a", to_room="b", rough=rough)
    spec = ZoneSpec(name="c", zone_type="dungeon", safe_point=(0.0, 0.0, 1.0))
    spec.rooms, spec.corridors = [a, b], [cor]
    _ensure_materials(spec)
    return spec


def _mesh(spec):
    mb = MeshBuilder()
    mb.add_corridor(spec.corridors[0], spec)
    return mb


def _faces(mb, up):
    out = []
    for p in mb.polygons:
        v = mb.vertices[p.v1]
        if up(v):
            out.append([(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z) for i in (p.v1, p.v2, p.v3)])
    return np.array(out)


@settings(max_examples=scaled(25), deadline=None)
@given(length=st.floats(30.0, 300.0), rise=st.floats(0.0, 20.0), rough=st.floats(0.01, 0.15))
def test_w8_clear_width_ends_and_floor(length, rise, rough):
    spec = _spec(rough, length, rise)
    mb = _mesh(spec)
    walls = _faces(mb, lambda v: abs(v.nz) < 0.5)
    ys = walls[:, :, 1]
    south, north = ys[ys.mean(axis=1) < 0], ys[ys.mean(axis=1) > 0]
    # Clear width: a share off each side at most, so 2 H of a 3 H corridor stays.
    assert south.max() <= -9.0 + rough * 18 + 1e-6 and north.min() >= 9.0 - rough * 18 - 1e-6
    assert north.min() - south.max() >= 18 * (1 - 2 * rough) - 1e-6
    # Square at both ends, where it meets the rooms: its ends lie on the wall planes, not in the
    # rooms' doors, so no mouth splays (S-392-Req-1; ``test_a_straight_rough_mouth_splays``).
    for end in (30.0, 30.0 + length):
        at = walls.reshape(-1, 3)
        here = at[np.abs(at[:, 0] - end) < 1e-6]
        assert len(here) and set(np.round(np.abs(here[:, 1]), 6)) == {9.0}
    # The floor is the plain corridor's: the same area at the same heights.
    plain = _faces(_mesh(_spec(0.0, length, rise)), lambda v: v.nz > 0.5)
    floor = _faces(mb, lambda v: v.nz > 0.5)

    def area(tris):
        return np.abs(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])).sum() / 2
    assert area(floor) == pytest.approx(area(plain), rel=1e-6)
    assert floor[:, :, 1].min() == -9.0 and floor[:, :, 1].max() == 9.0


@settings(max_examples=scaled(15), deadline=None)
@given(length=st.floats(30.0, 300.0), rise=st.floats(0.0, 20.0), rough=st.floats(0.01, 0.15))
def test_a_straight_rough_mouth_splays(length, rise, rough):
    """S-392-Req-1: a rough leg whose ends stand in its rooms' doors (``_wall_point``'s 2 u
    inset) is dug out of each wall: on the wall plane its walls stand out by the mouth's splay,
    past the mouth's depth they are within the passage's own width again, and its floor covers
    the plain corridor's and more."""
    def inset(spec):
        cor = spec.corridors[0]
        cor.from_x, cor.to_x = cor.from_x - 2.0, cor.to_x + 2.0
        return spec

    spec = inset(_spec(rough, length, rise))
    mb = _mesh(spec)
    walls = _faces(mb, lambda v: abs(v.nz) < 0.5).reshape(-1, 3)
    mouths = [room_mouths(spec.rooms[0], spec)[("c", "from")], room_mouths(spec.rooms[1], spec)[("c", "to")]]
    for end, (lo, hi, _depth, _head) in ((30.0, mouths[0]), (30.0 + length, mouths[1])):
        here = walls[np.abs(walls[:, 0] - end) < 1e-6]
        assert len(here) and set(np.round(here[:, 1], 6)) == {round(-9.0 - lo, 6), round(9.0 + hi, 6)}
    past = walls[(walls[:, 0] >= 30.0 + mouths[0][2] - 1e-6) & (walls[:, 0] <= 30.0 + length - mouths[1][2] + 1e-6)]
    assert np.abs(past[:, 1]).max() <= 9.0 + 1e-6

    def plan_area(tris):
        u, w = tris[:, 1, :2] - tris[:, 0, :2], tris[:, 2, :2] - tris[:, 0, :2]
        return np.abs(u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]).sum() / 2
    plain = _faces(_mesh(inset(_spec(0.0, length, rise))), lambda v: v.nz > 0.5)
    assert plan_area(_faces(mb, lambda v: v.nz > 0.5)) > plan_area(plain) + 1.0


def test_faces_wind_the_way_their_normals_say():
    mb = _mesh(_spec(0.15, rise=10.0))
    for p in mb.polygons:
        a, b, c = (np.array([mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z]) for i in (p.v1, p.v2, p.v3))
        v = mb.vertices[p.v1]
        assert np.dot(np.cross(b - a, c - a), [v.nx, v.ny, v.nz]) > 0


def test_a_y_leg_builds_too():
    spec = _spec(0.15)
    cor = spec.corridors[0]
    spec.rooms[0].open_walls, spec.rooms[1].open_walls = ["N"], ["S"]
    spec.rooms[1].center_x, spec.rooms[1].center_y = 0.0, 180.0
    cor.from_x, cor.from_y, cor.to_x, cor.to_y = 0.0, 30.0, 0.0, 150.0
    mb = _mesh(spec)
    walls = _faces(mb, lambda v: abs(v.nz) < 0.5)
    assert abs(walls[:, :, 0]).min() < 9.0
    for p in mb.polygons:
        a, b, c = (np.array([mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z]) for i in (p.v1, p.v2, p.v3))
        v = mb.vertices[p.v1]
        assert np.dot(np.cross(b - a, c - a), [v.nx, v.ny, v.nz]) > 0


def test_same_corridor_same_mesh():
    a, b = _mesh(_spec(0.15)), _mesh(_spec(0.15))
    assert [(v.x, v.y, v.z) for v in a.vertices] == [(v.x, v.y, v.z) for v in b.vertices]


@pytest.mark.parametrize("walls, expected", [("rough", True), ("hewn", True), ("built", False)])
def test_styles_set_the_break_and_stairs_and_bridges_stay_square(walls, expected):
    plan = ZonePlan(name="w9", zone_type="dungeon", room_count=12, layout="graph", walls=walls).validate()
    spec = plan_to_spec(plan, seed=11)
    style = load_styles()[walls]
    flat = [c for c in spec.corridors if c.steps == 0 and not c.bridge]
    assert flat and all(c.rough == style.corridor_break for c in flat)
    assert all(c.rough == 0 for c in spec.corridors if c.steps != 0 or c.bridge)
    assert bool(style.corridor_break) is expected
    assert all("rough" not in d or d["rough"] for d in spec.to_dict()["corridors"])


@pytest.mark.parametrize("theme, race, seed", [("warren", "", 11), ("mine_delve", "", 4), ("warren", "ogre", 10)])
def test_continuity_passes_on_built_zones(theme, race, seed):
    plan = ZonePlan(name="w9", zone_type="dungeon", room_count=12, layout="graph", dungeon_theme=theme,
                    dungeon_race=race).validate()
    spec = plan_to_spec(plan, seed=seed)
    surf = build_walk_surface(build_mesh(spec).to_ter("w9"), AGENT)
    bad = [c for c in corridor_continuity(surf, spec, AGENT) if not c.connected]
    assert not bad, bad
    h = body_height(race)
    style = load_styles()["rough"]
    assert 3 * h * (1 - 2 * style.corridor_break) >= 2 * h, "2 H clear of a 3 H corridor"


RACED = {"zone_type": "dungeon", "room_count": 12, "verticality": "moderate", "layout": "graph",
         "districts": True, "district_relationship": "intrusion",
         "district_plan": [{"purpose": "fortress", "race": "giant"}, {"purpose": "warren", "race": "goblin"}]}


@pytest.fixture(scope="module")
def raced_2002():
    spec = plan_to_spec(ZonePlan.from_controls(RACED, []), seed=2002, warnings=[])
    return spec, build_mesh(spec)


@pytest.fixture(scope="module")
def raced_2001():
    """The rough mouth's seed since S-426 (no build in this file has its case)."""
    spec = plan_to_spec(ZonePlan.from_controls(RACED, []), seed=2001, warnings=[])
    return spec, build_mesh(spec)


def _door(spec, room_id, cor_id):
    room = next(r for r in spec.rooms if r.id == room_id)
    (x0, y0, _), (x1, y1, _) = room.bounds
    for cor, end, side, c0, c1, top, floor in _corridor_openings(room, spec):
        if cor.id == cor_id:
            axis = 0 if side in "EW" else 1
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            return room, end, axis, plane, (-1.0 if side in "EN" else 1.0), c0, c1, top, floor


def test_a_rough_mouth_is_dug_out_of_its_wall(raced_2001, monkeypatch):
    """S-392-Req-1 (the user at 387: seed 2002 room_11's passage to room_10 "looks like an
    incursion and not a a wall that was dug out"): the passage's walls and head leave the room's
    wall at a slant, under 60 degrees from it, not square; the room's wall stands back over the
    splay, from the floor up to the head; and the walk gate reads the build whole. Seed 2002's
    goblin doors moved off their walls' middles at step 401 and its graph with them: no mouth
    there splays on its high side under a head now. Seed 2001's room_7 door to corr_6 is the first
    from 2000 that does under a head below 60 degrees, the same mouth before step 401 and after
    (2000's room_4 heads stand at 67, P-5 follow-up on steep heads). At step 406 goblin doors are
    cut 4.7 H wide and room_7's Outline redrawn round them: its roof's deepest fall (5.6 u) left
    no head over corr_6. Seed 2000's room_10 door to corr_7 is now the first from 2000 that
    splays on its high side under a head, both below 60 degrees (40 and 56). At step 412 tile
    rounding resized seed 2000's rooms and no door of it splays so; seed 2002's room_7 door to
    corr_10 is the first from 2000 that does, both below 60 degrees (49 and 54). At S-416 (a
    clash moves a link's doors before it drops one) seed 2002's links were renumbered and
    room_7-room_4 (corr_13) took a frame, whose door has no mouth; seed 2014's room_7 door to
    corr_2 is the first from 2000 that splays so, both below 60 degrees (38 and 58). At S-426
    (dais rooms drawn big before their sizes) seed 2014 was laid anew and room_7 has no corr_2;
    seed 2001's room_6 door to corr_8 is the first from 2000 that splays so, both below 60
    degrees (37 and 54). At S-440 (a climax trades draws with its District's biggest room before
    placement) seed 2001's room_6 head over corr_8 stands at 66 degrees; seed 2001's room_7 door
    to corr_6 is the first from 2000 that splays so, both below 60 degrees (41 and 52). At S-440
    task 7 (a climax grown in place, not traded with its District's biggest room) seed 2001's
    room_7 has no head over corr_6, and its room_6 door to corr_8 is again the first from 2000
    that splays so, both below 60 degrees (42 and 55)."""
    # Step 392's splay is what a doorway takes that has no cave's mouth (S-505-Req-2), so it is
    # built without one here.
    monkeypatch.setattr(cave_mouth, "plan_mouth", lambda *args, **kwargs: None)
    spec = raced_2001[0]
    mb = build_mesh(spec)
    room, end, axis, plane, inward, c0, c1, top, floor = _door(spec, "room_6", "corr_8")
    lo, hi, depth, head = room_mouths(room, spec)[("corr_8", end)]
    assert hi > 0 and head > 0          # its c0 side rises on the room's relief and stays square
    n_in = np.zeros(3)
    n_in[axis] = inward
    turns = {"hi": [], "head": [], "room": []}
    for p in mb.polygons:
        tri = np.array([(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z) for i in (p.v1, p.v2, p.v3)])
        d = -inward * (tri[:, axis] - plane)
        on = np.abs(d) < 1e-3
        n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
        n /= np.linalg.norm(n)
        along = tri[on, 1 - axis]
        if on.all() and n @ n_in > 0.99 and along.min() > c0 - lo + 1e-3 and along.max() < c1 + hi - 1e-3:
            turns["room"].append(tri[:, 2].min())        # the room's wall over the opening
        if on.sum() != 2 or d.max() < 1e-3:
            continue
        ang = np.degrees(np.arccos(np.clip(n @ n_in, -1, 1)))
        if abs(n[2]) < 0.3 and c1 - 1e-3 <= along.mean() <= c1 + hi + 1e-3:
            turns["hi"].append(ang)
        elif n[2] < -0.3 and c0 <= along.mean() <= c1 and tri[on, 2].min() > floor + 1.0:
            turns["head"].append(ang)
    assert turns["hi"] and max(turns["hi"]) < 60
    assert turns["head"] and max(turns["head"]) < 60
    assert turns["room"] and min(turns["room"]) == pytest.approx(top + head)
    surf = build_walk_surface(mb.to_ter("dug"), AGENT)
    assert all(c.connected for c in corridor_continuity(surf, spec, AGENT))


def test_a_breachs_passage_ceiling_ends_at_its_rim(raced_2002):
    """S-392-Req-2: a breach's rock stands ``BREACH_SET_BACK`` behind the wall plane; the
    passage's ceiling ends on it, so no strip of it stands in front of the rock under the broken
    wall's head (the thin dark line at the top of seed 2002's breach into room_11, at step 387)."""
    spec, mb = raced_2002
    breaches = [c for c in spec.corridors if c.transition is not None and c.transition.form == "breach"]
    assert breaches
    for cor in breaches:
        end = breach_rim_end(cor, spec)
        rid = cor.from_room if end == "from" else cor.to_room
        _room, _end, axis, plane, inward, c0, c1, top, _floor = _door(spec, rid, cor.id)
        ceiling = mb.material_id(spec.materials[cor.ceiling_material])
        for p in mb.polygons:
            if p.material != ceiling:
                continue
            tri = np.array([(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z) for i in (p.v1, p.v2, p.v3)])
            n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            if n[2] > -0.5 * np.linalg.norm(n) or np.abs(tri[:, 2] - top).min() > 3:
                continue
            d = -inward * (tri[:, axis] - plane)
            across = tri[:, 1 - axis]
            if (across >= c0 - 1e-3).all() and (across <= c1 + 1e-3).all() and (d > 1e-3).any():
                assert d.min() > BREACH_SET_BACK - 1e-4, (cor.id, tri)
