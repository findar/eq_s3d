"""
core/ter.py
-----------
Reader and writer for EverQuest EQG terrain / model files.

Both .ter (terrain, magic 'EQGT') and .mod/.mds (models, magic 'EQGM') share
the same binary layout.  This module handles both.

Binary layout (little-endian, packed — no alignment padding):

  mod_header:
    char[4]   magic          'EQGT' (terrain) | 'EQGM' (model)
    uint32    version        1 = vertex v1/v2, 3 = vertex v3 (adds color + a second UV)
    uint32    list_length    byte length of the string table that follows
    uint32    material_count
    uint32    vert_count
    uint32    tri_count

  [string table — list_length bytes]
    Null-terminated strings concatenated.  All name/shader/property values in
    the material section are byte offsets into this table.

  materials[material_count]:
    uint32  index           material index (0-based)
    uint32  name_offset     → string table
    uint32  shader_offset   → string table
    uint32  property_count

    properties[property_count]:
      uint32  name_offset   → string table
      uint32  type          0=float, 1=int, 2=string (offset into table)
      uint32  value         interpreted per type

  vertices[vert_count]  (version < 3):
    float  x, y, z         position
    float  i, j, k         normal
    float  u, v            UV

  vertices[vert_count]  (version >= 3):
    float   x, y, z
    float   i, j, k
    uint32  color           ARGB vertex color (stock terrain: 0xFF808080, neutral)
    float   u, v            UV: the texture's (the pair every shader samples)
    float   su, sv          second UV: 0 on most stock materials; a 2UV shader's
                            second map; an ``MPLBlend`` material's weight
                            (su = 1 shows ``e_TextureDiffuse0``, 0 shows
                            ``e_TextureDiffuse1``; sv = 1 - su)

  Read from the install (step 268): on every stock version 3 model and terrain the
  texture UV is the pair after the colour (``Opaque_MaxCB1.fx`` and ``MPLBasic``
  materials alike), and the last pair is 0 unless the shader takes a second set.
  Before step 268 this module read and wrote that first pair as two unknowns (0.0),
  which dropped the UVs of every version 3 model it re-wrote.

  polygons[tri_count]:
    uint32  v1, v2, v3      vertex indices
    int32   material        index into materials (-1 = no material)
    uint32  flags           0x01 = non-collidable (passable)

Reference: EQEmu/zone-utilities src/common/eqg_structs.h + eqg_model_loader.cpp
"""

from __future__ import annotations

import struct
from collections.abc import MutableSequence
from operator import attrgetter
from dataclasses import dataclass, field
from typing import Any, Callable, List, Optional, Sequence, Tuple

import numpy as np

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MAGIC_TERRAIN = b"EQGT"
MAGIC_MODEL   = b"EQGM"

SHADER_OPAQUE   = "Opaque_MaxCB1.fx"
SHADER_ALPHA    = "Alpha_MaxCB1.fx"
SHADER_ADD      = "AddAlpha_MPLBasicA.fx"    # adds its light: stock's torch and brazier flames
SHADER_CHROMA   = "Chroma_MaxCB1.fx"
SHADER_BOUNDARY = "Boundary.fx"
#: Stock's per-vertex blend of two textures with no normal maps (``beaststone2dirt``
#: in beastdomain): weight in the second UV (see the layout above).
SHADER_BLEND = "Opaque_MPLBlendNoBump.fx"

PROP_DIFFUSE  = "e_TextureDiffuse0"   # type=2 (string — filename)
PROP_DIFFUSE1 = "e_TextureDiffuse1"   # type=2: a blend's second texture
PROP_FALLBACK = "e_TextureFallback0"  # type=2: the texture a blend falls back to
PROP_NORMAL   = "e_TextureNormal0"    # type=2
PROP_ENVMAP   = "e_TextureEnvironment0"  # type=2
PROP_SHINY    = "e_fShininess0"       # type=0 (float)
PROP_SLIDE1X  = "e_fSlide1X"          # type=0 — UV scroll X (water/lava)
PROP_SLIDE1Y  = "e_fSlide1Y"          # type=0 — UV scroll Y

PROP_TYPE_FLOAT  = 0
PROP_TYPE_INT    = 1
PROP_TYPE_STRING = 2

