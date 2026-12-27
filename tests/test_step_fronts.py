"""The fronts of steps and the posts of a timber frame (step 497 task 15, S-497-Req-9).

A step's front is one course of whole cut stones on a laid floor and the floor's own picture on
natural ground, never the wall's picture behind it, so a flight can be told from the wall.
"""
from __future__ import annotations

import functools

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.geometry import _ensure_materials, build_mesh
from generators.stonework import TIMBER, add_stone_materials, dressed_of
from generators.textures.recipes import resolve
from generators.transitions import load_doorways
from generators.zone_spec import CorridorSpec, ZoneSpec

#: A fortress with three stair towers, a spiral, three sunken floors and a timber frame.
FORTRESS_SEED = 1451208788
#: A step is no higher than this, and no flight narrower than that (a pit's own sides, cut in
#: pieces beside a flight, are).
RISER = 3.0
NARROWEST = 7.5


@functools.lru_cache(maxsize=None)
def _fortress():
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme="fortress", layout="graph",
                    verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=FORTRESS_SEED)
    return spec, build_mesh(spec)


def _stepped(floor, wall):
    """A corridor of six hand-counted steps between walls of ``wall``."""
    spec = ZoneSpec(name="steps", zone_type="dungeon")
    spec.corridors.append(CorridorSpec("s", from_x=0, from_y=0, to_x=60, to_y=0, from_z=0.0, to_z=12.0,
                                       width=20, height=20, steps=6, floor_material=floor,
                                       wall_material=wall, ceiling_material=wall))
    for name in {floor, wall}:
        spec.add_material(name, f"{name}.dds")
    _ensure_materials(spec)
    add_stone_materials(spec)
    return spec, build_mesh(spec)


def _faces(mb):
    """Every face of ``mb``: (corners (N, 3, 3), uvs (N, 3, 2), unit normals, material names)."""
    corners = np.array([[(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z) for i in (p.v1, p.v2, p.v3)]
                        for p in mb.polygons])
    uvs = np.array([[(mb.vertices[i].u, mb.vertices[i].v) for i in (p.v1, p.v2, p.v3)]
                    for p in mb.polygons])
    normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    size = np.linalg.norm(normals, axis=1)
    names = np.array([mb.materials[p.material].name for p in mb.polygons])
    return corners, uvs, normals / np.where(size > 1e-9, size, 1.0)[:, None], names


def _floor_at(treads, x, y, z) -> bool:
    """Whether one of the up-facing triangles ``treads`` covers (x, y) at height ``z``."""
    level = treads[np.all(np.abs(treads[:, :, 2] - z) < 1e-3, axis=1)]
    if not len(level):
        return False
    a, b, c = level[:, 0, :2], level[:, 1, :2], level[:, 2, :2]
    inside = np.ones(len(level), bool)
    for p, q in ((a, b), (b, c), (c, a)):
        inside &= (q[:, 0] - p[:, 0]) * (y - p[:, 1]) - (q[:, 1] - p[:, 1]) * (x - p[:, 0]) >= -1e-6
    return bool(inside.any())


def _heights_over(treads, low):
    """The heights of the up-facing triangles that stand less than a body's height over ``low``."""
    z = np.unique(np.round(treads[:, 0, 2], 3))
    return z[(z > low + 0.05) & (z < low + 8.0)]


def _fronts(mb, off_rims=()):
    """The faces of ``mb`` that are a step's front, as (index, material name, uvs): upright, at
    most a step high, at least ``NARROWEST`` across, with floor just behind its head and open floor
    just in front of its foot (not the hidden back of the next step's block). Faces on the edge
    of a sunken floor (``off_rims``, boxes) are the pit's own sides and are left out."""
    corners, uvs, normals, names = _faces(mb)
    treads = corners[normals[:, 2] > 0.99]
    out = []
    for i, (tri, normal) in enumerate(zip(corners, normals)):
        low, high = tri[:, 2].min(), tri[:, 2].max()
        if abs(normal[2]) > 1e-3 or not 0.3 < high - low <= RISER or np.ptp(tri[:, :2], axis=0).max() < NARROWEST:
            continue
        mid = tri.mean(axis=0)
        if any(x0 - 0.01 <= mid[0] <= x1 + 0.01 and y0 - 0.01 <= mid[1] <= y1 + 0.01
               and (min(abs(mid[0] - x0), abs(mid[0] - x1)) < 0.01 and abs(normal[0]) > 0.9
                    or min(abs(mid[1] - y0), abs(mid[1] - y1)) < 0.01 and abs(normal[1]) > 0.9)
               for x0, y0, x1, y1 in off_rims):
            continue
        behind, ahead = mid - normal * 0.2, mid + normal * 0.2
        covered = any(_floor_at(treads, ahead[0], ahead[1], z) for z in _heights_over(treads, low))
        if not covered and _floor_at(treads, behind[0], behind[1], high) \
                and _floor_at(treads, ahead[0], ahead[1], low):
            out.append((i, names[i], uvs[i]))
    return out


