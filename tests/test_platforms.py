"""Step 497 task 12 (S-497-Req-7): a raised platform has sides that lean in under a cap one step
high, a course of cut stone along its top's edge and along each tread's front, and flat step
fronts; on natural ground the same shape is hewn. It is closed, the walk gate climbs it, and its
top and treads are floor as before.

The shape is read from the mesh the builder makes for one platform of a wizard's lair, a lava
forge, a tomb and a warren.
"""

from collections import Counter

import copy
import random

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface, check_features
from generators.shapes.courses import CutStone, Plain
from generators.shapes.flights import TREAD_DEPTH
from generators.shapes.platform import Top, flight_of, platform, steps
from core.ter import TerFile
from generators.geometry import MeshBuilder, _ensure_materials, build_mesh, dais_steps, feature_top_faces
from generators.room_context import contexts
from generators.mesh.features import _add_platform, _side_seen
from generators.room_features import DAIS, HEAPED, PLINTH
from generators.shapes.courses import corners_of
from generators.stonework import DRESSED, stone_of, stone_size
from generators.textures.recipes import resolve
from generators.textures.sheet import load_sheet

AGENT = AgentModel()
ZONES = (("wizard_lair", 3), ("lava_forge", 3), ("tomb", 3), ("warren", 1))


@pytest.fixture(scope="module", params=ZONES, ids=lambda z: z[0])
def zone(request):
    theme, seed = request.param
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme=theme,
                    layout="graph", verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=seed)
    _ensure_materials(spec)
    return spec, TerFile.from_bytes(build_mesh(spec).to_ter("p").to_bytes(), "p")


def _platforms(spec):
    """Each platform with the faces built for it alone: (room, feature, corners (M, 3, 3), uv
    (M, 3, 2), material names)."""
    for room in spec.rooms:
        for feat in room.features:
            if feat.kind != DAIS or feat.steps_side == HEAPED:    # a heap is fallen floor
                continue
            mb = MeshBuilder()
            _add_platform(mb, feat, room, spec, mb.material_id(spec.materials[room.floor_material]))
            corners, uv, names = [], [], []
            for p in mb.polygons:
                points = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
                corners.append([(v.x, v.y, v.z) for v in points])
                uv.append([(v.u, v.v) for v in points])
                names.append(mb.materials[p.material].name)
            yield room, feat, np.array(corners), np.array(uv), np.array(names)


def _normals(tri):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


def _key(point):
    return tuple(np.round(point, 3) + 0.0)


def _within(points, ring):
    """(N,) bool: which XY points lie inside ``ring``."""
    a = np.asarray(ring, float)
    b = np.roll(a, -1, axis=0)
    x, y = points[:, 0:1], points[:, 1:2]
    spans = (a[:, 1] > y) != (b[:, 1] > y)
    rise = np.where(b[:, 1] == a[:, 1], 1.0, b[:, 1] - a[:, 1])
    return (spans & (x < a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / rise)).sum(axis=1) % 2 == 1


def _on_side(points, a, b):
    """(N,) bool: which XY points lie on the side from ``a`` to ``b``."""
    way = np.subtract(b, a)
    share = np.clip((points - a) @ way / (way @ way), 0.0, 1.0)
    return np.linalg.norm(points - (np.asarray(a) + share[:, None] * way), axis=1) < 0.05


def test_it_is_closed_and_turned_out(zone):
    spec, _ter = zone
    seen = 0
    for room, feat, tri, _uv, _names in _platforms(spec):
        seen += 1
        edges = Counter((_key(t[i]), _key(t[(i + 1) % 3])) for t in tri for i in range(3))
        assert all(edges[a, b] == edges[b, a] for a, b in list(edges)), (room.id, "an open edge")
        assert np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1).min() > 1e-6
        origin = tri[0][0]
        assert sum(np.dot(a - origin, np.cross(b - origin, c - origin)) for a, b, c in tri) > 0, room.id
        assert tri[:, :, 2].min() == pytest.approx(room.floor_z), room.id
        assert tri[:, :, 2].max() == pytest.approx(room.floor_z + feat.height), room.id
    assert seen, "the zone has platforms"


