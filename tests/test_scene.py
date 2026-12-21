"""
tests/test_scene.py
-------------------
A scene saves to a file and loads back equal, and a file that is no scene is refused by name.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

import scene.store
from scene import (CUTOUT, Instance, Light, Marker, Material, Mesh, Model, Scene, Texture, Volume,
                   load, save)


def _mesh(**more) -> Mesh:
    return Mesh(positions=[[0.1, -0.0, 1 / 3], [math.pi, 2.0, 1e-300], [0.0, 1.0, 1e9 + 0.1]],
                normals=[[0.0, 0.0, 1.0]] * 3, uv=[[0.0, 0.1], [0.2, 0.3], [0.7, 1 / 7]],
                triangles=[[0, 1, 2], [2, 1, 0]], material=[0, -1], solid=[True, False], **more)


def everything() -> Scene:
    """One of each thing a scene holds, with every optional field set somewhere."""
    pixels = np.arange(2 * 3 * 4, dtype=np.uint8).reshape(2, 3, 4)
    world = Model("ter_all", "world",
                  _mesh(uv2=[[0.1, 0.9]] * 3, colour=[[1, 2, 3, 255]] * 3, blend=[0.1, 0.2, 1 / 3]),
                  [Material("rock", "rock", "lava", glows=True,
                            extras={"eq": {"properties": [["e_fShininess0", 0, 0.1]]}})],
                  extras={"eq": {"listed": None, "blend_rest": np.array([0.9, 0.8, 2 / 3])}})
    return Scene(
        name="all", world=world, models=[Model("tree", "tree", _mesh(),
                                               [Material("leaf", surface=CUTOUT)])],
        instances=[Instance("veg_0000", "tree", (0.1, 0.2, 0.3), 1 / 3, 0.1, -0.2, 1.1,
                            {"eq": {"a": [1, True, None, "é"]}})],
        lights=[Light("torch", (1.0, 2.0, 0.1), (1.0, 0.6, 0.25), 30.0)],
        volumes=[Volume("pool", "water", (0.0, 0.1, 0.2), (3.0, 4.0, 5.0))],
        markers=[Marker("gate_1", "gate", (1.0, 2.0, 3.0), {"tier": 1})],
        textures={"rock": Texture("rock", pixels),
                  "lava": Texture("lava", pixels[::-1], ("lava", "rock"), 90,
                                  {"eq": {"file": "lava.dds"}})})


def test_a_scene_loads_back_equal(tmp_path):
    made = everything()
    path = tmp_path / "all.scene"
    save(made, path)
    assert list(tmp_path.iterdir()) == [path]
    back = load(path)
    assert back == made
    assert back.world.mesh.positions.dtype == np.float64
    # Equality is worth something only if it sees one bit of one position.
    back.world.mesh.positions[0, 0] = np.nextafter(0.1, 1.0)
    assert back != made


def test_other_files_are_refused(tmp_path, monkeypatch):
    path = tmp_path / "x.scene"
    path.write_bytes(b"not a zip")
    with pytest.raises(ValueError, match="not a scene file"):
        load(path)
    np.savez(tmp_path / "x.npz", scene=np.array([{}], dtype=object), allow_pickle=True)
    with pytest.raises(ValueError, match="not a scene file"):
        load(tmp_path / "x.npz")
    monkeypatch.setattr(scene.store, "VERSION", 2)
    save(everything(), path)
    monkeypatch.undo()
    with pytest.raises(ValueError, match="version 2; this code reads 1"):
        load(path)


@pytest.mark.parametrize("value", [(1, 2), np.float32(1.0), {1: 2}])
def test_extras_that_would_not_come_back_the_same_are_refused(tmp_path, value):
    made = everything()
    made.world.extras["eq"]["bad"] = value
    with pytest.raises(TypeError, match="a scene"):
        save(made, tmp_path / "x.scene")