def _risers_across_x(mb):
    """The risers of a corridor that runs along x, as (material name, uvs): upright across it."""
    corners, uvs, normals, names = _faces(mb)
    return [(name, uv) for tri, uv, normal, name in zip(corners, uvs, normals, names)
            if abs(normal[0]) > 0.99 and np.ptp(tri[:, 2]) <= RISER and np.ptp(tri[:, 1]) > 19.0]


def _sunken_boxes(spec):
    boxes = []
    for room in spec.rooms:
        for feat in room.features:
            if feat.kind == "sunken":
                xs, ys = [p[0] for p in feat.plan], [p[1] for p in feat.plan]
                boxes.append((min(xs), min(ys), max(xs), max(ys)))
    return boxes


def _walls(spec):
    return ({room.wall_material for room in spec.rooms} | {room.wall_base for room in spec.rooms}
            | {cor.wall_material for cor in spec.corridors})


def _shows_whole_stones(material, fronts):
    """The fronts in cut stone, together: each lies between the two edges of the one band of the
    picture the course is laid from, and each riser begins and ends on a joint. ``fronts`` is
    (corners, uvs) a triangle; a riser is the triangles of one upright plane at one height, which
    the mesh may cut along its length."""
    frame = resolve(material).params["frame"]
    risers = {}
    for tri, uvs in fronts:
        along, down = uvs[:, 0] * 256 / frame["along"], uvs[:, 1] * 256 / frame["band"]
        assert np.all(np.isclose(down, 0, atol=1e-4) | np.isclose(down, 1, atol=1e-4)), (material, down)
        normal = np.cross(tri[1] - tri[0], tri[2] - tri[0])
        normal /= np.linalg.norm(normal)
        key = (tuple(np.round(normal, 2)), round(float(normal @ tri[0]), 1), round(float(tri[:, 2].min()), 1))
        risers.setdefault(key, []).extend(along)
    for key, along in risers.items():
        ends = np.array([min(along), max(along)])
        assert np.allclose(ends, np.round(ends), atol=1e-4) and ends[1] - ends[0] > 0.5, (material, key, ends)


def test_no_steps_front_wears_the_walls_picture_in_a_fortress():
    spec, mb = _fortress()
    fronts = _fronts(mb, _sunken_boxes(spec))
    stone = dressed_of("fortress_floor", "fortress_wall")
    assert len(fronts) >= 60                        # its towers, spiral and sunken floors
    assert not {name for _i, name, _uv in fronts} & _walls(spec)
    corners = _faces(mb)[0]
    laid = [(corners[i], uvs) for i, name, uvs in fronts if name == stone]
    assert laid
    _shows_whole_stones(stone, laid)


def test_hand_counted_steps_on_a_laid_floor_show_whole_stones():
    _spec, mb = _stepped("fortress_floor", "fortress_wall")
    fronts = _risers_across_x(mb)
    assert len(fronts) == 2 * 6                     # six risers, two triangles each
    stone = dressed_of("fortress_floor", "fortress_wall")
    assert {name for name, _uv in fronts} == {stone}
    corners = [tri for tri, normal in zip(*_faces(mb)[0:3:2])
               if abs(normal[0]) > 0.99 and np.ptp(tri[:, 2]) <= RISER and np.ptp(tri[:, 1]) > 19.0]
    _shows_whole_stones(stone, [(tri, uv) for tri, (_name, uv) in zip(corners, fronts)])


def test_steps_on_natural_ground_wear_the_floor():
    _spec, mb = _stepped("cave_floor", "cave_wall")
    fronts = _risers_across_x(mb)
    assert len(fronts) == 2 * 6
    assert {name for name, _uv in fronts} == {"cave_floor"}


def test_steps_whose_zone_names_no_stone_keep_the_walls_picture():
    spec, _mb = _stepped("fortress_floor", "fortress_wall")
    del spec.materials[dressed_of("fortress_floor", "fortress_wall")]
    assert {name for name, _uv in _risers_across_x(build_mesh(spec))} == {"fortress_wall"}


