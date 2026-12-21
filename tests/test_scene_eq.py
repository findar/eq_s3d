"""
tests/test_scene_eq.py
----------------------
A scene to an archive, byte for byte (step 463 tasks 2 and 3). The corpus (``scripts/equiv.py``)
proves it on real zones; here one tiny zone goes through a saved scene, and hand-made meshes cover
what a tiny zone has none of.
"""

from __future__ import annotations

import random

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.shipped import ShippedMesh, placed_in
from core.ter import (FLAG_PASSABLE, POLYGON, PROP_DIFFUSE, PROP_DIFFUSE1, SHADER_BLEND,
                      SHADER_CHROMA, VERTEX_V3, Material, MaterialProperty, Polygon, TerFile, Vertex)
from core.zon import ZonFile
from exporters.eq import archive, entries
from exporters.eq.read import load_ter_from_eqg, placed_models, read_scene
from generators import to_scene
from generators.builder import ZoneBuilder, placed_key
from generators.textures.dds import rgba_to_dds
from generators.zone_spec import ZoneSpec
from scene import CUTOUT, Instance, Mesh, Model, Scene, Texture, load, save
from scene import Material as SceneMaterial


def test_a_builds_scene_saved_and_loaded_gives_its_archive(tmp_path):
    """The corpus pins what a build writes from the scene in memory; this is the scene it hands
    on, through a file. Two rooms and no Props, so it needs no EverQuest install."""
    spec = plan_to_spec(ZonePlan(name="tiny", zone_type="dungeon", room_count=2), seed=4)
    built = ZoneBuilder(spec).build(tmp_path, write_glb=False)
    save(built.scene, tmp_path / "tiny.scene")
    back = load(tmp_path / "tiny.scene")
    assert back == built.scene
    # Less the archive's last four bytes, its write time.
    assert archive(back).to_bytes()[:-4] == built.eqg_path.read_bytes()[:-4]


def test_the_gate_reads_what_the_archive_holds(tmp_path):
    """The walk gate judges a build's scene, so what it reads must be the archive's to the last
    bit: a build with ground that fades, trees, Sites and rooms. The archive is read here by
    ``TerFile`` and the ZON, by no code the gate uses."""
    spec = plan_to_spec(ZonePlan(name="ships", zone_type="outdoor_dungeon", size="small", room_count=5), seed=2)
    built = ZoneBuilder(spec).build(tmp_path, write_glb=False)

    def same(mesh, ter):
        assert [m.name for m in mesh.materials] == [m.name for m in ter.materials]
        for name in (*VERTEX_V3.names, *POLYGON.names):
            if name != "color":                     # the gate reads none
                assert np.array_equal(mesh.column(name), ter.column(name)), name

    ter, _name = load_ter_from_eqg(built.eqg_path)
    assert any(m.second for m in built.scene.world.materials)
    same(ShippedMesh(built.scene.world), ter)
    here, there = placed_in(built.scene), placed_models(built.eqg_path)
    assert placed_key(here) == placed_key(there)
    assert {p.kind for p in here} == {"tree", "structure"}
    for a, b in {p.model_name: (p, q) for p, q in zip(here, there)}.values():
        same(a.model, b.model)
    # And the scene made of the archive, for a caller with only the file, is the same again.
    back = read_scene(built.eqg_path)
    same(ShippedMesh(back.world), ter)
    assert [(k, p.kind) for k, p in zip(placed_key(here), here)] == [
        (k, p.kind) for k, p in zip(placed_key(placed_in(back)), placed_in(back))]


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
