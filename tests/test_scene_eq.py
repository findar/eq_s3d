"""
tests/test_scene_eq.py
----------------------
A build to a scene and back to its archive, byte for byte (step 463 task 2). The corpus proves it
on real zones (``python scripts/scene_check.py``); here one tiny zone proves the check itself can
fail, and hand-made meshes cover what a tiny zone has none of.
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

import numpy as np
import pytest

from core.ter import (FLAG_PASSABLE, PROP_DIFFUSE, PROP_DIFFUSE1, SHADER_BLEND, SHADER_CHROMA,
                      Material, MaterialProperty, Polygon, TerFile, Vertex)
from core.zon import ZonFile
from exporters.eq import entries
from generators import to_scene
from generators.textures.dds import rgba_to_dds
from generators.zone_spec import ZoneSpec
from scene import CUTOUT, Instance, Mesh, Model, Scene, Texture
from scene import Material as SceneMaterial

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import equiv  # noqa: E402
import scene_check  # noqa: E402

#: Two rooms and no Props, so it needs no EverQuest install.
TINY = equiv.Case("tiny", "a test's own", {"zone_type": "dungeon", "room_count": 2}, 4,
                  install=False)


def test_a_tiny_build_comes_back_whole(tmp_path, capsys):
    assert scene_check.check([TINY], tmp_path) == 0, capsys.readouterr().out
    assert "1 archives" in capsys.readouterr().out


def test_a_dropped_hint_is_named(tmp_path, capsys, monkeypatch):
    convert = to_scene.to_scene

    def forgetful(*args, **kwargs):
        made = convert(*args, **kwargs)
        del made.world.extras["eq"]["listed"]       # the ZON writes the terrain in upper case
        return made
    monkeypatch.setattr(to_scene, "to_scene", forgetful)
    assert scene_check.check([TINY], tmp_path) == 1
    out = capsys.readouterr().out
    assert "tiny: tiny.zon: differs from byte" in out and "DIFFERENT: tiny" in out
    assert "ter_tiny.ter" not in out


@pytest.mark.parametrize("alpha", [False, True])
def test_pixels_to_dds_and_back(alpha):
    rng = np.random.default_rng(3)
    rgba = rng.integers(0, 256, (5, 7, 4), dtype=np.uint8)
    if not alpha:
        rgba[..., 3] = 255
    dds = rgba_to_dds(rgba[..., :3], rgba[..., 3] if alpha else None)
    pixels = to_scene._pixels("x.dds", dds)
    assert np.array_equal(pixels, rgba)
    assert rgba_to_dds(pixels[..., :3], pixels[..., 3]) == dds


def test_other_pictures_are_refused():
    with pytest.raises(ValueError, match="x.dds is not an uncompressed"):
        to_scene._pixels("x.dds", rgba_to_dds(np.zeros((4, 4, 3), np.uint8))[:-1])


@pytest.mark.parametrize("version, shader", [(2, SHADER_CHROMA), (3, SHADER_CHROMA),
                                             (3, SHADER_BLEND)])
def test_a_mesh_comes_back_byte_for_byte(version, shader):
    """Every column at full width, against ``TerFile``'s own writer: colours, a second UV that
    is a blend's weight or its own, passable triangles and one with no material."""
    rng = random.Random(version)
    ter = TerFile("ter_t", version=version)
    ter.materials = [Material(0, "m", shader, [
        MaterialProperty.float("e_fShininess0", 0.1), MaterialProperty.string(PROP_DIFFUSE1, "B.dds"),
        MaterialProperty.string(PROP_DIFFUSE, "a.dds"), MaterialProperty.int_("n", 7)])]
    ter.vertices = [Vertex(*(rng.uniform(-9e3, 9e3) for _ in range(8)), rng.getrandbits(32),
                           rng.random(), rng.random()) for _ in range(50)]
    ter.polygons = [Polygon(k, k + 1, k + 2, -1 if k == 3 else 0, FLAG_PASSABLE * (k % 2))
                    for k in range(48)]
    want = ter.to_bytes()
    grey = rgba_to_dds(np.full((2, 2, 3), 9, np.uint8))
    made = to_scene.to_scene(ZoneSpec("t"), ter, textures={"a.dds": grey, "B.dds": grey})
    assert made.world.materials[0].second == "b"
    assert entries(made)["ter_t.ter"] == want
    assert ter.to_bytes() == want, "the converter changed the mesh it read"


def test_a_scene_with_no_hints_still_makes_an_archive():
    """What a scene made elsewhere gets: names and shaders from the neutral fields."""
    mesh = Mesh(positions=np.eye(3), normals=np.eye(3), uv=np.zeros((3, 2)), triangles=[[0, 1, 2]],
                material=[0], solid=[True])
    bush = Model("bush", "tree", mesh, [SceneMaterial("leaf", "leaf", surface=CUTOUT)])
    files = entries(Scene("t", Model("ter_t", "world", mesh), [bush],
                          [Instance("bush_1", "bush", (1.0, 2.0, 3.0))],
                          textures={"leaf": Texture("leaf", np.zeros((4, 4, 4), np.uint8))}))
    assert sorted(files) == ["bush.mod", "leaf.dds", "t.zon", "ter_t.ter"]
    model = TerFile.from_bytes(files["bush.mod"])
    assert model.materials == [Material(0, "leaf", SHADER_CHROMA).add_diffuse("leaf.dds")]
    zon = ZonFile.from_bytes(files["t.zon"])
    assert zon.models[zon.objects[0].model_id] == "bush.mod"