@pytest.mark.parametrize("side", ["N", "S", "E", "W"])
def test_a_sunken_floors_flight_ends_in_cut_stone(side):
    from tests.test_floor_cuts import laid_cut, upright_faces

    spec, feat, mb = laid_cut(side)
    stone = dressed_of("fortress_floor", "fortress_wall")
    along = "x" if side in "NS" else "y"
    middle = sum(p[0 if side in "NS" else 1] for p in feat.plan) / len(feat.plan)
    # An end of the flight: an upright face 7 u to one side of its middle, under the floor.
    ends = [name for vs, name in upright_faces(mb)
            if abs(getattr(vs[0], "n" + along)) > 0.9
            and all(abs(abs(getattr(v, along) - middle) - 7.0) < 1e-3 for v in vs)
            and max(v.z for v in vs) < -0.5]
    assert ends and set(ends) == {stone}, set(ends)


def test_a_timber_posts_planks_stand_upright():
    spec, mb = _fortress()
    frames = [cor for cor in spec.corridors
              if cor.transition is not None and cor.transition.form == "frame"
              and cor.transition.material == TIMBER]
    assert frames
    corners, uvs, normals, names = _faces(mb)
    for cor in frames:
        t = cor.transition
        under = t.z + cor.height - t.lintel
        along, across = (0, 1) if t.along_x else (1, 0)
        line, middle = (t.x, t.y) if t.along_x else (t.y, t.x)
        mid = corners.mean(axis=1)
        posts = np.flatnonzero((names == TIMBER) & (np.abs(normals[:, 2]) < 1e-3)
                               & (np.abs(mid[:, along] - line) <= t.depth + 1e-3)
                               & (np.abs(mid[:, across] - middle) < cor.width / 2 + 3)
                               & (corners[:, :, 2].min(axis=1) < t.z))
        assert len(posts)
        for i in posts:
            # No post runs up behind the beam, and along a post the picture's u grows with height.
            assert corners[i, :, 2].max() <= under + 1e-3
            rise = corners[i, :, 2] - corners[i, 0, 2]
            scale = (uvs[i, :, 0] - uvs[i, 0, 0])[rise != 0] / rise[rise != 0]
            assert len(scale) and np.allclose(scale, scale[0]) and scale[0] > 0
            assert np.isclose(uvs[i, :, 1].min(), 0.0, atol=1e-5)          # a plank at the corner


#: A war city with two frames across passages of its iron wall.
WAR_CITY_SEED = 928760302


def test_a_frame_in_an_iron_wall_wears_the_casing_of_its_doorways():
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme="war_city", layout="graph",
                    verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=WAR_CITY_SEED)
    frames = [cor for cor in spec.corridors
              if cor.transition is not None and cor.transition.form == "frame"]
    assert frames and load_doorways()["war_city"][0] == "casing"
    worn = {room.door_surround for room in spec.rooms if room.door_surround}
    assert {cor.transition.material for cor in frames} <= worn
    corners, uvs, normals, names = _faces(build_mesh(spec))
    for cor in frames:
        t = cor.transition
        length = resolve(t.material).params["length"]
        along, across = (0, 1) if t.along_x else (1, 0)
        line, middle = (t.x, t.y) if t.along_x else (t.y, t.x)
        mid = corners.mean(axis=1)
        under = t.z + cor.height - t.lintel
        mine = (names == t.material) & (np.abs(mid[:, along] - line) <= t.depth + 1e-3) \
            & (np.abs(mid[:, across] - middle) < cor.width / 2 - 0.01) \
            & (mid[:, 2] > t.z) & (mid[:, 2] < t.z + cor.height)
        # A post's own cap, hidden under the beam, is narrow across: it is not a face anyone sees.
        mine &= (np.abs(normals[:, 2]) < 0.9) | (np.ptp(corners[:, :, across], axis=1) > 8.0)
        sides = np.flatnonzero(mine)
        assert len(sides)
        for i in sides:
            # How far the face goes across its bar, and how far one repeat goes along it.
            if abs(normals[i, 2]) > 0.9:                                    # the beam's underside
                wide, run = 2 * t.depth, across
            else:
                run = across if mid[i, 2] > under else 2
                wide = (t.lintel if mid[i, 2] > under else
                        t.jamb if abs(normals[i, along]) > 0.9 else 2 * t.depth)
            step = corners[i, :, run] - corners[i, 0, run]
            k = int(np.abs(step).argmax())
            repeat = abs(step[k] / (uvs[i, k, 0] - uvs[i, 0, 0]))
            bar = cor.width if run == across else under - t.z
            pieces = max(1, round(bar / (length * wide / 4)))       # whole quarters of a repeat
            assert repeat == pytest.approx(bar / pieces * 4, rel=1e-3), (cor.id, repeat, wide)
            assert repeat == pytest.approx(length * wide, rel=max(0.02, 0.5 / pieces + 0.02))
