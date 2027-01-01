"""Asset packs (``packs/``, ``scripts/check_pack.py``; step 465): what a loaded model holds, what
is measured of it, and that a file or a manifest the tool can't use is refused by name.

Packs come from strangers, so the refusals are tested one by one: each says what to do about it.
"""

from __future__ import annotations

import io
import json
import struct
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_pack  # noqa: E402
import make_fixture_pack  # noqa: E402
from exporters.gltf.glb import Glb  # noqa: E402
from packs import PackError, PackModel, default_rules, load, measure  # noqa: E402
from scene import ADDS, CUTOUT, METRES_PER_UNIT, OPAQUE, SEE_THROUGH, Mesh  # noqa: E402

M = METRES_PER_UNIT
HEAD = '[pack]\nname = "kit"\nsource = "a test"\nauthor = "a test"\nlicence = "CC0-1.0"\n'
#: A cuboid's corners, x then y then z, and its triangles seen from outside.
CORNERS = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], dtype=float)
BOX = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1],
                [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])


def picture(size=(8, 8), colour=(200, 100, 50, 255)) -> np.ndarray:
    return np.full((size[1], size[0], 4), colour, np.uint8)


def box(low=(0, 0, 0), high=(1, 1, 1), pixels=None, material=None, node=None, normals=False) -> Glb:
    """A one-box file, in metres and Y up."""
    out = Glb({})
    points = np.array(low) + CORNERS * (np.array(high) - np.array(low, dtype=float))
    fields = {"POSITION": out.vertices(points, bounds=True), "TEXCOORD_0": out.vertices(CORNERS[:, :2])}
    if normals:
        fields["NORMAL"] = out.vertices((CORNERS - 0.5) / np.sqrt(0.75))
    look = {}
    if pixels is not None:
        look["baseColorTexture"] = {"index": out.add("textures", {"source": out.image("p", pixels)})}
    out.add("materials", {"name": "Old Wood!", "pbrMetallicRoughness": look, **(material or {})})
    out.add("meshes", {"primitives": [{"attributes": fields, "indices": out.indices(BOX), "material": 0}]})
    out.doc["scenes"] = [{"nodes": [out.add("nodes", {"mesh": 0, **(node or {})})]}]
    return out


@pytest.fixture
def make(tmp_path):
    """``make(entries, chair=<Glb or bytes>, ...)``: a pack folder of those files."""
    def made(entries='thing = { kind = "crate" }', head=HEAD, **files) -> Path:
        (tmp_path / "pack.toml").write_text(f"{head}\n[models]\n{entries}\n", encoding="utf-8")
        for name, file in (files or {"thing": box()}).items():
            (tmp_path / f"{name}.glb").write_bytes(file if isinstance(file, bytes) else file.to_bytes())
        return tmp_path
    return made


def only(folder: Path) -> PackModel:
    (model,) = load(folder).models.values()
    return model


def refused(folder: Path) -> str:
    with pytest.raises(PackError) as e:
        load(folder)
    return str(e.value)


# -- the mesh -----------------------------------------------------------------------------------


def test_axes_scale_and_node_transforms(make):
    """glTF's +X, +Y (up) and +Z (front) are the scene's +X, +Z and -Y, in units of a foot; a node's
    turn and move, and its parent's, are in the mesh."""
    m = only(make(thing=box(high=(1, 2, 3))))
    at = m.model.mesh.positions
    assert np.allclose(at.min(0) * M, (0, -3, 0)) and np.allclose(at.max(0) * M, (1, 0, 2))
    assert np.allclose((m.width * M, m.depth * M, m.height * M, m.below), (1, 3, 2, 0))
    assert m.front == "-y" and m.wall_side == "+y"

    # A quarter turn about Y takes +X to -Z; the parent lifts by 5 and doubles.
    s = float(np.sqrt(0.5))
    file = box(high=(1, 2, 3), node={"rotation": [0, s, 0, s], "translation": [0, 1, 0]})
    parent = file.add("nodes", {"children": [0], "scale": [2, 2, 2], "translation": [0, 5, 0]})
    file.doc["scenes"] = [{"nodes": [parent]}]
    at = only(make('thing = { kind = "crate", scale = 0.5 }', thing=file)).model.mesh.positions * M
    assert np.allclose(at.min(0), (0, 0, 3.5), atol=1e-6) and np.allclose(at.max(0), (3, 1, 5.5), atol=1e-6)


@pytest.mark.parametrize("normals", [False, True])
@pytest.mark.parametrize("node", [{}, {"scale": [-1, 1, 1]}, {"scale": [1, 3, 1]}])
def test_fronts_and_normals_face_out(make, node, normals):
    """Every triangle is counter-clockwise from outside, on a mirrored node too, and its normals
    agree; with none in the file each triangle is flat."""
    mesh = only(make(thing=box(node=node, normals=normals))).model.mesh
    a, b, c = (mesh.positions[mesh.triangles[:, k]] for k in range(3))
    face, middle = np.cross(b - a, c - a), mesh.positions.mean(0)
    assert (np.einsum("ij,ij->i", face, (a + b + c) / 3 - middle) > 0).all()
    assert (np.einsum("ij,ij->i", face, mesh.normals[mesh.triangles[:, 0]]) > 0).all()
    assert np.allclose(np.linalg.norm(mesh.normals, axis=1), 1)
    assert len(mesh.positions) == (8 if normals else 36)


