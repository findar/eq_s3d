"""A passage dug in natural rock has no square corner under its roof (S-502-Req-3,
S-508-Req-5): both top corners of a doorway cut bare in rock are cut off, and the tunnel keeps
that section, five faces round, along both edges of its roof."""

from collections import Counter
from dataclasses import replace

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.closed import closed_report
from generators.builder import ZoneBuilder
from generators.geometry import (MeshBuilder, _corridor_openings, breach_rim_end, build_mesh,
                                 corridor_route)
from generators.mesh.context import NO_PASSAGE
from generators.mesh.passage import corners
from generators.mesh.passage import mouth as cave_mouth
from generators.pipeline import judge_walk
from generators.textures.recipes import INSIDE_PREFIX, NATURAL, resolve
from generators.shapes.passage_frames import PassageFrame
from generators.zone_spec import CorridorSpec, ZoneSpec


def _plan(theme, seed, **fields):
    """The spec of a 16-room graph dungeon of *theme*, with *fields* over its controls."""
    controls = dict(zone_type="dungeon", layout="graph", room_count=16, verticality="moderate")
    if theme:
        controls["dungeon_theme"] = theme
    return plan_to_spec(ZonePlan.from_controls({**controls, **fields}, []), seed=seed, warnings=[])


#: A goblin warren broken into an ogre's fortress: frames, breaches, laid and dug passages.
MIXED = dict(districts=True, district_relationship="intrusion",
             district_plan=[dict(purpose="fortress", race="ogre"),
                            dict(purpose="warren", race="goblin")])


def _rock(name):
    """Whether material *name* is raw rock, earth or ice."""
    recipe = resolve(name) if name else None
    return recipe is not None and recipe.family in NATURAL


def _triangles(mesh):
    """The corners of every triangle of *mesh*."""
    points = np.array([(v.x, v.y, v.z) for v in mesh.vertices])
    return points[np.array([(p.v1, p.v2, p.v3) for p in mesh.polygons])]


def _with_and_without(spec, monkeypatch):
    """The mesh with its corners cut, and the same one with none cut."""
    cut = build_mesh(spec)
    with monkeypatch.context() as patch:
        patch.setattr(corners, "cut_corners", lambda *a, **k: None)
        plain = build_mesh(spec)
    return cut, plain


def _added(cut, plain):
    """The triangles only the cut mesh has, as ``(corners, uvs, material name, uv scale)``."""
    def key(mesh, polygon):
        places = sorted((round(mesh.vertices[i].x, 3), round(mesh.vertices[i].y, 3),
                         round(mesh.vertices[i].z, 3))
                        for i in (polygon.v1, polygon.v2, polygon.v3))
        return tuple(places) + (mesh.materials[polygon.material].name,)

    left = Counter(key(plain, p) for p in plain.polygons)
    out = []
    for polygon in cut.polygons:
        name = key(cut, polygon)
        if left[name]:
            left[name] -= 1
            continue
        points = [cut.vertices[i] for i in (polygon.v1, polygon.v2, polygon.v3)]
        out.append((np.array([(v.x, v.y, v.z) for v in points]),
                    np.array([(v.u, v.v) for v in points]),
                    cut.materials[polygon.material].name, cut._uv_scale[polygon.material]))
    assert not +left, "the cut only adds faces"
    return out


