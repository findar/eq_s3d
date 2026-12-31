"""Step 497 task 19 (S-497-Req-11): a pillar that reaches its roof. In a laid room it is brick
between a stone foot and a moulded stone cap; in raw rock or ice it is a column wider at both
ends. Its foot is at the floor or the bed, its head at the roof all round, it has no open edge,
and nothing reads any part of it as floor.

The shapes are read over the twelve themes at seeds 1 to 3, and with gnolls, ogres and frogloks.
"""

import functools
import math
from collections import Counter

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from ai.themes import themes
from analyzer.traverse import check_features, AgentModel, build_walk_surface
from core.ter import TerFile
from generators import mapgeom
from generators.geometry import MeshBuilder, _ensure_materials, build_mesh, feature_top_faces
from generators.mesh.features import _add_pillar, _add_rock_pillar
from generators.semantics import flood_level
from generators.shapes.courses import corners_of, turn
from generators.shapes.pillars import (BODY, HEADS_APART, HIDDEN, INSIDE, ROCK, ground_of, head_out,
                                       lowest_ledge, pillar_of, reach_of, reaches_roof, scale_of)
from generators.stonework import DRESSED, pillar_stone
from generators.textures.sheet import load_sheet

THEMES = tuple(t.name for t in themes())
RACES = (("fortress", "gnoll"), ("wizard_lair", "ogre"), ("temple", "froglok"), ("mine_delve", "gnoll"),
         ("cave", "ogre"), ("sunken_ruin", "froglok"))
ZONES = [(theme, seed, "") for theme in THEMES for seed in (1, 2, 3)] + [
    (theme, 1, race) for theme, race in RACES]


@functools.lru_cache(maxsize=None)
def _spec(theme, seed, race):
    """The zone planned once a test run's worker, for the tests that only read it."""
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme=theme,
                    layout="graph", verticality="moderate", dungeon_race=race).validate()
    return plan_to_spec(plan, seed=seed)


def _pillars(spec):
    for room in spec.rooms:
        for feat in room.features:
            if reaches_roof(feat):
                kind, _body, _stone = pillar_stone(room.wall_material, room.wall_base, room.door_surround)
                water = flood_level(room, spec)
                water = -math.inf if water is None else water
                yield room, feat, pillar_of(room, feat, kind == DRESSED, water), water


def _depth(points, x, y):
    return min(turn(a, b, (x, y)) / math.dist(a, b) for a, b in zip(points, points[1:] + points[:1]))


def _key(point):
    return tuple(round(v, 4) for v in point)


def _faults(room, feat, sides, water):
    points = corners_of(feat.plan)
    scale = scale_of(points)
    ground = ground_of(room, points, head_out(room, feat), water)
    found = []
    edges = Counter()
    volume = 0.0
    for side in sides:
        ring = [_key(p) for p in side.corners]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            if a != b:
                edges[a, b] += 1
        for b, c in zip(side.corners[1:], side.corners[2:]):
            a = side.corners[0]
            volume += float(np.dot(np.subtract(a, (*points[0], ground.floor)),
                                   np.cross(np.subtract(b, a), np.subtract(c, a)))) / 6
    if any(edges[a, b] != edges[b, a] for a, b in edges):
        found.append("open")
    if volume <= 0:
        found.append("turned in")
    corners = [(side.part, p) for side in sides for p in side.corners]
    low = min(p[2] for _part, p in corners)
    high = max(p[2] for _part, p in corners)
    if abs(low - ground.foot) > 1e-6:
        found.append(f"foot at {low - ground.foot:.2f}")
    if not ground.low - 0.03 <= high <= room.floor_z + room.height + 1e-6 or abs(high - ground.high) > 0.03:
        found.append(f"head at {high - ground.high:.2f} of the roof")
    for side in sides:
        if side.part == HIDDEN:
            continue
        for x, y, z in side.corners:
            out = -_depth(points, x, y)
            allowed = 0.5 if z - ground.floor <= 9 * scale else 1.5
            if out > allowed * scale + 1e-3:
                found.append(f"{side.part} {out:.2f} out at {z - ground.floor:.1f} up")
            if side.part in (BODY, ROCK) and out < -INSIDE * scale - 1e-3:
                found.append(f"{side.part} {-out:.2f} inside")
    return sorted(set(found))


@pytest.mark.parametrize("zone", ZONES, ids=lambda z: f"{z[0]}-{z[1]}-{z[2] or 'man'}")
def test_every_pillar_is_closed_stands_on_the_floor_and_meets_its_roof(zone):
    spec = _spec(*zone)
    wrong, heads = [], []
    for room, feat, sides, water in _pillars(spec):
        wrong += [(room.id, fault) for fault in _faults(room, feat, sides, water)]
    assert not wrong, wrong[:8]
    for room in spec.rooms:
        stood = [f for f in room.features if reaches_roof(f)]
        for i, one in enumerate(stood):
            a = corners_of(one.plan)
            for other in stood[i + 1:]:
                b = corners_of(other.plan)
                apart = min(math.dist(p, q) for p in a for q in b)
                if apart >= 2 * 0.2 + HEADS_APART:
                    heads.append(apart - head_out(room, one) - head_out(room, other))
    assert min(heads, default=HEADS_APART) >= HEADS_APART - 1e-6