def test_a_gltf_with_its_files_beside_it(make, tmp_path):
    file = box(pixels=picture())
    doc = {**file.doc, "buffers": [{"uri": "my%20chair.bin", "byteLength": len(file.data)}]}
    view = doc["bufferViews"][doc["images"][0].pop("bufferView")]
    at = view["byteOffset"]
    folder = make('thing = { kind = "crate", file = "in/thing.gltf" }')
    (tmp_path / "in").mkdir()
    (tmp_path / "in" / "my chair.bin").write_bytes(file.data)
    (tmp_path / "wood.png").write_bytes(file.data[at:at + view["byteLength"]])
    doc["images"][0]["uri"] = "../wood.png"         # out of its own folder, not out of the pack's
    (tmp_path / "in" / "thing.gltf").write_text(json.dumps(doc), encoding="utf-8")
    pack = load(folder)
    assert [t.pixels[0, 0].tolist() for t in pack.textures.values()] == [[200, 100, 50, 255]]


# -- materials ----------------------------------------------------------------------------------


def test_the_base_colour(make):
    """The picture, or the material's colour where it has none, or both, as sRGB; and what of the
    material a scene has a field for."""
    pack = load(make(
        'a = { kind = "crate" }\nb = { kind = "crate" }\nc = { kind = "crate" }\nd = { kind = "crate" }',
        a=box(pixels=picture()), d=box(pixels=picture()),
        b=box(material={"pbrMetallicRoughness": {"baseColorFactor": [0.5, 1, 0, 1]},
                        "emissiveFactor": [1, 0.5, 0]}),
        c=box(pixels=picture(colour=(255, 255, 255, 100)),
              material={"alphaMode": "MASK", "alphaCutoff": 0.3, "doubleSided": True})))
    a, b, c, d = (m.model for m in pack.models.values())
    assert [m.materials[0].surface for m in (a, b, c)] == [OPAQUE, OPAQUE, CUTOUT]
    assert [m.materials[0].glows for m in (a, b, c)] == [False, True, False]
    assert a.materials[0].name == "prop_kit_0_old_wood"
    texel = [pack.textures[m.materials[0].texture].pixels[0, 0].tolist() for m in (a, b, c)]
    assert texel == [[200, 100, 50, 255], [188, 255, 0, 255], [255, 255, 255, 255]]
    assert a.materials[0].texture == d.materials[0].texture and len(pack.textures) == 3
    assert len(c.mesh.triangles) == 24          # a cut-out drawn on both sides has both


def test_what_a_player_passes_through(make):
    """A see-through surface, and all of a model that says so; its kind decides when it doesn't."""
    glass = {"alphaMode": "BLEND"}
    pack = load(make('a = { kind = "crate" }\nb = { kind = "web" }\nc = { kind = "web", solid = true }\n'
                     'd = { kind = "crate", solid = false }', a=box(material=glass), b=box(), c=box(), d=box()))
    assert [m.collision for m in pack.models.values()] == ["passable", "passable", "solid", "passable"]
    assert pack.models["kit.a"].model.materials[0].surface == SEE_THROUGH
    assert pack.models["kit.a"].outline is None


# -- what is measured ---------------------------------------------------------------------------


# -- a flame ------------------------------------------------------------------------------------

ADD = "AddAlpha_MPLBasicA.fx"
FLAME = {"eq": {"shader": ADD}, "frames": ["fire", "fire_1", "fire_2"], "frame_ms": 130}


def torch(extras=FLAME, mode="BLEND", sizes=((8, 8),) * 3) -> Glb:
    """A stick with a flame of two crossed cards over it, as the art pipeline writes one: the
    material's extras name the adding shader and the loop's textures, its own first."""
    out = Glb({})

    def part(points, uv, triangles, material):
        fields = {"POSITION": out.vertices(np.array(points, dtype=float), bounds=True),
                  "TEXCOORD_0": out.vertices(np.array(uv, dtype=float))}
        return {"attributes": fields, "indices": out.indices(np.array(triangles)),
                "material": material}

    def textured(name, size, colour):
        return out.add("textures", {"name": name, "source": out.image(
            name, picture(size, colour))})

    wood = textured("wood", (8, 8), (90, 60, 30, 255))
    fire = [textured(name, size, (255, 150 - 40 * k, 20, 200))
            for k, (name, size) in enumerate(zip(("fire", "fire_1", "fire_2"), sizes))]
    out.add("materials", {"name": "wood", "pbrMetallicRoughness": {
        "baseColorTexture": {"index": wood}}})
    out.add("materials", {
        "name": "flame", "alphaMode": mode, "doubleSided": True, "emissiveFactor": [1, 1, 1],
        "pbrMetallicRoughness": {"baseColorTexture": {"index": fire[0]}},
        **({} if extras is None else {"extras": extras})})
    stick = (np.array([-0.05, 0, 0]) + CORNERS * (0.1, 0.6, 0.1)).tolist()
    parts = [part(stick, CORNERS[:, :2], BOX, 0)]
    uv = [[0, 1], [1, 1], [1, 0], [0, 0]]
    for across in (np.array([1.0, 0, 0]), np.array([0, 0, 1.0])):
        card = [across * x + (0, y, 0) for x, y in
                ((-0.15, 0.5), (0.15, 0.5), (0.15, 1.1), (-0.15, 1.1))]
        parts.append(part(card, uv, [[0, 1, 2], [0, 2, 3]], 1))
    out.add("meshes", {"primitives": parts})
    out.doc["scenes"] = [{"nodes": [out.add("nodes", {"mesh": 0})]}]
    return out


TORCH = 'thing = { kind = "torch" }'


def test_a_flame_adds_its_light_and_loops(make):
    pack = load(make(TORCH, thing=torch()))
    model, = pack.models.values()
    flame = next(m for m in model.model.materials if m.surface == ADDS)
    loop = pack.textures[flame.texture]
    assert loop.frames[0] == flame.texture and len(set(loop.frames)) == 3 and loop.frame_ms == 130
    assert [pack.textures[f].pixels[0, 0].tolist() for f in loop.frames] == [
        [255, 150, 20, 200], [255, 110, 20, 200], [255, 70, 20, 200]]
    assert not [f for f in check_pack.faults(pack) if f.field == "file"]
    mesh = model.model.mesh
    adds = mesh.material == model.model.materials.index(flame)
    assert adds.sum() == 8 and not mesh.solid[adds].any() and mesh.solid[~adds].all()


