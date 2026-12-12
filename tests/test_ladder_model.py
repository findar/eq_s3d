"""Step 242 task 1: the procedural ladder model and the ladder test zone.

The client knows a GoD-on ladder by its name (``OBJ_LADDER``) and stock lays an
invisible solid slab over the rungs (step 240 design.md). These read what we write
back through our own readers: the model's length foot to top and its slab, and the
test zone's ZON (version 1) placing each ladder with its top at the upper floor.
"""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

from analyzer.footprints import _rotation
from core.paths import OutputRoot
from core.pfs import PfsArchive
from core.ter import SHADER_ALPHA, TerFile
from core.zon import ZonFile
from generators import ladder as lad

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import ladder_test_zone as ltz  # noqa: E402


@pytest.mark.parametrize("length", [14.0, 20.1, 41.0])
@pytest.mark.parametrize("slab", [True, False])
def test_model_reads_back(length, slab):
    model = lad.ladder_model(length, "human", slab)
    back = TerFile.from_bytes(model.to_bytes())
    assert back.to_bytes() == model.to_bytes()
    m = lad.measure(back)
    assert m.length == pytest.approx(length, abs=1e-4)
    assert (m.width, m.depth) == (pytest.approx(lad.WIDTH, abs=1e-4), pytest.approx(lad.DEPTH, abs=1e-4))
    if slab:
        assert (m.slab_material, m.slab_shader, m.slab_solid) == (lad.SLAB_MATERIAL, SHADER_ALPHA, True)
    else:
        assert m.slab_material is None
    assert all(p.flags & 1 == 0 for p in back.polygons)        # every face solid, as stock's
    rungs = lad.rung_heights(length)
    assert rungs[-1] == pytest.approx(length - lad.RUNG)       # the top rung at the top
    assert all(1.5 <= b - a <= 2.0 for a, b in zip(rungs, rungs[1:]))


def test_names_carry_the_mark():
    for slab in (True, False):
        stem = lad.model_stem("human", 20.1, slab)
        assert stem.startswith("OBJ_LADDER") and "LADDER" in stem
        assert lad.zon_model_name("human", 20.1, slab) == stem + ".MOD"
        assert lad.model_file("human", 20.1, slab) == stem.lower() + ".mod"
    assert lad.model_stem("human", 20.1, True) != lad.model_stem("human", 20.1, False)


def test_slab_texture_is_clear():
    tex = lad.ladder_textures(1)[lad.SLAB_TEXTURE]
    assert tex[:4] == b"DDS "
    assert set(tex[128 + 3::4]) == {0}                        # every alpha byte 0


def test_lean_tilts_the_top_toward_the_back():
    pitch, roll = lad.lean_angles(12.0)
    up = _rotation(0.0, pitch, roll) @ np.array([0.0, 0.0, 1.0])
    assert up[0] == pytest.approx(0.0, abs=1e-12)
    assert math.degrees(math.atan2(up[1], up[2])) == pytest.approx(12.0)


@pytest.fixture(scope="module")
def zone(tmp_path_factory):
    root = OutputRoot(tmp_path_factory.mktemp("ladder_out"))
    return root, ltz.write("arena", root=root)


def test_zone_written_only_under_its_folder(zone):
    root, res = zone
    assert res.format.passed
    for p in res.files:
        assert root.contains(p) and res.dir in p.parents
    names = sorted(p.name for p in res.dir.iterdir())
    assert names == ["INSTALL.txt", "arena.eqg", "arena.sql", "arena.zone.json"]
    sql = (res.dir / "arena.sql").read_text(encoding="utf-8")
    assert "safe_x=62.000, safe_y=100.000, safe_z=5.000" in sql      # server frame: swapped and "short_name='arena'" in sql


def test_zone_ladders_read_back(zone):
    _, res = zone
    arc = PfsArchive.from_file(res.dir / "arena.eqg")
    raw = arc.get("arena.zon")
    assert raw[:4] == b"EQGZ" and int.from_bytes(raw[4:8], "little") == 1
    zon = ZonFile.from_bytes(raw)
    assert zon.models[0] == "TER_ARENA.TER"
    by_stem = {}
    for o in zon.objects:
        model = zon.models[o.model_id]
        assert o.name.startswith("OBJ_LADDER") and model.startswith("OBJ_LADDER")
        by_stem.setdefault(model, []).append(o)
    assert sum(len(v) for v in by_stem.values()) == len(res.stations)
    for model, objs in by_stem.items():
        mesh = TerFile.from_bytes(arc.get(model.lower()))
        m = lad.measure(mesh)
        assert (m.slab_material is not None) == (not model.endswith("_BARE.MOD"))
        for o in objs:
            st = next(s for s in res.stations if lad.zon_model_name(ltz.RACE, s.length, s.slab) == model
                      and np.allclose(ltz.foot(s), [o.x, o.y, o.z], atol=1e-3))
            assert m.length == pytest.approx(st.length, abs=1e-3)
            rot = _rotation(o.yaw, o.pitch, o.roll)
            top = np.array([o.x, o.y, o.z]) + rot @ np.array([0.0, 0.0, m.length])
            # the top stands the overshoot over the upper floor, the foot on the floor
            assert top[2] == pytest.approx(st.rise + lad.OVERSHOOT, abs=1e-3)
            assert o.z == 0.0
            # its top back edge is the gap off the face it reaches
            back = np.array([o.x, o.y, o.z]) + rot @ np.array([0.0, lad.DEPTH / 2, m.length])
            assert float((back - [st.x, st.face_y, 0.0]) @ -st.facing) == pytest.approx(ltz.GAP, abs=1e-3)


def test_stations_cover_the_questions():
    sts = ltz.stations()
    for kind in ("ledge", "hatch"):
        for rise in (20.0, 40.0):
            for slab in (True, False):
                assert any(s.kind == kind and s.rise == rise and s.slab == slab for s in sts)
    assert any(s.lean > 0 and s.slab for s in sts) and any(s.lean > 0 and not s.slab for s in sts)
    assert len({s.number for s in sts}) == len(sts)


def test_every_theme_wears_its_own_wood():
    """Step 302: each dungeon theme's ladder names its own wood texture, which
    ``ladder_textures`` paints; no theme keeps the Site timber's texture name."""
    from generators.semantics import ARCHETYPES
    from generators.textures.sites import site_texture

    assert set(lad.LADDER_WOOD) == set(ARCHETYPES)
    seen = {}
    for theme in ARCHETYPES:
        model = TerFile.from_bytes(lad.ladder_model(20.1, "human", True, theme).to_bytes())
        wood = next(m for m in model.materials if m.index == lad.MAT_WOOD)
        name = lad.wood_texture(theme)
        assert name != lad.WOOD_TEXTURE and [pr.value_s for pr in wood.properties] == [name]
        tex = lad.ladder_textures(7, theme)
        assert set(tex) == {name, lad.SLAB_TEXTURE} and tex[name][:4] == b"DDS "
        seen[theme] = tex[name]
    planks = [t for t, (painter, _) in lad.LADDER_WOOD.items() if painter == lad.PLANKS]
    assert len({seen[t] for t in planks}) == len(planks)        # each built theme its own colour
    # no theme: the Site timber, as step 242
    assert lad.ladder_textures(7)[lad.WOOD_TEXTURE] == site_texture("timber", 7)
