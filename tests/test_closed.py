"""The closed-room check (S-489 task 1, ``analyzer/closed.py``) on a room and a passage made by
hand: each kind of planted fault is found where it is, and what a build does on purpose (edges
split on one side, floors behind walls, thin walls, water, hairline cracks) is not one."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.closed import _ball, _Faces, _leaving, closed_report
from analyzer.traverse import validate
from core.ter import FLAG_PASSABLE
from generators.builder import ZoneBuilder
from generators.geometry import (VENT_CRATER, MeshBuilder, _ensure_materials, breach_no_ledge,
                                 breach_outline, breach_slant)
from generators.outline import Outline
from generators.pipeline import generate_validated
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec
from scene import HIDDEN, OPAQUE, SEE_THROUGH, Material, Mesh, Model, Scene

# The room is 20 x 20 x 12 with a 6 x 8 door in its +x wall; the passage behind it is 20 long,
# 6 wide and 8 high, and closed at its far end.
MIDDLE = (10.0, 10.0)


def _quad(a, b, c, d, facing):
    """Two triangles over the corners (in a loop), turned to the point ``facing``."""
    corners = np.array([a, b, c, d], dtype=float)
    normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
    if normal @ (np.array(facing, dtype=float) - corners[0]) < 0:
        corners = corners[::-1]
    return [corners[[0, 1, 2]], corners[[0, 2, 3]]]


def _level(x0, x1, y0, y1, z, facing_z):
    """A floor or roof rectangle facing up or down, towards ``facing_z``."""
    return _quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z),
                 ((x0 + x1) / 2, (y0 + y1) / 2, facing_z))


def _upright(x0, y0, x1, y1, z0, z1, facing):
    """A wall from (x0, y0) to (x1, y1), ``z0`` to ``z1``, turned to ``facing``."""
    return _quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), facing)


def _tiles(x0, x1, y0, y1, hole=None):
    """A floor of tiles up to 4 u, so it has places to stand, without those in ``hole``
    (x0, x1, y0, y1)."""
    xs = sorted({*np.arange(x0, x1, 4.0), x1, *(hole[:2] if hole else ())})
    ys = sorted({*np.arange(y0, y1, 4.0), y1, *(hole[2:] if hole else ())})
    out = []
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            if not (hole and hole[0] <= a < hole[1] and hole[2] <= c < hole[3]):
                out += _level(a, b, c, d, 0.0, 1.0)
    return out


def _parts():
    """The closed room and passage, as named lists of triangles."""
    inside = (*MIDDLE, 4.0)
    passage = (30.0, 10.0, 4.0)
    return {
        "floor": _tiles(0, 20, 0, 20),
        "roof": _level(0, 20, 0, 20, 12.0, 0.0),
        "west": _upright(0, 0, 0, 20, 0, 12, inside),
        "south": _upright(0, 0, 20, 0, 0, 12, inside),
        "north": _upright(0, 20, 20, 20, 0, 12, inside),
        "east": (_upright(20, 0, 20, 7, 0, 12, inside) + _upright(20, 13, 20, 20, 0, 12, inside)),
        "over_door": _upright(20, 7, 20, 13, 8, 12, inside),
        "passage_floor": _tiles(20, 40, 7, 13),
        "passage_roof": _level(20, 40, 7, 13, 8.0, 0.0),
        "passage_south": _upright(20, 7, 40, 7, 0, 8, passage),
        "passage_north": _upright(20, 13, 40, 13, 0, 8, passage),
        "passage_end": _upright(40, 7, 40, 13, 0, 8, passage),
    }


def _report(parts, materials=None):
    """The check's report on the zone made of ``parts``. ``materials`` gives a part its own
    material: (name, surface)."""
    materials = materials or {}
    used = [Material("stone")]
    triangles, material = [], []
    for name, faces in parts.items():
        if name in materials:
            used.append(Material(materials[name][0], surface=materials[name][1]))
        triangles += faces
        material += [len(used) - 1 if name in materials else 0] * len(faces)
    points = np.concatenate(triangles)
    mesh = Mesh(positions=points, normals=np.zeros_like(points), uv=np.zeros((len(points), 2)),
                triangles=np.arange(len(points)).reshape(-1, 3), material=material,
                solid=np.ones(len(triangles), bool))
    scene = Scene("box", Model("world", "world", mesh, used))
    spec = ZoneSpec(
        name="box", safe_point=(*MIDDLE, 0.0),
        rooms=[RoomSpec("room_0", *MIDDLE, floor_z=0.0, width=20.0, depth=20.0, height=12.0)],
        corridors=[CorridorSpec("corr_0", *MIDDLE, 40.0, 10.0, width=6.0, height=8.0,
                                from_room="room_0")])
    shell = validate(scene, spec=spec, check_corridors=True).shell
    return closed_report(scene, spec, shell)


def test_a_closed_room_and_passage_has_no_gap():
    report = _report(_parts())
    assert report.closed and not report.cracks, [*map(str, report.gaps + report.see_out)]


def test_a_missing_roof_is_found():
    parts = _parts()
    del parts["roof"]
    report = _report(parts)
    assert not report.closed
    assert "room_0" in [s.place for s in report.see_out]
    assert any(g.place == "room_0" and g.at[2] == pytest.approx(12.0, abs=0.5)
               for g in report.gaps), [*map(str, report.gaps)]


def test_a_missing_wall_is_found():
    # No player "fits" in a room a level look leaves, so the ball of looks is what finds it.
    parts = _parts()
    del parts["west"]
    report = _report(parts)
    assert not report.closed
    assert "room_0" in [s.place for s in report.see_out]


def test_a_hole_in_the_floor_is_found():
    parts = _parts()
    parts["floor"] = _tiles(0, 20, 0, 20, hole=(4.0, 10.0, 4.0, 10.0))
    report = _report(parts)
    assert not report.closed
    (gap,) = report.gaps
    assert gap.place == "room_0" and gap.size == pytest.approx(6.0, abs=1.0)
    assert gap.at == pytest.approx((7.0, 7.0, 0.0), abs=1.5)
    assert str(gap).startswith("gap in room_0 at (") and "stone" in str(gap) and "\n" not in str(gap)


def test_walls_turned_outwards_are_found():
    parts = _parts()
    for name in ("west", "south", "north", "east", "over_door"):
        parts[name] = [face[::-1] for face in parts[name]]
    report = _report(parts)
    assert not report.closed
    assert "room_0" in [s.place for s in report.see_out]


def test_a_missing_triangle_over_the_door_is_found():
    parts = _parts()
    parts["over_door"] = parts["over_door"][:1]
    report = _report(parts)
    assert not report.closed and report.gaps
    for gap in report.gaps:
        x, y, z = gap.at
        assert x == pytest.approx(20.0, abs=0.5) and 7.0 <= y <= 13.0 and 8.0 <= z <= 12.0, str(gap)


@pytest.mark.parametrize("surface", [HIDDEN, SEE_THROUGH])
def test_a_roof_nobody_sees_is_no_roof(surface):
    report = _report(_parts(), {"roof": ("lid", surface)})
    assert "room_0" in [s.place for s in report.see_out]


def test_an_edge_split_on_one_side_only_is_closed():
    inside = (*MIDDLE, 4.0)
    parts = _parts()
    parts["west"] = (_upright(0, 0, 0, 9, 0, 5, inside) + _upright(0, 9, 0, 20, 0, 5, inside)
                     + _upright(0, 0, 0, 20, 5, 12, inside))
    report = _report(parts)
    assert report.closed and not report.cracks, [*map(str, report.gaps + report.see_out)]


def test_a_floor_that_runs_on_behind_a_wall_is_closed():
    parts = _parts()
    parts["behind"] = _tiles(-4, 0, 0, 20)
    report = _report(parts)
    assert report.closed, [*map(str, report.gaps + report.see_out)]


def test_a_thin_wall_drawn_on_both_sides_is_closed():
    parts = _parts()
    parts["screen"] = (_upright(5, 6, 5, 14, 0, 12, (0, 10, 4))
                       + _upright(5, 6, 5, 14, 0, 12, (10, 10, 4)))
    report = _report(parts)
    assert report.closed, [*map(str, report.gaps + report.see_out)]


def test_water_over_a_floor_is_not_looked_at():
    # Above the eye and facing up: every look upwards would meet its back.
    parts = _parts()
    parts["water"] = _level(0, 20, 0, 20, 7.0, 8.0)
    report = _report(parts, {"water": ("liquid_water", OPAQUE)})
    assert report.closed, [*map(str, report.gaps + report.see_out)]


def test_a_hairline_crack_is_counted_and_nothing_else():
    parts = _parts()
    parts["floor"] = _tiles(0, 10, 0, 20) + _tiles(10.06, 20, 0, 20)
    report = _report(parts)
    assert report.cracks and report.closed, [*map(str, report.gaps + report.see_out)]
    assert all(x == pytest.approx(10.0, abs=0.1) and z == 0.0 for x, _, z in report.cracks)


@pytest.fixture(scope="module")
def dungeon(tmp_path_factory):
    """The dungeon ``test_export`` builds (the plain plan, seed 3). The check calls it closed:
    neither traced fault occurs in it (step 489's design)."""
    plan = ZonePlan(name="ex_dungeon", zone_type="dungeon")
    plan.validate()
    build = generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="dungeon",
                               zone_id=plan.name, seed=3, output_dir=tmp_path_factory.mktemp("closed"),
                               write_glb=False, validate_enabled=False, failure_log=None)
    return build.result.scene, build.spec