def test_no_side_wears_the_wall_and_the_edge_of_the_top_differs_from_its_middle(zone):
    spec, _ter = zone
    for room, feat, tri, _uv, names in _platforms(spec):
        kind, stone = stone_of(room.floor_material, room.wall_material, room.door_surround)
        floor = spec.materials[room.floor_material].name
        cut = spec.materials[stone].name
        if kind != DRESSED:
            assert set(names) == {cut}, (room.id, "hewn from one rock")
            continue
        normals = _normals(tri)
        sides = np.abs(normals[:, 2]) < 0.9
        # What lies in a plane of the room's Box, or on a side of the platform against a wall, is
        # in the wall, where nobody sees it: it wears the floor's picture, not a wall's stone.
        (x0, y0, _), (x1, y1, _) = room.bounds
        buried = np.zeros(len(tri), bool)
        for axis, at in ((0, x0), (0, x1), (1, y0), (1, y1)):
            buried |= (np.abs(tri[:, :, axis] - at) < 0.05).all(axis=1)
        points = corners_of(feat.plan)
        for a, b in zip(points, points[1:] + points[:1]):
            if not _side_seen(room, a, b):
                buried |= np.all([_on_side(tri[:, i, :2], a, b) for i in range(3)], axis=0)
        assert set(names[sides & ~buried]) == {cut}, (room.id, "a side or a step's front")
        assert set(names[sides & buried]) <= {floor}, (room.id, "an end in the wall")
        top = (np.abs(tri[:, :, 2] - (room.floor_z + feat.height)) < 0.01).all(axis=1) & (normals[:, 2] > 0)
        assert set(names[top]) == {cut, floor}, (room.id, "a course round the paving")


def test_the_cap_stands_upright_over_a_short_plain_slant(zone):
    """A cap that leans as a whole shows every joint slanting, seen along it (task 21). Over the
    waist the side goes out over a fifth of the cap's height at most, inside the joints of one
    stone, and all above that is upright."""
    spec, _ter = zone
    slant = load_sheet()["blocks"]["cap_slant"]
    margin = load_sheet()["blocks"]["plain_margin"]
    for room, feat, tri, uv, _names in _platforms(spec):
        kind, stone = stone_of(room.floor_material, room.wall_material, room.door_surround)
        if kind != DRESSED:
            continue
        steps = dais_steps(feat.height)
        riser = feat.height / (steps + 1 if steps and feat.steps_side else 3)
        under = room.floor_z + feat.height - riser
        normals = _normals(tri)
        # the cap's sides: over the outline, from the waist up, and not level
        cap = ((tri[:, :, 2] >= under - 0.01).all(axis=1) & (np.abs(normals[:, 2]) < 0.999)
               & _within(tri.mean(axis=1)[:, :2], corners_of(feat.plan)))
        low = cap & (tri[:, :, 2].max(axis=1) <= under + slant * riser + 0.01)
        assert np.abs(normals[cap & ~low, 2]).max() < 1e-3, (room.id, "the cap leans")
        assert low.any() and (cap & ~low).any(), (room.id, "a slant and an upright")
        pixels = uv[low] * 256
        along, band = stone_size(stone)
        assert pixels.min() >= margin - 0.01, (room.id, "a joint on the slant")
        assert pixels[:, :, 0].max() <= along - margin + 0.01, (room.id, "a joint on the slant")
        assert pixels[:, :, 1].max() <= band - margin + 0.01, (room.id, "a joint on the slant")


def test_a_step_front_shows_whole_stones(zone):
    spec, _ter = zone
    for room, feat, tri, uv, names in _platforms(spec):
        kind, stone = stone_of(room.floor_material, room.wall_material, room.door_surround)
        if kind != DRESSED or not feat.steps_side:
            continue
        out = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[feat.steps_side]
        normals = _normals(tri)
        front = (normals[:, 0] * out[0] + normals[:, 1] * out[1] > 0.999) & (names == spec.materials[stone].name)
        outside = ~_within(tri.mean(axis=1)[:, :2], corners_of(feat.plan))
        assert (front & outside).any(), (room.id, "the steps have fronts")
        frame = resolve(stone).params["frame"]
        for face in uv[front & outside]:
            stones = (face[:, 0].max() - face[:, 0].min()) / (frame["along"] / 256)
            assert stones == pytest.approx(round(stones)) and stones >= 1, (room.id, "a stone cut off")
            assert face[:, 1].max() == pytest.approx(frame["band"] / 256), (room.id, "one course")
            assert face[:, 1].min() == pytest.approx(0.0, abs=1e-6), (room.id, "a course cut across")


