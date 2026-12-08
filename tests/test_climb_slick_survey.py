"""Step 341 task 1: ``scripts/climb_slick_survey.py`` reads the slick and climb marks.

The slick mark is a ``DRN__`` region's ``_S_`` flag letters (``.s3d``) or an ``ASL``
region name (``.eqg``); a tag read wrong would count Velious' slick floors as plain ones,
and the server's water maps are read by their own layout.
"""

import os
import struct
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
cs = pytest.importorskip("climb_slick_survey")

EQ = Path(os.environ.get("EQ_PATH", ""))


@pytest.mark.parametrize("name,ud,kind,flags", [
    ("Z0001_ZONE", "DRN__00134000000000000000000000_S_000000000000", "slick", "_S_"),
    ("Z0001_ZONE", "DRN__00134000000000000000000000_N_000000000000", "drn", "_N_"),
    ("SLIP_ZONE", "DRN__00000000000000000000000000_S_000000000000", "slick", "_S_"),
    ("SLIP_ZONE", "", "slick", ""),
    ("Z0001_ZONE", "SLN__00596000000000000000000000___000000000000", "slime", "___"),
    ("Z0001_ZONE", "WTN__00596000000000000000000000___000000000000", "water", "___"),
    ("WT_ZONE", "", "water", ""),
    ("Z0001_ZONE", "DRNTP00255000006000000000000000___000000000000", "zoneline", "___"),
    ("Z0001_ZONE", "WTNTP00255000006000000000000000___000000000000", "water+zoneline", "___"),
    ("Z0001_ZONE", "", "other", ""),
])
def test_s3d_region_kind(name, ud, kind, flags):
    assert cs.s3d_region_kind(name, ud) == (kind, flags)


def test_eqg_region_kind():
    assert cs.eqg_region_kind("ASL_icefloor") == "slick"
    assert cs.eqg_region_kind("AWT_pool") == "water"
    assert cs.eqg_region_kind("asl_lower") == "other"      # case and all, as awater reads


def test_slick_floors_reads_the_floor_under_a_region():
    """Two floors: one under a slick region (BSP: x >= 0 is region 1, else none), one
    not. Only the first is slick; the ice-drawn second is ice but not slick."""
    a = np.array([[0, 0, 0], [0, 10, 0], [10, 0, 0]], float)     # clockwise from above
    b = a - [20, 0, 0]
    tri = np.stack([a, b])
    nodes = np.zeros(3, np.dtype([("n", "<f4", 3), ("d", "<f4"), ("r", "<u4"),
                                  ("l", "<u4"), ("rt", "<u4")]))
    nodes[0] = ((1, 0, 0), 0, 0, 2, 3)
    nodes[1]["r"] = 1
    nodes[2]["r"] = 2
    out = cs.slick_floors(tri, np.array([0, 0]), np.array(["SNOW", "ICEFLOOR"]), nodes,
                          {1: "slick", 2: "water"})
    assert out["slick_area"] == pytest.approx(50.0)
    assert out["slick_share"] == pytest.approx(0.5)
    assert out["slick_mats"] == ["SNOW"]
    assert out["ice_area"] == pytest.approx(100.0)       # SNOW and ICE both look icy
    assert out["ice_in_slick"] == pytest.approx(0.5)


def test_wtr_types_reads_both_versions():
    v1 = b"EQEMUWATER" + struct.pack("<II", 1, 3)
    for num, special, l, r in ((1, 0, 2, 3), (2, 6, 0, 0), (3, 1, 0, 0)):
        v1 += struct.pack("<i4fiiii", num, 1, 0, 0, 0, 0, special, l, r)
    assert cs.wtr_types(v1) == (1, {6: 1, 1: 1})
    v2 = b"EQEMUWATER" + struct.pack("<II", 2, 2)
    v2 += struct.pack("<I12f", 6, *[0] * 12) + struct.pack("<I12f", 8, *[0] * 12)
    assert cs.wtr_types(v2) == (2, {6: 1, 8: 1})


def test_client_tags_whole_strings():
    data = b"\0ASL\0xx\0LADDERCALLBACK\0"
    got = cs.client_tags(data, ("ASL", "LADDER", "LADDERCALLBACK"))
    assert got == {"ASL": True, "LADDER": False, "LADDERCALLBACK": True}


@pytest.mark.skipif(not (EQ / "velketor.s3d").exists(), reason="EQ_PATH not set")
def test_velketor_has_slick_floor():
    """Velketor's Labyrinth: slick regions over its ice floors, and no polygon flag sets
    them apart (every slick floor face is flag 0, as most floors)."""
    r = cs.s3d_zone(EQ, "velketor")
    assert r["regions"]["slick"] > 100
    assert r["slick_area"] > 10000
    assert set(r["slick_flags"]) == {0}