def _checked(scene, spec):
    return closed_report(scene, spec, validate(scene, spec=spec, check_corridors=True).shell)


def test_a_built_dungeon_without_one_rooms_roof_fails_by_that_rooms_name(dungeon):
    scene, spec = dungeon
    report = _checked(scene, spec)
    assert report.closed, [*map(str, report.gaps + report.see_out)]

    room, mesh = spec.rooms[0], scene.world.mesh
    a, b, c = (mesh.positions[mesh.triangles[:, k]] for k in range(3))
    off = np.abs((a + b + c) / 3 - (room.center_x, room.center_y, room.floor_z + room.height))
    roof = ((np.cross(b - a, c - a)[:, 2] < 0) & (off[:, 0] < room.width / 2)
            & (off[:, 1] < room.depth / 2) & (off[:, 2] < room.height / 2))
    assert roof.any()
    open_mesh = replace(mesh, triangles=mesh.triangles[~roof], material=mesh.material[~roof],
                        solid=mesh.solid[~roof])
    report = _checked(replace(scene, world=replace(scene.world, mesh=open_mesh)), spec)
    assert not report.closed
    assert room.id in [s.place for s in report.see_out], [*map(str, report.see_out)]


# ---------------------------------------------------------------------------
# The two doorway faults (S-489 task 2)
# ---------------------------------------------------------------------------