def _assert_no_wall_of_theirs(spec):
    """The room contexts Decor reads have the same walls with the blocks and platforms built and
    left out."""
    bare = copy.deepcopy(spec)
    for room in bare.rooms:
        room.features = [f for f in room.features if f.kind not in (PLINTH, DAIS)]
    walls = {c.id: c.to_dict()["walls"] for c in contexts(bare, build_mesh(bare))}
    assert {c.id: c.to_dict()["walls"] for c in contexts(spec, build_mesh(spec))} == walls


def test_no_side_of_a_block_or_a_platform_is_a_wall_for_decor(zone):
    """Their sides lean: nothing is hung on one."""
    _assert_no_wall_of_theirs(zone[0])


def test_a_platforms_side_up_a_slanted_wall_is_no_wall_for_decor():
    """A side against a wall stands upright on the wall's own line (task 21). Where that wall
    doesn't run along the room's Box, the side still wears the floor's picture: in the wall's it
    was read as more wall, and Decor moved its props."""
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, districts=True, rooms_seed=105,
                    decor_seed=205,
                    district_plan=[{"purpose": "fortress"}, {"purpose": "warren", "race": "goblin"}],
                    district_relationship="intrusion", decor="normal").validate()
    spec = plan_to_spec(plan, seed=5)
    _ensure_materials(spec)
    _assert_no_wall_of_theirs(spec)


def test_the_walk_gate_climbs_it_and_its_top_is_floor(zone):
    spec, ter = zone
    surface = build_walk_surface(ter, AGENT, spec=spec)
    for room, feat, tri, _uv, _names in _platforms(spec):
        assert not feature_top_faces(tri, np.ones(len(tri), bool), spec).any() or any(
            f.kind != DAIS for f in room.features), (room.id, "a platform's face read as no floor")
        assert check_features(surface, room, spec, AGENT).reason == "", room.id


# Small slips (task 21), each on one shape made by itself
# ---------------------------------------------------------------------------

#: A cap's own numbers, where the stone has them: these rules hold with or without them.
_CAP = {name: value for name, value in (("slant", 0.2), ("margin", 7.0)) if name in CutStone._fields}
_STONE = CutStone(85.0, 43.0, 2.6, 1.3, 1.8, 3.0, 5.0, **_CAP)
_ROOM = [(0.0, 0.0), (20.0, 0.0), (20.0, 12.0), (0.0, 12.0)]
_TOP = Top(0.05, 1.3, 0.7, 2.6, (True, True, True, True))


def _tri(faces):
    return np.array([f.corners for f in faces], float), np.array([f.uv for f in faces], float)


def _closed(tri):
    edges = Counter((_key(t[i]), _key(t[(i + 1) % 3])) for t in tri for i in range(3))
    return all(edges[a, b] == edges[b, a] for a, b in list(edges))


def test_a_side_against_a_wall_goes_straight_up_it():
    """Leaning in there it left a groove along the wall and a tip at the cap's end."""
    top = _TOP._replace(seen=(True, False, True, True))         # the side at x = 20
    tri, _uv = _tri(platform(_ROOM, 0.0, 6.0, 2.0, _STONE, top, None))
    short = 20.0 - tri[:, :, 0].ravel()
    assert not ((short > 0.001) & (short < 0.95)).any(), "a groove along the wall"
    assert np.isclose(tri[:, :, 0].min(), 0.0) and (np.abs(tri[:, :, 0] - 0.9) < 0.001).any(), "a seen side leans"
    assert _closed(tri)


def test_the_course_of_a_narrowed_top_keeps_its_scale():
    """A short side leaves the course less than its border: it shows less of the stone."""
    thin = [(0.0, 0.0), (20.0, 0.0), (20.0, 1.6), (0.0, 1.6)]
    faces = platform(thin, 0.0, 6.0, 2.0, _STONE, _TOP, None)
    course = [f for f in faces if not f.on_floor and all(abs(c[2] - 6.0) < 1e-6 for c in f.corners)]
    tri, uv = _tri(course)
    flat = np.concatenate([tri[:, 1:, :2] - tri[:, :1, :2]], axis=1)
    down = np.linalg.solve(flat, (uv[:, 1:, 1] - uv[:, :1, 1])[..., None])[..., 0]
    assert np.linalg.norm(down, axis=1) == pytest.approx(_STONE.band / 256 / _TOP.border, rel=0.01)


