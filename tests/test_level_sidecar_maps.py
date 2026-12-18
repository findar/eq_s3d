"""
tests/test_level_sidecar_maps.py
--------------------------------
Dungeon verticality task 8 (Requirement 8; design "Controls and sidecar",
finding 4): the sidecar's ``layout`` block records Levels, connectors and
the Stacked_Share, and a stacked build's EQ map files and outline put each
Level on its own depth band.

V9  stacked builds map each Level on its own depth band.

The stacked builds use task 4's vertical test rule set
(``tests/test_topology_levels.py`` ``VERT``) with ``GraphEngine(stacking=True)``,
as task 5's tests do, built through the pipeline (ZoneBuilder plus the map
post-pass that writes the outline and the EQ map files).
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import STAIR_SHAPES, _union_area, layout_sidecar, stacked_share, stair_shape
import math

import generators.eqmap as eqmap
from generators.eqmap import (STAIR_COLOUR, STAIR_TEXT, build_map_file, map_to_world,
                              parse_map_layer)
from generators.mapgeom import DepthBand, OutlineSet, Polyline
from generators.geometry import AUTO_STAIRS, stair_layout
from generators.mapview import render_map_svg
from generators.layout import LayoutGenerator, room_links
from generators.layout_engine import GraphEngine
from generators.pipeline import generate_validated
from generators.topology.ruleset import load_rule_set
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec

from tests.test_topology_levels import VERT

_SVG = "{http://www.w3.org/2000/svg}"

# (rooms, seed): two Levels and three Levels on the shipped code.
STACKED = [(8, 1), (12, 4)]


@pytest.fixture(scope="module")
def vert(tmp_path_factory):
    p = tmp_path_factory.mktemp("rules") / "vert.toml"
    p.write_text(VERT, encoding="utf-8")
    return load_rule_set(p)


@pytest.fixture(scope="module", params=STACKED, ids=lambda p: f"n{p[0]}s{p[1]}")
def stacked_build(request, vert, tmp_path_factory):
    n, seed = request.param
    name = f"lvmap{n}_{seed}"

    def factory(s):
        gen = LayoutGenerator("dungeon", seed=s, engine=GraphEngine(vert, stacking=True))
        spec = gen.generate(name, room_count=n)
        spec.layout = gen.layout_record          # as ai.expand.plan_to_spec does
        return spec

    vb = generate_validated(factory, zone_type="dungeon", zone_id=name, seed=seed,
                            output_dir=tmp_path_factory.mktemp(name),
                            write_glb=False, failure_log=None)
    side = json.loads((vb.build_dir / f"{name}.zone.json").read_text(encoding="utf-8"))
    return vb, side


# ---------------------------------------------------------------------------
# The sidecar's layout block
# ---------------------------------------------------------------------------

def test_stacked_sidecar_records_levels_connectors_and_share(stacked_build):
    vb, side = stacked_build
    spec, lay = vb.spec, side["layout"]
    assert lay["levels"] == spec.layout["levels"]
    assert len(set(lay["levels"].values())) > 1
    assert set(lay["connectors"]) == {c.id for c in spec.corridors}
    levels = lay["levels"]
    for c in room_links(spec):
        rec = lay["connectors"][c.id]
        extra = {"over"} if c.bridge else set()
        assert set(rec) == {"kind", "rise", "stair", "risers", "flights", "landings",
                            "switchback"} | extra
        assert rec["rise"] == pytest.approx(abs(c.to_z - c.from_z), abs=0.01)
        if levels[c.from_room] != levels[c.to_room]:
            # Every edge across Levels is a planned stair (task 5).
            assert c.steps == AUTO_STAIRS and rec["kind"] == "stair"
            assert rec["stair"] in STAIR_SHAPES
            assert rec["switchback"] is (rec["stair"] == "switchback")
            if rec["stair"] == "water_column":           # swum: nothing to climb
                assert (rec["risers"], rec["flights"], rec["landings"]) == (0, 0, 0)
            else:
                assert rec["risers"] >= rec["rise"] / 2.0 - 1e-6     # Riser_Cap 2 u
                assert rec["flights"] >= 1 and rec["landings"] == rec["flights"] - 1
        else:
            kinds = ("bridge",) if c.bridge else ("ramp", "flat")
            assert rec["kind"] in kinds and rec["risers"] == 0
            assert rec["stair"] is None and rec["flights"] == rec["landings"] == 0
            assert rec["switchback"] is False
    # A folded stair: a Switchback, or a stair tower (step 118).
    assert any(r["stair"] in ("switchback", "tower") for r in lay["connectors"].values())
    assert 0.0 < lay["stacked_share"] < 1.0
    assert lay["stacked_share"] == stacked_share(spec)


def test_unstacked_graph_and_classic_blocks():
    """A graph build on one Level gets the keys (all Level 0, share 0); a
    classic build leaves them out (its block is step 6's)."""
    graph = plan_to_spec(ZonePlan(name="g1", room_count=6, layout="graph",
                                  verticality="flat").validate(),
                         seed=3)
    lay = layout_sidecar(graph)
    assert set(lay["levels"].values()) == {0}
    assert lay["stacked_share"] == 0.0
    assert all(r["kind"] != "stair" for r in lay["connectors"].values())
    classic = plan_to_spec(ZonePlan(name="c1", room_count=6, layout="classic").validate(),
                           seed=3)
    assert not {"levels", "connectors", "stacked_share"} & set(layout_sidecar(classic))


def test_stacked_share_method():
    """Floor area under a room on a higher Level, over all room floor area."""
    spec = ZoneSpec(name="share", zone_type="dungeon")
    spec.rooms = [RoomSpec("low", 0, 0, floor_z=0, width=100, depth=100),
                  RoomSpec("high", 50, 0, floor_z=150, width=100, depth=100),
                  RoomSpec("top", 0, 0, floor_z=300, width=100, depth=100)]
    spec.layout = {"engine": "graph", "levels": {"low": 0, "high": 1, "top": 2}}
    # low: covered by the union of high and top = 100 x 100 (all of it);
    # high: half under top; top: nothing above.
    assert stacked_share(spec) == pytest.approx((10000 + 5000) / 30000, abs=1e-4)
    assert _union_area([(0, 0, 10, 10), (5, 5, 15, 15)]) == pytest.approx(175)
    spec.corridors = [CorridorSpec("c", 0, 0, 1, 0, from_z=0, to_z=150,
                                   steps=10, from_room="low", to_room="high")]
    rec = layout_sidecar(spec)["connectors"]["c"]
    assert rec == {"kind": "stair", "rise": 150.0, "stair": "straight", "risers": 10,
                   "flights": 1, "landings": 0, "switchback": False}


def _stair_labels(spec):
    """The map's stair labels (the layered map): corridor id -> data-kind."""
    root = ET.fromstring(render_map_svg(spec, outline_missing=True))
    return {t.get("data-corridor"): t.get("data-kind") for t in root.iter(_SVG + "text")
            if t.get("class") == "stair"}


def test_spiral_and_water_column_read_as_such():
    """S-71-Req-1: a spiral and a water column are recorded and labelled by their shape,
    not as a Switchback (P-2-22); a Switchback's flights and landings are its plan's."""
    from tests.test_stair_geometry import SPIRALS
    spiral = SPIRALS[0]
    (cor,) = [c for c in spiral.corridors if c.steps == AUTO_STAIRS]
    cid, lay = cor.id, stair_layout(cor, {r.id: r for r in spiral.rooms})
    spiral = ZoneSpec.from_dict(spiral.to_dict())        # SPIRALS is shared: a copy
    spiral.layout = {"engine": "graph"}
    rec = layout_sidecar(spiral)["connectors"][cid]
    assert (rec["stair"], rec["switchback"]) == ("spiral", False)
    assert (rec["flights"], rec["landings"], rec["risers"]) == (6, 5, lay.plan.risers)
    assert _stair_labels(spiral)[cid] == "spiral"

    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12,
                                   "verticality": "moderate", "dungeon_race": ""}, [])
    plan.name = "s71"
    # A water column and towers: seed 13 until S-454 (rule-tagged columns), 25 the first after it.
    spec = plan_to_spec(plan, seed=25, warnings=[])
    rooms = {r.id: r for r in spec.rooms}
    recs = layout_sidecar(spec)["connectors"]
    labels = _stair_labels(spec)
    shafts = [c for c in spec.corridors if c.shaft]
    assert shafts and all(recs[c.id]["stair"] == "water_column" for c in shafts)
    assert all(not recs[c.id]["switchback"] and labels[c.id] == "water_column" for c in shafts)
    # Step 118: a Switchback of more than two flights is a stair tower, named so.
    folded = [c for c in spec.corridors if recs[c.id]["stair"] in ("switchback", "tower")]
    assert any(recs[c.id]["stair"] == "tower" for c in folded)
    for c in folded:
        lay = stair_layout(c, rooms)
        shape, p = ("tower" if lay.tower else "switchback"), lay.plan
        assert recs[c.id]["stair"] == shape and labels[c.id] == shape
        assert recs[c.id]["switchback"] is (shape == "switchback")
        assert (recs[c.id]["flights"], recs[c.id]["landings"]) == (p.flights, p.flights - 1)


