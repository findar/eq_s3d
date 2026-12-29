"""Step 497 task 3 (S-497-Req-1, S-497-Req-2): a boulder is two rocks grown together. It keeps
the floor outline the layout gave it, its sides lean in, its top is not one level face, and it
is closed by an underside on its own foot. Its up-facing faces are no floor and stay walls.
Every rock, low or tall, has a blunt top (step 497 task 18).

The shape is read from the built mesh, on rooms of laid walls in a tomb, a sunken ruin and a
corrupted sanctum: a room of raw rock has no boulder (S-505 task 7).
"""

import math
import random
from collections import Counter

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from ai.themes import themes
from analyzer.traverse import AgentModel, build_walk_surface, check_features
from core.ter import TerFile
from generators.geometry import DEFAULT_UV_SCALE, _ensure_materials, build_mesh, feature_top_faces
from generators.room_features import BOULDER, Feature, solid_plan
from generators.room_layouts import rubble_material
from generators.shapes.boulder import _edge_hit, _one_rock, grown_rock
from generators.textures.recipes import NATURAL, resolve
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec

AGENT = AgentModel()
#: A tomb, a sunken ruin and a corrupted sanctum with boulders; some are square.
ZONES = (("tomb", 3), ("sunken_ruin", 3), ("corrupted_sanctum", 10))
MOST_TRIANGLES = 48
ON = 0.01           # how near (u) a corner counts as on a line or a level


def _arrays(ter):
    """A built TER's triangles (M, 3, 3), their unit normals and their material names."""
    v = np.array([(p.x, p.y, p.z) for p in ter.vertices])
    tri = v[np.array([(p.v1, p.v2, p.v3) for p in ter.polygons])]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    names = np.array([ter.materials[p.material].name for p in ter.polygons])
    return tri, n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None], names


def _off_edges(points, plan):
    """(N,) how far each XY point lies from the nearest edge of ``plan``."""
    a = np.asarray(plan, float)
    ab = np.roll(a, -1, axis=0) - a
    t = np.clip(((points[:, None] - a) * ab).sum(axis=2) / (ab ** 2).sum(axis=1), 0, 1)
    return np.linalg.norm(points[:, None] - (a + t[..., None] * ab), axis=2).min(axis=1)


def _within(points, plan):
    """(N,) bool: which XY points lie inside ``plan`` or on it."""
    a = np.asarray(plan, float)
    b = np.roll(a, -1, axis=0)
    x, y = points[:, 0:1], points[:, 1:2]
    spans = (a[:, 1] > y) != (b[:, 1] > y)
    rise = np.where(b[:, 1] == a[:, 1], 1.0, b[:, 1] - a[:, 1])
    inside = (spans & (x < a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / rise)).sum(axis=1) % 2 == 1
    return inside | (_off_edges(points, plan) <= ON)


def _over_outlines(spec, ter):
    """Each boulder of ``spec`` with which of the built faces lie over its outline, from the
    floor to its top: (room, feature, mask)."""
    tri, normal, _names = _arrays(ter)
    for room in spec.rooms:
        for feat in room.features:
            if feat.kind != BOULDER:
                continue
            top = room.floor_z + (feat.height if feat.height > 0 else room.height)
            inside = _within(tri[:, :, :2].reshape(-1, 2), feat.plan).reshape(-1, 3).all(axis=1)
            level = (tri[:, :, 2] >= room.floor_z - ON).all(axis=1) & (tri[:, :, 2] <= top + ON).all(axis=1)
            floor = (np.abs(tri[:, :, 2] - room.floor_z) <= ON).all(axis=1) & (normal[:, 2] > 0)
            yield room, feat, inside & level & ~floor


def _boulders(spec, ter):
    """Each boulder of ``spec`` with the faces built for it, those in its own material:
    (room, feature, triangles, normals)."""
    tri, normal, names = _arrays(ter)
    out = []
    for room, feat, over in _over_outlines(spec, ter):
        mine = over & (names == rubble_material(room))
        out.append((room, feat, tri[mine], normal[mine]))
    return out


def _key(point):
    return tuple(np.round(point, 3) + 0.0)