def test_the_ends_of_a_flight_show_whole_stones():
    """So a joint turns each outer corner with the front's, and none is doubled."""
    flight = flight_of([[(4.0, 12.0), (12.0, 12.0), (12.0, 18.0)], [(4.0, 12.0), (12.0, 12.0), (12.0, 15.0)]],
                       "N", 2.0)
    tri, uv = _tri(steps(flight, 0.0, _STONE, _TOP))
    ends = np.ptp(tri[:, :, 0], axis=1) < 1e-6                  # the faces across x are the ends
    for corners, places in zip(tri[ends], uv[ends]):
        away = corners[:, 1] - flight.start[1]
        line = 2 * TREAD_DEPTH if corners[:, 2].max() <= 2.0 + 1e-6 else TREAD_DEPTH
        outer = np.isclose(away, line) | np.isclose(away, -0.9)
        stones = places[outer, 0] * 256 / _STONE.along
        assert stones == pytest.approx(np.round(stones), abs=1e-6), "a stone cut off at an end"


def test_raw_rock_runs_on_over_the_waist_up_the_slope():
    """No line between the band under the waist and the one over it, and the rock keeps its size."""
    rock = Plain(1 / 24)
    faces = platform(_ROOM, 0.0, 6.0, 2.0, rock, _TOP, random.Random(3))
    sides = [f for f in faces
             if len({round(c[2], 3) for c in f.corners}) > 1]     # not the top or the underside
    edges = {}
    for face in sides:
        for i in range(3):
            a, b = (i, (i + 1) % 3)
            ends = [(_key(face.corners[k]), np.array(face.uv[k])) for k in (a, b)]
            if all(abs(key[2] - 4.0) < 0.01 for key, _ in ends):
                edges.setdefault(frozenset(key for key, _ in ends), []).append(dict(ends))
    assert edges, "a waist"
    for ends, both in edges.items():
        assert len(both) == 2
        for key in ends:
            assert np.abs(both[0][key] - both[1][key]).max() < 1e-6, (key, "the picture breaks")
    for face in sides:
        tri, uv = np.array(face.corners), np.array(face.uv)
        slope = np.linalg.pinv(tri[1:] - tri[0]) @ (uv[1:] - uv[0])       # pictures a unit
        assert np.linalg.norm(slope, axis=0) * 24 == pytest.approx(1.0, rel=0.25), "skewed or stretched"


def test_a_hewn_side_against_a_wall_goes_straight_up_it():
    """The warren's stage left a groove along its wall."""
    top = _TOP._replace(seen=(True, False, True, True))
    tri, _uv = _tri(platform(_ROOM, 0.0, 6.0, 2.0, Plain(1 / 24), top, random.Random(3)))
    short = 20.0 - tri[:, :, 0].ravel()
    assert not ((short > 0.001) & (short < 1.3)).any(), "a groove along the wall"
    assert _closed(tri)


def test_a_wall_side_at_a_slant_stays_on_its_walls_line():
    """A room of many sides stands a platform against walls that don't meet square."""
    six = [(0.0, 0.0), (20.0, 0.0), (26.0, 6.0), (20.0, 12.0), (0.0, 12.0)]
    top = _TOP._replace(seen=(True, False, False, True, True))
    for stone, rng in ((_STONE, None), (Plain(1 / 24), random.Random(3))):
        tri, _uv = _tri(platform(six, 0.0, 6.0, 2.0, stone, top, rng))
        x, y = tri[:, :, 0].ravel(), tri[:, :, 1].ravel()
        assert (x - y).max() <= 20.0 + 1e-6 and (x + y).max() <= 32.0 + 1e-6, "past a wall"
        waist = tri.reshape(-1, 3)[np.isclose(tri.reshape(-1, 3)[:, 2], 4.0)]
        assert np.isclose(waist[:, :2], (26.0, 6.0)).all(axis=1).any(), "two walls meet at their own corner"
        assert _closed(tri)