def _rough_leg_mesh(dx, dy):
    """A rough passage running the way (dx, dy) between two rooms, its ends 2 u inside them as a
    build's are, so both of its mouths splay."""
    length, inset = 120.0, 2.0
    far = 60.0 + length
    sides = {(1, 0): ("E", "W"), (-1, 0): ("W", "E"), (0, 1): ("N", "S"), (0, -1): ("S", "N")}[dx, dy]
    rooms = [RoomSpec(name, x, y, width=60.0, depth=60.0, height=30.0, open_walls=[side])
             for name, x, y, side in (("a", 0.0, 0.0, sides[0]), ("b", dx * far, dy * far, sides[1]))]
    start, end = 30.0 - inset, 30.0 + length + inset
    cor = CorridorSpec("c", dx * start, dy * start, dx * end, dy * end, width=18.0, height=15.0,
                       from_room="a", to_room="b", rough=0.1)
    spec = ZoneSpec(name="c", zone_type="dungeon", safe_point=(0.0, 0.0, 1.0),
                    rooms=rooms, corridors=[cor])
    _ensure_materials(spec)
    mb = MeshBuilder()
    mb.add_corridor(cor, spec)
    return mb


@pytest.mark.parametrize("dx, dy", [(1, 0), (-1, 0), (0, 1), (0, -1)], ids=["+x", "-x", "+y", "-y"])
def test_a_rough_legs_roof_is_as_wide_as_its_floor(dx, dy):
    mb = _rough_leg_mesh(dx, dy)

    def pieces(up):
        """The plan corners of each floor (``up`` 1) or roof (-1) piece, two triangles each."""
        triangles = [(p.v1, p.v2, p.v3) for p in mb.polygons if mb.vertices[p.v1].nz * up > 0.5]
        return sorted(sorted({(round(mb.vertices[i].x, 3), round(mb.vertices[i].y, 3))
                              for i in first + second})
                      for first, second in zip(triangles[::2], triangles[1::2]))

    floor = pieces(1)
    across = 1 if dx else 0
    assert any(abs(corner[across]) > 9.0 for piece in floor for corner in piece), "no mouth widened"
    assert pieces(-1) == floor


