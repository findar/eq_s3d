"""
core/wld.py
-----------
Minimal WLD reader for Classic–PoP era zones (the .s3d / WLD format).

Scope: GEOMETRY AND ITS PICTURES. This reader extracts zone mesh geometry
(vertices, polygons), and which picture each polygon wears: from the mesh's
material list (0x31) through the material (0x30), its texture reference (0x05)
and texture (0x04) to the file name (0x03). It does NOT handle skeletons, animations, mob models, BSP
trees, lights, or object placement — those aren't needed for the current goal
(measuring geometric fidelity of real zones to calibrate the generator).

A WLD lives inside an .s3d PFS archive (which our existing core.pfs reads).

Format reference: Windcatcher's WLD File Reference. Old-format files use
16-bit texture coords; new-format use 32-bit. We detect via the version field.

Fragment layout (all little-endian):
  Header (28 bytes): magic, version, fragment_count, bsp_region_count,
                     unknown, string_hash_size, unknown2
  String hash (string_hash_size bytes, XOR-encoded)
  Fragments: each is [uint32 size][uint32 id][uint32 name_ref][...payload...]
             (size counts the bytes AFTER the size field's... actually after
              id+name onward — see _iter_fragments for the exact stride)
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

WLD_MAGIC = 0x54503D02
VERSION_OLD = 0x00015500   # 16-bit texture coords
VERSION_NEW = 0x1000C800   # 32-bit texture coords

FRAG_TEXTURE_NAMES = 0x03
FRAG_TEXTURE       = 0x04
FRAG_TEXTURE_REF   = 0x05
FRAG_MATERIAL      = 0x30
FRAG_TEXTURE_LIST  = 0x31
FRAG_MESH          = 0x36

#: The low byte of a render method that lets the eye through: masked (a grate, a banner's cut
#: edge) or blended.
_SEE_THROUGH_METHODS = frozenset({0x07, 0x0B, 0x13, 0x17})


@dataclass(frozen=True)
class WldMaterial:
    """What one entry of a mesh's material list wears. ``picture`` is the file's name in the
    zone's archive, in lower case (of an animation, the first frame), or None for none."""
    picture: Optional[str] = None
    render_method: int = 0

    @property
    def invisible(self) -> bool:
        """The client draws nothing: a face that only stops a player, or bounds a region."""
        return self.render_method == 0

    @property
    def see_through(self) -> bool:
        """The client draws it with the eye let through, wholly or in part."""
        return self.render_method & 0xFF in _SEE_THROUGH_METHODS


@dataclass
class WldMesh:
    """Geometry extracted from one 0x36 Mesh fragment (world-space).

    ``uvs`` holds one (u, v) per vertex when the fragment's texcoord count
    matches its vertex count (else it is empty); ``polygon_textures`` holds
    each polygon's index into the mesh's texture list, expanded from the
    fragment's polygon-texture groups (empty if they don't cover every
    polygon). ``materials`` is that texture list, one entry a material."""
    vertices: List[Tuple[float, float, float]] = field(default_factory=list)
    polygons: List[Tuple[int, int, int, int]] = field(default_factory=list)  # v1,v2,v3,flag
    uvs: List[Tuple[float, float]] = field(default_factory=list)
    polygon_textures: List[int] = field(default_factory=list)
    materials: List[WldMaterial] = field(default_factory=list)

    @property
    def polygon_count(self) -> int:
        return len(self.polygons)


@dataclass
class WldZone:
    """All zone meshes + texture names from a WLD file."""
    meshes: List[WldMesh] = field(default_factory=list)
    texture_names: List[str] = field(default_factory=list)
    is_old_format: bool = True

    @property
    def total_vertices(self) -> int:
        return sum(len(m.vertices) for m in self.meshes)

    @property
    def total_polygons(self) -> int:
        return sum(m.polygon_count for m in self.meshes)

    def all_triangles(self) -> List[Tuple]:
        """Return every triangle as (p0, p1, p2) world-space point tuples."""
        tris = []
        for m in self.meshes:
            for v1, v2, v3, _flag in m.polygons:
                if v1 < len(m.vertices) and v2 < len(m.vertices) and v3 < len(m.vertices):
                    tris.append((m.vertices[v1], m.vertices[v2], m.vertices[v3]))
        return tris


# ---------------------------------------------------------------------------
# String hash (XOR-encoded)
# ---------------------------------------------------------------------------

_XOR_KEY = bytes([0x95, 0x3A, 0xC5, 0x2A, 0x95, 0x7A, 0x95, 0x6A])