def test_a_flame_of_no_extras_stands_still(make):
    """The same file to a reader that knows neither key: a blended card of its first picture."""
    pack = load(make(TORCH, thing=torch(extras=None)))
    model, = pack.models.values()
    assert [m.surface for m in model.model.materials] == [OPAQUE, SEE_THROUGH]
    assert not any(t.frames for t in pack.textures.values())


def test_a_still_and_a_looping_flame_of_one_picture_are_two_textures(make):
    folder = make('a = { kind = "torch" }\nb = { kind = "torch" }', a=torch(),
                  b=torch(extras={"eq": {"shader": ADD}}))
    pack = load(folder)
    first = [next(m.texture for m in pack.models[f"kit.{k}"].model.materials if m.surface == ADDS)
             for k in "ab"]
    assert first[0] != first[1]
    assert [len(pack.textures[t].frames) for t in first] == [3, 0]


@pytest.mark.parametrize("file, says", [
    (dict(mode="OPAQUE"), "set its alphaMode to BLEND"),
    (dict(extras={"eq": {"shader": "Opaque_MaxCB1.fx"}}), "is the only one"),
    (dict(extras={"eq": "AddAlpha"}), "no table"),
    (dict(extras={"frames": ["fire", "fire_1"]}), "a loop has both"),
    (dict(extras={"frame_ms": 100}), "a loop has both"),
    (dict(extras={"frames": ["fire"], "frame_ms": 100}), "from 2 to 64"),
    (dict(extras={"frames": ["fire"] * 65, "frame_ms": 100}), "from 2 to 64"),
    (dict(extras={"frames": "fire", "frame_ms": 100}), "from 2 to 64"),
    (dict(extras={"frames": ["fire", 1], "frame_ms": 100}), "from 2 to 64"),
    (dict(extras={"frames": ["fire", "smoke"], "frame_ms": 100}), "0 of the file's textures"),
    (dict(extras={"frames": ["fire_1", "fire"], "frame_ms": 100}), "first frame is its own"),
    (dict(extras={"frames": ["fire", "fire_1"], "frame_ms": 0}), "from 1 to 10000"),
    (dict(extras={"frames": ["fire", "fire_1"], "frame_ms": 1.5}), "from 1 to 10000"),
    (dict(sizes=((8, 8), (16, 16), (8, 8))), "different sizes"),
    (dict(sizes=((8, 8), (8, 8), (9, 8))), "power of two"),
])
def test_a_wrong_flame_is_refused(make, file, says):
    assert says in refused(make(TORCH, thing=torch(**file)))