@pytest.mark.parametrize("zone", [z for z in ZONES if z[1] == 1], ids=lambda z: f"{z[0]}-{z[2] or 'man'}")
def test_few_triangles_past_its_body_and_its_ends(zone):
    """At most 70, not counting the two hidden ends, the rows of the body, the courses of a foot
    that goes down into a sunken floor, or what runs on above the lowest roof over its head,
    which is mostly in the rock."""
    spec = _spec(*zone)
    for room, feat, sides, water in _pillars(spec):
        points = corners_of(feat.plan)
        ground = ground_of(room, points, head_out(room, feat), water)
        shaft = sorted({round(min(p[2] for p in s.corners), 4) for s in sides if s.part == BODY})
        count = 0
        for side in sides:
            low = min(p[2] for p in side.corners)
            row = side.part == BODY and round(low, 4) in shaft[1:]
            sunk = max(p[2] for p in side.corners) <= ground.floor + 1e-6
            if side.part != HIDDEN and not row and not sunk and low < ground.low - 1e-6:
                count += len(side.corners) - 2
        assert count <= 70, (room.id, count)


def test_each_side_of_the_body_begins_and_ends_on_a_joint_with_whole_courses():
    from generators.mesh.features import _brick_layer
    spec = _spec("fortress", 3, "")
    room, feat, sides, _water = next(iter(_pillars(spec)))
    pitch, offset, columns = 40.0, 6.0, (0.0, 128.0)
    lay = _brick_layer(1 / 32, (pitch, offset, columns), sides)
    body = [s for s in sides if s.part == BODY]
    assert body
    for side in body:
        uvs = lay(side)
        us = sorted({round(u * 256, 3) for u, _v in uvs})
        assert us[0] == 0, us
        width = math.dist(side.corners[0][:2], side.corners[1][:2]) * 8          # dots at its size
        ends = [c + k * 256 for k in range(8) for c in columns]
        joint = min((e for e in ends if e > 0), key=lambda e: abs(e - width))
        expected = joint if abs(joint / width - 1) <= 1 / 3 else width
        assert abs(us[-1] - expected) < 0.01, (us, width)
    lows = [min(v for _u, v in lay(s)) * 256 for s in body]
    highs = [max(v for _u, v in lay(s)) * 256 for s in body]
    assert abs((min(lows) - offset) % pitch) < 0.01 or abs((min(lows) - offset) % pitch - pitch) < 0.01
    assert abs((max(highs) - offset) % pitch) < 0.01 or abs((max(highs) - offset) % pitch - pitch) < 0.01


def test_what_it_is_made_of_goes_by_the_wall():
    assert pillar_stone("war_city_rock_wall", "", "wizard_lair_doorframe_wall")[1:] == (
        "war_city_rock_wall", "war_city_rock_wall")
    assert pillar_stone("lava_wall", "base", "frame") == ("hewn", "lava_wall", "lava_wall")
    assert pillar_stone("war_city_wall", "", "craft_door_iron_wall") == (
        DRESSED, "war_city_wall", "craft_door_iron_wall")
    bones = pillar_stone("tomb_skull_wall", "tomb_wall", "tomb_doorframe_wall")
    assert bones == (DRESSED, "tomb_wall", "tomb_doorframe_wall")


@pytest.fixture(scope="module", params=(("fortress", 3), ("war_city", 3), ("ice_keep", 3), ("mine_delve", 3),
                                        ("sunken_ruin", 1)), ids=lambda z: z[0])
def built(request):
    from generators.mesh import features
    theme, seed = request.param
    spec = _spec(theme, seed, "")
    _ensure_materials(spec)
    mesh = build_mesh(spec)
    real = features._add_pillar
    features._add_pillar = lambda *_args: False
    try:
        plain = build_mesh(spec)
    finally:
        features._add_pillar = real
    return spec, mesh, plain


def _ter(mesh):
    return TerFile.from_bytes(mesh.to_ter("p").to_bytes(), "p")


def test_no_face_of_it_is_floor_and_every_room_reads_as_with_plain_pillars(built):
    from generators.room_context import contexts
    spec, mesh, plain = built
    ter = _ter(mesh)
    v = np.array([(p.x, p.y, p.z) for p in ter.vertices])
    tri = v[np.array([(p.v1, p.v2, p.v3) for p in ter.polygons])]
    up = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 2] > 0
    surface = build_walk_surface(ter, AgentModel(), spec=spec)
    assert not surface.standable[:len(tri)][feature_top_faces(tri, up, spec)].any()
    for room in spec.rooms:
        if any(reaches_roof(f) for f in room.features):
            assert check_features(surface, room, spec, AgentModel()).reason == "", room.id
    assert [c.to_dict() for c in contexts(spec, mesh)] == [c.to_dict() for c in contexts(spec, plain)]