def _decode_string_hash(data: bytes) -> bytes:
    out = bytearray(len(data))
    for i, b in enumerate(data):
        out[i] = b ^ _XOR_KEY[i % 8]
    return bytes(out)


# ---------------------------------------------------------------------------
# Reader
# ---------------------------------------------------------------------------

def load_wld(data: bytes) -> WldZone:
    """Parse a WLD byte buffer into a WldZone (geometry + texture names)."""
    magic, version, frag_count, _bsp, _u1, hash_size, _u2 = struct.unpack_from(
        "<IIIIIII", data, 0
    )
    if magic != WLD_MAGIC:
        raise ValueError(f"Not a WLD file (magic=0x{magic:08X})")

    is_old = (version == VERSION_OLD)
    zone = WldZone(is_old_format=is_old)

    # String hash (decoded, used for texture filenames)
    hash_start = 28
    string_hash = _decode_string_hash(data[hash_start:hash_start + hash_size])

    pos = hash_start + hash_size
    fragments: List[Tuple[int, int]] = []       # (id, where its body starts), from fragment 1
    material_lists: List[int] = []              # of each mesh of the zone, its 0x31's number
    for _ in range(frag_count):
        if pos + 8 > len(data):
            break
        size, frag_id = struct.unpack_from("<II", data, pos)
        # Fragment body begins after size+id; `size` counts bytes from the
        # name_ref field (inclusive) to the fragment's end.
        body_start = pos + 8
        body_end = body_start + size
        fragments.append((frag_id, body_start))

        if frag_id == FRAG_MESH:
            mesh = _parse_mesh(data, body_start, body_end, is_old)
            if mesh is not None:
                zone.meshes.append(mesh)
                material_lists.append(struct.unpack_from("<I", data, body_start + 8)[0])
        elif frag_id == FRAG_TEXTURE_NAMES:
            name = _parse_texture_name(data, body_start, body_end, string_hash)
            if name:
                zone.texture_names.append(name)

        pos = body_end

    lists = {number: _materials(data, fragments, number, string_hash)
             for number in set(material_lists)}
    for mesh, number in zip(zone.meshes, material_lists):
        mesh.materials = lists[number]

    return zone


def _body(fragments: List[Tuple[int, int]], number: int, wanted: int) -> Optional[int]:
    """Where the body of fragment ``number`` (counted from 1) starts, or None where there is no
    such fragment or it is not of the ``wanted`` id."""
    if not 0 < number <= len(fragments) or fragments[number - 1][0] != wanted:
        return None
    return fragments[number - 1][1]


def _materials(data: bytes, fragments: List[Tuple[int, int]], number: int,
               string_hash: bytes) -> List[WldMaterial]:
    """The materials of the 0x31 fragment ``number``: name_ref, flags, count, then one
    reference to a 0x30 fragment for each."""
    start = _body(fragments, number, FRAG_TEXTURE_LIST)
    if start is None:
        return []
    count = struct.unpack_from("<I", data, start + 8)[0]
    return [_material(data, fragments, ref, string_hash)
            for ref in struct.unpack_from(f"<{count}I", data, start + 12)]


def _material(data: bytes, fragments: List[Tuple[int, int]], number: int,
              string_hash: bytes) -> WldMaterial:
    """The 0x30 fragment ``number``: name_ref, flags, render method, pen, brightness, scaled
    ambient, and a reference to a 0x05 fragment."""
    start = _body(fragments, number, FRAG_MATERIAL)
    if start is None:
        return WldMaterial()
    method = struct.unpack_from("<I", data, start + 8)[0]
    reference = struct.unpack_from("<I", data, start + 24)[0]
    return WldMaterial(_picture_name(data, fragments, reference, string_hash), method)


def _picture_name(data: bytes, fragments: List[Tuple[int, int]], number: int,
                  string_hash: bytes) -> Optional[str]:
    """The first picture of the 0x05 fragment ``number``. It names a 0x04 (name_ref, flags,
    frame count, a word for each of flags 4 and 8, then a reference a frame), which names a
    0x03 with the file."""
    start = _body(fragments, number, FRAG_TEXTURE_REF)
    if start is None:
        return None
    start = _body(fragments, struct.unpack_from("<I", data, start + 4)[0], FRAG_TEXTURE)
    if start is None:
        return None
    flags = struct.unpack_from("<I", data, start + 4)[0]
    first = start + 12 + (4 if flags & 4 else 0) + (4 if flags & 8 else 0)
    start = _body(fragments, struct.unpack_from("<I", data, first)[0], FRAG_TEXTURE_NAMES)
    if start is None:
        return None
    name = _parse_texture_name(data, start, len(data), string_hash)
    return name.split("\0")[0].lower() if name else None


