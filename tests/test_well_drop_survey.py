"""Step 216 task 1: ``scripts/well_drop_survey.py`` reads an open well's drop as
``well_drop`` does, and its options say what they cost."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import well_drop_survey as wds  # noqa: E402
from generators.geometry import SAFE_FALL, well_drop  # noqa: E402
from tests.test_stair_geometry import GIANT, HUMAN, stair_spec  # noqa: E402


@pytest.mark.parametrize("args,giant", [
    ((102.0, 60.0, *HUMAN), False),
    ((380.0, 200.0, *GIANT), True),
])
def test_survey_reads_the_open_well_as_well_drop(args, giant, monkeypatch):
    """The survey's per-pair reading of an open well is ``well_drop``'s: its
    deepest pair (a body's radius long or more) is the drop, the stretch within
    ``SAFE_FALL`` is part of the opening; a giant's tower drops past it, its
    flight cap can't bring it under, and only part of its opening is safe."""
    import generators.geometry as geo
    import generators.shapes.stairs as stairs
    monkeypatch.setattr(geo, "well_pick", lambda waypoints: "open")
    monkeypatch.setattr(stairs, "well_pick", lambda waypoints: "open")    # stair_layout's own
    spec = stair_spec(*args)
    cor = spec.corridors[0]
    rooms = {r.id: r for r in spec.rooms}
    row = wds.stair_row(cor, rooms)
    assert row["kind"] == "tower" and row["drew"] == "open"
    from generators.geometry import corridor_route, _room_rects
    route = corridor_route(cor, rooms)
    carry = None if route.carry < 0 else route.carry
    lay = wds._open_layout(
        (list(route.waypoints), list(route.axes), carry, cor.from_z, cor.to_z, cor.width / 2),
        dict(avoid=_room_rects(rooms.values()), height=cor.height))
    gaps = wds.well_gaps(lay, cor.width / 2, cor.height)
    drop = well_drop(lay, cor.width / 2, cor.height)
    assert row["drop"] == pytest.approx(drop, abs=0.01)
    assert max(abs(a - b) for a, b in gaps) >= drop - 1e-6
    assert 0 < row["safe"] <= row["meet"]
    assert (drop > SAFE_FALL) == giant
    if giant:
        assert row["well"] != "open"
        assert row["safe"] < row["meet"] / 2
        assert row["flight"]["cap"] is None and row["flight"]["deepest"] > SAFE_FALL
        assert row["shelf"]["shelves"] >= 1
    else:
        assert row["well"] == "open" and row["safe"] == row["meet"]


def test_stock_rail_reads_its_length_and_safe_stretch():
    """Step 233: a stock well's rail is read per edge class (each gap seen from
    both sides, half an ``EDGE_STEP`` each), and the rail over a drop within
    ``SAFE_FALL`` is counted apart (highkeep rails 2-6 u drops too)."""
    import numpy as np
    cls = np.array(["railed", "railed", "railed", "open", "walled", "railed"])
    d = np.array([2.0, 14.0, 22.0, 1.8, 12.0, float("nan")])
    r = wds._railed(cls, d, {})
    assert r["rail_len"] == 2.0 and r["open_len"] == 0.5 and r["wall_len"] == 0.5
    assert r["rail_drop_min"] == 2.0 and r["rail_drop_max"] == 22.0
    assert r["rail_safe"] == 0.5 and r["open_safe"] == 0.5
