"""The closed-room check (S-489 task 1, ``analyzer/closed.py``) on a room and a passage made by
hand: each kind of planted fault is found where it is, and what a build does on purpose (edges
split on one side, floors behind walls, thin walls, water, hairline cracks) is not one."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.closed import closed_report
from analyzer.traverse import validate
from generators.geometry import MeshBuilder, _ensure_materials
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
# P-5-378. No build the suite already makes keeps its scene, so these are built here.
DOORWAY_ZONES = {
    "tomb": (6, dict(dungeon_theme="tomb")),
    "goblin warren": (1, dict(dungeon_theme="warren", dungeon_race="goblin")),
    "lava forge": (2, dict(dungeon_theme="lava_forge")),
    "temple": (1, dict(dungeon_theme="temple")),
}


def _at_a_doorway(gap, spec):
    """Whether ``gap`` is within 20 u, in plan, of a corridor's end: at a door or its mouth."""
    ends = [end for c in spec.corridors for end in ((c.from_x, c.from_y), (c.to_x, c.to_y))]
    return min(np.hypot(x - gap.at[0], y - gap.at[1]) for x, y in ends) < 20.0


@pytest.mark.parametrize("name", DOORWAY_ZONES)
def test_no_doorway_of_a_built_dungeon_has_a_gap(name, tmp_path):
    seed, fields = DOORWAY_ZONES[name]
    plan = ZonePlan(name="doorways", zone_type="dungeon", layout="graph", room_count=12, **fields)
    plan.validate()
    build = generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="dungeon",
                               zone_id=plan.name, seed=seed, output_dir=tmp_path,
                               write_glb=False, validate_enabled=False, failure_log=None)
    report = _checked(build.result.scene, build.spec)
    # Doorways only: the goblin warren also has three gaps at the tops of pits, task 3's to close.
    doorway = [g for g in report.gaps if _at_a_doorway(g, build.spec)]
    assert not doorway and not report.see_out, [*map(str, doorway + report.see_out)]