def test_a_built_torch_burns_in_every_file(tmp_path, monkeypatch):
    """S-509-Req-2: a build whose one pack is the torch: the ``.eqg`` adds its light and holds its
    loop, the page's and the engines' files say both, and each lit torch has one lamp, inside its
    flame."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from core.pfs import PfsArchive
    from core.ter import TerFile
    from exporters import gltf
    from exporters.gltf import preview
    from generators.builder import ZoneBuilder

    kit = tmp_path / "kit"
    kit.mkdir()
    (kit / "pack.toml").write_text(f"{HEAD}\n[models]\n{TORCH}\n", encoding="utf-8")
    (kit / "thing.glb").write_bytes(torch().to_bytes())
    monkeypatch.setenv("EQ_S3D_PACKS", str(kit))
    spec = plan_to_spec(ZonePlan(zone_type="dungeon", room_count=5, decor="dense"), 4)
    result = ZoneBuilder(spec).build(output_dir=tmp_path / "out")
    scene = result.scene
    (model,) = [m for m in scene.models if m.kind == "prop"]
    flame = next(k for k, m in enumerate(model.materials) if m.surface == ADDS)
    loop = scene.textures[model.materials[flame].texture]
    assert len(loop.frames) == 3 and loop.frame_ms == 130

    # One lamp a torch, in the middle of its flame, and no second one there.
    torches = [i for i in scene.instances if i.model == model.name]
    lamps = [lt for lt in scene.lights if lt.name.startswith("decor_light_")]
    assert torches and len(lamps) == len(torches)
    middle = model.mesh.positions[np.unique(model.mesh.triangles[model.mesh.material == flame])]
    wanted = [i.scale * preview._turn(i) @ middle.mean(0) + i.position for i in torches]
    assert np.allclose([lt.position for lt in lamps], wanted, atol=0.01)
    assert len({tuple(np.round(lt.position, 2)) for lt in lamps}) == len(lamps)

    arc = PfsArchive.from_file(result.eqg_path)
    ter = TerFile.from_bytes(arc.get(f"{model.name}.mod"), name="torch")
    assert [m.shader for m in ter.materials] == ["Opaque_MaxCB1.fx", ADD]
    assert arc.get(f"{loop.name}.txt").decode().split() == [
        "3", "130", *(f"{f}.dds" for f in loop.frames)]
    assert all(arc.get(f"{f}.dds") for f in loop.frames)
    # The client adds no baked shade to a flame: its corners are white.
    lit = next(arc.get(n) for n in arc.list_files() if n.startswith("decor_") and n.endswith(".lit"))
    colours = np.frombuffer(lit[8:], np.uint8).reshape(-1, 4)
    own = np.unique(model.mesh.triangles[model.mesh.material == flame])
    assert (colours[own, :3] == 255).all()

    for data, frames in ((result.glb_path.read_bytes(),
                          lambda doc, e: [doc["images"][doc["textures"][k]["source"]]["name"]
                                          for k in e["frames"]["textures"]]),
                         (gltf.glb(scene), lambda doc, e: e["frames"])):
        doc = json.loads(data[20:20 + struct.unpack_from("<I", data, 12)[0]])
        fire, = [m for m in doc["materials"] if m.get("extras", {}).get("adds")]
        assert fire["alphaMode"] == "BLEND" and fire["emissiveFactor"] == [1.0, 1.0, 1.0]
        assert frames(doc, fire["extras"]) == list(loop.frames)


def mesh_of(*boxes) -> Mesh:
    """Upright boxes, each (low, high) in units, as one solid mesh."""
    points = np.concatenate([np.array(a) + CORNERS * (np.array(b, float) - np.array(a)) for a, b in boxes])
    tris = np.concatenate([BOX + 8 * k for k in range(len(boxes))])
    n = len(tris)
    return Mesh(points, np.zeros_like(points), points[:, :2], tris, np.zeros(n), np.ones(n))


HUT = [((0, 0, 0), (1, 20, 10)), ((19, 0, 0), (20, 20, 10)), ((0, 19, 0), (20, 20, 10)), ((0, 0, 9), (20, 20, 10))]


def test_the_measures(make):
    m = only(make('thing = { kind = "torch", front = "+x" }', thing=box((-0.1, -0.5, 0), (0.4, 1.5, 1))))
    assert np.allclose([m.height * M, m.below * M, m.back * M], [1.5, 0.5, 0.1])
    assert m.wall_side == "-x" and m.solid_share == 1.0 and not m.walk_in and m.points == (0, 0)
    assert np.allclose(np.array(m.outline) * M, [(-.25, -.5), (.25, -.5), (.25, .5), (-.25, .5)], atol=0.01)
    # On a wall its middle hangs at its kind's height, wherever its origin is.
    assert m.over + (m.height - m.below) / 2 == pytest.approx(default_rules().kinds["torch"].middle)
    assert m.set == "neutral" and m.condition == "unknown" and m.category == "light"


def test_measured_as_the_stock_models_were():
    """Placement's distances were tuned to the stock catalogue's measures, so these agree with it.
    Its taper (``points``) is pinned: the stock catalogue's ``points_of`` read these meshes so before
    it was deleted (S-465 task 5)."""
    from analyzer.footprints import _hull
    from site_survey import measure_model

    spindle = Mesh([[0, 0, 0], [3, 0, 7], [-3, 3, 7], [-3, -3, 7], [0, 0, 20]], np.zeros((5, 3)), np.zeros((5, 2)),
                   [[0, 2, 1], [0, 3, 2], [0, 1, 3], [4, 1, 2], [4, 2, 3], [4, 3, 1]], np.zeros(6), np.ones(6))
    walled = mesh_of(*HUT[:3])
    closed = mesh_of(*HUT, ((0, 0, 0), (20, 1, 10)))
    for mesh, inside, points in ((mesh_of(*HUT), True, [0, 0]), (walled, False, [0, 0]), (closed, False, [0, 0]),
                                 (spindle, False, [3.5, 3.5])):
        old = measure_model(mesh.positions, mesh.triangles, ~mesh.solid)
        assert measure.walk_in(mesh) == old["walk_in"] == inside
        assert measure.solid_share(mesh) == pytest.approx(old["solid_share"])
        plan = mesh.positions[:, :2]
        assert np.allclose(measure.outline(mesh), _hull(plan - (plan.min(0) + plan.max(0)) / 2), atol=0.006)
        assert list(measure.points(mesh)) == points


# -- refusals -----------------------------------------------------------------------------------


def _set(kind, **fields):
    return lambda file: file.doc[kind][0].update(fields)


def _primitive(**fields):
    return lambda file: file.doc["meshes"][0]["primitives"][0].update(fields)


#: What is done to a good file, and a piece of what is said of it.
BAD_FILES = {
    "draco": (lambda f: f.doc.update(extensionsUsed=["KHR_draco_mesh_compression"]), "Draco compression"),
    "meshopt": (lambda f: f.doc.update(extensionsUsed=["EXT_meshopt_compression"]), "meshopt compression"),
    "ktx2": (lambda f: f.doc.update(extensionsRequired=["KHR_texture_basisu"]), "KTX2 pictures"),
    "unknown need": (lambda f: f.doc.update(extensionsRequired=["XX_new"]), "it needs XX_new"),
    "animated": (lambda f: f.add("animations", {}), "it is animated"),
    "skinned": (lambda f: f.add("skins", {}), "it is skinned"),
    "morph": (_primitive(targets=[{}]), "it changes shape"),
    "lines": (_primitive(mode=1), "export plain triangles"),
    "old gltf": (lambda f: f.doc["asset"].update(version="1.0"), "not glTF 2.0"),
    "empty": (lambda f: f.doc.update(scenes=[{"nodes": []}]), "it has no triangles"),
    "big": (_set("nodes", scale=[100, 100, 100]), "set its scale, as in scale = 0.01"),
    "small": (_set("nodes", scale=[1e-3, 1e-3, 1e-3]), "too small to see"),
    # A file that lies, or a hostile one.
    "count past its data": (_set("accessors", count=2 ** 40), "counts more than"),
    "view past its buffer": (_set("bufferViews", byteLength=2 ** 40), "runs past its buffer"),
    "stride of nothing": (_set("bufferViews", byteStride=0), "whole number from 12 up"),
    "index below 0": (_set("nodes", mesh=-1), "whole number from 0 up"),
    "no such mesh": (_set("nodes", mesh=7), "no meshes[7]"),
    "a loop": (_set("nodes", children=[0]), "in its tree twice"),
    "not a number": (_set("nodes", translation=[float("nan"), 0, 0]), "not a number"),
    "a corner past the points": (_set("accessors", count=3), "a corner it has no point for"),
    "misshapen": (lambda f: f.doc.update(meshes=5), "export it again"),
    "buffer outside": (lambda f: f.doc["bufferViews"][0].update(buffer=f.doc.setdefault("buffers", [{}, {
        "uri": "../../secret.bin", "byteLength": 9}]) and 1), "not a file inside the pack's folder"),
    "buffer on the web": (lambda f: f.doc["bufferViews"][0].update(buffer=f.doc.setdefault("buffers", [{}, {
        "uri": "https://example.com/a.bin", "byteLength": 9}]) and 1), "not a file inside the pack's folder"),
}


@pytest.mark.parametrize("fault", BAD_FILES)
def test_a_bad_file_is_refused(make, fault):
    spoil, says = BAD_FILES[fault]
    file = box()
    spoil(file)
    if "buffers" in file.doc:       # to_bytes would write its own list over it
        body = json.dumps(file.doc).encode()
        body += b" " * (-len(body) % 4)
        data = bytes(file.data) + b"\0" * (-len(file.data) % 4)
        chunks = struct.pack("<II", len(body), 0x4E4F534A) + body + struct.pack("<II", len(data), 0x004E4942) + data
        file = struct.pack("<III", 0x46546C67, 2, 12 + len(chunks)) + chunks
    said = refused(make(thing=file))
    assert "thing: file: " in said and says in said, said


def _jpeg_of(size):
    out = io.BytesIO()
    Image.new("RGB", size).save(out, "JPEG")
    return out.getvalue()


@pytest.mark.parametrize("size, says", [((2048, 8), "1024 pixels a side is the most"), ((100, 8), "power of two")])
def test_a_picture_of_the_wrong_size_is_refused(make, size, says):
    assert says in refused(make(thing=box(pixels=picture(size))))


@pytest.mark.parametrize("data", [b"no picture", b"\x89PNG\r\n\x1a\n" + b"\0" * 40, _jpeg_of((64, 64))[:300]],
                         ids=["text", "png", "jpeg cut short"])
def test_a_corrupt_picture_is_refused(make, data):
    file = box(pixels=picture())
    file.doc["bufferViews"][file.doc["images"][0]["bufferView"]].update(byteOffset=len(file.data),
                                                                        byteLength=len(data))
    file.data += data
    assert "can't be read as PNG or JPEG" in refused(make(thing=file))


def test_a_file_cut_anywhere_is_refused_not_a_crash(make):
    whole = box(pixels=picture(), normals=True).to_bytes()
    for at in range(0, len(whole) - 4, 97):
        assert "thing: file: " in refused(make(thing=whole[:at]))


def test_too_many_triangles(make):
    """Over the limit is refused, before it is built; over the budget is warned of."""
    limits = default_rules().limits
    file = box()
    file.doc["scenes"][0]["nodes"] = list(range(limits.triangles_most // 12 + 1))
    file.doc["nodes"] = [{"mesh": 0}] * len(file.doc["scenes"][0]["nodes"])
    assert "over 20000 triangles" in refused(make(thing=file))
    file.doc["nodes"] = file.doc["nodes"][:limits.triangles // 12 + 1]
    file.doc["scenes"][0]["nodes"] = list(range(len(file.doc["nodes"])))
    assert "1512 triangles" in str(load(make(thing=file)).warnings[0])


#: (what stands in the manifest, a piece of what is said): the pack's own lines, then a model's.
BAD_HEADS = [
    (HEAD.replace('licence = "CC0-1.0"', ""), "pack.toml: licence: missing"),
    (HEAD.replace('"CC0-1.0"', '" "'), "pack.toml: licence: ' ' won't do"),
    (HEAD.replace("licence", "license"), "license: no such field: did you mean licence?"),
    (HEAD.replace('source = "a test"', ""), "pack.toml: source: missing"),
    (HEAD.replace('author = "a test"', ""), "pack.toml: author: missing"),
    (HEAD.replace('"kit"', '"My Kit"'), "name: 'My Kit' won't do: write a name is lower-case"),
    (HEAD + "may_commit = 1", "may_commit: 1 won't do: write true or false"),
    ("", "there is no [pack] table"),
    ("[pack", "pack.toml: "),
]
BAD_ENTRIES = [
    ("thing = {}", "thing: kind: missing: write what it is"),
    ('thing = { kind = "crat" }', "thing: kind: 'crat' won't do: write 'crate'?"),
    ('thing = { kind = "zzz" }', "one of the kinds in rules/packs.toml: altar, anvil"),
    ('thing = { kind = "crate", mount = "roof" }', "mount: 'roof' won't do: write one of floor, wall"),
    ('thing = { kind = "crate", front = "+y" }', "glTF is Y up"),
    ('thing = { kind = "crate", scale = 0 }', "scale: 0 won't do: write a number over 0"),
    ('thing = { kind = "crate", colour = "red" }', "thing: colour: no such field"),
    ('thing = { kind = "crate", condition = "broken" }', "write one of ruined, pristine"),
    ('thing = { kind = "crate", looks = "ice" }', "a list of names"),
    ('thing = { kind = "crate", upside_down = true }', "only a ceiling model is turned over"),
    ('thing = { kind = "torch", column = true }', "only a floor model is a column"),
    ('"Big Thing" = { kind = "crate" }', "Big Thing: a name is lower-case"),
    ('thing = "crate"', "write what it is"),
    ('thing = { kind = "crate", file = "../thing.glb" }', "not a file inside the pack's folder"),
    ('thing = { kind = "crate", file = "C:/thing.glb" }', "not a file inside the pack's folder"),
    ('thing = { kind = "crate", file = "/thing.glb" }', "not a file inside the pack's folder"),
    ('thing = { kind = "crate", file = "a\\\\thing.glb" }', "with / between folders"),
    ('thing = { kind = "crate", file = "none.glb" }', "there is no file 'none.glb'"),
    ("", "under [models], a line for each model"),
]


@pytest.mark.parametrize("head, entries, says",
                         [(h, 'thing = { kind = "crate" }', s) for h, s in BAD_HEADS]
                         + [(HEAD, e, s) for e, s in BAD_ENTRIES])
def test_a_bad_manifest_is_refused(make, head, entries, says):
    said = refused(make(entries, head))
    assert says in said, said


def test_every_fault_is_named_at_once(make):
    said = refused(make('a = { kind = "crate" }\nb = { knd = "crate" }', HEAD.replace("author", "autor")))
    for says in ("pack.toml: author: missing", "a: file: there is no file 'a.glb'", "b: kind: missing",
                 "b: knd: no such field: did you mean kind?"):
        assert says in said, said


def test_a_folder_without_a_manifest(tmp_path):
    assert "there is no pack.toml in this folder" in refused(tmp_path)


# -- scripts/check_pack.py ------------------------------------------------------------------------


def test_check_pack(make, capsys):
    assert check_pack.main([str(make())]) == 0
    assert "kit: 1 models" in capsys.readouterr().out
    assert check_pack.main([str(make("thing = {}"))]) == 1
    assert "thing: kind: missing" in capsys.readouterr().out
    assert check_pack.main([str(make('thing = { kind = "crate", looks = ["icy"] }'))]) == 1
    assert "'icy' is no room tag" in capsys.readouterr().out


def test_a_trap_on_open_ground_must_say_it_is_for_indoors(make, capsys):
    """Two walls a body fits between only from above: the gate would fail a Site it stood at."""
    file = box((0, 0, 0), (3, 3, 0.2))
    others = [box((0, 0, 2.8), (3, 3, 3)), box((0, 0, 0), (0.2, 3, 3)), box((2.8, 0, 0), (3, 3, 3))]
    for other in others:
        at = len(file.doc["accessors"])
        view, start = len(file.doc["bufferViews"]), len(file.data)
        file.data += other.data
        file.doc["bufferViews"] += [{**v, "byteOffset": v["byteOffset"] + start} for v in other.doc["bufferViews"]]
        file.doc["accessors"] += [{**a, "bufferView": a["bufferView"] + view} for a in other.doc["accessors"]]
        (one,) = other.doc["meshes"][0]["primitives"]
        file.doc["meshes"][0]["primitives"].append({
            "attributes": {k: v + at for k, v in one["attributes"].items()}, "indices": one["indices"] + at})
    assert check_pack.main([str(make(thing=file))]) == 1
    assert "write indoors = true" in capsys.readouterr().out
    assert check_pack.main([str(make('thing = { kind = "crate", indoors = true }', thing=file))]) == 0


def test_two_packs_of_one_name_are_refused(tmp_path, capsys):
    """Even with no model name in common: a model's key and its pictures' names start with its
    pack's name, so a build can't tell the two apart (phase 4b check)."""
    from generators.builder import Shelf
    folders = []
    for where, model in (("a", "barrel"), ("b", "keg")):
        folder = tmp_path / where / "kit"
        folder.mkdir(parents=True)
        (folder / "pack.toml").write_text(f'{HEAD}\n[models]\n{model} = {{ kind = "{model}" }}\n',
                                          encoding="utf-8")
        (folder / f"{model}.glb").write_bytes(box().to_bytes())
        folders.append(folder)
    assert check_pack.main([str(f) for f in folders]) == 1
    assert "a second pack named 'kit'" in capsys.readouterr().out
    with pytest.raises(ValueError, match="a second pack named 'kit'"):
        Shelf(tuple(folders))


def test_the_kinds_are_decors():
    """The kinds a pack may name are the ones recipes ask for, each in the same Category."""
    from generators.decor.catalogue import KINDS
    assert {k.name: k.category for k in default_rules().kinds.values()} == KINDS


# -- texture art: [textures] and [picks] (S-466) ---------------------------------------------------

SHEET = HEAD + """
[textures]
temple_wall = { slot = "surface" }
temple_floor = { slot = "surface", file = "floors/t.png", abandoned = "floors/t_worn.png", ruined = "floors/t_ruin.png" }
liquid_water = { slot = "liquid", materials = ["liquid_slime"], frames = ["water_f02.png", "water_f03.png"], frame_ms = 150 }
"""
#: Each file of SHEET, and the colour it is painted.
SHEET_FILES = {"temple_wall.png": (120, 110, 96), "floors/t.png": (60, 58, 60),
               "floors/t_worn.png": (70, 60, 50), "floors/t_ruin.png": (80, 60, 40),
               "liquid_water.png": (20, 60, 120), "water_f02.png": (22, 62, 122),
               "water_f03.png": (24, 64, 124)}


def png(path: Path, size=(256, 256), colour=(10, 20, 30)) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(picture(size, (*colour, 255))).save(path)


@pytest.fixture
def sheet(tmp_path):
    """``sheet(manifest)``: a pack folder of texture pictures, every file of ``SHEET`` 256 px."""
    def made(manifest: str = SHEET) -> Path:
        folder = tmp_path / "sheet"
        for file, colour in SHEET_FILES.items():
            png(folder / file, colour=colour)
        (folder / "pack.toml").write_text(manifest, encoding="utf-8")
        return folder
    return made


def test_a_pack_of_textures_and_no_models(sheet):
    pack = load(sheet())
    assert pack.models == {} and pack.textures == {} and bool(pack.sheets) and pack.sheets.picks is None
    named = pack.sheets.named
    assert set(named) == {"temple_wall", "temple_floor", "liquid_water"}
    wall, floor, water = named["temple_wall"], named["temple_floor"], named["liquid_water"]
    assert (wall.slot, wall.picture.file, wall.fills) == ("surface", "temple_wall.png", ("temple_wall",))
    assert floor.picture.file == "floors/t.png"
    assert {v: p.file for v, p in floor.variants.items()} == {"abandoned": "floors/t_worn.png",
                                                              "ruined": "floors/t_ruin.png"}
    assert [f.file for f in water.frames] == ["water_f02.png", "water_f03.png"] and water.frame_ms == 150
    assert water.fills == ("liquid_water", "liquid_slime")
    assert pack.sheets.for_material("liquid_slime") is water and pack.sheets.for_material("x_wall") is None
    # The pictures come out as their pixels, RGBA, and can't be changed by a reader.
    for named_ in (wall, floor, water):
        for _field, got in named_.pictures:
            assert got.pixels.shape == (256, 256, 4) and not got.pixels.flags.writeable
            assert (got.pixels == (*SHEET_FILES[got.file], 255)).all(), got.file


PICKS = HEAD + """
[picks]
tint = 0.5
natural = ["dirt", "rock"]
surfaces = { floor = "tiles", wall = "bricks", ceiling = "rock" }
ground = { plains = "dirt", lava = "" }
liquids = { water = "dirt" }
large = { bricks = "bricks_big" }
recolours = { drygrass = [-0.25, 0.8, 1.3] }
cover = { dirt = "dirt", rubble = "rock" }