FLAG_PASSABLE = 0x01  # polygon is non-collidable

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class MaterialProperty:
    name: str
    type: int           # PROP_TYPE_*
    value_f: float = 0.0
    value_i: int   = 0
    value_s: str   = ""

    @classmethod
    def float(cls, name: str, value: float) -> "MaterialProperty":
        return cls(name=name, type=PROP_TYPE_FLOAT, value_f=value)

    @classmethod
    def int_(cls, name: str, value: int) -> "MaterialProperty":
        return cls(name=name, type=PROP_TYPE_INT, value_i=value)

    @classmethod
    def string(cls, name: str, value: str) -> "MaterialProperty":
        return cls(name=name, type=PROP_TYPE_STRING, value_s=value)


@dataclass
class Material:
    """A single material inside a TER/MOD file."""
    index: int
    name: str
    shader: str = SHADER_OPAQUE
    properties: List[MaterialProperty] = field(default_factory=list)

    def add_diffuse(self, filename: str) -> "Material":
        self.properties.append(MaterialProperty.string(PROP_DIFFUSE, filename))
        return self

    def add_normal(self, filename: str) -> "Material":
        self.properties.append(MaterialProperty.string(PROP_NORMAL, filename))
        return self

    def add_shininess(self, value: float = 1.0) -> "Material":
        self.properties.append(MaterialProperty.float(PROP_SHINY, value))
        return self


@dataclass
class Vertex:
    """A single vertex (position + normal + UV + optional color)."""
    x: float
    y: float
    z: float
    nx: float = 0.0
    ny: float = 0.0
    nz: float = 1.0
    u: float  = 0.0
    v: float  = 0.0
    color: int = 0xFFFFFFFF   # ARGB, only written in version 3
    su: float = 0.0           # second UV, only written in version 3 (a blend's weight)
    sv: float = 0.0


@dataclass
class Polygon:
    """A triangle referencing three vertex indices."""
    v1: int
    v2: int
    v3: int
    material: int = 0       # index into material list; -1 = none
    flags: int    = 0       # FLAG_PASSABLE etc.


# Record layouts on disk, read whole with ``np.frombuffer`` (step 52): field order and
# names match the dataclasses above, so a record row is a Vertex / Polygon's arguments.
VERTEX_V2 = np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"),
                      ("nx", "<f4"), ("ny", "<f4"), ("nz", "<f4"),
                      ("u", "<f4"), ("v", "<f4")])
VERTEX_V3 = np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"),
                      ("nx", "<f4"), ("ny", "<f4"), ("nz", "<f4"),
                      ("color", "<u4"), ("u", "<f4"), ("v", "<f4"),
                      ("su", "<f4"), ("sv", "<f4")])
POLYGON = np.dtype([("v1", "<u4"), ("v2", "<u4"), ("v3", "<u4"),
                    ("material", "<i4"), ("flags", "<u4")])

_VERTEX_FIELDS = ("x", "y", "z", "nx", "ny", "nz", "u", "v", "color", "su", "sv")  # Vertex's order
#: The version 3 fields a version 1-2 file lacks, and what a read of one gives.
_V3_ONLY = {"color": 0xFFFFFFFF, "su": 0.0, "sv": 0.0}
_POLYGON_FIELDS = ("v1", "v2", "v3", "material", "flags")


class RecordList(MutableSequence):
    """The ``vertices`` / ``polygons`` of a parsed TER: a thin list view over the
    file's record array.

    Until something reads an element it holds only the array (``records``), so a
    reader that wants arrays (:meth:`TerFile.column`) never makes a Python object
    per vertex. The first element read, iteration or edit builds the list of
    :class:`Vertex` / :class:`Polygon` once (all columns at once, no per-field
    unpacking) and from then on it is that list: edits go to it, and ``records``
    is ``None``."""

    __slots__ = ("_records", "_fields", "_make", "_items")

    def __init__(self, records: np.ndarray, fields: Sequence[str], make: Callable[..., Any]):
        self._records: Optional[np.ndarray] = records
        self._fields = tuple(fields)
        self._make = make
        self._items: Optional[list] = None

    @property
    def records(self) -> Optional[np.ndarray]:
        """The parsed record array, or ``None`` once the list is built."""
        return self._records

    def _list(self) -> list:
        if self._items is None:
            rec = self._records
            cols = [rec[f].tolist() for f in self._fields]
            self._items = list(map(self._make, *cols))
            self._records = None
        return self._items

    def __len__(self) -> int:
        return len(self._records) if self._items is None else len(self._items)

    def __getitem__(self, i):
        return self._list()[i]

    def __setitem__(self, i, value) -> None:
        self._list()[i] = value

    def __delitem__(self, i) -> None:
        del self._list()[i]

    def insert(self, i: int, value) -> None:
        self._list().insert(i, value)

    def __iter__(self):
        return iter(self._list())

    def __eq__(self, other) -> bool:
        if isinstance(other, (list, RecordList)):
            return self._list() == list(other)
        return NotImplemented

    def __repr__(self) -> str:
        return repr(self._list())


