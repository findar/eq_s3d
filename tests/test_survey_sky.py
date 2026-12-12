"""Step 110 (P-5-63, P-5-66): where the surveys read sky, and a Prop by a room's left-out edge.

A built zone has no sky in its mesh, so neither survey reads a lid there: every room keeps its
ceiling, the tallest's too. A stock zone has sky only where it draws none: its invisible
faces (``wall_survey.sky_faces``) are the lid, so a stock dungeon's tallest chamber keeps its
drawn ceiling and a city's cloud lid stays open. The stock tests need the install
(``EQ_PATH``) and skip without it.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from ai.expand import plan_to_spec  # noqa: E402
from ai.schema import ZonePlan  # noqa: E402
from analyzer.traverse import AgentModel  # noqa: E402
from generators.decor.stock import eq_path_from_env  # noqa: E402
from generators.geometry import build_mesh  # noqa: E402
import decor_survey as ds  # noqa: E402
import wall_survey as ws  # noqa: E402

EQ = eq_path_from_env()
needs_install = pytest.mark.skipif(EQ is None, reason="EQ_PATH is not set (no EQ install to read)")


def _built(zone_type: str, seed: int):
    spec = plan_to_spec(ZonePlan(name="s", zone_type=zone_type).validate(), seed=seed)
    return spec, build_mesh(spec).to_ter("s")


@pytest.mark.parametrize("zone_type, seed", [("city", 11), ("dungeon", 1)])
def test_the_wall_survey_reads_no_lid_in_a_built_zone(zone_type, seed):
    """Its tallest room's ceiling was read as a lid: city 11 read 2 of 3 rooms covered,
    dungeon 1 3 of 5. Every room is under its ceiling."""
    spec, ter = _built(zone_type, seed)
    r = ws.measure(ter, AgentModel(), floors_up=True, spec=spec)
    assert r["covered"] == r["rooms"], (r["covered"], r["rooms"])


def test_a_built_zone_keeps_every_ceiling():
    tris = np.array([[[0, 0, 30], [10, 0, 30], [0, 10, 30]]], float)
    kept, lid = ws.open_ceilings(tris, floors_up=True, sky=None)
    assert len(kept) == 1 and not lid


def _top_ceiling_floor(surf: ds.Surfaces, tris: np.ndarray) -> np.ndarray:
    """Floor points under a zone's top drawn ceiling faces."""
    top = tris[:, :, 2].max()
    c = tris[tris[:, :, 2].min(1) >= top - ws.LID_TOL].mean(1)
    fl = surf.floor.below(c, sink=1e6)
    ok = np.isfinite(fl)
    return np.c_[c[ok, :2], fl[ok]]


@needs_install
def test_a_stock_dungeons_tallest_chamber_keeps_its_ceiling():
    """Kurn's top ceiling is drawn (SPLAINREDWALL): read with its sky faces it is a ceiling,
    in both surveys; read by the old top-of-zone lid it was sky."""
    mesh = ds.load_mesh(EQ, "kurn")
    sky = ws.sky_faces(EQ, "kurn")
    with_sky = ds.Surfaces(mesh, floors_up=False, sky=sky)
    pts = _top_ceiling_floor(with_sky, with_sky.ceil.tris)
    assert len(pts) >= 3
    assert with_sky.covered(pts).all()
    assert ds.Surfaces(mesh, floors_up=False).covered(pts).mean() < 0.1  # the old lid
    kept, lid = ws.open_ceilings(with_sky.ceil.tris, floors_up=False, sky=sky)
    assert not lid and len(kept) == len(with_sky.ceil.tris)


@needs_install
def test_a_stock_citys_cloud_lid_stays_sky():
    """North Qeynos closes its sky with CLOUD_MDF faces it doesn't draw: the floor under them
    reads open, as it did under the top-of-zone lid."""
    mesh = ds.load_mesh(EQ, "qeynos2")
    sky = ws.sky_faces(EQ, "qeynos2")
    assert len(sky)
    surf = ds.Surfaces(mesh, floors_up=False, sky=sky)
    fl = surf.floor.below(sky.mean(1), sink=1e6)
    pts = np.c_[sky.mean(1)[np.isfinite(fl), :2], fl[np.isfinite(fl)]]
    assert len(pts) >= 10
    assert surf.covered(pts).mean() < 0.1
    assert ds.Surfaces(mesh, floors_up=False).covered(pts).mean() < 0.1


def test_a_prop_by_a_rooms_left_out_corner_is_in_that_room():
    """Dungeon seed 11's climax: the split leaves its corners out of the room (beside the
    Features whose floor step 103 cuts out), and WALLTORCHARMSTUB200 on its south wall over
    one read as a corridor's (P-5-66). A corner touching one room only is that room's. At S-426
    (a dais room takes its dais line without a roll, so the room's feature stream moved) its
    pillars stand elsewhere and the south wall's floor is one wide piece, no corner; the torch
    hangs on its north wall now, over its north-east corner (the floor at (302-306, 54))."""
    spec, ter = _built("dungeon", 11)
    torch = ds.Placed(304.0, 54.0, 115.4, 0.0, 1.0, "WALLTORCHARMSTUB200")      # (292.8, -54.0) until S-426
    corridor = ds.Placed(175.3, 56.0, 5.5, 0.0, 1.0, "TORCHPOINT")       # between two rooms
    m = ds.measure_zone(ter, AgentModel(), [torch, corridor], [None, None], floors_up=True, spec=spec)
    where = m["_where"]
    assert where[0] >= 0, where
    assert where[1] == -1, where