[picks.themes]
temple = { floor = "tiles", wall = "bricks" }
city = { floor = "tiles", ceiling = "" }
"""
PICTURES = {"dirt": (64, 64), "rock": (64, 128), "tiles": (64, 64), "bricks": (64, 64),
            "bricks_big": (128, 128)}


def picked(tmp_path, manifest: str = PICKS) -> Path:
    folder = tmp_path / "picked"
    for stem, size in PICTURES.items():
        png(folder / f"{stem}.png", size)
    (folder / "pack.toml").write_text(manifest, encoding="utf-8")
    return folder


def test_each_picks_table_is_read(tmp_path):
    picks = load(picked(tmp_path)).sheets.picks
    assert picks.tint == 0.5 and picks.natural == ("dirt", "rock")
    assert picks.surfaces == {"floor": "tiles", "wall": "bricks", "ceiling": "rock"}
    assert picks.ground == {"plains": "dirt", "lava": None} and picks.liquids == {"water": "dirt"}
    assert picks.large == {"bricks": "bricks_big"} and picks.recolours == {"drygrass": (-0.25, 0.8, 1.3)}
    assert picks.cover == {"dirt": "dirt", "rubble": "rock"}
    assert picks.themes == {"temple": {"floor": "tiles", "wall": "bricks"},
                            "city": {"floor": "tiles", "ceiling": None}}
    assert {s: p.size for s, p in picks.pictures.items()} == PICTURES


def _remove(file):
    return lambda folder: (folder / file).unlink()


def _resize(file, size):
    return lambda folder: png(folder / file, size)


def _write(file, data):
    return lambda folder: (folder / file).write_bytes(data)


#: (what changes in the manifest, what changes on disk, what is said): one fault each.
BAD_SHEETS = [
    (('temple_wall = { slot = "surface" }', "temple_wall = {}"), None, "temple_wall: slot: missing"),
    (None, _remove("temple_wall.png"), "temple_wall: file: there is no file 'temple_wall.png'"),
    (None, _remove("water_f03.png"), "liquid_water: frames: there is no file 'water_f03.png'"),
    (None, _remove("floors/t_worn.png"), "temple_floor: abandoned: there is no file 'floors/t_worn.png'"),
    (None, _resize("floors/t_ruin.png", (256, 100)),
     "temple_floor: ruined: its picture is 256 x 100: each side must be a power of two"),
    (None, _resize("temple_wall.png", (2048, 2048)),
     "temple_wall: file: its picture is 2048 x 2048: 1024 pixels a side is the most"),
    (None, _write("temple_wall.png", b"\x89PNG\r\n\x1a\n" + b"\0" * 40),
     "temple_wall: file: its picture can't be read as PNG or JPEG"),
    (('file = "floors/t.png"', 'file = "../t.png"'), None,
     "temple_floor: file: '../t.png' is not a file inside the pack's folder"),
    (("frame_ms = 150", 'frame_ms = "fast"'), None, "liquid_water: frame_ms: 'fast' won't do"),
    ((", frame_ms = 150", ""), None, "liquid_water: frame_ms: missing"),
    (('slot = "surface" }', 'slot = "surface", colour = "red" }'), None,
     "temple_wall: colour: no such field"),
    (('materials = ["liquid_slime"]', 'materials = ["temple_wall"]'), None,
     "liquid_water: materials: temple_wall is filled twice"),
    (("temple_wall = {", '"Temple Wall" = {'), None, "Temple Wall: a material's name"),
]


@pytest.mark.parametrize("change, disk, says", BAD_SHEETS)
def test_a_bad_sheet_is_refused(sheet, change, disk, says):
    folder = sheet(SHEET.replace(*change) if change else SHEET)
    if disk:
        disk(folder)
    said = refused(folder)
    assert says in said, said
    assert said.count("\n") == 1, said          # this fault and no other


BAD_PICKS = [
    (('wall = "bricks" }', 'wall = "nothing" }'), "picks: themes.temple.wall: there is no picture 'nothing.png'"),
    (('natural = ["dirt", "rock"]', 'natural = ["dirt", "mud"]'), "picks: natural[1]: there is no picture 'mud.png'"),
    (('bricks = "bricks_big"', 'brick = "bricks_big"'), "picks: large.brick: there is no picture 'brick.png'"),
    (('cover = { dirt = "dirt"', 'cover = { dirt = ""'), "picks: cover.dirt: '' won't do"),
    (('ceiling = "rock" }', 'roof = "rock" }'), "picks: surfaces.roof: no such surface"),
    (("tint = 0.5", "tint = 2"), "picks: tint: 2 won't do"),
    (("[-0.25, 0.8, 1.3]", "[0.8, 1.3]"), "picks: recolours.drygrass: [0.8, 1.3] won't do"),
    (("tint = 0.5", "tnt = 0.5"), "picks: tnt: no such field: did you mean tint?"),
]


@pytest.mark.parametrize("change, says", BAD_PICKS)
def test_bad_picks_are_refused(tmp_path, change, says):
    said = refused(picked(tmp_path, PICKS.replace(*change)))
    assert says in said, said


def test_a_bad_picked_picture_is_refused(tmp_path):
    folder = picked(tmp_path)
    png(folder / "odd.png", (48, 64))
    assert "picks: odd.png: its picture is 48 x 64: each side must be a power of two" in refused(folder)


def test_every_sheet_fault_is_named_at_once(sheet):
    folder = sheet(SHEET.replace('temple_wall = { slot = "surface" }', "temple_wall = {}"))
    (folder / "water_f02.png").unlink()
    png(folder / "floors" / "t.png", (2048, 2048))
    said = refused(folder)
    for says in ("temple_wall: slot: missing", "liquid_water: frames: there is no file 'water_f02.png'",
                 "temple_floor: file: its picture is 2048 x 2048"):
        assert says in said, said


def test_check_pack_fits_each_picture_to_its_slot(sheet, tmp_path, capsys):
    """The texture sheet's slot and tile size: a 128 px wall and a wall in the wrong slot fail."""
    from generators.textures.sheet import load_sheet, slot_of
    assert slot_of("temple_wall")["kind"] == "surface" and load_sheet()["tile_px"] == 256
    folder = sheet()
    assert check_pack.main([str(folder)]) == 0
    assert "kit: 0 models, 0 pictures, 3 named textures" in capsys.readouterr().out
    png(folder / "temple_wall.png", (128, 128))
    assert check_pack.main([str(folder)]) == 1
    assert ("temple_wall: file: temple_wall.png is 128 x 128: the surface slot's picture is 256 x 256"
            in capsys.readouterr().out)
    folder = sheet(SHEET.replace('temple_wall = { slot = "surface" }', 'temple_wall = { slot = "ground" }'))
    assert check_pack.main([str(folder)]) == 1
    out = capsys.readouterr().out
    assert "temple_wall: slot: temple_wall.png fills temple_wall, which takes the surface slot" in out
    assert "not ground" in out
    folder = sheet(SHEET.replace('slot = "liquid"', 'slot = "surface"'))
    assert check_pack.main([str(folder)]) == 1
    out = capsys.readouterr().out
    assert "liquid_water: frames: only a liquid loops" in out and "takes the liquid slot" in out
    # A picked picture's sides divide the tile.
    folder = picked(tmp_path)
    assert check_pack.main([str(folder)]) == 0
    capsys.readouterr()
    png(folder / "huge.png", (512, 512))
    assert check_pack.main([str(folder)]) == 1
    assert ("picks: huge.png: it is 512 x 512: a picked picture's sides each divide the tile"
            in capsys.readouterr().out)


