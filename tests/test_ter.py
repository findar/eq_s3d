"""
tests/test_ter.py
-----------------
Round-trip tests for TER/MOD binary serialisation.
"""

import struct
import pytest
from core.ter import (
    TerFile, Material, MaterialProperty, Vertex, Polygon,
    MAGIC_TERRAIN, MAGIC_MODEL, SHADER_OPAQUE,
    PROP_TYPE_FLOAT, PROP_TYPE_STRING, FLAG_PASSABLE,
)


def _make_simple_ter() -> TerFile:
    """Create a minimal valid TerFile (one quad = two triangles)."""
    ter = TerFile(name="test", magic=MAGIC_TERRAIN, version=2)

    mat = Material(index=0, name="stone_floor", shader=SHADER_OPAQUE)
    mat.add_diffuse("stone_floor_01.dds")
    mat.add_shininess(1.0)
    ter.materials.append(mat)

    # Four corners of a 100×100 floor quad
    ter.vertices = [
        Vertex(x=  0, y=  0, z=0, nx=0, ny=0, nz=1, u=0.0, v=0.0),
        Vertex(x=100, y=  0, z=0, nx=0, ny=0, nz=1, u=4.0, v=0.0),
        Vertex(x=100, y=100, z=0, nx=0, ny=0, nz=1, u=4.0, v=4.0),
        Vertex(x=  0, y=100, z=0, nx=0, ny=0, nz=1, u=0.0, v=4.0),
    ]

    ter.polygons = [
        Polygon(v1=0, v2=1, v3=2, material=0, flags=0),
        Polygon(v1=0, v2=2, v3=3, material=0, flags=0),
    ]
    return ter


class TestTerRoundTrip:
    def test_roundtrip_counts(self):
        ter = _make_simple_ter()
        data = ter.to_bytes()
        ter2 = TerFile.from_bytes(data, name="test")
        assert len(ter2.materials) == 1
        assert len(ter2.vertices)  == 4
        assert len(ter2.polygons)  == 2

    def test_roundtrip_vertex_positions(self):
        ter = _make_simple_ter()
        ter2 = TerFile.from_bytes(ter.to_bytes(), name="test")
        for orig, parsed in zip(ter.vertices, ter2.vertices):
            assert abs(orig.x - parsed.x) < 0.001
            assert abs(orig.y - parsed.y) < 0.001
            assert abs(orig.z - parsed.z) < 0.001

    def test_roundtrip_uvs(self):
        ter = _make_simple_ter()
        ter2 = TerFile.from_bytes(ter.to_bytes(), name="test")
        for orig, parsed in zip(ter.vertices, ter2.vertices):
            assert abs(orig.u - parsed.u) < 0.001
            assert abs(orig.v - parsed.v) < 0.001

    def test_roundtrip_material_name(self):
        ter = _make_simple_ter()
        ter2 = TerFile.from_bytes(ter.to_bytes(), name="test")
        assert ter2.materials[0].name == "stone_floor"
        assert ter2.materials[0].shader == SHADER_OPAQUE

    def test_roundtrip_diffuse_property(self):
        ter = _make_simple_ter()
        ter2 = TerFile.from_bytes(ter.to_bytes(), name="test")
        props = ter2.materials[0].properties
        diffuse = next((p for p in props if "Diffuse" in p.name), None)
        assert diffuse is not None
        assert diffuse.value_s == "stone_floor_01.dds"

    def test_roundtrip_polygon_flags(self):
        ter = _make_simple_ter()
        ter.polygons[1].flags = FLAG_PASSABLE
        ter2 = TerFile.from_bytes(ter.to_bytes(), name="test")
        assert ter2.polygons[1].flags == FLAG_PASSABLE

    def test_bounds(self):
        ter = _make_simple_ter()
        bmin, bmax = ter.bounds
        assert bmin == (0.0, 0.0, 0.0)
        assert bmax == (100.0, 100.0, 0.0)

    def test_multiple_materials(self):
        ter = _make_simple_ter()
        mat2 = Material(index=1, name="lava_floor", shader=SHADER_OPAQUE)
        mat2.add_diffuse("lava_01.dds")
        ter.materials.append(mat2)
        ter.polygons[1].material = 1
        ter2 = TerFile.from_bytes(ter.to_bytes(), name="test")
        assert len(ter2.materials) == 2
        assert ter2.polygons[1].material == 1

    def test_version3_vertex(self):
        ter = _make_simple_ter()
        ter.version = 3
        for v in ter.vertices:
            v.color = 0xFFAA8844
        ter2 = TerFile.from_bytes(ter.to_bytes(), name="test")
        assert ter2.version == 3
        assert ter2.vertices[0].color == 0xFFAA8844

    def test_version3_second_uv_round_trips(self):
        """Step 268: version 3 writes the texture UV after the colour and the second
        UV (``su``, ``sv``: a blend's weight) last, and reads both back."""
        ter = _make_simple_ter()
        ter.version = 3
        for k, v in enumerate(ter.vertices):
            v.su, v.sv = float(k % 2), 1.0 - (k % 2)
        data = ter.to_bytes()
        ter2 = TerFile.from_bytes(data, name="test")
        assert [(v.u, v.v) for v in ter2.vertices] == [(v.u, v.v) for v in ter.vertices]
        assert [(v.su, v.sv) for v in ter2.vertices] == [(0.0, 1.0), (1.0, 0.0)] * 2
        assert ter2.column("su").tolist() == [0.0, 1.0, 0.0, 1.0]
        # On disk: colour, then u, v, then u2, v2
        start = len(data) - 2 * 20 - 4 * 44
        assert struct.unpack_from("<Iffff", data, start + 24 + 44) == (0xFFFFFFFF, 4.0, 0.0, 1.0, 0.0)

    def test_version2_reads_no_second_uv(self):
        ter2 = TerFile.from_bytes(_make_simple_ter().to_bytes())
        assert ter2.column("su").tolist() == [0.0] * 4
        assert ter2.vertices[1].su == 0.0

    def test_magic_preserved(self):
        ter = _make_simple_ter()
        ter2 = TerFile.from_bytes(ter.to_bytes(), name="test")
        assert ter2.magic == MAGIC_TERRAIN


