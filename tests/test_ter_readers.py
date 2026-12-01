"""Step 56 task 2: each reader of a parsed TER reads whole columns (``TerFile.column``) and
gives what it gave when it built one Python object per vertex and polygon.

The references below are the readers as they were (per-object), on stock TERs and models
(EQ_PATH) and on a TER this project builds, both record-backed (parsed) and list-backed.
"""

import math
import statistics
from pathlib import Path

import numpy as np
import pytest

from analyzer.extractor import ZoneExtractor, ZoneMetrics
from analyzer.footprints import collidable_triangles
from analyzer.style_builder import _zone_meshes
from core.ter import FLAG_PASSABLE, Polygon, TerFile, Vertex
from generators.outdoor_dungeon import _Grid
from generators.vegetation.placement import ter_heights


# -- the readers as they were ------------------------------------------------------------

def _old_collidable(model):
    v = np.array([[p.x, p.y, p.z] for p in model.vertices], dtype=np.float64).reshape(-1, 3)
    f = np.array([[q.v1, q.v2, q.v3] for q in model.polygons
                  if not q.flags & FLAG_PASSABLE], dtype=np.int64).reshape(-1, 3)
    return v[f]


def _old_heights(ter, shape):
    nx, ny = shape
    return np.fromiter((v.z for v in ter.vertices[:nx * ny]), dtype=np.float64,
                       count=nx * ny).reshape(nx, ny)


def _old_mesh(ter):
    return (np.array([[v.x, v.y, v.z] for v in ter.vertices]),
            np.array([[v.u, v.v] for v in ter.vertices]),
            np.array([[p.v1, p.v2, p.v3] for p in ter.polygons], dtype=np.int64))


def _old_geometry(ter):
    m = ZoneMetrics(zone_name="t")
    xs = [v.x for v in ter.vertices]
    ys = [v.y for v in ter.vertices]
    zs = [v.z for v in ter.vertices]
    m.bbox_min = (min(xs), min(ys), min(zs))
    m.bbox_max = (max(xs), max(ys), max(zs))
    uv = []
    for v in ter.vertices:
        s = max(abs(v.u), abs(v.v))
        if s > 0 and not math.isnan(s) and not math.isinf(s):
            uv.append(s)
    if uv:
        uv.sort()
        k = int(len(uv) * 0.99)
        c = uv[:k] if k > 0 else uv
        m.uv_scale_mean = statistics.median(c)
        m.uv_scale_std = statistics.stdev(c) if len(c) > 1 else 0.0
    verts = ter.vertices
    tris = [(verts[p.v1], verts[p.v2], verts[p.v3]) for p in ter.polygons
            if p.v1 < len(verts) and p.v2 < len(verts) and p.v3 < len(verts)]
    ZoneExtractor("t.eqg")._edge_stats(
        [((a.x, a.y, a.z), (b.x, b.y, b.z), (c.x, c.y, c.z)) for a, b, c in tris], m)
    return m


# -- the TERs ------------------------------------------------------------------------------

#: A stock terrain and its models (arena, the smallest archive ``tests/test_ter.py`` reads:
#: that test covers ``column`` itself on every TER and model version).
_STOCK = ("arena",)


def _stock():
    from core.pfs import PfsArchive
    from generators.decor.stock import eq_path_from_env

    eq = eq_path_from_env()
    if eq is None:
        pytest.skip("EQ_PATH is not set (no EQ install to read)")
    for zone in _STOCK:
        arc = PfsArchive.from_file(eq / f"{zone}.eqg")
        for e in arc.get_by_extension("ter") + arc.get_by_extension("mod")[:20]:
            yield e.name, e.data


