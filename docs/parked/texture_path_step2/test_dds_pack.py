"""Packed textures (texture path step 2): DXT1/DXT5 with a full mipmap chain."""
import io
import struct

import numpy as np
import pytest
from PIL import Image

from core.eqg import EqgZone, dds_alpha, dds_to_rgb
from generators.textures import dds


def _level(packed: bytes, k: int) -> np.ndarray:
    """Mip level ``k`` of a packed DDS, decoded by Pillow from a one-level copy."""
    height, width = struct.unpack_from("<II", packed, 12)
    block = 16 if packed[84:88] == b"DXT5" else 8
    off, h, w = 128, height, width
    for _ in range(k):
        off += max(1, -(-h // 4)) * max(1, -(-w // 4)) * block
        h, w = max(1, h // 2), max(1, w // 2)
    size = max(1, -(-h // 4)) * max(1, -(-w // 4)) * block
    head = bytearray(packed[:128])
    struct.pack_into("<III", head, 12, h, w, size)
    struct.pack_into("<I", head, 28, 1)
    return np.asarray(Image.open(io.BytesIO(bytes(head) + packed[off:off + size])).convert("RGBA"))


def _psnr(a, b) -> float:
    err = ((a.astype(float) - b.astype(float)) ** 2).mean()
    return 99.0 if err == 0 else 10 * np.log10(255 ** 2 / err)


@pytest.fixture(scope="module")
def stone():
    from generators.textures.procedural import recipe_rgb
    rgb = recipe_rgb("tomb_wall", (112, 102, 88))
    assert rgb is not None
    return rgb


def test_an_opaque_texture_packs_as_dxt1_with_every_level(stone):
    packed = dds.pack_dds(dds.rgba_to_dds(stone))
    assert packed[84:88] == b"DXT1"
    assert struct.unpack_from("<I", packed, 28)[0] == 9          # 256 down to 1
    assert len(packed) < len(dds.rgba_to_dds(stone)) / 5
    chain = dds.mip_chain(np.dstack([stone, np.full(stone.shape[:2], 255, np.uint8)]))
    for k in (0, 1, 3, 6, 8):
        got = _level(packed, k)
        assert got.shape[:2] == chain[k].shape[:2]
        assert _psnr(got[..., :3], chain[k][..., :3]) > 30, k


def test_alpha_packs_as_dxt5(stone):
    alpha = np.tile(np.array([0, 255], np.uint8), (256, 128))
    packed = dds.pack_dds(dds.rgba_to_dds(stone, alpha))
    assert packed[84:88] == b"DXT5"
    assert np.array_equal(_level(packed, 0)[..., 3], alpha)
    assert np.array_equal(dds_alpha(packed), alpha)


def test_the_top_level_keeps_the_picture(stone):
    """Mortar lines stay: the packed top level is within DXT1's usual error of the drawing."""
    assert _psnr(dds_to_rgb(dds.pack_dds(dds.rgba_to_dds(stone))), stone) > 32


def test_mip_levels_average_in_linear_light():
    """A 1-texel light line on black halves to its linear mean, not its sRGB mean."""
    img = np.zeros((4, 4, 4), np.uint8)
    img[..., 3] = 255
    img[:, 0, :3] = 255
    level = dds.mip_chain(img)[1]
    assert int(level[0, 0, 0]) == round(255 * 0.5 ** (1 / 2.2))


def test_anything_not_raw_comes_back_unchanged(stone):
    packed = dds.pack_dds(dds.rgba_to_dds(stone))
    assert dds.pack_dds(packed) is packed
    assert dds.pack_dds(b"not a dds") == b"not a dds"


def test_the_archive_packs_only_when_asked(stone, monkeypatch):
    raw = dds.rgba_to_dds(stone)
    plain, packed = EqgZone("t"), EqgZone("t", texture_packer=dds.pack_dds)
    for z in (plain, packed):
        z.add_texture("w.dds", raw)
    entry = lambda z: z.build_archive().get("w.dds")  # noqa: E731
    assert entry(plain) == raw
    assert entry(packed)[84:88] == b"DXT1"
    monkeypatch.delenv("EQ_S3D_DDS_FORMAT", raising=False)
    assert dds.dds_format() == "raw"
    monkeypatch.setenv("EQ_S3D_DDS_FORMAT", "DXT")
    assert dds.dds_format() == "dxt"