# ---------------------------------------------------------------------------
# Step 52: the numpy read gives what the per-vertex struct read gave
# ---------------------------------------------------------------------------

def _struct_read(data: bytes):
    """The pre-step-52 reader's vertex and polygon loops, kept as the reference."""
    version, list_length, mat_count, vert_count, tri_count = struct.unpack_from("<5I", data, 4)
    pos = 24 + (4 if data[:4] == MAGIC_MODEL else 0) + list_length
    for _ in range(mat_count):
        prop_count = struct.unpack_from("<I", data, pos + 12)[0]
        pos += 16 + 12 * prop_count
    vertices = []
    for _ in range(vert_count):
        if version < 3:
            x, y, z, nx, ny, nz, u, v = struct.unpack_from("<ffffffff", data, pos)
            color, su, sv = 0xFFFFFFFF, 0.0, 0.0
            pos += 32
        else:
            x, y, z, nx, ny, nz, color, u, v, su, sv = struct.unpack_from("<ffffffIffff", data, pos)
            pos += 44
        if version < 3:
            su = sv = 0.0
        vertices.append(Vertex(x=x, y=y, z=z, nx=nx, ny=ny, nz=nz, u=u, v=v, color=color,
                               su=su, sv=sv))
    polygons = []
    for _ in range(tri_count):
        v1, v2, v3, mat, flags = struct.unpack_from("<IIIiI", data, pos)
        pos += 20
        polygons.append(Polygon(v1=v1, v2=v2, v3=v3, material=mat, flags=flags))
    return vertices, polygons


# Terrain v2 (anguish) and v3 (arena), models v1 to v3 (bazaar, oldcommons).
_STOCK = ("anguish", "arena", "bazaar", "oldcommons")


def _stock_entries():
    from core.pfs import PfsArchive
    from generators.decor.stock import eq_path_from_env

    eq = eq_path_from_env()
    if eq is None:
        pytest.skip("EQ_PATH is not set (no EQ install to read)")
    for zone in _STOCK:
        arc = PfsArchive.from_file(eq / f"{zone}.eqg")
        yield from arc.get_by_extension("ter")
        yield from arc.get_by_extension("mod")[:25]


def test_numpy_read_matches_struct_read_on_stock():
    seen = set()
    for entry in _stock_entries():
        data = entry.data
        old_v, old_p = _struct_read(data)
        ter = TerFile.from_bytes(data)
        seen.add((data[:4], ter.version))
        # Arrays straight from the records, before any object is built
        import numpy as np
        for name in ("x", "y", "z", "nx", "ny", "nz", "u", "v", "color", "su", "sv"):
            assert np.array_equal(ter.column(name), [getattr(o, name) for o in old_v]), name
        for name in ("v1", "v2", "v3", "material", "flags"):
            assert np.array_equal(ter.column(name), [getattr(o, name) for o in old_p]), name
        # The list view: the same objects, and the same bytes written back
        assert len(ter.vertices) == len(old_v) and len(ter.polygons) == len(old_p)
        assert ter.vertices == old_v and ter.polygons == old_p
        ref = TerFile.from_bytes(data)
        ref.vertices, ref.polygons = old_v, old_p
        assert ter.to_bytes() == ref.to_bytes()
        # Step 268: a stock file re-written reads back the same (version 3's two UV
        # pairs kept: before, the texture UV was written as 0.0)
        again = TerFile.from_bytes(ter.to_bytes())
        for name in ("u", "v", "su", "sv", "color"):
            assert np.array_equal(again.column(name), ter.column(name)), (entry.name, name)
    assert {(b"EQGT", 2), (b"EQGT", 3), (b"EQGM", 1), (b"EQGM", 2), (b"EQGM", 3)} <= seen


def test_record_list_becomes_a_list_on_first_read():
    ter = TerFile.from_bytes(_make_simple_ter().to_bytes())
    assert ter.vertices.records is not None
    assert ter.column("z", 2).tolist() == [0.0, 0.0]
    assert ter.vertices.records is not None          # arrays never build objects
    ter.vertices[0].z = 5.0                          # first read builds the list ...
    ter.vertices.append(Vertex(1, 2, 3))
    assert ter.vertices.records is None
    assert ter.column("z").tolist() == [5.0, 0.0, 0.0, 0.0, 3.0]   # ... and edits stick
    assert TerFile.from_bytes(ter.to_bytes()).column("z").tolist() == [5.0, 0.0, 0.0, 0.0, 3.0]