def _odd(stray: bool = False) -> TerFile:
    """A small TER with the cases a vectorised reader can get wrong: a NaN and an infinite
    UV, a NaN only in ``v``, passable faces; ``stray`` adds a polygon naming a vertex that
    isn't there (only the extractor's fidelity reader skips one)."""
    ter = TerFile(name="odd")
    rng = np.random.default_rng(56)
    for k in range(40):
        x, y, z = (float(np.float32(c)) for c in rng.uniform(-50, 50, 3))
        u, v = (float(np.float32(c)) for c in rng.uniform(-3, 3, 2))
        if k == 3:
            u = float("nan")
        if k == 5:
            v = float("nan")
        if k == 7:
            u = float("inf")
        ter.vertices.append(Vertex(x, y, z, u=u, v=v))
    for k in range(60):
        a, b, c = (int(i) for i in rng.integers(0, 40, 3))
        ter.polygons.append(Polygon(a, b, c, flags=FLAG_PASSABLE if k % 7 == 0 else 0))
    if stray:
        ter.polygons.append(Polygon(0, 1, 40))
    return ter


@pytest.fixture(scope="module")
def built() -> bytes:
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.builder import ZoneBuilder

    spec = plan_to_spec(ZonePlan(name="readers", zone_type="dungeon", room_count=4).validate(),
                        seed=56)
    spec.decor = "none"
    ter, _backend, _warnings = ZoneBuilder(spec)._build_geometry("readers", 2)
    return ter.to_bytes()


def _views(data: bytes):
    """The same TER parsed (record-backed) and as a list of objects."""
    parsed = TerFile.from_bytes(data, name="t")
    listed = TerFile.from_bytes(data, name="t")
    listed.vertices, listed.polygons = list(listed.vertices), list(listed.polygons)
    return parsed, listed


def _same(a, b) -> bool:
    return a == b or (isinstance(a, float) and math.isnan(a) and math.isnan(b))


def _check(data: bytes) -> None:
    old = TerFile.from_bytes(data, name="t")
    want_tri = _old_collidable(old)
    want_mesh = _old_mesh(old)
    want_geo = _old_geometry(old)
    n = len(old.vertices)
    shape = (max(1, int(math.isqrt(n)) - 1), max(1, int(math.isqrt(n)) - 1))
    want_z = _old_heights(old, shape)
    for ter in _views(data):
        assert np.array_equal(collidable_triangles(ter), want_tri)
        assert np.array_equal(ter_heights(ter, shape), want_z)
        assert np.array_equal(_Grid(ter, (0.0, 0.0), 1.0, shape).z, want_z)
        m = ZoneMetrics(zone_name="t")
        ZoneExtractor("t.eqg")._extract_geometry(ter, m)
        ZoneExtractor("t.eqg")._extract_fidelity_ter(ter, m)
        for f in ("bbox_min", "bbox_max"):
            assert all(_same(a, b) for a, b in zip(getattr(m, f), getattr(want_geo, f))), f
        for f in ("uv_scale_mean", "uv_scale_std", "edge_median", "edge_mean"):
            assert _same(getattr(m, f), getattr(want_geo, f)), f
    if len(old.polygons) and (want_mesh[2] < n).all():
        (P, T, F), = _zone_meshes(_OneTer(data), "t", Path("t.eqg"))
        for got, want in zip((P, T, F), want_mesh):
            assert np.array_equal(got, want, equal_nan=True)


class _OneTer:
    """An archive holding one TER, for ``style_builder._zone_meshes``."""

    def __init__(self, data: bytes):
        self.data = data

    def list_files(self):
        return ["t.ter"]

    def get(self, name):
        return self.data


def test_readers_match_on_an_odd_ter():
    data = _odd().to_bytes()
    _check(data)
    ter = _odd()                                  # never written: objects only
    assert np.array_equal(collidable_triangles(ter), _old_collidable(ter))
    for ter in _views(_odd(stray=True).to_bytes()):
        m = ZoneMetrics(zone_name="t")
        ZoneExtractor("t.eqg")._extract_fidelity_ter(ter, m)
        want = _old_geometry(ter)
        assert (m.edge_median, m.edge_mean) == (want.edge_median, want.edge_mean)


def test_readers_match_on_a_built_ter(built):
    _check(built)


def test_readers_match_on_stock():
    seen = 0
    for _name, data in _stock():
        _check(data)
        seen += 1
    assert seen > 4