def _open_edges(tris):
    """The edges, each as its two corners, that no other face runs the other way."""
    edges = Counter((_key(t[i]), _key(t[(i + 1) % 3])) for t in tris for i in range(3))
    assert max(edges.values()) == 1, "two faces run one edge the same way"
    return [(a, b) for a, b in edges if (b, a) not in edges]


@pytest.fixture(scope="module", params=ZONES, ids=[theme for theme, _seed in ZONES])
def zone(request):
    theme, seed = request.param
    plan = ZonePlan(name="t", zone_type="dungeon", room_count=8, layout="graph", features="dense",
                    dungeon_theme=theme)
    spec = plan_to_spec(plan.validate(), seed=seed)
    ter = TerFile.from_bytes(build_mesh(spec).to_ter("f").to_bytes(), "f")
    boulders = _boulders(spec, ter)
    assert boulders, "the zone has a boulder"
    return spec, ter, boulders


def test_a_boulder_stands_on_the_outline_the_layout_gave_it(zone):
    for room, feat, tris, normals in zone[2]:
        underside = (np.abs(tris[:, :, 2] - room.floor_z) <= ON).all(axis=1) & (normals[:, 2] < -0.999)
        assert underside.any(), (room.id, "an underside")
        foot = _open_edges(tris[~underside])
        ends = np.array([p for edge in foot for p in edge])
        assert np.abs(ends[:, 2] - room.floor_z).max() <= ON, (room.id, "an open edge above the floor")
        assert _off_edges(ends[:, :2], feat.plan).max() <= ON, (room.id, "the foot leaves the outline")
        middles = np.array([(np.array(a) + np.array(b))[:2] / 2 for a, b in foot])
        assert _off_edges(middles, feat.plan).max() <= ON, (room.id, "the foot leaves the outline")
        for x, y in feat.plan:
            assert np.hypot(ends[:, 0] - x, ends[:, 1] - y).min() <= ON, (room.id, "an outline corner")
        assert not _open_edges(tris), (room.id, "closed, underside and all")


def test_a_boulder_has_few_faces_all_turned_out(zone):
    for room, _feat, tris, normals in zone[2]:
        underside = (np.abs(tris[:, :, 2] - room.floor_z) <= ON).all(axis=1)
        assert (~underside).sum() <= MOST_TRIANGLES, room.id
        assert normals[~underside, 2].min() >= -1e-4, (room.id, "a face leans out")
        from_floor = tris - (tris[0, 0, 0], tris[0, 0, 1], room.floor_z)
        volume = np.einsum("fi,fi->f", from_floor[:, 0], np.cross(from_floor[:, 1], from_floor[:, 2])).sum() / 6
        assert volume > 0, (room.id, "the fronts point inward")


def test_no_side_is_upright_to_the_top_and_the_top_is_not_one_level_face(zone):
    for room, feat, tris, normals in zone[2]:
        height = feat.height if feat.height > 0 else room.height
        standing = (np.abs(normals[:, 2]) < 0.05) & (tris[:, :, 2].min(axis=1) <= room.floor_z + ON)
        assert (tris[standing, :, 2] - room.floor_z).max(initial=0.0) < 0.8 * height, (room.id, "upright")
        high = (normals[:, 2] > 0.2) & (tris[:, :, 2].mean(axis=1) > room.floor_z + height / 2)
        assert np.ptp(tris[high, :, 2]) > 0.1 * height, (room.id, "a level top")


def test_no_reader_takes_a_boulder_for_floor_and_its_faces_stay_walls(zone):
    spec, ter, boulders = zone
    surf = build_walk_surface(ter, AGENT, spec=spec)
    tri, normal, _names = _arrays(ter)
    tops = feature_top_faces(tri, normal[:, 2] > 0, spec)
    for room, feat, tris, normals in boulders:
        keys = {frozenset(map(_key, t)) for t, n in zip(tris, normals) if n[2] > 1e-4}
        mine = np.array([frozenset(map(_key, t)) in keys for t in tri])
        assert mine.sum() == len(keys) > 0
        assert tops[mine].all(), (room.id, "an up-facing face read as floor")
        assert not surf.standable[:len(tri)][mine].any(), room.id
        assert surf.solid[:len(tri)][mine].all(), (room.id, "a face the walk gate walks through")


