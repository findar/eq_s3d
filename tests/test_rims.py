"""The course of cut stone round a drop in a laid floor (step 497 task 14, S-497-Req-8).

A sunken floor, a basin or a pool in a laid floor has one course of whole cut stones round it,
cut out of the floor itself; natural ground and a crack keep their raw edge.
"""
from __future__ import annotations

import functools
import math

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface, check_outline
from generators.geometry import MeshBuilder, _ensure_materials, build_mesh
from generators.mesh.rooms import _room_cuts
from generators.outline import Outline
from generators.room_features import SUNKEN, Feature
from generators.semantics import LavaPool
from generators.shapes.courses import CutStone, corners_of, turn
from generators.stonework import add_stone_materials, dressed_of
from generators.zone_spec import RoomSpec, ZoneSpec

AGENT = AgentModel()
#: Plans with holes in laid floors; the sunken ruin's ``room_6`` pool has 20 corners.
PLANS = ("fortress", "wizard_lair", "sunken_ruin")


@functools.lru_cache(maxsize=None)
def _planned(theme):
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme=theme, layout="graph",
                    verticality="moderate").validate()
    return plan_to_spec(plan, seed=2)


@functools.lru_cache(maxsize=None)
def _surface(theme):
    return build_walk_surface(build_mesh(_planned(theme)).to_ter("rims"), AGENT)


def _cut_corner(east, north):
    """A room 100 x 60 with its north east corner cut off, holding a sunken floor whose own
    north east corner stands at (``east``, ``north``) beside the cut."""
    hole = [(-10.0, -14.0), (east, -14.0), (east, north), (-10.0, north)]
    room = RoomSpec("a", 0.0, 0.0, width=100.0, depth=60.0, height=40.0,
                    floor_material="fortress_floor", wall_material="fortress_wall",
                    features=[Feature(SUNKEN, hole, height=-6.0, steps_side="S")])
    room.outline = Outline(verts=[(-50.0, -30.0), (50.0, -30.0), (50.0, 10.0), (30.0, 30.0), (-50.0, 30.0)],
                           cells=[[0, 1, 2, 3, 4]], core=(-48.0, -28.0, 48.0, 28.0))
    spec = ZoneSpec(name="rim", zone_type="dungeon", safe_point=(-40.0, 0.0, 1.0))
    spec.rooms = [room]
    for name in ("fortress_floor", "fortress_wall"):
        spec.add_material(name, f"{name}.dds")
    _ensure_materials(spec)
    add_stone_materials(spec)
    return spec


def _stone(room):
    return dressed_of(room.floor_material, room.wall_material, room.door_surround)


def _floors(mb, room):
    """The room's level faces turned up at its floor's height or over it (not a bed or a
    step down): each (three plan corners, material name, area)."""
    for p in mb.polygons:
        a, b, c = (mb.vertices[i] for i in (p.v1, p.v2, p.v3))
        twice = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
        level = max(a.z, b.z, c.z) - min(a.z, b.z, c.z) < 1e-3
        if twice > 0 and level and abs(a.z - room.floor_z) < 1e-3:
            yield [(v.x, v.y) for v in (a, b, c)], mb.materials[p.material].name, twice / 2


def _built(room, spec):
    mb = MeshBuilder()
    mb.add_room(room, spec)
    return mb


def _covers(triangle, point):
    a, b, c = triangle
    return min(turn(a, b, point), turn(b, c, point), turn(c, a, point)) > -1e-6


def _holed(spec):
    return [(room, pools) for room in spec.rooms for pools in [_room_cuts(room, spec)]
            if any(pool.form != "fissure" for pool in pools)]


def _assert_rimmed(spec, room, pools):
    """A course round every hole of ``room``, and no floor lost or laid twice."""
    stone = _stone(room)
    assert stone and stone != room.floor_material and stone in spec.materials
    faces = list(_floors(_built(room, spec), room))
    course = [triangle for triangle, name, _area in faces if name == stone]
    for pool in pools:
        points = corners_of(pool.rim)
        for a, b in zip(points, points[1:] + points[:1]):
            size = math.dist(a, b)
            out = ((b[1] - a[1]) / size, -(b[0] - a[0]) / size)
            beside = ((a[0] + b[0]) / 2 + out[0] * 0.5, (a[1] + b[1]) / 2 + out[1] * 0.5)
            assert any(_covers(t, beside) for t in course), (room.id, pool.stem, a, b)

    named = spec.materials.pop(stone)
    try:
        bare = list(_floors(_built(room, spec), room))
    finally:
        spec.materials[stone] = named
    assert sum(area for *_, area in faces) == pytest.approx(sum(area for *_, area in bare), abs=0.05)