# -- the fixture pack (scripts/make_fixture_pack.py) ------------------------------------------------

FIXTURE = make_fixture_pack.FOLDER


@pytest.fixture(scope="module")
def fixture():
    return load(FIXTURE)


def test_the_fixture_pack_is_what_its_script_writes():
    made = make_fixture_pack.files()
    assert sorted(made) == sorted(p.name for p in FIXTURE.iterdir() if p.suffix in (".glb", ".toml"))
    for name, data in made.items():         # git may give the manifest this system's line ends
        assert (FIXTURE / name).read_bytes().replace(b"\r\n", b"\n" if name == "pack.toml" else b"\r\n") == data, name


def test_the_fixture_pack_fills_every_recipe(fixture, tmp_path, capsys):
    """Nothing is wrong with it, and no recipe line goes without; a copy with no licence fails."""
    assert check_pack.faults(fixture) == [] and not fixture.warnings
    assert check_pack.recipe_gaps([fixture]) == []
    assert {m.set for m in fixture.models.values()} == {"neutral", "goblin"}
    copy = Path(shutil.copytree(FIXTURE, tmp_path / "copy"))
    text = (copy / "pack.toml").read_text(encoding="utf-8")
    (copy / "pack.toml").write_text(text.replace('licence = "CC0-1.0"\n', ""), encoding="utf-8")
    assert check_pack.main([str(copy)]) == 1
    assert "pack.toml: licence: missing" in capsys.readouterr().out