def _parse_texture_name(data: bytes, start: int, end: int, string_hash: bytes) -> Optional[str]:
    """
    0x03: contains encoded bitmap filename(s). Return the first name.

    Body layout: name_ref (DWORD) | count-1 (DWORD) | per name: len (WORD) +
    XOR-encoded bytes.
    """
    try:
        pos = start
        pos += 4  # name_ref
        pos += 4  # count field (number of names, minus 1)
        name_len = struct.unpack_from("<H", data, pos)[0]
        pos += 2
        raw = data[pos:pos + name_len]
        decoded = _decode_string_hash(raw)
        return decoded.rstrip(b"\x00").decode("ascii", errors="replace")
    except Exception:
        return None


def _parse_mesh(data: bytes, start: int, end: int, is_old: bool) -> Optional[WldMesh]:
    """
    Parse a 0x36 Mesh fragment's geometry.

    Layout after the name_ref (which is the first DWORD of the body):
      name_ref (DWORD)
      flags (DWORD)
      fragment1..4 (4 x DWORD)
      centerX/Y/Z (3 x FLOAT)
      params2[0..2] (3 x DWORD)
      maxDist (FLOAT), min/max XYZ (6 x FLOAT)
      vertexCount, texCoordCount, normalCount, colorCount, polygonCount,
      vertexPieceCount, polygonTexCount, vertexTexCount, size9, scale  (10 x WORD)
      vertices[vertexCount]:  3 x SIGNED WORD  (×1/(1<<scale), + center)
      texcoords[texCoordCount]: 2 x (SWORD old / SDWORD new)
      normals[normalCount]: 3 x SIGNED BYTE
      colors[colorCount]: DWORD
      polygons[polygonCount]: WORD flag + 3 x WORD vertex index
      vertexPieces[vertexPieceCount]: WORD count + WORD bone index
      polygonTextures[polygonTexCount]: WORD polygon count + WORD texture index
    Texcoords are fixed point / 256 in both formats (old: SWORD, new: SDWORD).
    """
    try:
        pos = start
        pos += 4  # name_ref
        pos += 4  # flags
        pos += 16  # fragment1..4
        cx, cy, cz = struct.unpack_from("<fff", data, pos); pos += 12
        pos += 12  # params2[0..2]
        pos += 4   # maxDist
        pos += 24  # min/max XYZ (6 floats)

        (vcount, tcount, ncount, ccount, pcount,
         vpcount, ptcount, vtcount, size9, scale) = struct.unpack_from("<HHHHHHHHHH", data, pos)
        pos += 20

        inv_scale = 1.0 / float(1 << scale) if scale < 31 else 1.0

        # Vertices
        verts: List[Tuple[float, float, float]] = []
        for _ in range(vcount):
            x, y, z = struct.unpack_from("<hhh", data, pos)
            pos += 6
            verts.append((x * inv_scale + cx, y * inv_scale + cy, z * inv_scale + cz))

        # Texcoords: fixed point / 256 (old SWORD pairs, new SDWORD pairs)
        tc_fmt, tc_stride = ("<hh", 4) if is_old else ("<ii", 8)
        uvs: List[Tuple[float, float]] = [
            (u / 256.0, v / 256.0)
            for u, v in struct.iter_unpack(tc_fmt, data[pos:pos + tcount * tc_stride])
        ]
        pos += tcount * tc_stride
        if len(uvs) != vcount:
            uvs = []

        # Normals (skip)
        pos += ncount * 3

        # Colors (skip)
        pos += ccount * 4

        # Polygons
        polys: List[Tuple[int, int, int, int]] = []
        for _ in range(pcount):
            flag, v1, v2, v3 = struct.unpack_from("<HHHH", data, pos)
            pos += 8
            polys.append((v1, v2, v3, flag))

        # Vertex pieces (skip), then the polygon-texture groups
        pos += vpcount * 4
        poly_tex: List[int] = []
        for count, tex in struct.iter_unpack("<HH", data[pos:pos + ptcount * 4]):
            poly_tex.extend([tex] * count)
        if len(poly_tex) != len(polys):
            poly_tex = []

        mesh = WldMesh(vertices=verts, polygons=polys, uvs=uvs,
                       polygon_textures=poly_tex)
        return mesh
    except Exception:
        return None