@pytest.mark.parametrize("theme", PLANS)
def test_every_hole_in_a_laid_floor_has_a_course_and_no_open_seam(theme):
    spec = _planned(theme)
    holed = _holed(spec)
    assert holed
    surface = _surface(theme)
    for room, pools in holed:
        _assert_rimmed(spec, room, pools)
        if room.outline is not None:
            verdict = check_outline(surface, room, spec, AGENT)
            assert verdict.ok, (room.id, verdict.reason)


def test_the_sunken_ruins_pool_of_many_corners_is_one_of_them():
    pools = _room_cuts(next(r for r in _planned("sunken_ruin").rooms if r.id == "room_6"),
                       _planned("sunken_ruin"))
    assert max(len(pool.rim) for pool in pools) >= 20


@pytest.mark.parametrize("east, north", [(38.0, 15.0), (40.0, 16.0)], ids=["full_width", "narrowed"])
def test_a_hole_beside_a_cut_corner_keeps_its_course_off_the_wall(east, north):
    spec = _cut_corner(east, north)
    room = spec.rooms[0]
    _assert_rimmed(spec, room, _room_cuts(room, spec))
    mb = _built(room, spec)
    course = [p for t, name, _a in _floors(mb, room) if name == _stone(room) for p in t]
    assert max(x + y for x, y in course) <= 60.0 - 0.3 * math.sqrt(2) + 1e-6
    verdict = check_outline(build_walk_surface(mb.to_ter("rim"), AGENT), room, spec, AGENT)
    assert verdict.ok, verdict.reason


def test_a_crack_keeps_its_broken_edge():
    spec = _cut_corner(30.0, 10.0)
    room = spec.rooms[0]
    mb = MeshBuilder()
    floor = mb.material_id(spec.materials[room.floor_material])
    crack = LavaPool("fissure_0", ((-10.0, -2.0), (30.0, -2.0), (30.0, 2.0), (-10.0, 2.0)), -1.0, -8.0,
                     room.id, "lava", "fissure")
    tris = [[(-50.0, -30.0, 0.0), (50.0, -30.0, 0.0), (50.0, 30.0, 0.0)],
            [(-50.0, -30.0, 0.0), (50.0, 30.0, 0.0), (-50.0, 30.0, 0.0)]]
    mb._add_lava(room, spec, [crack], tris, floor)
    assert _stone(room) in spec.materials
    assert not [t for t, name, _a in _floors(mb, room) if name == _stone(room)]


def test_a_caves_pools_have_no_course():
    spec = _planned("cave")
    holed = _holed(spec)
    assert holed
    for room, _pools in holed:
        assert not _stone(room)
        assert {name for _t, name, _a in _floors(_built(room, spec), room)} == {room.floor_material}


def _joints(cell, stone):
    """The places of a cell's corners, in stones along and courses across."""
    return [(u * 256 / stone.along, v * 256 / stone.band)
            for u, v in (cell.place(x, y) for x, y in cell.corners)]


@pytest.mark.parametrize("sides", [4, 8], ids=["square", "octagon"])
def test_a_course_shows_whole_stones_along_every_side(sides):
    """At a sharp corner one stone fills it; at a blunt one the joint lies on the mitre."""
    from generators.shapes.courses import rim_course
    stone = CutStone(85.0, 51.0, 2.6, 1.3, 1.8, 3.0, 5.0)
    points = [(20.0 * math.cos(2 * math.pi * k / sides), 20.0 * math.sin(2 * math.pi * k / sides))
              for k in range(sides)]
    ring, cells = rim_course(points, 3.0, stone, 2.6, 45)
    along = [cell for cell in cells if len(cell.corners) == 4]
    corner = [cell for cell in cells if len(cell.corners) == 3]
    assert len(along) == sides
    assert len(corner) == (2 * sides if sides == 4 else 0)      # a square's corners, in halves
    assert len(ring) == (3 * sides if sides == 4 else sides)
    for cell in along + corner:
        for u, v in _joints(cell, stone):
            assert u == pytest.approx(round(u), abs=1e-6)       # every corner on a joint
            assert v == pytest.approx(0, abs=1e-6) or v == pytest.approx(1, abs=1e-6)
    for cell in corner:
        assert {round(u) for u, _v in _joints(cell, stone)} <= {0, 1}
