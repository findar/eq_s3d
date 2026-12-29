"""A passage dug in natural rock has no square corner under its roof (S-502-Req-3): both top
corners of a doorway cut bare in rock are cut off, and a long level passage is cut along both
edges of its roof."""

from collections import Counter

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
from generators.zone_spec import CorridorSpec, Transition, ZoneSpec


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


# How a long cut ends: a straight tunnel 100 long along x, 15 wide and 15 high
# ---------------------------------------------------------------------------

def _tunnel(transition=None, reveal_at=None, doorway_at_start=False):
    """The faces a long cut adds to a straight level tunnel of dark rock, as their x extents:
    ``(least, most)`` of the cut along each of the two roof edges."""
    spec = ZoneSpec(name="tunnel", zone_type="dungeon")
    for name in ("cave_wall", INSIDE_PREFIX + "cave_wall", "cave_floor"):
        spec.add_material(name, f"{name}.dds")
    cor = CorridorSpec("c", 0.0, 0.0, 100.0, 0.0, from_z=0.0, to_z=0.0, width=15.0, height=15.0)
    cor.wall_material = INSIDE_PREFIX + "cave_wall"
    cor.transition = transition
    mesh = MeshBuilder()
    wall = mesh.material_id(spec.materials[cor.wall_material])
    quad = mesh._facing_quad
    for y, inward in ((-7.5, (0.0, 1.0, 0.0)), (7.5, (0.0, -1.0, 0.0))):
        quad([(0, y, 0), (100, y, 0), (100, y, 15), (0, y, 15)], inward, wall)
    quad([(0, -7.5, 15), (100, -7.5, 15), (100, 7.5, 15), (0, 7.5, 15)], (0.0, 0.0, -1.0), wall)
    if reveal_at is not None:
        mesh.ctx.reveals[("c", "to")] = dict(axis=0, at=reveal_at, c0=-7.5, c1=7.5)
    doors = []
    if doorway_at_start:
        for y, towards in ((-7.5, 1), (7.5, -1)):
            corner = np.array([0.0, y, 15.0])
            doors.append(corners.DoorCorner(
                corner, corner - np.array([0, 0, 4.0]), corner + np.array([0, towards * 4.0, 0]),
                np.array([-1.0, 0, 0]), 3.0, (0, 0.0, -1.0, -7.5, 7.5, 0.0, 15.0)))
    before = len(mesh.polygons)
    faces = corners._faces_since(mesh, 0)
    corners._cut_long_edges(mesh, cor, spec, faces, doors, wall)
    edges = {}
    for polygon in mesh.polygons[before:]:
        points = [mesh.vertices[i] for i in (polygon.v1, polygon.v2, polygon.v3)]
        side = np.sign(sum(p.y for p in points))
        for p in points:
            low, high = edges.get(side, (p.x, p.x))
            edges[side] = (min(low, p.x), max(high, p.x))
    assert all(door.taken for door in doors)
    return sorted(edges.values())


def _across(form, x):
    """A frame or breach standing across the tunnel at ``x``."""
    return Transition(form, x, 0.0, 0.0, along_x=True, material="cave_wall")


def test_a_long_cut_runs_out_short_of_a_bare_end():
    assert _tunnel() == [(1.0, 99.0)] * 2


def test_a_long_cut_runs_into_the_doorways_own_cut():
    assert _tunnel(doorway_at_start=True) == [(0.0, 99.0)] * 2


@pytest.mark.parametrize("form", ["frame", "breach"])
def test_a_long_cut_stops_short_of_what_stands_across(form):
    # Its last section stands 4 u clear, and it runs out 1 u short of that.
    assert _tunnel(_across(form, 80.0)) == [(1.0, 75.0)] * 2
    assert _tunnel(_across(form, 20.0)) == [(25.0, 99.0)] * 2


def test_a_long_cut_stops_short_of_a_painted_stone_doorway():
    assert _tunnel(reveal_at=100.0) == [(1.0, 95.0)] * 2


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
