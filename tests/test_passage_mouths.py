"""Where a passage meets a room (S-502-Req-3): no water lies on a bridge, no laid passage opens
bare into a rock wall, no corner cut stands past a low roof, a rock passage's sloping roof keeps
its picture's size, and a framed doorway's stone lining crosses the whole roof."""

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from ai.themes import themes
from generators.geometry import _corridor_openings, build_mesh, room_water_line
from generators.materials import mouth_stone
from generators.semantics import FLOOD_MATERIAL
from generators.textures.recipes import INSIDE_PREFIX
from generators.zone_spec import RegionSpec
from tests.test_bridges import DECK_Z, bridge_spec


def _faces(mesh, name):
    """The corners, (faces, 3, 3), of every face of *mesh* that wears material *name*."""
    index = next((m.index for m in mesh.materials if m.name == name), None)
    return np.array([[(mesh.vertices[i].x, mesh.vertices[i].y, mesh.vertices[i].z)
                      for i in (p.v1, p.v2, p.v3)]
                     for p in mesh.polygons if p.material == index]).reshape(-1, 3, 3)


def _flooded_bridge(along_x):
    """A bridge whose "from" room is flooded 3.6 u deep, over its end of the deck."""
    spec = bridge_spec(along_x=along_x)
    room = spec.rooms[0]
    spec.add_material(FLOOD_MATERIAL, f"{FLOOD_MATERIAL}.dds", shader="Opaque_MaxCB1.fx",
                      color=(58, 104, 128))
    spec.regions.append(RegionSpec("flood", "water", room.center_x, room.center_y,
                                   DECK_Z + 1.8, room.width / 2, room.depth / 2, 1.8))
    assert room_water_line(room, spec) == pytest.approx(DECK_Z + 3.6)
    return spec


@pytest.mark.parametrize("along_x", [True, False])
def test_no_water_lies_on_a_bridge(along_x):
    """The room keeps its water, which ends at its doorway; none of it runs out over the deck."""
    spec = _flooded_bridge(along_x)
    room = spec.rooms[0]
    water = _faces(build_mesh(spec), FLOOD_MATERIAL)
    assert len(water), "the room has its water"
    (x0, y0, _), (x1, y1, _) = room.bounds
    assert (water[..., 0] >= x0 - 0.01).all() and (water[..., 0] <= x1 + 0.01).all()
    assert (water[..., 1] >= y0 - 0.01).all() and (water[..., 1] <= y1 + 0.01).all()


def _plan(theme, seed):
    """The spec of a 16-room graph dungeon of *theme*."""
    controls = dict(zone_type="dungeon", layout="graph", room_count=16, verticality="moderate",
                    dungeon_theme=theme)
    return plan_to_spec(ZonePlan.from_controls(controls, []), seed=seed, warnings=[])


def _bare_mouths(spec, mesh):
    """Each laid passage's mouth in a rock wall with no stone of its own on that wall plane."""
    bare = []
    for room in spec.rooms:
        for cor, end, side, c0, c1, top, floor in _corridor_openings(room, spec):
            stone = mouth_stone(spec, cor, end, room)
            if not stone or room.door_surround:
                continue
            axis = 0 if side in "EW" else 1
            plane = room.bounds[1 if side in "EN" else 0][axis]
            faces = _faces(mesh, stone)
            across, height = faces[..., 1 - axis], faces[..., 2]
            here = ((np.abs(faces[..., axis] - plane) < 0.05).all(axis=1)
                    & (across.max(axis=1) > c0 - 6) & (across.min(axis=1) < c1 + 6)
                    & (height.max(axis=1) > floor) & (height.min(axis=1) < top + 6))
            if not here.any():
                bare.append((room.id, cor.id, end, stone))
    return bare


#: Every dungeon theme, and the tomb whose judged room has such a mouth.
THEMES = sorted(t.name for t in themes())


@pytest.mark.parametrize("theme", ["tomb"] + [pytest.param(t, marks=pytest.mark.slow)
                                              for t in THEMES if t != "tomb"])
def test_no_laid_passage_opens_bare_into_a_rock_wall(theme):
    spec = _plan(theme, 1)
    assert _bare_mouths(spec, build_mesh(spec)) == []


def _triangle(mesh, polygon):
    """The three vertices of *polygon*, their places (3, 3) and its unit normal."""
    vertices = [mesh.vertices[i] for i in (polygon.v1, polygon.v2, polygon.v3)]
    points = np.array([(v.x, v.y, v.z) for v in vertices])
    normal = np.cross(points[1] - points[0], points[2] - points[0])
    length = np.linalg.norm(normal)
    return vertices, points, normal / length if length > 1.0 else None


def _drawn_out(mesh, polygon):
    """The most and the least the face shows its picture at, over the size the picture has."""
    vertices, points, _normal = _triangle(mesh, polygon)
    places = np.array([(v.u, v.v) for v in vertices]) / mesh._uv_scale[polygon.material]
    _turn, flat = np.linalg.qr(np.array([points[1] - points[0], points[2] - points[0]]).T)
    sides = np.array([places[1] - places[0], places[2] - places[0]]).T
    sizes = np.linalg.svd(sides @ np.linalg.inv(flat), compute_uv=False)
    return sizes[0], sizes[1]


@pytest.mark.parametrize("theme, seed", [("mine_delve", 2), ("corrupted_sanctum", 1)])
def test_a_rock_passages_sloping_roof_keeps_its_pictures_size(theme, seed):
    """No piece of a dug passage's roof shows its picture drawn out by a third (P-5-422)."""
    mesh = build_mesh(_plan(theme, seed))
    roofs = [p for p in mesh.polygons
             if mesh.materials[p.material].name.startswith(INSIDE_PREFIX)
             and mesh.materials[p.material].name.endswith("_ceiling")]
    roofs = [p for p in roofs if (n := _triangle(mesh, p)[2]) is not None and n[2] < 0]
    assert len(roofs) > 100
    drawn = [_drawn_out(mesh, p) for p in roofs]
    assert [(big, small) for big, small in drawn if big > 1.3 or small < 1 / 1.3] == []


def test_a_framed_doorways_lining_crosses_the_whole_roof():
    """Behind a framed doorway no piece of the passage's roof, level or sloping, stays rock
    where the frame's stone lines it: a flat piece turned to stone and a steep one left beside
    it read as a stray strip."""
    spec = _plan("corrupted_sanctum", 2)
    mesh = build_mesh(spec)
    assert mesh.ctx.reveals
    corridors = {c.id: c for c in spec.corridors}
    left = []
    for (cor_id, end), frame in mesh.ctx.reveals.items():
        axis = frame["axis"]
        for polygon in mesh.polygons:
            if mesh.materials[polygon.material].name != corridors[cor_id].ceiling_material:
                continue
            _vertices, points, normal = _triangle(mesh, polygon)
            middle = points.mean(axis=0)
            depth = frame["out"] * (middle[axis] - frame["at"])
            if (normal is not None and normal[2] < -0.2 and 0 < depth < 1.0
                    and frame["c0"] + 0.5 < middle[1 - axis] < frame["c1"] - 0.5
                    and abs(middle[2] - frame["top"]) < 6):
                left.append((cor_id, end, round(float(normal[2]), 2)))
    assert left == []
