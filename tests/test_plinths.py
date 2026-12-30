"""Step 497 task 10 (S-497-Req-5): a block that stands in a room is leaning sides under a moulded
cap, in cut stone over a laid floor and hewn from the rock on natural ground. Its foot is the
layout's outline, its top is level at its height, it has no open edge, and nothing reads any face
of it as floor.

The shape is read from the built mesh, on a wizard's lair, a temple, a tomb, a war city and
a warren.
"""

from collections import Counter

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from ai.themes import themes
from analyzer.traverse import AgentModel, build_walk_surface, check_features
from core.ter import TerFile
from generators.geometry import _ensure_materials, build_mesh, feature_top_faces
from generators.room_features import PLINTH
from generators.shapes.courses import CutStone, corners_of, moved
from generators.shapes.plinth import CAP_OUT, _dressed_levels, most_faces, plinth, stands_on
from generators.stonework import (DRESSED, FALLBACK_STONE, TIMBER, cut_from_floor, has_rail, pillar_stone,
                                  rail_material, stone_of)
from generators.textures.recipes import INSIDE_PREFIX, resolve
from tests.test_theme_colours import lab, mean_colour, plans

AGENT = AgentModel()
# Themes with laid rooms: a room of raw rock keeps no block but a throne's (S-507-Req-1).
ZONES = (("wizard_lair", 1), ("temple", 1), ("tomb", 3), ("war_city", 1), ("warren", 1))
ON = 0.01


@pytest.fixture(scope="module", params=ZONES, ids=lambda z: z[0])
def built(request):
    theme, seed = request.param
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme=theme,
                    layout="graph", verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=seed)
    _ensure_materials(spec)
    return spec, TerFile.from_bytes(build_mesh(spec).to_ter("p").to_bytes(), "p")


def _arrays(ter):
    v = np.array([(p.x, p.y, p.z) for p in ter.vertices])
    tri = v[np.array([(p.v1, p.v2, p.v3) for p in ter.polygons])]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    names = np.array([ter.materials[p.material].name for p in ter.polygons])
    return tri, n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None], names


def _within(points, ring):
    """(N,) bool: which XY points lie inside ``ring`` or on it."""
    a = np.asarray(ring, float)
    b = np.roll(a, -1, axis=0)
    x, y = points[:, 0:1], points[:, 1:2]
    spans = (a[:, 1] > y) != (b[:, 1] > y)
    rise = np.where(b[:, 1] == a[:, 1], 1.0, b[:, 1] - a[:, 1])
    inside = (spans & (x < a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / rise)).sum(axis=1) % 2 == 1
    ab = b - a
    t = np.clip(((points[:, None] - a) * ab).sum(axis=2) / (ab ** 2).sum(axis=1), 0, 1)
    return inside | (np.linalg.norm(points[:, None] - (a + t[..., None] * ab), axis=2).min(axis=1) <= ON)


def _plinths(spec, ter):
    """Each plinth with its faces: (room, feature, foot height, top height, triangles, normals,
    materials). A face is a plinth's when all of it lies over the outline or the cap's edge,
    between its foot and its top, and it is not the floor at its foot."""
    tri, normal, names = _arrays(ter)
    for room in spec.rooms:
        for feat in room.features:
            if feat.kind != PLINTH:
                continue
            base, top = room.floor_z + stands_on(room, feat), room.floor_z + feat.height
            ring = moved(corners_of(feat.plan), CAP_OUT + 0.05)
            mine = (_within(tri[:, :, :2].reshape(-1, 2), ring).reshape(-1, 3).all(axis=1)
                    & (tri[:, :, 2] >= base - ON).all(axis=1) & (tri[:, :, 2] <= top + ON).all(axis=1))
            floor = (np.abs(tri[:, :, 2] - base) <= ON).all(axis=1) & (normal[:, 2] > 0)
            mine &= ~floor
            yield room, feat, base, top, tri[mine], normal[mine], names[mine]


def _key(point):
    return tuple(np.round(point, 2) + 0.0)


def _underside(tri, normal, base):
    return (np.abs(tri[:, :, 2] - base) <= ON).all(axis=1) & (normal[:, 2] < 0)


