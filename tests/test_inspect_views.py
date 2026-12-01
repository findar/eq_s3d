"""The inspector's top and side views (S-57 task 2, S-57-Req-2): a stacked build's two floors
show one over the other in the side (X-Z) view, at their heights, beside the top (X-Y) view."""

from __future__ import annotations

import pytest

from analyzer import inspect
from generators.builder import ZoneBuilder
from generators.zone_spec import RoomSpec, ZoneSpec

LOW, HIGH = 0.0, 150.0


@pytest.fixture(scope="module")
def stacked(tmp_path_factory):
    """Two rooms, the upper one over most of the lower, built as a zone."""
    spec = ZoneSpec(name="stk", zone_type="dungeon")
    spec.rooms = [RoomSpec("low", 0, 0, floor_z=LOW, width=200, depth=200),
                  RoomSpec("high", 60, 0, floor_z=HIGH, width=200, depth=200)]
    spec.safe_point = (0.0, 0.0, LOW + 5.0)
    res = ZoneBuilder(spec).build(output_dir=tmp_path_factory.mktemp("stk"), write_glb=False)
    return res.eqg_path


def test_the_side_view_shows_both_floors(stacked):
    tris = inspect.zone_triangles(stacked)
    v = inspect.views(tris)
    half = (v["z_rows"][0] - v["z_rows"][1]) / 2
    floors = [z for z, row in zip(v["z_rows"], v["side"]) if "=" in row]
    for want in (LOW, HIGH):
        assert any(abs(z - want) <= half for z in floors), (want, floors)
    # Each floor where its room is: the lower one's row starts at the zone's west edge, the
    # upper one's doesn't (it is set 60 u east).
    row = {want: next(r for z, r in zip(v["z_rows"], v["side"]) if abs(z - want) <= half)
           for want in (LOW, HIGH)}
    assert row[LOW].startswith("=") and row[HIGH].startswith(" ")
    # A ceiling is not floor: the top row (the upper room's ceiling) has none.
    assert "=" not in v["side"][0] and "#" in v["side"][0]
    assert all(len(r) == inspect.VIEW_COLS for r in v["side"] + v["top"])


def test_the_inspector_prints_the_side_view_beside_the_top(stacked):
    text = inspect.views_text(inspect.zone_triangles(stacked))
    lines = text.splitlines()
    assert "Top (X-Y)" in lines[0] and "Side (X-Z)" in lines[0]
    assert sum("=" in ln.split("│")[-2] for ln in lines if ln.count("│") == 4) >= 2
    assert ", Z 0.." in lines[-1]
