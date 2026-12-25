"""
tests/test_pack_sheet_build.py
------------------------------
S-466-Req-3 end to end (S-466 task 4): a build pointed at a sheet pack with one replaced wall
texture shows that picture in the ``.eqg`` and in the ``.glb``, and nothing else changes.

A small dungeon of no theme (its walls are ``dungeon_wall``) is built twice at one seed: once
with the default pack alone, and once with ``EQ_S3D_PACKS`` naming the fixture pack and a pack written
here, whose one ``[textures]`` entry is a 256 px ``dungeon_wall.png`` made from numbers (a
pattern no provider draws). The textures are read back from the build's own outputs, so the
test holds whichever provider draws the other materials.
"""

from __future__ import annotations

import io
import json
import struct

import numpy as np
import pytest
from PIL import Image

import core.env
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.pfs import PfsArchive
from core.ter import TerFile
from generators import builder
from generators.builder import ZoneBuilder
from generators.textures import factory
from generators.textures.dds import dds_to_rgb

WALL = "dungeon_wall"
PACK = "wallpack"
SIZE = 256              # the texture sheet's tile_px: a named picture is that square
NO_KEYS = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "STABILITY_API_KEY",
           "EQ_S3D_TEXTURE_PROVIDER", builder.PACKS_SETTING)


def _pattern() -> np.ndarray:
    """A picture no provider draws: red the column, green the row, blue their xor."""
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.uint8)
    return np.dstack([x, y, x ^ y, np.full((SIZE, SIZE), 255, np.uint8)])


def _write_pack(folder) -> None:
    folder.mkdir(parents=True)
    (folder / "pack.toml").write_text(
        f'[pack]\nname = "{PACK}"\nsource = "made from numbers by a test"\nauthor = "us"\n'
        f'licence = "CC0-1.0"\n\n[textures]\n{WALL} = {{ slot = "surface" }}\n',
        encoding="utf-8")
    Image.fromarray(_pattern(), "RGBA").save(folder / f"{WALL}.png")


def _glb_images(path) -> dict:
    """{material name: its base colour image's RGB pixels} of a ``.glb``."""
    data = path.read_bytes()
    (json_len,) = struct.unpack_from("<I", data, 12)
    doc = json.loads(data[20:20 + json_len])
    blob = data[20 + json_len + 8:]
    out = {}
    for mat in doc["materials"]:
        tex = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if tex is None:
            continue
        view = doc["bufferViews"][doc["images"][doc["textures"][tex["index"]]["source"]]
                                  ["bufferView"]]
        start = view.get("byteOffset", 0)
        png = blob[start:start + view["byteLength"]]
        out[mat["name"]] = np.array(Image.open(io.BytesIO(png)).convert("RGB"))
    return out


def _build(out, monkeypatch, packs: str):
    """The plain dungeon at seed 7, built into ``out`` with ``EQ_S3D_PACKS`` = ``packs`` (none
    when blank), on the no-key path (as ``conftest.no_api_keys``, here for a module fixture)."""
    for name in NO_KEYS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(core.env, "DOTENV_PATH", core.env.DOTENV_PATH.parent / ".env.none")
    factory.set_provider(None)
    if packs:
        monkeypatch.setenv(builder.PACKS_SETTING, packs)
    # No other test's packs or pictures leak in (the shelves and sheets are per process).
    monkeypatch.setattr(builder, "_SHELVES", {})
    monkeypatch.setattr(builder, "_SHEETS", {})
    monkeypatch.setattr(factory, "_cache", {})
    spec = plan_to_spec(ZonePlan(name="pkwall", zone_type="dungeon", layout="classic"), seed=7)
    result = ZoneBuilder(spec).build(output_dir=out, write_glb=True)
    arc = PfsArchive.from_file(result.eqg_path)
    side = {e["material"]: e for e in json.loads(
        result.sidecar_path.read_text(encoding="utf-8"))["textures"]}
    return arc, _glb_images(result.glb_path), side