def test_the_foot_is_the_outline_and_the_top_is_level_at_its_height(built):
    spec, ter = built
    seen = 0
    for room, feat, base, top, tri, normal, _names in _plinths(spec, ter):
        seen += 1
        under = tri[_underside(tri, normal, base)]
        corners = {_key(c[:2]) for t in under for c in t}
        assert corners == {_key(p) for p in corners_of(feat.plan)}, (room.id, "foot")
        heights = tri[:, :, 2]
        assert heights.min() == pytest.approx(base, abs=ON), room.id
        assert heights.max() == pytest.approx(top, abs=ON), room.id
        level = (np.abs(heights - top) <= ON).all(axis=1) & (normal[:, 2] > 0.999)
        assert level.any(), (room.id, "no level top")
    assert seen, "the zone has blocks"


def test_closed_every_face_turned_out_and_few(built):
    spec, ter = built
    for room, feat, base, _top, tri, normal, _names in _plinths(spec, ter):
        edges = Counter((_key(t[i]), _key(t[(i + 1) % 3])) for t in tri for i in range(3))
        assert max(edges.values()) == 1, (room.id, "faces turned against each other")
        assert all((b, a) in edges for a, b in edges), (room.id, "an open edge")
        origin = tri[0][0]
        volume = sum(np.dot(a - origin, np.cross(b - origin, c - origin)) for a, b, c in tri)
        assert volume > 0, (room.id, "the faces point inward")
        corners = len(corners_of(feat.plan))
        assert len(tri) - _underside(tri, normal, base).sum() <= most_faces(corners), (room.id, len(tri))


def test_it_leans_and_nothing_shows_the_wall_on_a_laid_floor(built):
    spec, ter = built
    for room, feat, base, _top, tri, normal, names in _plinths(spec, ter):
        sides = ~_underside(tri, normal, base) & (np.abs(normal[:, 2]) < 0.999)
        assert (np.abs(normal[sides, 2]) > 0.02).any(), (room.id, "every side is upright")
        kind, stone = stone_of(room.floor_material, room.wall_material, room.door_surround)
        assert set(names) == {spec.materials[stone].name}, (room.id, kind)
        if kind == DRESSED:
            assert spec.materials[room.wall_material].name not in names, (room.id, "wears the wall")


@pytest.mark.parametrize("corners", (4, 6, 8))
@pytest.mark.parametrize("height", (3.0, 5.0))
def test_a_cap_stands_upright_over_a_short_plain_slant(corners, height):
    """Its joints stand (task 21): the cap goes out over its lowest fifth, inside the joints of one
    stone, and is upright above. A block of many corners has that upright ring too, closed."""
    ring = [(6 * np.cos(2 * np.pi * i / corners), 6 * np.sin(2 * np.pi * i / corners))
            for i in range(corners)]
    stone = CutStone(85.0, 43.0, 2.6, 1.3, 1.8, 3.0, 5.0, slant=0.2, margin=7.0)
    faces = plinth(ring, 0.0, height, stone, None)
    tri = np.array([f.corners for f in faces])
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    cap = min(max(0.26 * height, 0.8), 1.8, 0.55 * height)
    side = np.abs(normal[:, 2]) < 0.999
    upright = side & (tri[:, :, 2] >= height - 0.8 * cap - ON).all(axis=1)
    assert upright.sum() == 2 * corners and np.abs(normal[upright, 2]).max() < 1e-6, "the cap leans"
    slant = (side & (np.abs(tri[:, :, 2].max(axis=1) - (height - 0.8 * cap)) <= ON)
             & (np.abs(tri[:, :, 2].min(axis=1) - (height - cap)) <= ON))
    assert slant.sum() == 2 * corners, "no slant under the cap"
    pixels = np.array([f.uv for f in faces])[slant] * 256
    assert pixels.min() >= 6.99 and pixels[:, :, 0].max() <= 36.01, "a joint on the slant"
    assert len(faces) - (corners - 2) <= most_faces(corners)
    edges = Counter((_key(t[i]), _key(t[(i + 1) % 3])) for t in tri for i in range(3))
    assert all(edges[a, b] == 1 and edges[b, a] == 1 for a, b in list(edges)), "an open edge"


def test_no_face_of_it_is_floor_and_the_room_still_walks(built):
    spec, ter = built
    surface = build_walk_surface(ter, AGENT, spec=spec)
    for room, feat, base, top, tri, normal, _names in _plinths(spec, ter):
        ups = normal[:, 2] > 0
        assert feature_top_faces(tri[ups], np.ones(ups.sum(), bool), spec).all(), (room.id, "read as floor")
        assert check_features(surface, room, spec, AGENT).reason == "", room.id
    every, normals, _names = _arrays(ter)
    tops = feature_top_faces(every, normals[:, 2] > 0, spec)
    assert not surface.standable[:len(every)][tops].any()