# A door 18 wide and 10 high in the east wall of a room, under a roof that is ``south`` high at the
# door's south end and ``north`` at its north end. The last two numbers are the areas of wall the
# doorway needs over the door: turned into the room, and turned to the corridor.
DOOR_TOP, ROOF = 10.0, 20.0


@pytest.mark.parametrize("south, north, into_room, to_corridor", [
    (14.0, 13.0, 63.0, 0.0),
    (14.0, 10.0, 36.0, 0.0),
    (14.0, 8.0, 24.0, 6.0),
    (10.0, 8.0, 0.0, 18.0),
    (8.0, 7.0, 0.0, 45.0),
], ids=["above at both ends", "above at one, level at the other", "crossing the door's top",
        "below at one, level at the other", "below at both ends"])
def test_the_wall_over_a_door_closes_under_a_sloping_roof(south, north, into_room, to_corridor):
    room, spec = _room_with_a_door(south, north)
    mb = MeshBuilder()
    mb.add_outline_room(room, spec)

    area = {-1.0: 0.0, 1.0: 0.0}                            # by the way each face looks, in x
    for p in mb.polygons:
        a, b, c = (np.array([mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z])
                   for i in (p.v1, p.v2, p.v3))
        middle = (a + b + c) / 3
        if np.allclose([a[0], b[0], c[0]], 30.0) and abs(middle[1]) < 9.0:
            cross = np.cross(b - a, c - a)
            way = float(np.sign(cross[0]))
            assert mb.vertices[p.v1].nx == way, "wound against its normal"
            area[way] += np.linalg.norm(cross) / 2
    assert area[-1.0] == pytest.approx(into_room)
    assert area[1.0] == pytest.approx(to_corridor)


def test_a_low_doors_frame_is_as_wide_as_under_a_level_roof():
    """The back of the wall over a low door is no jamb: the frame goes round the whole hole,
    here one 2 u wider each side than the passage, as a splayed mouth leaves it."""
    holes = []
    for south, north in ((ROOF, ROOF), (8.0, 14.0)):
        room, spec = _room_with_a_door(south, north)
        stone = "fortress_doorframe_wall"                     # laid in long and short stones
        spec.materials[stone] = replace(spec.materials[room.wall_material], name=stone)
        room.door_surround = stone
        mb = MeshBuilder()
        mb.add_outline_room(room, spec)
        spec.corridors[0] = replace(spec.corridors[0], width=14.0)
        mb._surround_doors(room, spec, 0)
        hole = mb.ctx.reveals[("c", "from")]
        holes.append((hole["c0"], hole["c1"]))
    level, low = holes
    assert level == pytest.approx((-9.0, 9.0))
    assert low == pytest.approx(level)


