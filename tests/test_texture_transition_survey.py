"""Step 247 task 1: ``scripts/texture_transition_survey.py`` tells a soft texture line from a
hard one, and a doorway's seam from an island's.

The design leans on three readings: a band texture laid between two others is a transition
(the classic path tiles), a seam across a passage from wall to wall is a threshold, and an
EQG blend material carries its weight in the first UV's u. Each is checked on a scene whose
answer is known, the last on a stock zone.
"""

import os
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
tt = pytest.importorskip("texture_transition_survey")

EQ = Path(os.environ.get("EQ_PATH", ""))


def _grid(nx, ny, cell, texture, z=0.0):
    """An up-facing floor of nx by ny square cells: (verts, faces, tex), each cell's texture
    ``texture(i, j)``, its own four vertices (as stock meshes split vertices per texture)."""
    vs, fs, ts = [], [], []
    for i in range(nx):
        for j in range(ny):
            x0, y0 = i * cell, j * cell
            k = len(vs)
            vs += [(x0, y0, z), (x0 + cell, y0, z), (x0 + cell, y0 + cell, z), (x0, y0 + cell, z)]
            fs += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
            ts += [texture(i, j)] * 2
    return vs, fs, ts


def _wall(x0, x1, y, step, height, tex, base):
    """An upright wall along y from x0 to x1, a vertex every ``step`` at its foot (so it
    shares the floor's corners): (verts, faces, tex)."""
    vs, fs, ts = [], [], []
    x = x0
    while x < x1 - 1e-9:
        k = base + len(vs)
        vs += [(x, y, 0.0), (x + step, y, 0.0), (x + step, y, height), (x, y, height)]
        fs += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        ts += [tex] * 2
        x += step
    return vs, fs, ts


def _mesh(parts, name="scene"):
    vs, fs, ts = [], [], []
    for v, f, t in parts:
        base = len(vs)
        vs += v
        fs += [tuple(i + base for i in tri) for tri in f]
        ts += t
    return tt.make_mesh(name, np.array(vs, float), np.array(fs), np.array(ts, object),
                        floors_up=True)


def test_corridor_seam_is_a_threshold():
    """A corridor 8 u wide, stone then dirt at x = 20, walled both sides: one threshold
    chain 8 u long; the seam is level, grid-laid, hard (no transition texture)."""
    floor = _grid(10, 2, 4.0, lambda i, j: "stone" if i < 5 else "dirt")
    south = _wall(0, 40, 0.0, 4.0, 12.0, "wall", 0)
    north = _wall(0, 40, 8.0, 4.0, 12.0, "wall", 0)
    r = tt.measure_mesh(_mesh([floor, south, north]))
    assert r["seam"]["floor_floor"] == pytest.approx(8.0)
    assert r["chains"]["thresholds"] == 1 and r["chains"]["threshold"] == pytest.approx(8.0)
    assert r["chains"]["open"] == 0 and r["chains"]["loop"] == 0
    assert r["soft_share"] == 0 and r["crease_share"] == 0 and r["axis_share"] == 1.0
    assert r["transitions"] == {}


def test_band_between_two_textures_is_a_transition_and_an_island_a_loop():
    """Grass left, sand right, one column of ``zq`` between them: ``zq`` is a geometric
    transition and every grass|sand line touches it. A 2 x 2 mud patch inside the grass
    borders one texture only: not a transition, and its seam is a closed loop."""
    def tex(i, j):
        if 2 <= i <= 3 and 4 <= j <= 5:
            return "mud"
        return "grass" if i < 8 else ("zq" if i == 8 else "sand")
    r = tt.measure_mesh(_mesh([_grid(14, 10, 4.0, tex)]))
    assert r["transitions"] == {"zq": "geometric"}
    band_len = 2 * 40.0
    assert r["seam"]["floor_floor"] == pytest.approx(band_len + 32.0)
    assert r["soft_share"] == pytest.approx(band_len / (band_len + 32.0), abs=1e-3)   # 3 places
    assert r["named_share"] == 0
    assert r["chains"]["loop"] == pytest.approx(32.0)
    assert r["chains"]["open"] == pytest.approx(band_len)


def test_names():
    fam = ["sgrass", "spath", "spathtol", "spatht"] + [f"drymud{k}" for k in range(1, 10)]
    assert tt.name_kind("hhdrockgrass", fam) == "blend"
    assert tt.name_kind("sandtrans", fam) == "blend"
    assert tt.name_kind("beastgrass2dirt", fam) == "blend"
    assert tt.name_kind("spathtol", fam) == "piece"
    assert tt.name_kind("spatht", fam) == "piece"
    assert tt.name_kind("drymud5", fam) == "set"
    for plain in ("sgrass", "spath", "rockwall", "16roof", "pgrass2", "pq2hhpath"):
        assert tt.name_kind(plain, fam) is None, plain


@pytest.mark.skipif(not (EQ / "beastdomain.eqg").is_file(), reason="needs EQ_PATH")
def test_stock_blend_weight_is_u():
    """Beast's Domain's ``beastgrass2dirt`` (``MPLBlendNoBump``: grass and dirt): every
    vertex weight is 0 or 1 in u, with v = 1 - u, and some faces fade across."""
    from core.pfs import PfsArchive
    from core.ter import TerFile
    arc = PfsArchive.from_file(EQ / "beastdomain.eqg")
    t = TerFile.from_bytes(arc.get("ter_beastdomain.ter"))
    m = next(m for m in t.materials if m.name == "beastgrass2dirt")
    assert tt.technique(m) == "blend"
    w = tt.blend_weights(t, m.index)
    assert w["binary"] == 1.0 and w["v_is_1_minus_u"]
    assert 0.05 < w["mixed_faces"] < 0.5
