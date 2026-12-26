"""
tests/test_gltf_export.py
-------------------------
The glTF export of a small scene made by hand, read back from its bytes: where things land and
which way they face, what the collider holds, and what is left out.
"""

from __future__ import annotations

import io
import json
import math
import struct

import numpy as np
import pytest
from PIL import Image

from core.paths import OutputRoot
from exporters import gltf
from scene import (CUTOUT, HIDDEN, SEE_THROUGH, Instance, Light, Marker, Material, Mesh, Model,
                   Scene, Texture, Volume)

M = gltf.METRES_PER_UNIT
_TYPES = {5126: "<f4", 5121: "u1", 5123: "<u2", 5125: "<u4"}


class Read:
    """A ``.glb`` read back."""

    def __init__(self, data: bytes) -> None:
        magic, version, size, length, kind = struct.unpack_from("<IIIII", data)
        assert (magic, version, size, kind) == (0x46546C67, 2, len(data), 0x4E4F534A)
        self.doc = json.loads(data[20:20 + length])
        self.data = data[28 + length:]
        self.nodes = {n["name"]: n for n in self.doc["nodes"]}

    def view(self, index: int) -> bytes:
        view = self.doc["bufferViews"][index]
        return self.data[view["byteOffset"]:view["byteOffset"] + view["byteLength"]]

    def values(self, index: int) -> np.ndarray:
        accessor = self.doc["accessors"][index]
        return np.frombuffer(self.view(accessor["bufferView"]),
                             _TYPES[accessor["componentType"]]).reshape(accessor["count"], -1)

    def parts(self, node: str) -> dict:
        """A node's mesh by material: each one's attributes, and its triangles' corners."""
        out = {}
        for part in self.doc["meshes"][self.nodes[node]["mesh"]]["primitives"]:
            read = {name: self.values(a) for name, a in part["attributes"].items()}
            read["corners"] = read["POSITION"][self.values(part["indices"]).reshape(-1, 3)]
            out[self.doc["materials"][part["material"]]["name"]] = read
        return out

    def picture(self, texture: str) -> Image.Image:
        source = next(t["source"] for t in self.doc["textures"] if t["name"] == texture)
        image = self.doc["images"][source]
        assert image["mimeType"] == "image/png"
        return Image.open(io.BytesIO(self.view(image["bufferView"])))

    def material(self, name: str) -> dict:
        return next(m for m in self.doc["materials"] if m["name"] == name)


def _flat(count: int, solid, **more) -> Mesh:
    """``count`` floor triangles facing up, each of its own material: the k-th at height k."""
    corner = np.array([[0.0, 0.0, 0.0], [10.0, 0.0, 0.0], [0.0, 20.0, 0.0]])
    return Mesh(positions=np.concatenate([corner + (0, 0, k) for k in range(count)]),
                normals=[[0.0, 0.0, 2.0]] * 3 * count, uv=[[0.0, 0.0], [1.0, 0.0], [0.0, 0.25]] * count,
                triangles=np.arange(3 * count).reshape(-1, 3), material=range(count), solid=solid,
                **more)


def small_scene() -> Scene:
    def picture(name: str, alpha: int = 255, **more) -> Texture:
        pixels = np.full((4, 8, 4), alpha, np.uint8)
        pixels[0, 0, :3] = (200, 0, 0)          # the top left
        return Texture(name, pixels, **more)

    world = Model("ter_small", "world", _flat(
        5, [True, True, False, False, True], blend=[1.0, 0.5, 0.0] * 5,
        colour=[[128, 128, 128, 255]] * 15),
        [Material("floor", "floor"), Material("floor2dirt", "floor", "dirt"),
         Material("water", "water", surface=SEE_THROUGH), Material("lava", "lava", glows=True),
         Material("shell", surface=HIDDEN)])
    bush = Model("bush", "tree", _flat(2, [True, False]),
                 [Material("bark", "floor"), Material("leaf", "leaf", surface=CUTOUT)])
    lamp = Model("stock_lamp", "prop", _flat(1, [True]), [Material("brass", "brass")])
    door = Model("door", "door", _flat(1, [True]), [Material("plank", "floor")])
    return Scene(
        "small", world, [bush, lamp, door],
        [Instance("bush_0", "bush", (100.0, 200.0, 30.0), yaw=0.7, pitch=-0.4, roll=0.3, scale=2.0),
         Instance("bush_1", "bush", (0.0, 0.0, 0.0)), Instance("lamp_0", "stock_lamp", (1.0, 2.0, 3.0))],
        [Light("torch", (1.0, 2.0, 3.0), (0.5, 0.25, 0.0), 40.0)],
        [Volume("pool", "water", (10.0, 20.0, -5.0), (3.0, 4.0, 5.0))],
        [Marker("safe_point", "safe_point", (5.0, 6.0, 7.0)),
         Marker("gate_1", "gate", (0.0, 0.0, 0.0), {"tier": 1})],
        {t.name: t for t in (picture("floor"), picture("dirt"), picture("leaf", 0), picture("brass"),
                             picture("water"), picture("lava", frames=("lava", "lava_f01"), frame_ms=90),
                             picture("lava_f01"))})


@pytest.fixture(scope="module")
def made() -> Read:
    return Read(gltf.glb(small_scene()))