def _legend_rows(svg):
    """The layered map's legend: (data-layer, label) per row."""
    root = ET.fromstring(svg)
    (legend,) = [g for g in root.iter(_SVG + "g") if g.get("id") == "legend"]
    return [(g.get("data-layer"), g.find(_SVG + "text").text) for g in legend.iter(_SVG + "g")
            if g.get("class") == "legend-row"]


def test_s90_stairs_legend_row_and_map_file_labels(monkeypatch):
    """S-90-Req-1: the layered map's legend names the Stairs layer (and only where a
    stair is drawn); the EQ map file carries one label per stair naming its shape, in
    ``STAIR_COLOUR``, and every other record is what it was without them."""
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12,
                                   "verticality": "moderate", "dungeon_race": ""}, [])
    plan.name = "s90"
    spec = plan_to_spec(plan, seed=25, warnings=[])     # a water column and towers (13 until S-454)
    rooms = {r.id: r for r in spec.rooms}
    shapes = [s[0] for s in (stair_shape(c, rooms) for c in spec.corridors) if s]
    assert {"water_column", "tower"} <= set(shapes)

    rows = _legend_rows(render_map_svg(spec, outline_missing=True))
    assert ("stairs", "stair (by its shape)") in rows
    flat = ZoneSpec.from_dict(spec.to_dict())
    flat.corridors = [c for c in flat.corridors if stair_shape(c, rooms) is None]
    assert "stairs" not in {k for k, _ in _legend_rows(render_map_svg(flat, outline_missing=True))}

    band = DepthBand(0, -math.inf, math.inf, 0.0, "main", 0)
    outline = OutlineSet((Polyline(((0.0, 0.0, 0.0), (0.0, 10.0, 0.0)), "wall", 0),),
                         (band,), (0, 0, 0, 0, 0, 0), 0, True)
    (layer,) = build_map_file(outline, spec, "s90").layers
    stairs = [p for p in layer.labels if (p.r, p.g, p.b) == STAIR_COLOUR]
    assert sorted(p.text for p in stairs) == sorted(STAIR_TEXT[s] for s in shapes)
    monkeypatch.setattr(eqmap, "stair_marks", lambda spec: [])
    (bare,) = build_map_file(outline, spec, "s90").layers
    assert bare.lines == layer.lines
    assert bare.labels == [p for p in layer.labels if (p.r, p.g, p.b) != STAIR_COLOUR]