def test_the_map_draws_no_line_round_a_ledge(built):
    """The walk gate's floor is cut along a pillar's foot, so its outline is there: no line of the
    map runs round a shoulder or a cap, at or over the top of the foot."""
    spec, mesh, _plain = built
    outline = mapgeom.extract_outline(_ter(mesh), spec.safe_point, spec=spec)
    assert len(outline.polylines) > 1
    for room in spec.rooms:
        for feat in room.features:
            if not reaches_roof(feat):
                continue
            ring = reach_of(corners_of(feat.plan))
            over = lowest_ledge(room, feat)
            near = [p for line in outline.polylines for p in line.points
                    if over <= p[2] < room.floor_z + room.height and _depth(ring, p[0], p[1]) >= 0]
            assert not near, (room.id, near[:3])


def test_a_sloping_foot_shows_one_size_on_wide_and_narrow_sides():
    """One stone over 5.3 u and over 3.2 u drew the wide sides out (task 21)."""
    spec = _spec("wizard_lair", 1, "")
    _ensure_materials(spec)
    stretched = {}
    for room in spec.rooms:
        for feat in room.features:
            if not reaches_roof(feat):
                continue
            mb = MeshBuilder()
            assert _add_pillar(mb, feat, room, spec)
            for p in mb.polygons:
                v = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
                tri = np.array([(a.x, a.y, a.z) for a in v])
                uv = np.array([(a.u, a.v) for a in v])
                normal = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                normal /= np.linalg.norm(normal)
                if not 0.05 < abs(normal[2]) < 0.95 or tri[:, 2].max() > room.floor_z + 6:
                    continue                                    # the foot's sloping faces only
                across = np.cross((0.0, 0.0, 1.0), normal)
                across /= np.linalg.norm(across)
                climb = np.cross(normal, across)                    # up the slope
                for a, b in ((0, 1), (1, 2), (2, 0)):               # each face has one level edge
                    edge = tri[b] - tri[a]
                    if abs(edge[2]) > 1e-6:
                        continue
                    apex = tri[3 - a - b]
                    along = abs(uv[b][0] - uv[a][0]) / np.linalg.norm(edge)      # pictures a unit
                    up = abs(uv[3 - a - b][1] - uv[a][1]) / abs((apex - tri[a]) @ climb)
                    stretched[room.id] = max(stretched.get(room.id, 1.0), along / up, up / along)
    assert stretched, "a pillar with a sloping foot"
    assert max(stretched.values()) < 1.4, stretched


class _Laid:
    """Stands for a mesh builder whose one picture takes ``1 / scale`` units: keeps the faces
    laid, as (corners, pictures' places)."""

    def __init__(self, scale):
        self._uv_scale, self.faces = {0: scale}, []

    def _add_face(self, corners, uvs, _normal, _material):
        self.faces.append((np.array(corners), np.array(uvs)))


def _drawn_out(corners, uvs):
    """How much further one way than the other a triangle's picture is drawn (1: not at all)."""
    edges = corners[1:] - corners[0]
    across = edges[0] / np.linalg.norm(edges[0])
    down = edges[1] - across * (edges[1] @ across)
    flat = edges @ np.array([across, down / np.linalg.norm(down)]).T
    most, least = np.linalg.svd(np.linalg.solve(flat, uvs[1:] - uvs[0]), compute_uv=False)
    return most / least


@pytest.mark.parametrize("zone", ZONES, ids=lambda z: "-".join(str(v) for v in z if v))
def test_a_rock_columns_picture_is_nowhere_cut_and_is_drawn_out_little(zone):
    """S-508-Req-3: whatever size the picture, it goes a whole number of times round, so faces
    that share a corner show the same spot of it there. By their area, most faces of a zone's
    columns are drawn out one way by no more than the sheet's give. Not every face: a column
    drawn in at its waist has faces its own shape draws further, never past ``worst``."""
    give, worst = load_sheet()["pillar"]["rock_give"], 1.75
    spec = _spec(*zone)
    hewn = [sides for room, _feat, sides, _water in _pillars(spec)
            if pillar_stone(room.wall_material, room.wall_base, room.door_surround)[0] != DRESSED]
    for repeat in (12.0, 24.0, 48.0, 96.0):             # units a picture takes
        over, area = 0.0, 0.0
        for sides in hewn:
            laid = _Laid(1 / repeat)
            _add_rock_pillar(laid, sides, 0)
            places = {}
            for side, (corners, uvs) in zip(sides, laid.faces):
                if not side.share:
                    continue
                for corner, place in zip(side.corners, uvs):
                    first = places.setdefault(corner, place)
                    assert abs(place[0] - first[0] - round(place[0] - first[0])) < 1e-6, (repeat, corner)
                    assert abs(place[1] - first[1]) < 1e-6, (repeat, corner)
                size = np.linalg.norm(np.cross(corners[1] - corners[0], corners[2] - corners[0])) / 2
                if size >= 1.0:                         # a sliver shows no picture to speak of
                    drawn = _drawn_out(corners, uvs)
                    assert drawn <= worst, (repeat, drawn)
                    area, over = area + size, over + size * (drawn > 1 + give)
        assert over <= 0.4 * area, (repeat, over / area)