def test_a_floor_stays_a_floor(made):
    """Z up becomes Y up by a quarter turn: a known point, and a floor's front still up."""
    assert made.nodes["safe_point"]["translation"] == pytest.approx([5 * M, 7 * M, -6 * M])
    floor = made.parts("world")["floor"]
    np.testing.assert_allclose(floor["corners"][0], [[0, 0, 0], [10 * M, 0, 0], [0, 0, -20 * M]], atol=1e-6)
    np.testing.assert_array_equal(floor["NORMAL"], [[0, 1, 0]] * 3)
    a, b, c = floor["corners"][0]
    assert np.cross(b - a, c - a)[1] > 0
    np.testing.assert_array_equal(floor["TEXCOORD_0"], [[0, 0], [1, 0], [0, 0.25]])
    assert made.picture("floor").getpixel((0, 0)) == (200, 0, 0)    # uv (0, 0) is the top left


def test_everything_is_there_but_the_stock_art(made):
    top = [made.doc["nodes"][k]["name"] for k in made.doc["scenes"][0]["nodes"]]
    assert top == ["world", "trees", "lights", "volumes", "markers", gltf.COLLISION]
    assert {n: len(made.nodes[n]["children"]) for n in top[1:-1]} == {
        "trees": 2, "lights": 1, "volumes": 1, "markers": 2}
    assert made.nodes["bush_0"]["mesh"] == made.nodes["bush_1"]["mesh"]
    assert made.nodes["pool"]["extras"] == {"kind": "water", "size": pytest.approx([6 * M, 10 * M, 8 * M])}
    assert made.nodes["gate_1"]["extras"] == {"kind": "gate", "tier": 1}
    # The door has a mesh and no node; the lamp, its picture and its collision are nowhere.
    assert [m["name"] for m in made.doc["meshes"]] == ["ter_small", "bush", "door", "collision"]
    assert "brass" not in [t["name"] for t in made.doc["textures"]]
    assert made.doc["asset"]["extras"]["left_out"] == {"models": 1, "placements": 1}


def test_a_packs_prop_is_exported():
    """S-465: a Prop from a pack (``prop_<pack>_<name>``) is the generator's own art, so it is
    drawn with its picture, a node where it stands and its collision; only stock art is left out."""
    scene = small_scene()
    stock = next(m for m in scene.models if m.name == "stock_lamp")
    scene.models.append(Model("prop_fixture_lamp", "prop", stock.mesh, stock.materials))
    scene.instances.append(Instance("lamp_1", "prop_fixture_lamp", (4.0, 5.0, 6.0)))
    got = Read(gltf.glb(scene))
    assert got.doc["asset"]["extras"]["left_out"] == {"models": 1, "placements": 1}
    assert [m["name"] for m in got.doc["meshes"]] == ["ter_small", "bush", "door", "prop_fixture_lamp", "collision"]
    assert [got.doc["nodes"][k]["name"] for k in got.nodes["props"]["children"]] == ["lamp_1"]
    assert "brass" in [t["name"] for t in got.doc["textures"]]
    assert len(got.parts(gltf.COLLISION)["collision"]["corners"]) == 6


def test_a_light(made):
    light, = made.doc["extensions"]["KHR_lights_punctual"]["lights"]
    assert light["range"] == pytest.approx(40 * M)
    # The scene's colour (0.5, 0.25, 0) is linear light, as glTF's is: nothing is decoded.
    assert light["color"] == pytest.approx([1.0, 0.25 / 0.5, 0.0])
    assert light["intensity"] == pytest.approx(0.5 * gltf.LIGHT_PER_METRE * 40 * M)


def test_the_collider_is_the_solid_triangles(made):
    """Drawn or hidden, the zone's and each placed model's, where the nodes put them."""
    corners = made.parts(gltf.COLLISION)["collision"]["corners"]
    assert [float(t[0, 1]) for t in corners[:3]] == pytest.approx([0, 1 * M, 4 * M])
    assert len(corners) == 5
    for k, name in enumerate(("bush_0", "bush_1"), start=3):
        node = made.nodes[name]
        *axis, w = node["rotation"]
        assert math.hypot(*axis, w) == pytest.approx(1.0)
        points = made.parts(name)["bark"]["corners"][0] * node["scale"]
        points = points + 2 * np.cross(axis, np.cross(axis, points) + w * points)
        np.testing.assert_allclose(corners[k], points + node["translation"], atol=1e-4)


def test_surfaces(made):
    parts = made.parts("world")
    assert sorted(parts) == ["floor", "floor2dirt", "lava", "water"]         # not the hidden shell
    # The weight is in the alpha, and the neutral grey is no tint.
    np.testing.assert_allclose(parts["floor2dirt"]["COLOR_0"] / 0xFFFF,
                               [[1, 1, 1, 1], [1, 1, 1, 0.5], [1, 1, 1, 0]], atol=1e-4)
    assert "COLOR_0" not in parts["floor"]
    assert made.material("floor2dirt")["extras"] == {"second": "dirt"}
    assert made.material("lava")["extras"] == {"frames": ["lava", "lava_f01"], "frame_ms": 90}
    assert "emissiveTexture" in made.material("lava")
    water = made.material("water")
    assert (water["alphaMode"], water["pbrMetallicRoughness"]["baseColorFactor"][3]) == (
        "BLEND", gltf.SHEET_ALPHA)
    assert made.material("leaf")["alphaMode"] == "MASK"
    assert [made.picture(t).mode for t in ("dirt", "leaf", "lava_f01")] == ["RGB", "RGBA", "RGB"]


def test_export_writes_one_file(tmp_path):
    made = small_scene()
    path, = gltf.export(made, None, OutputRoot(tmp_path))
    assert path.name == "small.glb"
    assert path.read_bytes() == gltf.glb(made)
