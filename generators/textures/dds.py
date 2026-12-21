"""
generators/textures/dds.py
---------------------------
DDS encoding, and reading back what it wrote. Writes uncompressed A8R8G8B8 DDS, which
the RoF2 client loads directly. (DXT1/DXT5 compression is a future optimisation;
uncompressed is simplest and correct.) :func:`blend_textures` names the two DDS files a
TER's blend material shows.

Also provides the seamless-tiling helper used by the procedural provider.
"""

from __future__ import annotations

import struct
from typing import Optional

import numpy as np

from core.ter import PROP_DIFFUSE, PROP_DIFFUSE1, SHADER_BLEND

_DDS_MAGIC = b"DDS "
_DDSD_CAPS        = 0x1
_DDSD_HEIGHT      = 0x2
_DDSD_WIDTH       = 0x4
_DDSD_PIXELFORMAT = 0x1000
_DDSD_PITCH       = 0x8
_DDPF_RGB         = 0x40
_DDPF_ALPHAPIXELS = 0x1
_DDSCAPS_TEXTURE  = 0x1000


def dds_header(width: int, height: int) -> bytes:
    """128-byte DDS header for uncompressed A8R8G8B8."""
    pitch = width * 4
    flags = _DDSD_CAPS | _DDSD_HEIGHT | _DDSD_WIDTH | _DDSD_PIXELFORMAT | _DDSD_PITCH

    header = bytearray(124)
    struct.pack_into("<I", header, 0, 124)
    struct.pack_into("<I", header, 4, flags)
    struct.pack_into("<I", header, 8, height)
    struct.pack_into("<I", header, 12, width)
    struct.pack_into("<I", header, 16, pitch)

    pf = 72
    struct.pack_into("<I", header, pf, 32)
    struct.pack_into("<I", header, pf + 4, _DDPF_RGB | _DDPF_ALPHAPIXELS)
    struct.pack_into("<I", header, pf + 8, 0)
    struct.pack_into("<I", header, pf + 12, 32)
    struct.pack_into("<I", header, pf + 16, 0x00FF0000)   # R
    struct.pack_into("<I", header, pf + 20, 0x0000FF00)   # G
    struct.pack_into("<I", header, pf + 24, 0x000000FF)   # B
    struct.pack_into("<I", header, pf + 28, 0xFF000000)   # A

    struct.pack_into("<I", header, 104, _DDSCAPS_TEXTURE)
    return _DDS_MAGIC + bytes(header)


def rgba_to_dds(rgb: np.ndarray, alpha: Optional[np.ndarray] = None) -> bytes:
    """
    Encode an (H, W, 3) uint8 RGB array (optionally with an (H, W) alpha array)
    into an uncompressed A8R8G8B8 DDS. Stored little-endian B, G, R, A per pixel.
    """
    h, w = rgb.shape[0], rgb.shape[1]
    out = np.empty((h, w, 4), dtype=np.uint8)
    out[..., 0] = rgb[..., 2]  # B
    out[..., 1] = rgb[..., 1]  # G
    out[..., 2] = rgb[..., 0]  # R
    out[..., 3] = alpha if alpha is not None else 255
    return dds_header(w, h) + out.tobytes()


def dds_to_rgb(data: bytes) -> np.ndarray:
    """Decode an uncompressed 32-bit A8R8G8B8 DDS (the format the texture
    providers write) to an (H, W, 3) uint8 RGB array, top row first. Raises
    ``ValueError`` for anything else (compressed or other layouts)."""
    if len(data) < 128 or data[:4] != b"DDS ":
        raise ValueError("not a DDS file")
    height, width = struct.unpack_from("<II", data, 12)
    bits, rmask, gmask, bmask = struct.unpack_from("<IIII", data, 88)
    if (bits, rmask, gmask, bmask) != (32, 0x00FF0000, 0x0000FF00, 0x000000FF):
        raise ValueError(f"unsupported DDS pixel format ({bits} bpp)")
    body = data[128:128 + width * height * 4]
    if len(body) != width * height * 4:
        raise ValueError("DDS pixel data is truncated")
    bgra = np.frombuffer(body, dtype=np.uint8).reshape(height, width, 4)
    return np.ascontiguousarray(bgra[..., 2::-1])


def dds_alpha(data: bytes) -> Optional[np.ndarray]:
    """The alpha of an A8R8G8B8 DDS as an (H, W) uint8 array, or ``None`` when it is
    solid (every texel 255) or not that format. A see-through painted liquid's
    (step 421) is the only kind the builders write."""
    try:
        dds_to_rgb(data)
    except ValueError:
        return None
    height, width = struct.unpack_from("<II", data, 12)
    alpha = np.frombuffer(data[128:128 + width * height * 4], dtype=np.uint8)[3::4]
    return None if alpha.min() == 255 else alpha.reshape(height, width).copy()


def blend_textures(mat) -> Optional[tuple]:
    """A blend material's (``e_TextureDiffuse0``, ``e_TextureDiffuse1``) file names, or
    ``None`` for any other material."""
    if mat.shader != SHADER_BLEND:
        return None
    tex = {p.name: p.value_s for p in mat.properties}
    if PROP_DIFFUSE not in tex or PROP_DIFFUSE1 not in tex:
        return None
    return tex[PROP_DIFFUSE], tex[PROP_DIFFUSE1]


def make_tileable(img: np.ndarray, blend: float = 0.25) -> np.ndarray:
    """
    Make an (H, W, C) float image seamlessly tileable using the offset-and-blend
    method: shift by half, then cross-fade the seams with a mirrored copy so the
    edges match their opposite edges.

    Returns a float array in the same range as the input.
    """
    h, w = img.shape[0], img.shape[1]

    # Horizontal blend: feather the left edge with a mirrored right edge.
    bw = max(1, int(w * blend))
    ramp_x = np.linspace(0.0, 1.0, bw, dtype=np.float32)
    out = img.astype(np.float32).copy()

    # Blend left strip with the mirror of the right strip
    left = out[:, :bw]
    right_mirror = out[:, -bw:][:, ::-1]
    for c in range(out.shape[2]):
        out[:, :bw, c] = left[:, :, c] * ramp_x[None, :] + right_mirror[:, :, c] * (1 - ramp_x)[None, :]

    # Vertical blend
    bh = max(1, int(h * blend))
    ramp_y = np.linspace(0.0, 1.0, bh, dtype=np.float32)
    top = out[:bh, :]
    bottom_mirror = out[-bh:, :][::-1, :]
    for c in range(out.shape[2]):
        out[:bh, :, c] = top[:, :, c] * ramp_y[:, None] + bottom_mirror[:, :, c] * (1 - ramp_y)[:, None]

    return out