def _ray(triangles, start, way):
    """How far from ``start`` along the unit ``way`` the nearest face stands."""
    a = triangles[:, 0]
    e, f = triangles[:, 1] - a, triangles[:, 2] - a
    h = np.cross(way, f)
    det = (e * h).sum(axis=1)
    ok = np.abs(det) > 1e-9
    inverse = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
    s = start - a
    u = (s * h).sum(axis=1) * inverse
    q = np.cross(s, e)
    v = (q @ way) * inverse
    t = (f * q).sum(axis=1) * inverse
    hit = ok & (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (t > 1e-4)
    return float(t[hit].min()) if hit.any() else 999.0


def _openings(spec, cor):
    """Each doorway of ``cor``: ``(room, end, axis, plane, sign into the room, c0, c1, floor,
    top)``."""
    for room in spec.rooms:
        if room.id not in (cor.from_room, cor.to_room):
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        for _c, end, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
            axis, plane, sign = {"E": (0, x1, 1.0), "W": (0, x0, -1.0), "N": (1, y1, 1.0),
                                 "S": (1, y0, -1.0)}[side]
            yield room, end, axis, plane, sign, c0, c1, floor, top


def _bare_doors(spec):
    """``(corridor, middle of the doorway at its floor, into the room, across, width,
    height)`` of each doorway a dug passage opens bare in a rock wall."""
    out = []
    for cor in spec.corridors:
        t = cor.transition
        if (cor.hidden is not None or not cor.wall_material.startswith(INSIDE_PREFIX)
                or (t is not None and t.material and t.form != "seam")):
            continue
        for room, _end, axis, plane, sign, c0, c1, floor, top in _openings(spec, cor):
            if not _rock(room.wall_material):
                continue
            at, way, across = np.zeros(3), np.zeros(3), np.zeros(3)
            at[axis], at[1 - axis], at[2] = plane, (c0 + c1) / 2, floor
            way[axis], across[1 - axis] = sign, 1.0
            out.append((cor, at, way, across, c1 - c0, top - floor))
    return out


def _on_doorway(added, axis, plane, c0, c1, floor, top):
    """Whether an added triangle lies in this doorway's hole."""
    for points, *_rest in added:
        middle = points.mean(axis=0)
        if (np.abs(points[:, axis] - plane).max() < 0.01 and c0 < middle[1 - axis] < c1
                and floor < middle[2] < top):
            return True
    return False


def _low_roof_sides(mesh, spec, at, way, width, height):
    """The sides (-1, 1) of the doorway at ``at`` where a room's roof comes down below its head
    on the wall's plane."""
    axis = int(np.argmax(np.abs(way)))
    ceilings = {room.ceiling_material for room in spec.rooms}
    index = {m.index for m in mesh.materials if m.name in ceilings}
    sides = set()
    for polygon in mesh.polygons:
        if polygon.material not in index:
            continue
        for i in (polygon.v1, polygon.v2, polygon.v3):
            v = mesh.vertices[i]
            point = (v.x, v.y, v.z)
            off = point[1 - axis] - at[1 - axis]
            # A little past the doorway's edge: the roof's line between two corners counts too.
            if abs(point[axis] - at[axis]) < 0.05 and abs(off) < width and \
                    at[2] < point[2] < at[2] + height - 0.05:
                sides.add(np.sign(off))
    return sides


@pytest.mark.parametrize("theme, seed", [("cave", 812), ("warren", 821)])
def test_both_top_corners_of_a_rock_doorway_are_cut(theme, seed, monkeypatch):
    """A piece of the room's own rock, in the plane of its wall, closes each top corner, but
    where the room's roof comes down below the doorway's head."""
    # The doorways that take no cave's mouth (S-505-Req-2) are cut; built here with none.
    monkeypatch.setattr(cave_mouth, "plan_mouth", lambda *args, **kwargs: None)
    spec = _plan(theme, seed)
    rooms = {r.id: r for r in spec.rooms}
    cut, plain = _with_and_without(spec, monkeypatch)
    added = _added(cut, plain)
    doors = _bare_doors(spec)
    assert len(doors) > 10
    square = []
    for cor, at, way, _across, width, height in doors:
        axis = int(np.argmax(np.abs(way)))
        rock = {rooms[r].wall_material for r in (cor.from_room, cor.to_room) if r in rooms}
        sides = set()
        for points, _uv, name, _scale in added:
            middle = points.mean(axis=0)
            if (name in rock and np.abs(points[:, axis] - at[axis]).max() < 0.01
                    and abs(middle[1 - axis] - at[1 - axis]) < width
                    and 0.5 * height < middle[2] - at[2] < 2 * height):
                sides.add(np.sign(middle[1 - axis] - at[1 - axis]))
        sides |= _low_roof_sides(plain, spec, at, way, width, height)
        if sides != {-1.0, 1.0}:
            square.append((cor.id, sides))
    assert not square, square


@pytest.mark.parametrize("race, seed", [("", 812), ("froglok", 913)])
def test_the_way_through_keeps_its_width(race, seed, monkeypatch):
    """As wide as without the cut at 0.4 and 0.6 of its height, and as high over its middle."""
    spec = _plan("cave", seed, **({"dungeon_race": race} if race else {}))
    cut, plain = _with_and_without(spec, monkeypatch)
    with_cut, without = _triangles(cut), _triangles(plain)
    up = np.array([0.0, 0.0, 1.0])
    for cor, at, way, across, _width, _height in _bare_doors(spec):
        def near(t, at=at):
            return t[np.abs(t.mean(axis=1) - at)[:, :2].max(axis=1) < 80]
        ours, theirs = near(with_cut), near(without)
        for back in (0.05, 1.6, 3.2):
            for share in (0.4, 0.6):
                point = at + way * back + up * share * cor.height
                for side in (across, -across):
                    assert _ray(ours, point, side) >= _ray(theirs, point, side) - 0.02, (
                        cor.id, back, share)
            point = at + way * back + up * 3.0
            assert _ray(ours, point, up) >= _ray(theirs, point, up) - 0.02, (cor.id, back)


def test_a_long_level_passage_is_cut_along_both_roof_edges(monkeypatch):
    """The level run-up of a warren's long stair was a square tube. Down its middle rock stands
    nearer in both top edges than without the cut."""
    spec = _plan("warren", 1718275279)
    rooms = {r.id: r for r in spec.rooms}
    cor = next(c for c in spec.corridors if c.id == "corr_2")
    assert cor.wall_material.startswith(INSIDE_PREFIX) and cor.rough == 0
    cor.frames = ""                         # a frame's head would stop the rays that look
    cut, plain = _with_and_without(spec, monkeypatch)
    with_cut, without = _triangles(cut), _triangles(plain)
    way = [np.array(p, dtype=float) for p in corridor_route(cor, rooms).waypoints]
    half, up = cor.height / 2, np.array([0.0, 0.0, 1.0])
    first, last = max(zip(way, way[1:]), key=lambda leg: np.linalg.norm(leg[1] - leg[0]))
    looked = square = 0
    for p, q, z in ((first, last, cor.from_z), (last, first, cor.to_z)):
        length = float(np.linalg.norm(q - p))
        along = (q - p) / length
        across = np.array([-along[1], along[0], 0.0])
        run = cor.width                     # past the bend, as far as floor and roof stay level
        while run < length and all(
                abs(_ray(without, np.array([*(p + along * run), z + half]), d) - half) < 0.01
                for d in (up, -up)):
            run += 1.5
        if run - cor.width / 2 < 1.6 * cor.height:
            continue                        # too short to read as a tube
        for s in np.arange(cor.width, run - 1.3 * cor.height, 3.0):
            for sign in (-1.0, 1.0):
                to = across * sign * cor.width + up * cor.height
                to = to / np.linalg.norm(to)
                start = np.array([*(p + along * s), z + half])
                looked += 1
                square += _ray(without, start, to) - _ray(with_cut, start, to) < 0.3 * cor.height / 15
    assert looked > 10 and not square, (looked, square)


# The section, and how it ends: a straight tunnel 100 long along x, 18 wide and 15 high
@pytest.mark.parametrize("rise, on, twists", [(2.5, False, True), (0.0, False, False),
                                              (2.5, True, False)])
def test_a_cut_stops_before_a_short_steep_fold_that_would_twist_it(rise, on, twists):
    """A piece 3 long that climbs 2.5 and turns away, where the cut runs out: laid, it would
    show its back. A level one is cut, and so is one the edge goes on past."""
    way = np.array((np.cos(np.pi / 6), -np.sin(np.pi / 6), 0.0))
    start = np.array((0.0, 0.0, 10.0))
    end = start + way * 3.0 + (0.0, 0.0, rise)
    normal = np.array((-way[1], way[0], 0.0))
    edges = [corners.Edge(start - (10.0, 0.0, 0.0), start, np.array((0.0, 1.0, 0.0)), None, 4.0),
             corners.Edge(start, end, normal, None, 4.0)]
    if on:
        edges.append(corners.Edge(end, end + way * 10.0, normal, None, 4.0))
    nodes = corners._join(edges)
    assert corners._twists(nodes, *nodes.edges[1], 1.0) is twists


# ---------------------------------------------------------------------------

def _tunnel(laid_from=100.0, doorway_at_start=False, frames=(), width=18.0, height=15.0):
    """A straight level tunnel of dark rock with its section cut: ``(mesh, the index of the
    first face of the cut)``."""
    spec = ZoneSpec(name="tunnel", zone_type="dungeon")
    for name in ("cave_wall", INSIDE_PREFIX + "cave_wall", "cave_floor"):
        spec.add_material(name, f"{name}.dds")
    cor = CorridorSpec("c", 0.0, 0.0, 100.0, 0.0, from_z=0.0, to_z=0.0, width=width,
                       height=height)
    cor.wall_material = INSIDE_PREFIX + "cave_wall"
    mesh = MeshBuilder()
    wall = mesh.material_id(spec.materials[cor.wall_material])
    floor = mesh.material_id(spec.materials["cave_floor"])
    quad, half = mesh._facing_quad, width / 2
    stretches = [(0.0, laid_from, wall)]
    if laid_from < 100.0:
        spec.add_material("temple_wall", "temple_wall.dds")
        stretches.append((laid_from, 100.0, mesh.material_id(spec.materials["temple_wall"])))
    for x0, x1, material in stretches:
        for y, inward in ((-half, (0.0, 1.0, 0.0)), (half, (0.0, -1.0, 0.0))):
            quad([(x0, y, 0), (x1, y, 0), (x1, y, height), (x0, y, height)], inward, material)
        for z, facing, of in ((height, -1.0, material), (0.0, 1.0, floor)):
            quad([(x0, -half, z), (x1, -half, z), (x1, half, z), (x0, half, z)],
                 (0.0, 0.0, facing), of)
    doors = []
    if doorway_at_start:
        for y, towards in ((-half, 1), (half, -1)):
            corner = np.array([0.0, y, height])
            doors.append(corners.DoorCorner(
                corner, corner - np.array([0, 0, 3.0]), corner + np.array([0, towards * 3.0, 0]),
                np.array([-1.0, 0, 0]), 3.0, (0, 0.0, -1.0, -half, half, 0.0, height)))
    before = len(mesh.polygons)
    faces = corners._faces_since(mesh, 0)
    passage = NO_PASSAGE if not frames else replace(NO_PASSAGE, frames=frames)
    corners.cut_roof_corners(mesh, cor, spec, faces, doors, passage)
    assert all(door.taken for door in doors)
    return mesh, before


def _spans(built):
    """The x extents of the cut along each of the two roof edges: ``(least, most)``."""
    mesh, before = built
    edges = {}
    for polygon in mesh.polygons[before:]:
        points = [mesh.vertices[i] for i in (polygon.v1, polygon.v2, polygon.v3)]
        side = np.sign(sum(p.y for p in points))
        for p in points:
            low, high = edges.get(side, (p.x, p.x))
            edges[side] = (min(low, p.x), max(high, p.x))
    return sorted(edges.values())


def _cut_at(built, x, side=1.0, half=9.0, height=15.0):
    """How far the cut takes from the roof corner on ``side`` at ``x``, along the corner's
    diagonal: 0.0 where the corner is square."""
    triangles = _triangles(built[0])
    start = np.array([x, side * (half - 6.0), height - 6.0])
    way = np.array([0.0, side, 1.0]) / np.sqrt(2)
    return 6.0 * np.sqrt(2) - _ray(triangles, start, way)


def test_the_tunnel_is_five_faces_round():
    """Wall, cut, roof, cut, wall: each cut 4 wide and 4 deep, run out at a bare end."""
    built = _tunnel()
    for side in (-1.0, 1.0):
        assert _cut_at(built, 50.0, side) == pytest.approx(4.0 / np.sqrt(2))
        assert 0.0 < _cut_at(built, 2.0, side) < _cut_at(built, 4.5, side)
    assert _spans(built) == [(0.0, 100.0)] * 2


@pytest.mark.parametrize("width, height, deep", [(12.0, 15.0, 3.9), (18.0, 13.0, 4.0 * 13 / 15),
                                                 (5.0, 15.0, 0.0)])
def test_the_middle_keeps_its_headroom(width, height, deep):
    """A narrow tunnel takes a smaller cut, one too narrow none: 12 u of headroom stays over
    the middle 10 u (of a passage 15 high; a lower one's sizes are smaller with it)."""
    mesh, before = _tunnel(width=width, height=height)
    points = [mesh.vertices[i] for p in mesh.polygons[before:] for i in (p.v1, p.v2, p.v3)]
    if not deep:
        assert not points
        return
    assert height - min(p.z for p in points) == pytest.approx(deep)
    scale = height / 15
    triangles = _triangles(mesh)
    for y in np.linspace(-5 * scale, 5 * scale, 9):
        start = np.array([50.0, float(y), 1.0])
        assert 1.0 + _ray(triangles, start, np.array([0.0, 0.0, 1.0])) >= 12.0 * scale


def test_a_cut_takes_the_doorways_own_cut():
    built = _tunnel(doorway_at_start=True)
    assert _spans(built) == [(0.0, 100.0)] * 2
    assert _cut_at(built, 0.01) == pytest.approx(3.0 / np.sqrt(2), abs=0.01)


def test_a_timber_frame_stands_in_a_square_slot():
    """The cut stops just short of each of a frame's faces, a triangle of rock closing it, so
    the beam rests on its posts."""
    frame = PassageFrame(x=50.0, y=0.0, z=0.0, along_x=True, half=9.0, height=15.0, timber=True)
    built = _tunnel(frames=(frame,))
    face = frame.reach + corners.CLEAR_OF_FRAME
    for side in (-1.0, 1.0):
        assert _cut_at(built, 50.0, side) == pytest.approx(0.0, abs=1e-6)
        for x in (50.0 - face - 0.01, 50.0 + face + 0.01):
            assert _cut_at(built, x, side) == pytest.approx(4.0 / np.sqrt(2))
    mesh, before = built
    caps = [p for p in mesh.polygons[before:]
            if len({round(mesh.vertices[i].x, 6) for i in (p.v1, p.v2, p.v3)}) == 1]
    assert len(caps) == 8                              # four, each with its back


def test_a_piece_that_twists_to_look_up_is_laid_on_both_sides():
    """Its back would show from the tunnel otherwise."""
    facing = np.array((0.0, 1.0, -1.0))
    down = [np.array(p, dtype=float) for p in ((0, 0, 0), (4, 0, 0), (4, 4, 4))]
    up = [np.array(p, dtype=float) for p in ((0, 0, 0), (4, 0, 0), (4, -1, 4))]
    assert not corners._folded_over(down, facing)
    assert corners._folded_over(up, facing)


def test_a_cut_ends_where_the_rock_does():
    """Past x = 80 the walls are laid stone, as in a painted doorway's lining: the cut runs out
    to the edge there."""
    assert _spans(_tunnel(laid_from=80.0)) == [(0.0, 80.0)] * 2


def test_a_step_between_two_roofs_is_not_cut():
    """Two flights side by side share only the strip of wall between their roofs' heights: a
    cut there would hang in the open air under it."""
    wall = np.array([[(0, 0, 8), (10, 0, 8), (10, 0, 10)], [(0, 0, 8), (10, 0, 10), (0, 0, 10)]],
                    dtype=float)
    edge = corners.Edge(np.array((0.0, 0, 10)), np.array((10.0, 0, 10)), np.array((0.0, 1, 0)),
                        None)
    assert corners._wall_reaches(wall, edge, 1.5)
    assert not corners._wall_reaches(wall, edge, 4.0)


def test_two_walls_back_to_back_each_keep_their_own_cut():
    """A wall between two flights has a face on each side: their edges share places, and are
    not one another's way on."""
    near, far = np.array((0.0, 0, 10)), np.array((10.0, 0, 10))
    nodes = corners._join([corners.Edge(near, far, np.array((0.0, side, 0)), None)
                           for side in (1.0, -1.0)])
    assert [len(at) for at in nodes.at] == [1, 1, 1, 1]


# What stays square
# ---------------------------------------------------------------------------

def test_only_rock_is_added(monkeypatch):
    spec = _plan("", 932, **MIXED)
    added = _added(*_with_and_without(spec, monkeypatch))
    assert added and all(_rock(name) for _points, _uv, name, _scale in added)


def test_a_passage_with_laid_walls_stays_square():
    spec = _plan("", 932, **MIXED)
    mesh = build_mesh(spec)
    laid = [c for c in spec.corridors if not c.wall_material.startswith(INSIDE_PREFIX)]
    assert laid
    before = len(mesh.polygons)
    for cor in laid:
        corners.cut_corners(mesh, cor, spec, 0, NO_PASSAGE)
    assert len(mesh.polygons) == before


def test_a_classic_layouts_passages_stay_square(monkeypatch):
    cut, plain = _with_and_without(_plan("cave", 812, layout="classic"), monkeypatch)
    assert not _added(cut, plain)


def test_a_passage_behind_a_panel_keeps_its_doorways(monkeypatch):
    """A hidden panel is as large as the doorway's square hole: no corner there."""
    spec = _plan("cave", 926, hidden_walls="many")
    added = _added(*_with_and_without(spec, monkeypatch))
    panels = [c for c in spec.corridors if c.hidden is not None]
    assert panels and added
    for cor in panels:
        for room, _end, axis, plane, _sign, c0, c1, floor, top in _openings(spec, cor):
            assert not _on_doorway(added, axis, plane, c0, c1, floor, top), (cor.id, room.id)


def test_an_end_a_breach_breaks_stays_square(monkeypatch):
    spec = _plan("", 932, **MIXED)
    added = _added(*_with_and_without(spec, monkeypatch))
    broken = 0
    for cor in spec.corridors:
        t = cor.transition
        if (not cor.wall_material.startswith(INSIDE_PREFIX) or t is None or t.form != "breach"
                or not t.material):
            continue
        for room, end, axis, plane, _sign, c0, c1, floor, top in _openings(spec, cor):
            if end == breach_rim_end(cor, spec) and _rock(room.wall_material):
                broken += 1
                assert not _on_doorway(added, axis, plane, c0, c1, floor, top), cor.id
    assert broken, "no breach into a rock wall any more: take another seed"


def test_an_end_at_a_frame_stays_square(monkeypatch):
    spec = _plan("ice_keep", 1)
    added = _added(*_with_and_without(spec, monkeypatch))
    framed = 0
    for cor in spec.corridors:
        t = cor.transition
        if not cor.wall_material.startswith(INSIDE_PREFIX) or t is None or t.form != "frame":
            continue
        for room, _end, axis, plane, _sign, c0, c1, floor, top in _openings(spec, cor):
            if (_rock(room.wall_material) and t.along_x == (axis == 0)
                    and abs((t.x, t.y)[axis] - plane) <= 6 * cor.height / 15):
                framed += 1
                assert not _on_doorway(added, axis, plane, c0, c1, floor, top), cor.id
    assert framed, "no frame at a rock doorway any more: take another seed"


def test_a_doorway_with_a_painted_stone_frame_stays_square():
    spec = _plan("cave", 812)
    cor = next(c for c in spec.corridors if c.transition is None)
    mesh = MeshBuilder()
    assert not corners._doorway_is_dressed(mesh, cor, spec, "from", 0, 0.0)
    mesh.ctx.reveals[(cor.id, "from")] = {}
    assert corners._doorway_is_dressed(mesh, cor, spec, "from", 0, 0.0)


def test_a_corner_with_no_edge_behind_it_is_left():
    """Where no face of its passage stands at a doorway's corner nothing is cut: nothing would
    close the cut from behind."""
    spec = _plan("cave", 812)
    mesh = build_mesh(spec)
    before = len(mesh.polygons)
    for cor in spec.corridors:
        corners.cut_corners(mesh, cor, spec, before, NO_PASSAGE)    # as if it had laid no face
    assert len(mesh.polygons) == before


# The pieces themselves
# ---------------------------------------------------------------------------

def test_no_corner_piece_stretches_its_picture(monkeypatch):
    """Every added face shows its picture at 0.6 to 1.6 times its size, whichever way it
    leans."""
    cut, plain = _with_and_without(_plan("cave", 812), monkeypatch)
    added = _added(cut, plain)
    assert len(added) > 100
    for points, uv, name, scale in added:
        e, f = points[1] - points[0], points[2] - points[0]
        normal = np.cross(e, f)
        x = e / np.linalg.norm(e)
        y = np.cross(normal / np.linalg.norm(normal), x)
        flat = np.array([[e @ x, e @ y], [f @ x, f @ y]])
        size = np.linalg.svd(np.linalg.solve(flat, uv[1:] - uv[0]), compute_uv=False) / scale
        assert 0.6 <= size.min() and size.max() <= 1.6, (name, points, size)


def _cracks(spec, tmp_path):
    """The cracks ``closed_report`` finds in the built zone, which must walk."""
    built = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    walk = judge_walk(built, spec)
    assert walk.passed and walk.corridors_passed
    return closed_report(built.scene, spec, walk.shell).cracks


@pytest.mark.parametrize("race, seed, walls", [("goblin", 3000, ""), ("lizardman", 3022, "hewn")])
def test_a_corner_follows_the_roofs_folds(race, seed, walls, tmp_path):
    """A winding passage's roof folds between its door and its first section: a cut laid
    straight across the fold left a slit (both of these)."""
    spec = _plan("cave", seed, dungeon_race=race, room_count=8, verticality="flat",
                 **({"walls": walls} if walls else {}))
    assert not _cracks(spec, tmp_path)


def _corners_past_the_roof(spec, mesh, added):
    """Each doorway whose cut corner (a triangle of ``added`` in the wall's plane) reaches over
    the room's own roof there."""
    past = []
    triangles = _triangles(mesh)
    names = [mesh.materials[p.material].name for p in mesh.polygons]
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    for room in spec.rooms:
        if not _rock(room.wall_material):
            continue
        for cor, end, side, c0, c1, top, _floor in _corridor_openings(room, spec):
            axis = 0 if side in "EW" else 1
            plane = room.bounds[1 if side in "EN" else 0][axis]
            flat = np.abs(triangles[:, :, axis] - plane) < 0.05
            # The room's own roof: rooms beside or below it may wear the same ceiling.
            own = np.all((triangles > np.array(room.bounds[0]) - 0.05)
                         & (triangles < np.array(room.bounds[1]) + 0.05), axis=2)
            roof = [(triangles[i][a], triangles[i][b]) for i in np.flatnonzero(flat.sum(axis=1) >= 2)
                    for a, b in ((0, 1), (1, 2), (2, 0))
                    if names[i] == room.ceiling_material and normals[i, 2] < 0
                    and flat[i, a] and flat[i, b] and own[i, a] and own[i, b]]
            for corner, *_rest in added:
                across, height = corner[:, 1 - axis], corner[:, 2]
                if np.abs(corner[:, axis] - plane).max() > 0.05 or across.max() < c0 - 3 \
                        or across.min() > c1 + 3 or height.min() > room.bounds[1][2] \
                        or height.max() < room.bounds[0][2]:
                    continue
                for a, b in roof:
                    low, high = sorted((a[1 - axis], b[1 - axis]))
                    first, last = max(low, across.min()), min(high, across.max())
                    if last - first < 0.1:
                        continue
                    if any(height.max() - 0.05 > a[2] + (b[2] - a[2]) * (u - a[1 - axis])
                           / (b[1 - axis] - a[1 - axis]) for u in (first, last)):
                        past.append((room.id, cor.id, end))
    return sorted(set(past))


@pytest.mark.parametrize("seed", [1, 4])
def test_no_corner_stands_past_a_low_roof(seed, monkeypatch):
    """A rough room's roof can come down below a passage's head: a corner cut there would cross
    it and show a thin point, so it is left square."""
    spec = _plan("warren", seed)
    cut, plain = _with_and_without(spec, monkeypatch)
    assert _corners_past_the_roof(spec, cut, _added(cut, plain)) == []