def test_outdoor_dungeon_accepts_verticality():
    """The Controls panel now sends verticality for an outdoor dungeon; the
    plan keeps it and expands without error (task 7 makes it act)."""
    for v in ("flat", "moderate", "dramatic"):
        warnings: list = []
        plan = ZonePlan.from_controls({"zone_type": "outdoor_dungeon", "rooms": 5,
                                       "verticality": v, "layout": "graph"}, warnings)
        assert plan.verticality == v
        assert not [w for w in warnings if "verticality" in str(w)]
        plan.name = f"odv_{v}"
        spec = plan_to_spec(plan, seed=5)
        assert spec.rooms and "levels" in layout_sidecar(spec)


# ---------------------------------------------------------------------------
# V9: each Level on its own depth band
# ---------------------------------------------------------------------------

def _band_of(bands, z):
    (band,) = [b for b in bands
               if (b["z_lo"] is None or z >= b["z_lo"]) and (b["z_hi"] is None or z < b["z_hi"])]
    return band["index"]


def test_v9_each_level_on_its_own_band_and_map_layer(stacked_build):
    vb, side = stacked_build
    spec, levels = vb.spec, side["layout"]["levels"]
    bands = side["outline"]["bands"]
    # One EQ map layer (file) per stacked Level.
    assert len(bands) == len(set(levels.values()))
    assert all(b["file"] for b in bands)
    assert {b["file"] for b in bands} <= set(side["map_files"])

    # Each Level's room floors lie on one band, and different Levels on
    # different bands.
    band_of_level = {}
    for r in spec.rooms:
        band_of_level.setdefault(levels[r.id], set()).add(_band_of(bands, r.floor_z))
    assert all(len(b) == 1 for b in band_of_level.values()), band_of_level
    assert len({next(iter(b)) for b in band_of_level.values()}) == len(band_of_level)

    # Each room's walls are drawn in its band's map file.
    layers = {}
    for b in bands:
        parsed = parse_map_layer((vb.build_dir / b["file"]).read_text(encoding="utf-8"),
                                 b["index"])
        assert not parsed.skipped, parsed.skipped
        layers[b["index"]] = parsed.layer
    for r in spec.rooms:
        x0, x1 = r.center_x - r.width / 2 - 1, r.center_x + r.width / 2 + 1
        y0, y1 = r.center_y - r.depth / 2 - 1, r.center_y + r.depth / 2 + 1

        def in_room(mx, my, mz):
            x, y, z = map_to_world(mx, my, mz)
            return x0 <= x <= x1 and y0 <= y <= y1 and abs(z - r.floor_z) < 4.0

        layer = layers[_band_of(bands, r.floor_z)]
        assert any(in_room(l.x1, l.y1, l.z1) and in_room(l.x2, l.y2, l.z2)
                   for l in layer.lines), r.id