def _room_with_a_door(south, north):
    """A room with a door in its east wall, under a roof ``south`` and ``north`` high at the
    door's two ends, and its spec."""
    verts = [(x, y) for y in (-30.0, -9.0, 9.0, 30.0) for x in (-30.0, 30.0)]
    drop = [0.0] * len(verts)
    drop[3], drop[5] = ROOF - south, ROOF - north           # (30, -9) and (30, 9)
    outline = Outline(verts=verts, cells=[[0, 1, 3, 2], [2, 3, 5, 4], [4, 5, 7, 6]],
                      core=(-30.0, -9.0, 30.0, 9.0), drop=drop)
    room = RoomSpec("a", 0.0, 0.0, width=60.0, depth=60.0, height=ROOF, open_walls=["E"],
                    outline=outline)
    corridor = CorridorSpec("c", 30.0, 0.0, 130.0, 0.0, width=18.0, height=DOOR_TOP, from_room="a")
    spec = ZoneSpec(name="o", zone_type="dungeon", safe_point=(0.0, 0.0, 1.0),
                    rooms=[room], corridors=[corridor])
    _ensure_materials(spec)
    return room, spec


# Four dungeons that each had a gap at a doorway, the first two the ones filed as P-5-410 and
# P-5-378; the goblin warren had three more at the tops of its pits. No build the suite already
# makes keeps its scene, so these are built here.
DOORWAY_ZONES = {
    "tomb": (6, dict(dungeon_theme="tomb")),
    "goblin warren": (1, dict(dungeon_theme="warren", dungeon_race="goblin")),
    "lava forge": (2, dict(dungeon_theme="lava_forge")),
    "temple": (1, dict(dungeon_theme="temple")),
}


@pytest.mark.parametrize("name", DOORWAY_ZONES)
def test_a_built_dungeon_has_no_gap(name, tmp_path):
    seed, fields = DOORWAY_ZONES[name]
    plan = ZonePlan(name="doorways", zone_type="dungeon", layout="graph", room_count=12, **fields)
    plan.validate()
    build = generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="dungeon",
                               zone_id=plan.name, seed=seed, output_dir=tmp_path,
                               write_glb=False, validate_enabled=False, failure_log=None)
    report = _checked(build.result.scene, build.spec)
    assert report.closed, [*map(str, report.gaps + report.see_out)]


# ---------------------------------------------------------------------------
# The four kinds of gap left (S-489 task 3)
# ---------------------------------------------------------------------------

def _short_rough_passage(length):
    """A rough passage with ``length`` u between its two doors, which both splay."""
    far, inset = 60.0 + length, 2.0
    rooms = [RoomSpec(name, x, 0.0, width=60.0, depth=60.0, height=30.0, open_walls=[side])
             for name, x, side in (("a", 0.0, "E"), ("b", far, "W"))]
    cor = CorridorSpec("c", 30.0 - inset, 0.0, 30.0 + length + inset, 0.0, width=18.0,
                       height=15.0, from_room="a", to_room="b", rough=0.1)
    spec = ZoneSpec(name="c", zone_type="dungeon", safe_point=(0.0, 0.0, 1.0),
                    rooms=rooms, corridors=[cor])
    _ensure_materials(spec)
    mb = MeshBuilder()
    mb.add_corridor(cor, spec)
    return mb


def test_both_mouths_of_a_short_rough_passage_keep_their_raised_heads():
    """One door's mouth is the other's next knot: the second to splay set the first's head
    back down, under a room wall cut to the raised one, and left a slot over the door."""
    length = 3.5
    mb = _short_rough_passage(length)
    roof = [mb.vertices[i] for p in mb.polygons for i in (p.v1, p.v2, p.v3)
            if mb.vertices[i].nz < -0.5]
    for door in (30.0, 30.0 + length):
        heads = [v.z for v in roof if v.x == pytest.approx(door, abs=0.01)]
        assert heads and min(heads) > 16.0, (door, heads)