@dataclass
class TerFile:
    """
    Complete in-memory representation of a .ter or .mod file.

    Usage::

        ter = TerFile(name="myzone", magic=MAGIC_TERRAIN)
        mat = Material(index=0, name="stone_wall", shader=SHADER_OPAQUE)
        mat.add_diffuse("stone_wall_01.dds")
        ter.materials.append(mat)

        ter.vertices.append(Vertex(0, 0, 0, u=0.0, v=0.0))
        ...
        ter.polygons.append(Polygon(0, 1, 2, material=0))

        data = ter.to_bytes()
    """

    name: str
    magic: bytes = MAGIC_TERRAIN
    version: int = 2
    materials: List[Material] = field(default_factory=list)
    vertices: List[Vertex]    = field(default_factory=list)
    polygons: List[Polygon]   = field(default_factory=list)

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    @classmethod
    def from_bytes(cls, data: bytes, name: str = "") -> "TerFile":
        """Parse a TER/MOD file from raw bytes."""
        pos = 0

        def read(fmt: str) -> tuple:
            nonlocal pos
            size = struct.calcsize(fmt)
            result = struct.unpack_from(fmt, data, pos)
            pos += size
            return result

        magic        = data[0:4]
        version,     = struct.unpack_from("<I", data, 4)
        list_length, = struct.unpack_from("<I", data, 8)
        mat_count,   = struct.unpack_from("<I", data, 12)
        vert_count,  = struct.unpack_from("<I", data, 16)
        tri_count,   = struct.unpack_from("<I", data, 20)
        pos = 24

        if magic not in (MAGIC_TERRAIN, MAGIC_MODEL):
            raise ValueError(f"Unrecognised TER magic: {magic!r}")

        # For 'EQGM' models there is an additional bone_count uint32
        if magic == MAGIC_MODEL:
            pos += 4  # skip bone_count

        # String table
        list_start = pos
        pos += list_length

        def str_at(offset: int) -> str:
            end = data.index(b"\x00", list_start + offset)
            return data[list_start + offset : end].decode("ascii", errors="replace")

        # Materials
        materials: List[Material] = []
        for _ in range(mat_count):
            idx, name_off, shader_off, prop_count = struct.unpack_from("<IIII", data, pos)
            pos += 16
            mat = Material(
                index=idx,
                name=str_at(name_off),
                shader=str_at(shader_off),
            )
            for _ in range(prop_count):
                pname_off, ptype, pval = struct.unpack_from("<III", data, pos)
                pos += 12
                prop = MaterialProperty(name=str_at(pname_off), type=ptype)
                if ptype == PROP_TYPE_STRING:
                    prop.value_s = str_at(pval)
                elif ptype == PROP_TYPE_FLOAT:
                    prop.value_f = struct.unpack_from("<f", struct.pack("<I", pval))[0]
                else:
                    prop.value_i = pval
                mat.properties.append(prop)
            materials.append(mat)

        # Vertices and polygons: whole record arrays, a list view over each
        vdt = VERTEX_V2 if version < 3 else VERTEX_V3
        vrec = np.frombuffer(data, dtype=vdt, count=vert_count, offset=pos)
        pos += vert_count * vdt.itemsize
        prec = np.frombuffer(data, dtype=POLYGON, count=tri_count, offset=pos)
        pos += tri_count * POLYGON.itemsize
        fields = _VERTEX_FIELDS if version >= 3 else _VERTEX_FIELDS[:8]
        vertices = RecordList(vrec, fields, Vertex)
        polygons = RecordList(prec, _POLYGON_FIELDS, Polygon)

        ter = cls(name=name, magic=magic, version=version)
        ter.materials = materials
        ter.vertices  = vertices
        ter.polygons  = polygons
        return ter

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def to_bytes(self) -> bytes:
        """Serialise to bytes ready to embed in a PFS archive."""
        # --- Build string table -----------------------------------------
        string_table = bytearray()
        _offsets: dict[str, int] = {}

        def intern(s: str) -> int:
            """Add string to table if not present; return byte offset."""
            if s not in _offsets:
                _offsets[s] = len(string_table)
                string_table.extend(s.encode("ascii") + b"\x00")
            return _offsets[s]

        # Pre-intern all strings so we know their offsets before writing
        for mat in self.materials:
            intern(mat.name)
            intern(mat.shader)
            for prop in mat.properties:
                intern(prop.name)
                if prop.type == PROP_TYPE_STRING:
                    intern(prop.value_s)

        list_length = len(string_table)

        # --- Header -----------------------------------------------------
        out = bytearray()
        out += self.magic
        out += struct.pack("<IIIII",
            self.version,
            list_length,
            len(self.materials),
            len(self.vertices),
            len(self.polygons),
        )

        # Extra bone_count for model files
        if self.magic == MAGIC_MODEL:
            out += struct.pack("<I", 0)

        # String table
        out += bytes(string_table)

        # --- Materials --------------------------------------------------
        for mat in self.materials:
            out += struct.pack("<IIII",
                mat.index,
                intern(mat.name),
                intern(mat.shader),
                len(mat.properties),
            )
            for prop in mat.properties:
                if prop.type == PROP_TYPE_FLOAT:
                    raw_val = struct.unpack("<I", struct.pack("<f", prop.value_f))[0]
                elif prop.type == PROP_TYPE_STRING:
                    raw_val = intern(prop.value_s)
                else:
                    raw_val = prop.value_i
                out += struct.pack("<III", intern(prop.name), prop.type, raw_val)

        # --- Vertices ---------------------------------------------------
        if self.version < 3:
            for v in self.vertices:
                out += struct.pack("<ffffffff",
                    v.x, v.y, v.z, v.nx, v.ny, v.nz, v.u, v.v)
        else:
            for v in self.vertices:
                out += struct.pack("<ffffffIffff",
                    v.x, v.y, v.z, v.nx, v.ny, v.nz,
                    v.color, v.u, v.v, v.su, v.sv,
                )

        # --- Polygons ---------------------------------------------------
        for p in self.polygons:
            out += struct.pack("<IIIiI", p.v1, p.v2, p.v3, p.material, p.flags)

        return bytes(out)

    # ------------------------------------------------------------------
    # Convenience
    # ------------------------------------------------------------------

    def column(self, name: str, stop: Optional[int] = None) -> np.ndarray:
        """One field of every vertex (``x`` ... ``v``, ``color``, ``su``, ``sv``) or polygon (``v1`` ...
        ``flags``), the first ``stop`` of them, as a numpy array: float64 for a vertex
        float, int64 otherwise. Straight from the parsed records when the list was never
        built; from the objects otherwise."""
        if name in _VERTEX_FIELDS:
            seq, kind = self.vertices, (np.int64 if name == "color" else np.float64)
        elif name in _POLYGON_FIELDS:
            seq, kind = self.polygons, np.int64
        else:
            raise KeyError(name)
        rec = seq.records if isinstance(seq, RecordList) else None
        if rec is not None:
            if name not in rec.dtype.names:
                return np.full(len(rec[:stop]), _V3_ONLY[name], dtype=kind)
            return rec[name][:stop].astype(kind)
        items = seq[:stop] if stop is not None else seq
        # ``map`` of one ``attrgetter``: the same values, without a generator frame per
        # object (step 127).
        return np.fromiter(map(attrgetter(name), items), dtype=kind, count=len(items))

    @property
    def bounds(self) -> Tuple[Tuple[float, float, float], Tuple[float, float, float]]:
        """Return (min_xyz, max_xyz) bounding box."""
        if not self.vertices:
            return (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
        xs = [v.x for v in self.vertices]
        ys = [v.y for v in self.vertices]
        zs = [v.z for v in self.vertices]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    def __repr__(self) -> str:
        return (
            f"TerFile({self.name!r}, "
            f"mats={len(self.materials)}, "
            f"verts={len(self.vertices)}, "
            f"polys={len(self.polygons)})"
        )