def _bands_crossed(bands, lo, hi):
    """The Sidecar bands holding some height in ``[lo, hi]``."""
    return [b["index"] for b in bands
            if (b["z_lo"] is None or b["z_lo"] <= hi) and (b["z_hi"] is None or lo < b["z_hi"])]


def test_s90_each_stair_labelled_in_its_band_file(stacked_build):
    """S-90-Req-1, S-102-Req-1 over a stacked build: the written map files hold a stair
    label per stair the Sidecar records per band its run crosses, naming its shape, in
    that band's file. A stacked build's stairs join Levels, so some cross two bands."""
    vb, side = stacked_build
    bands = side["outline"]["bands"]
    got = []
    for b in bands:
        parsed = parse_map_layer((vb.build_dir / b["file"]).read_text(encoding="utf-8"),
                                 b["index"])
        got += [(b["index"], p.text) for p in parsed.layer.labels
                if (p.r, p.g, p.b) == STAIR_COLOUR]
    want = [(i, STAIR_TEXT[side["layout"]["connectors"][c.id]["stair"]])
            for c in vb.spec.corridors if side["layout"]["connectors"][c.id]["stair"]
            for i in _bands_crossed(bands, *sorted((c.from_z, c.to_z)))]
    assert want and sorted(got) == sorted(want)
    assert len(want) > sum(1 for c in vb.spec.corridors
                           if side["layout"]["connectors"][c.id]["stair"])