@pytest.mark.parametrize("height", (0.3, 0.8, 1.0, 1.4, 1.5, 2.0, 3.0))
def test_a_very_low_block_still_rises_ring_on_ring(height):
    """Its cap and its foot course never cross, whatever its height: no ring stands under the one
    before it, and two rings at one height are a ledge, which stands further out or in."""
    for corners in (4, 6, 8):
        levels = _dressed_levels(height, 6.0, corners, 0.2)
        assert levels[0][0] == 0 and levels[-1][0] == pytest.approx(height)
        for (z0, out0), (z1, out1) in zip(levels, levels[1:]):
            assert z1 >= z0 and (z1 > z0 or out1 != out0), levels


#: How far (Lab) a shape's stone may be from the nearer of its room's floor and wall. Measured over
#: the twelve themes at seeds 1 to 4: the furthest right one is the tomb's by its bone walls, 8.7.
STONE_LIMIT = 12.0


@pytest.mark.parametrize("theme", [pytest.param(t, marks=pytest.mark.slow) if t in ("cave", "mine_delve") else t
                                   for t in sorted(t.name for t in themes())])
def test_no_shape_is_cut_from_a_stone_of_another_colour(theme):
    """Blocks, platforms, pillars' feet and caps and rails of stone. Between walls of iron with no
    stone frame the stone is the floor's colour: a sandstone there is near enough in the mean to
    pass the limit and still shows at once."""
    faults, seen = [], set()
    for spec in plans(theme):
        rooms = {room.id: room for room in spec.rooms}
        shapes = []
        for room in spec.rooms:
            floor, wall = room.floor_material, room.wall_material
            kind, stone = stone_of(floor, wall, room.door_surround)
            if kind == DRESSED:
                shapes.append((stone, floor, wall))
            kind, body, cap = pillar_stone(wall, room.wall_base, room.door_surround)
            worn = (stone_of(floor, wall, room.door_surround)[1], body, cap)
            faults += [f"{room.id}: a passage's dark copy {name}" for name in worn if name.startswith(INSIDE_PREFIX)]
            if kind == DRESSED and any(f.kind == "pillar" and f.height <= 0 for f in room.features):
                shapes.append((cap, floor, wall))
        shapes += [(rail_material(c.floor_material, c.wall_material), c.floor_material, c.wall_material)
                   for c in spec.corridors if has_rail(c, rooms)]
        for stone, floor, wall in shapes:
            if stone == TIMBER or stone not in spec.materials or (stone, floor, wall) in seen:
                continue
            seen.add((stone, floor, wall))
            drawn = {name: lab(mean_colour(name, spec.materials[name].color)) for name in (stone, floor, wall)}
            apart = {name: float(np.linalg.norm(drawn[stone] - drawn[name])) for name in (floor, wall)}
            if min(apart.values()) > STONE_LIMIT:
                faults.append(f"{stone} by {floor} and {wall}: {apart}")
            if stone == cut_from_floor(floor) and apart[floor] > 3.0:
                faults.append(f"{stone}: {apart[floor]:.1f} from its floor")
            if resolve(wall).family == "metal" and stone == FALLBACK_STONE:
                faults.append(f"{stone} among the iron of {wall}")
    assert not faults


@pytest.mark.parametrize("corners", (4, 6))
def test_a_lip_under_a_course_shows_a_slice_at_the_stones_own_scale(corners):
    """A whole course squashed into a lip read as a stack of thin plates (task 21)."""
    ring = [(6 * np.cos(2 * np.pi * i / corners), 6 * np.sin(2 * np.pi * i / corners))
            for i in range(corners)]
    from generators.shapes.courses import CutStone
    from generators.shapes.plinth import plinth
    cap = {name: value for name, value in (("slant", 0.2), ("margin", 7.0)) if name in CutStone._fields}
    stone = CutStone(85.0, 43.0, 2.6, 1.3, 1.8, 3.0, 5.0, **cap)
    low = 0
    for face in plinth(ring, 0.0, 3.0, stone, None):
        z, uv = np.array(face.corners)[:, 2], np.array(face.uv)
        rise = np.ptp(z)
        plain = (uv * 256).min() >= 6.99 and (uv[:, 0] * 256).max() <= 36.01
        upright = rise > 0 and np.linalg.matrix_rank(np.array(face.corners)[1:, :2] - face.corners[0][:2], 1e-6) == 1
        if upright and rise < stone.course and not plain:
            low += 1
            assert np.ptp(uv[:, 1]) * 256 / stone.band * stone.course == pytest.approx(rise, rel=0.01)
    assert low, "a lip"