@pytest.fixture(scope="module")
def builds(tmp_path_factory):
    """(no sheet pack, the wall pack): each the ``.eqg``, the ``.glb``'s images, the sidecar."""
    root = tmp_path_factory.mktemp("pack_sheet_build")
    pack = root / PACK
    _write_pack(pack)
    with pytest.MonkeyPatch.context() as mp:
        plain = _build(root / "plain", mp, "")
    with pytest.MonkeyPatch.context() as mp:
        packed = _build(root / "packed", mp, f"{builder.FIXTURE_PACK};{pack}")
    return plain, packed


def test_the_replaced_wall_is_the_packs_picture_in_the_eqg_and_the_glb(builds):
    (_, _, plain_side), (arc, glb, side) = builds
    assert plain_side[WALL]["pack"] == "painted_all"    # the default pack's, before (S-501)
    entry = side[WALL]
    assert entry["texture_mode"] == "pack"
    assert (entry["pack"], entry["pack_file"]) == (PACK, f"{WALL}.png")
    assert entry["texture"] == f"{WALL}.dds"
    want = _pattern()[..., :3]
    assert np.array_equal(dds_to_rgb(arc.get(f"{WALL}.dds")), want)
    # The page's preview may re-encode a picture: compare the pixels it carries.
    assert glb[WALL].shape == want.shape and np.array_equal(glb[WALL], want)


def test_nothing_else_changes(builds):
    (plain_arc, plain_glb, plain_side), (arc, glb, side) = builds
    files = set(arc.list_files())
    assert files == set(plain_arc.list_files())
    others = sorted(files - {f"{WALL}.dds"})
    assert any(f.endswith(".dds") for f in others)
    for name in others:
        assert arc.get(name) == plain_arc.get(name), name
    assert set(glb) == set(plain_glb) and WALL in glb
    for name in set(glb) - {WALL}:
        assert np.array_equal(glb[name], plain_glb[name]), name
    assert {k: v for k, v in side.items() if k != WALL} == \
           {k: v for k, v in plain_side.items() if k != WALL}
    drawn = {e.get("pack") for e in side.values() if e["texture_mode"] == "pack"}
    assert drawn == {PACK, "painted_all"}       # the default pack still fills the rest


def _world_mesh(archive) -> TerFile:
    """The world mesh an archive holds: its one terrain file, read back."""
    names = [n for n in archive.list_files() if n.lower().endswith(".ter")]
    assert len(names) == 1, names
    return TerFile.from_bytes(archive.get(names[0]))


def _material_names(mesh: TerFile) -> np.ndarray:
    """Each triangle's material by name (an index of -1, no material, reads '')."""
    names = np.array([m.name for m in mesh.materials] + [""])
    index = mesh.column("material")
    assert index.min() >= -1 and index.max() < len(mesh.materials)
    return names[index]


def _assert_same_mesh(plain: TerFile, other: TerFile) -> None:
    """Positions and triangles equal, exactly and in order: no tolerance, no sorting."""
    assert len(plain.vertices) > 0 and len(plain.polygons) > 0
    assert len(other.vertices) == len(plain.vertices), "vertex count"
    for column in ("x", "y", "z"):
        assert np.array_equal(other.column(column), plain.column(column)), f"position {column}"
    assert len(other.polygons) == len(plain.polygons), "triangle count"
    for column in ("v1", "v2", "v3"):
        assert np.array_equal(other.column(column), plain.column(column)), f"corner {column}"
    assert np.array_equal(_material_names(other), _material_names(plain)), "material name"
    assert np.array_equal(other.column("material"), plain.column("material")), "material index"


def test_the_world_mesh_is_the_same_with_and_without_the_sheet_pack(builds):
    """Phase 4d's rule that a surface look can't move a vertex (``docs/REARCHITECTURE.md``,
    "Three layers"): the world mesh read from the build with no sheet pack and from the build
    with one has the same positions and the same triangles, each with the same material's
    name. It reads the terrain file each archive holds, not the spec."""
    (plain_arc, _, _), (arc, _, _) = builds
    plain = _world_mesh(plain_arc)
    assert any(_material_names(plain) != "")
    _assert_same_mesh(plain, _world_mesh(arc))