def test_s102_one_finder_serves_both_maps(monkeypatch):
    """S-102-Req-1: the layered map's stair labels and the client map's are one list,
    ``eqmap.stair_marks``: the same stairs at the same plan points, and with that finder
    emptied neither map draws a stair."""
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12,
                                   "verticality": "moderate", "dungeon_race": ""}, [])
    plan.name = "s102"
    spec = plan_to_spec(plan, seed=25, warnings=[])     # a water column and towers (13 until S-454)
    marks = eqmap.stair_marks(spec)
    assert len(marks) >= 3

    svg = render_map_svg(spec, outline_missing=True)
    root = ET.fromstring(svg)
    a, b, s = (float(root.get(f"data-frame-{k}")) for k in "abs")
    page = [(t.get("data-corridor"), t.get("data-kind"),
             (float(t.get("x")) - a) / s, (b - float(t.get("y")) + 3) / s)
            for t in root.iter(_SVG + "text") if t.get("class") == "stair"]
    assert [(c, k) for c, k, _x, _y in page] == [(m.corridor, m.shape) for m in marks]
    tol = 0.051 / s + 1e-6
    assert all(abs(x - m.x) <= tol and abs(y - m.y) <= tol for (_c, _k, x, y), m in zip(page, marks))

    band = DepthBand(0, -math.inf, math.inf, 0.0, "main", 0)
    outline = OutlineSet((Polyline(((0.0, 0.0, 0.0), (0.0, 10.0, 0.0)), "wall", 0),),
                         (band,), (0, 0, 0, 0, 0, 0), 0, True)
    (layer,) = build_map_file(outline, spec, "s102").layers
    client = [(p.text, map_to_world(p.x, p.y, p.z)[:2]) for p in layer.labels
              if (p.r, p.g, p.b) == STAIR_COLOUR]
    assert [t for t, _ in client] == [STAIR_TEXT[m.shape] for m in marks]
    assert all(math.isclose(x, m.x, abs_tol=1e-3) and math.isclose(y, m.y, abs_tol=1e-3)
               for (_t, (x, y)), m in zip(client, marks))

    monkeypatch.setattr(eqmap, "stair_marks", lambda spec: [])
    assert 'class="stair"' not in render_map_svg(spec, outline_missing=True)
    (bare,) = build_map_file(outline, spec, "s102").layers
    assert not [p for p in bare.labels if (p.r, p.g, p.b) == STAIR_COLOUR]


def test_s102_a_tall_stair_is_labelled_on_every_layer(monkeypatch):
    """S-102-Req-1 (P-2-30): a stair from 0 to 150 over three bands split at 50 and 100
    has a label on each, 2 u over the middle of its part there (25, 75, 125); one inside a
    band keeps its one label at its mid height; the walls and the room labels are what they
    were without the stairs."""
    spec = ZoneSpec(name="tall", zone_type="dungeon")
    spec.rooms = [RoomSpec("low", 0, 0, floor_z=0, role="entrance"),
                  RoomSpec("high", 300, 0, floor_z=150, role="climax"),
                  RoomSpec("mid", 0, 300, floor_z=60),
                  RoomSpec("mid2", 300, 300, floor_z=80)]
    spec.corridors = [CorridorSpec("tall", 0, 0, 300, 0, from_z=0, to_z=150,
                                   steps=10, from_room="low", to_room="high"),
                      CorridorSpec("short", 0, 300, 300, 300, from_z=60, to_z=80,
                                   steps=4, from_room="mid", to_room="mid2")]
    bands = (DepthBand(0, -math.inf, 50.0, 0.0, "main", 0),
             DepthBand(1, 50.0, 100.0, 70.0, "above", 1),
             DepthBand(2, 100.0, math.inf, 150.0, "above", 2))
    walls = tuple(Polyline(((0.0, 0.0, z), (0.0, 10.0, z)), "wall", i)
                  for i, z in ((0, 0.0), (1, 70.0), (2, 150.0)))
    outline = OutlineSet(walls, bands, (0, 0, 0, 0, 0, 0), 0, True)
    layers = build_map_file(outline, spec, "tall").layers
    got = sorted((layer.index, p.text, tuple(round(v, 4) for v in map_to_world(p.x, p.y, p.z)))
                 for layer in layers for p in layer.labels if (p.r, p.g, p.b) == STAIR_COLOUR)
    assert got == [(0, "Stair", (150.0, 0.0, 27.0)), (1, "Stair", (150.0, 0.0, 77.0)),
                   (1, "Stair", (150.0, 300.0, 72.0)), (2, "Stair", (150.0, 0.0, 127.0))]

    monkeypatch.setattr(eqmap, "stair_marks", lambda spec: [])
    bare = build_map_file(outline, spec, "tall").layers
    for with_, without in zip(layers, bare):
        assert with_.lines == without.lines
        assert without.labels == [p for p in with_.labels if (p.r, p.g, p.b) != STAIR_COLOUR]