def test_the_gate_refuses_a_row_of_boulders_between_two_doors():
    """A room with a door west and east, and boulders wall to wall across it."""
    row = [Feature(BOULDER, solid_plan("square", 0.0, -44.0 + 12.0 * k, 12.0, random.Random(k)), height=7.0)
           for k in range(8)]
    row.append(Feature(BOULDER, solid_plan("square", 0.0, 49.0, 2.0, random.Random(9)), height=7.0))
    middle = RoomSpec("a", 0.0, 0.0, width=120.0, depth=100.0, height=40.0, open_walls=["W", "E"], features=row)
    east = RoomSpec("b", 220.0, 0.0, width=100.0, depth=60.0, height=40.0, open_walls=["W"])
    west = RoomSpec("c", -220.0, 0.0, width=100.0, depth=60.0, height=40.0, open_walls=["E"])
    spec = ZoneSpec(name="f", zone_type="dungeon", safe_point=(0.0, 0.0, 1.0))
    spec.rooms = [middle, east, west]
    spec.corridors = [CorridorSpec("e", 60.0, 0.0, 170.0, 0.0, width=18.0, height=30.0, from_room="a", to_room="b"),
                      CorridorSpec("w", -60.0, 0.0, -170.0, 0.0, width=18.0, height=30.0, from_room="a",
                                   to_room="c")]
    _ensure_materials(spec)

    def verdict():
        surf = build_walk_surface(build_mesh(spec).to_ter("f"), AGENT, spec=spec)
        return check_features(surf, middle, spec, AGENT)

    refused = verdict()
    assert not refused.ok and "cut off" in refused.reason, refused.reason
    middle.features = row[:2]
    assert verdict().ok, "two of them leave a way through"


def test_a_boulder_in_a_room_of_laid_stone_wears_rock():
    """S-500-Req-13: a sunken ruin's fallen rock is not papered in its brick."""
    plan = ZonePlan(name="t", zone_type="dungeon", room_count=8, layout="graph", features="dense",
                    dungeon_theme="sunken_ruin")
    spec = plan_to_spec(plan.validate(), seed=3)
    ter = TerFile.from_bytes(build_mesh(spec).to_ter("f").to_bytes(), "f")
    names = _arrays(ter)[2]
    rocks = list(_over_outlines(spec, ter))
    assert any(resolve(room.wall_material).family not in NATURAL for room, _feat, _over in rocks), \
        "a boulder in a room of laid stone"
    for room, _feat, over in rocks:
        assert {resolve(name).family for name in names[over]} == {"cave_rock"}, room.id


@pytest.mark.parametrize("form", ("", "abandoned_", "ruined_"))
@pytest.mark.parametrize("theme", sorted(t.name for t in themes()))
def test_the_rock_a_boulder_asks_for_is_rock(theme, form):
    for tex_set in (f"{theme}_{form}".rstrip("_"), f"gnoll_{theme}_{form}".rstrip("_")):
        room = RoomSpec("a", 0.0, 0.0, wall_material=f"{tex_set}_wall")
        natural = resolve(room.wall_material).family in NATURAL
        assert rubble_material(room) == (room.wall_material if natural else f"{tex_set}_rock_wall")
        assert resolve(f"{tex_set}_rock_wall").family == "cave_rock", tex_set


def test_a_bone_rooms_fallen_rock_is_of_the_stone_under_the_bones():
    room = RoomSpec("a", 0.0, 0.0, wall_material="craft_ossuary_wall", wall_base="tomb_wall")
    assert rubble_material(room) == "tomb_rock_wall"
    room.wall_base = "tomb_rock_wall"
    assert rubble_material(room) == "tomb_rock_wall"


@pytest.mark.parametrize("form", ("square", "cut", "rough"))
def test_the_rock_is_the_same_from_the_same_seed_and_another_from_another(form):
    plan = solid_plan(form, 3.0, -4.0, 11.0, random.Random(5))
    rock = grown_rock(plan, 7.0, random.Random("a"))
    assert grown_rock(plan, 7.0, random.Random("a")) == rock
    assert grown_rock(plan, 7.0, random.Random("b")) != rock
    assert max(z for face in rock.sides for _x, _y, z in face) == 7.0, "the big rock's peak"