def _inside(point, polygon):
    """Whether ``point`` lies inside ``polygon``, both in the plane (ray casting)."""
    x, y = point
    crossings = sum((y1 > y) != (y2 > y) and x < x1 + (x2 - x1) * (y - y1) / (y2 - y1)
                    for (x1, y1), (x2, y2) in zip(polygon, polygon[1:] + polygon[:1]))
    return crossings % 2 == 1


def test_every_face_round_a_torn_hole_looks_into_it():
    """A tooth of the edge that leans over was turned away: its side was picked by where the
    hole's middle lay."""
    ins, outs = (4.0, 3.0, 3.0), (0.0, 0.0, 0.0)
    for seed in range(40):
        rng = random.Random(seed)
        front, m = breach_outline(-9.0, 9.0, -1.0, 16.0, ins, outs, rng)
        rear = breach_slant(front, m, -9.0, 9.0, 16.0, ins, outs, rng)
        mb = MeshBuilder()
        stone = mb.material_id(_wall_materials()["wall"])
        # u is x, along the wall y: the hole's front at x = 0, its back at x = -1.
        mb._add_broken_piece(lambda u, a, z: (u, a, z), (1.0, 0.0, 0.0), 0.0, -1.0,
                             (-12.0, 12.0, -1.0, 19.0), front, rear, m, stone)
        holes = {0.0: breach_no_ledge(front, m), -1.0: breach_no_ledge(rear, m)}

        faces = 0
        for p in mb.polygons:
            corners = [np.array([mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z])
                       for i in (p.v1, p.v2, p.v3)]
            if len({c[0] for c in corners}) == 1:
                continue                        # the piece's front or back
            a, b, c = corners
            normal = np.cross(b - a, c - a)[1:]
            # The face's edge on the front or back outline: the two corners at one x.
            x, pair = next((x, [q[1:] for q in corners if q[0] == x]) for x in holes
                           if sum(q[0] == x for q in corners) == 2)
            if np.linalg.norm(pair[1] - pair[0]) < 1e-6:
                continue
            faces += 1
            just_off = (pair[0] + pair[1]) / 2 + 0.01 * normal / np.linalg.norm(normal)
            assert _inside(tuple(just_off), list(holes[x])), (seed, x, pair)
        assert faces


def test_a_lava_vents_crater_has_a_rock_floor_under_its_lava():
    """A liquid hides nothing from the check, nor from a look over the lip into an empty cone."""
    mb = MeshBuilder()
    materials = _wall_materials()
    rock, lava = (mb.material_id(materials[n]) for n in ("wall", "floor"))
    pool = SimpleNamespace(rim=[(0.0, 0.0), (60.0, 0.0), (60.0, 60.0), (0.0, 60.0)], bed=-6.0,
                           surface=-1.0)
    mb._add_vent(pool, 8.0, 40.0, rock, lava)

    corners = [[mb.vertices[i] for i in (p.v1, p.v2, p.v3)] for p in mb.polygons]
    flat = {p.material: [] for p in mb.polygons}
    for p, vs in zip(mb.polygons, corners):
        if len({round(v.z, 3) for v in vs}) == 1:
            flat[p.material].append(vs)
            if p.material == rock:
                assert not p.flags & FLAG_PASSABLE, "rock collides: the format gate asks it"
    sheet_z, floor_z = flat[lava][0][0].z, flat[rock][0][0].z
    assert floor_z == pytest.approx(sheet_z - VENT_CRATER)
    assert len(flat[rock]) == len(flat[lava]), "the floor covers what the sheet does"
    # The lip reaches down to the floor, so nothing is open between them.
    lip = [v.z for vs in corners for v in vs if max(u.z for u in vs) == 8.0
           and min(u.z for u in vs) > sheet_z - 2 * VENT_CRATER]
    assert min(lip) == pytest.approx(floor_z)