def as_decor(m: PackModel):
    """A pack's model as ``generators.decor`` reads one (``catalogue.from_pack`` since S-465 task 4)."""
    from generators.decor.catalogue import from_pack
    return from_pack(m)


def test_placement_furnishes_rooms_from_the_pack(fixture):
    """A pack's model answers all placement asks of one: rooms of two peoples, a store and a shrine
    are lit and furnished, the goblins from their own Set first."""
    from tests.test_decor_placement import box_room
    from generators.decor.catalogue import KINDS, Catalogue
    from generators.decor.placement import check, place
    from generators.decor.rules import load_decor

    models = {k: as_decor(m) for k, m in fixture.models.items()}
    decor = Catalogue(models=models, kinds=dict(KINDS), sets=("neutral", "goblin"))
    rules, sets = load_decor(), {}
    for race, room in (("goblin", "barracks"), ("human", "barracks"), ("", "storeroom"), ("", "shrine")):
        context = box_room(room_type=room, race=race)
        got = place(context, rules, decor, "dense", may_be_bare=False)
        assert check(context, got) == []
        assert not [d for d in got.drops if "no model" in d.reason]
        placed = [models[p.key] for p in got.props]
        assert len(placed) >= 6 and {"light"} < {m.tags.category for m in placed}, (race, room)
        sets[race, room] = {m.tags.set for m in placed}
    assert "goblin" in sets["goblin", "barracks"] and sets["human", "barracks"] == {"neutral"}