@pytest.mark.parametrize("seed", range(20))
@pytest.mark.parametrize("height", (4.0, 7.0, 20.0))
def test_every_rock_has_a_blunt_top(height, seed):
    """The ring of corners under the peak stands high and wide: each at least 0.84 of the rock's
    height up, and the ring a third of the way out to the foot's edge, on the mean of its
    corners (the corners of one ring stand unevenly)."""
    half = [(0.0, 0.0), (4.0, 0.0), (4.0, 8.0), (0.0, 8.0)]
    saddle = (0.0, 4.0, 0.46 * height)
    faces = _one_rock(half, saddle, height, 4, 3, random.Random(seed))
    peak = max((p for face in faces for p in face), key=lambda p: p[2])
    crown = {p for face in faces if peak in face for p in face if p != peak}
    assert len(crown) == 3 and peak[2] == height
    assert min(z for _x, _y, z in crown) >= 0.84 * height
    middle = (2.0, 4.0)
    out = [math.dist(middle, (x, y)) / math.dist(middle, _edge_hit(half, middle, math.atan2(y - middle[1], x - middle[0])))
           for x, y, _z in crown]
    assert sum(out) / len(out) >= 1 / 3, "a spike"


def test_every_boulder_of_the_three_zones_can_be_laced(zone):
    """A crown that stuck out of its shoulder could not be laced to it."""
    for room, feat, _tris, _normals in zone[2]:
        height = feat.height if feat.height > 0 else room.height
        for stream in range(20):
            assert grown_rock(feat.plan, height, random.Random(stream)).sides


def test_a_boulders_picture_runs_on_over_its_edges_at_its_own_size(zone):
    """Each rock is one piece of picture, cut once: at most a quarter of the edges two faces
    share are broken by more than a twentieth of a picture, and no face shows the picture at
    under 0.6 or over 1.5 times its size."""
    spec, ter, boulders = zone
    place = np.array([(p.u, p.v) for p in ter.vertices])[np.array([(p.v1, p.v2, p.v3) for p in ter.polygons])]
    tri = _arrays(ter)[0]
    density = {r.id: spec.materials[r.wall_material].texel_density for r in spec.rooms}
    scales = {rid: 1.0 / d if d else DEFAULT_UV_SCALE for rid, d in density.items()}
    shared = broken = 0
    for room, _feat, tris, normals in boulders:
        underside = (np.abs(tris[:, :, 2] - room.floor_z) <= ON).all(axis=1) & (normals[:, 2] < -0.999)
        keys = {frozenset(map(_key, t)) for t in tris[~underside]}
        mine = [i for i, t in enumerate(tri) if frozenset(map(_key, t)) in keys]
        edges = {}
        for i in mine:
            corners, places = tri[i] * scales[room.id], place[i]
            e1, e2 = corners[1] - corners[0], corners[2] - corners[0]
            along = e1 / np.linalg.norm(e1)
            normal = np.cross(e1, e2)
            across = np.cross(normal / np.linalg.norm(normal), along)
            surface = np.array([[np.linalg.norm(e1), e2 @ along], [0.0, e2 @ across]])
            picture = np.stack([places[1] - places[0], places[2] - places[0]], axis=1)
            size = np.linalg.svd(picture @ np.linalg.inv(surface), compute_uv=False)
            # A needle narrower than 0.15 u shows no picture: where the cleft all but meets a corner.
            longest = max(np.linalg.norm(e1), np.linalg.norm(e2), np.linalg.norm(e2 - e1))
            if np.linalg.norm(normal) >= 0.15 * scales[room.id] * longest:
                assert 0.6 <= size.min() and size.max() <= 1.5, (room.id, size)
            for a, b in ((0, 1), (1, 2), (2, 0)):
                ends = sorted(((_key(tri[i][a]), place[i][a]), (_key(tri[i][b]), place[i][b])),
                              key=lambda end: end[0])
                edges.setdefault((ends[0][0], ends[1][0]), []).append(np.array([ends[0][1], ends[1][1]]))
        for twice in edges.values():
            if len(twice) == 2:
                shared += 1
                broken += np.linalg.norm(twice[0] - twice[1], axis=1).max() > 0.05
    assert shared and broken <= 0.25 * shared, (broken, shared)
