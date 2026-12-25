"""The stills of a built zone (analyzer/still.py, step 498), on one small hand-made room."""

from __future__ import annotations

import os
import random
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest

from analyzer import still
from exporters.eq import archive
from scene import Material, Mesh, Model, Scene, Texture

#: The materials, by colour: the floor and three walls, the north wall, a solid block.
_COLOURS = {"grey": (128, 128, 128), "red": (200, 20, 20), "green": (20, 200, 20)}
_NORTH = 1


def _box(low, high, material: int, inward: bool):
    """The six sides of a box as (four corners, material), counter-clockwise seen from inside
    it (``inward``) or from outside."""
    middle = (np.add(low, high)) / 2
    out = []
    for axis in range(3):
        a, b = (axis + 1) % 3, (axis + 2) % 3
        for end in (low[axis], high[axis]):
            corners = []
            for u, v in ((low[a], low[b]), (high[a], low[b]), (high[a], high[b]), (low[a], high[b])):
                corner = [0.0, 0.0, 0.0]
                corner[axis], corner[a], corner[b] = end, u, v
                corners.append(corner)
            normal = np.cross(np.subtract(corners[1], corners[0]),
                              np.subtract(corners[2], corners[0]))
            if (normal @ (middle - corners[0]) > 0) != inward:
                corners.reverse()
            north = inward and axis == 1 and end == high[axis]
            out.append((corners, _NORTH if north else material))
    return out


@pytest.fixture(scope="module")
def zone(tmp_path_factory) -> still.Zone:
    """A 40 x 40 x 20 room, its north wall red, with a green block 12 u high in one corner,
    written as an .eqg and loaded back."""
    quads = (_box((-20, -20, 0), (20, 20, 20), 0, inward=True)
             + _box((5, 5, 0), (15, 15, 12), 2, inward=False))
    positions = np.array([corner for corners, _ in quads for corner in corners], dtype=float)
    triangles = np.array([[4 * q + a, 4 * q + b, 4 * q + c] for q in range(len(quads))
                          for a, b, c in ((0, 1, 2), (0, 2, 3))])
    normals = np.zeros_like(positions)
    normals[:, 2] = 1.0
    mesh = Mesh(positions, normals, np.zeros((len(positions), 2)), triangles,
                material=np.repeat([material for _, material in quads], 2),
                solid=np.ones(len(triangles), dtype=bool))
    textures = {name: Texture(name, np.full((4, 4, 4), (*colour, 255), np.uint8))
                for name, colour in _COLOURS.items()}
    world = Model("ter_box", "world", mesh, [Material(name, name) for name in _COLOURS])
    path = tmp_path_factory.mktemp("still") / "box.eqg"
    archive(Scene("box", world, textures=textures)).write_file(path)
    return still.load(path)


def _north(zone: still.Zone):
    eye = still.stand(zone, -5.0, -5.0, 0.0)
    return still.draw(zone, eye, (-5.0, 20.0, eye[2]), size=(120, 80))


def test_a_still_shows_the_wall_it_faces_in_that_walls_colour(zone):
    picture = _north(zone)
    red, green, blue = picture.image[40, 60].astype(int)
    assert red > 100 and red > 3 * green and red > 3 * blue
    assert picture.depth[40, 60] == pytest.approx(25.0, abs=0.01)


def test_a_missing_face_shows_as_void(zone):
    without_north = zone.keep(zone.material != _NORTH)
    picture = _north(without_north)
    assert tuple(picture.image[40, 60]) == still.VOID_COLOUR
    assert picture.face[40, 60] == -1


def test_stand_gives_an_eye_over_the_floor_and_refuses_a_point_inside_a_solid(zone):
    assert still.stand(zone, -5.0, -5.0, 0.0) == pytest.approx((-5.0, -5.0, still.EYE))
    assert still.stand(zone, 10.0, 10.0, 0.0) is None


def test_open_views_stand_over_a_floor_under_a_roof_and_apart(zone):
    found = still.open_views(zone, random.Random(3), 4)
    assert len(found) >= 2
    for view in found:
        eye = np.array(view.eye)
        assert still.cast(zone, eye, np.array([0.0, 0.0, -1.0]))[0] == pytest.approx(
            still.EYE, abs=0.5)
        assert 1 < still.cast(zone, eye, np.array([0.0, 0.0, 1.0]))[0] < 60
        level = np.array([view.toward[0] - eye[0], view.toward[1] - eye[1], 0.0])
        assert 25 < still.cast(zone, eye, level / np.linalg.norm(level))[0] < 160
    for first, second in combinations(found, 2):
        assert np.linalg.norm(np.subtract(first.eye, second.eye)) >= 15
    assert still.open_views(zone, random.Random(3), 4) == found


def test_load_real_says_what_is_missing(monkeypatch, tmp_path):
    monkeypatch.delenv("EQ_PATH", raising=False)
    with pytest.raises(FileNotFoundError, match="EQ_PATH is not set"):
        still.load_real("befallen")
    with pytest.raises(FileNotFoundError, match="befallen.s3d"):
        still.load_real("befallen", tmp_path)


_EQ = Path(os.environ.get("EQ_PATH", ""))


@pytest.mark.skipif(not (_EQ / "befallen.s3d").is_file(), reason="needs EQ_PATH with befallen.s3d")
def test_a_real_dungeon_loads_the_right_way_round():
    real = still.load_real("befallen")
    found = still.open_views(real, random.Random("befallen"), 3)
    assert len(found) == 3
    for view in found:                                  # the floor under each eye faces up
        front, back = still.cast(real, np.array(view.eye), np.array([0.0, 0.0, -1.0]))
        assert front == pytest.approx(still.EYE, abs=0.5) and front < back
    picture = still.draw(real, found[0].eye, found[0].toward, size=(220, 138))
    assert (picture.face >= 0).all()                    # no pixel sees nothing