def test_no_room_is_looked_round_from_inside_its_dais(tmp_path):
    """The walk floor's middle under a dais's corner put the look inside the dais, which then
    "saw out" of a closed room."""
    plan = ZonePlan.from_controls(dict(zone_type="dungeon", rooms=16, layout="graph",
                                       decor="none", dungeon_theme="tomb"))
    spec = plan_to_spec(plan, seed=7)
    build = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = _checked(build.scene, spec)
    assert not report.see_out, [*map(str, report.see_out)]


def _wall_materials():
    spec = ZoneSpec(name="hand", zone_type="dungeon", safe_point=(0.0, 0.0, 1.0),
                    rooms=[RoomSpec("a", 0.0, 0.0, width=60.0, depth=60.0, height=30.0)])
    _ensure_materials(spec)
    return spec.materials


def test_a_rails_post_is_open_only_where_it_runs_into_the_top_rail():
    mb = MeshBuilder()
    stone = mb.material_id(_wall_materials()["wall"])
    # A level stretch of rail 10 u long at a well's edge, its top rail 4 u over the floor.
    mb._rail_posts(0.0, True, [(0.0, 10.0, 0.0)], [0.0, 10.0], [4.0, 4.0], 0.5, 2.0, 0.5, 0.4, stone)

    def at(i):
        v = mb.vertices[i]
        return round(v.x, 3), round(v.y, 3), round(v.z, 3)

    uses = Counter(tuple(sorted((at(a), at(b)))) for p in mb.polygons
                   for a, b in ((p.v1, p.v2), (p.v2, p.v3), (p.v3, p.v1)))
    open_edges = [edge for edge, count in uses.items() if count == 1]
    top = max(end[2] for edge in uses for end in edge)
    assert open_edges and all(a[2] == b[2] == top for a, b in open_edges), sorted(open_edges)


@pytest.mark.parametrize("drop", [0.003, 7.0], ids=["falls 0.003 u", "drops 7 u"])
def test_a_walls_sloping_foot_stays_on_its_floor_where_a_sill_cuts_it(drop):
    """A passage 26 u from its door's plane to its end, its walls with a course 0.2 u high at
    the foot: the sill's line crosses the course's diagonal just over the foot."""
    materials = _wall_materials()
    mb = MeshBuilder()
    floor, wall, sill = (mb.material_id(materials[n]) for n in ("floor", "wall", "ceiling"))
    length, half, course = 26.0, 9.0, 0.2
    mb.add_quad((0.0, -half, 0.0), (length, -half, -drop), (length, half, -drop), (0.0, half, 0.0),
                normal=(0.0, 0.0, 1.0), material=floor)
    for y in (-half, half):
        mb.add_quad((0.0, y, 0.0), (0.0, y, course), (length, y, course - drop), (length, y, -drop),
                    normal=(0.0, -np.sign(y), 0.0), material=wall)

    mb._cut_sill(0, 0, 0.0, 1.0, -half, half, 0.0, floor, sill, sill_depth=8.0)

    foot = [mb.vertices[i] for p in mb.polygons if p.material == wall
            for i in (p.v1, p.v2, p.v3)]
    lowest = {}
    for v in foot:
        key = (round(v.x, 3), round(v.y, 3))
        lowest[key] = min(v.z, lowest.get(key, v.z))
    assert len({x for x, _y in lowest}) > 2, "the sill's line cuts the walls"
    for (x, y), z in lowest.items():
        assert z == pytest.approx(-drop * x / length, abs=0.01), (x, y)


def test_two_diagonals_cuts_a_hair_apart_still_fold_together():
    """S-401: a wall's fan diagonals cross a cut's plane a hair apart, and the band that thin
    between them is folded away, where the outline's own cut never is."""
    mb = MeshBuilder()
    stone = mb.material_id(_wall_materials()["wall"])
    for top in (10.0, 10.1):                # two diagonals from the foot's one end
        mb.add_quad((0.0, 0.0, 0.0), (20.0, 0.0, 0.0), (20.0, 0.0, top), (0.0, 0.0, top),
                    normal=(0.0, 1.0, 0.0), material=stone)
    first, second = mb.polygons[0], mb.polygons[2]
    cache: dict = {}
    one = mb._edge_cut(cache, first.v1, first.v3, 0, 2.0)
    assert mb._edge_cut(cache, second.v1, second.v3, 0, 2.0) == one
    outline = {tuple(sorted((second.v1, second.v3)))}
    cache.pop((*sorted((second.v1, second.v3)), 0, 2.0))
    own = mb._edge_cut(cache, second.v1, second.v3, 0, 2.0, outline)
    assert own != one and mb.vertices[own].z == pytest.approx(1.01)


# Two dungeons with a race that between them held three kinds of gap: a winding passage's
# creased roof, and round a torn doorway faces turned away and a slit over it.
RACED_ZONES = [("cave", "giant", 700), ("cave", "gnoll", 714)]


@pytest.mark.parametrize("theme, race, seed", RACED_ZONES)
def test_a_raced_dungeon_is_closed(theme, race, seed, tmp_path):
    plan = ZonePlan.from_controls(dict(zone_type="dungeon", rooms=16, layout="graph",
                                       decor="none", dungeon_theme=theme, dungeon_race=race))
    spec = plan_to_spec(plan, seed=seed)
    build = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = _checked(build.scene, spec)
    assert report.closed, [*map(str, report.gaps + report.see_out)]


def _slit_box(width, upright, half=10.0):
    """A closed box, ``2 * half`` u a side, round an eye at its middle, with a slit ``width`` u wide in its
    east side where one look of the ball meets it: ``upright``, or lying level."""
    look = _ball()[np.argmax(_ball()[:, 0])]
    _, y, z = half * look / look[0]
    at = y if upright else z
    eye = (0.0, 0.0, 0.0)
    h = half
    faces = (_level(-h, h, -h, h, -h, 0.0) + _level(-h, h, -h, h, h, 0.0)
             + _upright(-h, -h, -h, h, -h, h, eye) + _upright(-h, -h, h, -h, -h, h, eye)
             + _upright(-h, h, h, h, -h, h, eye))
    for low, high in ((-h, at - width / 2), (at + width / 2, h)):
        faces += (_upright(h, low, h, high, -h, h, eye) if upright
                  else _upright(h, -h, h, h, low, high, eye))
    return _Faces(np.array(faces), np.zeros(len(faces))), {"box": np.array(eye)}


@pytest.mark.parametrize("upright", [True, False], ids=["upright", "level"])
def test_a_hairline_crack_is_no_way_out(upright):
    """A slit 0.003 u wide lets one look of the ball through and nobody sees it; through a slit
    of 0.5 u a player sees out."""
    assert _leaving(*_slit_box(0.003, upright)) == []
    assert [seen.place for seen in _leaving(*_slit_box(0.5, upright))] == ["box"]
    # Far off the hair is narrower, so a slit of a rim gap's width is still reported.
    assert _leaving(*_slit_box(0.003, upright, half=80.0)) == []
    assert [seen.place for seen in _leaving(*_slit_box(0.4, upright, half=80.0))] == ["box"]



def test_a_dungeon_with_a_one_way_drop_is_closed(tmp_path):
    """S-489-Req-7: a temple whose drop into ``room_2`` hung a strip of floor over it."""
    plan = ZonePlan.from_controls(dict(zone_type="dungeon", rooms=10, layout="graph",
                                       decor="none", dungeon_theme="temple"))
    spec = plan_to_spec(plan, seed=7)
    assert any(cor.drop for cor in spec.corridors)
    build = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = _checked(build.scene, spec)
    assert report.closed, [*map(str, report.gaps + report.see_out)]
