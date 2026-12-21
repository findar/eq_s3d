"""Wilderness advisory data in the ``.zone.json`` sidecar (wilderness spec task 8).

A wilderness build's sidecar carries the biome (and the fallback record when
one fired), the edge declaration, the invisible walls (S-326: polylines), the damaging lava
regions, per-region intent and the POI anchors. It is advisory only: none of it
reaches the ``.eqg``, and room-graph sidecars gain no new key.
"""

from __future__ import annotations

import json

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import ZoneBuilder

WILD_KEYS = {"biome", "biome_substitution", "edge_connections",
             "invisible_walls", "lava", "region_intent", "poi_anchors"}


def _build(tmp_path, plan, **kw):
    spec = plan_to_spec(plan, seed=1337, **kw)
    result = ZoneBuilder(spec).build(output_dir=tmp_path)
    return spec, result, json.loads(result.sidecar_path.read_text())


@pytest.fixture
def karana(tmp_path):
    # A lava element keeps the interior lava patch (step 35 task 2: off otherwise).
    plan = ZonePlan(name="karana", zone_type="wilderness", elemental_tint="lava")
    return _build(tmp_path, plan, edges={"N": "zoneline", "E": "river"})


def test_wilderness_sidecar_carries_the_advisory_data(karana):
    spec, result, data = karana
    assert data["biome"] == "plains"
    assert "biome_substitution" not in data
    assert data["edge_connections"] == {
        "N": "zoneline", "E": "river", "S": "mountain", "W": "mountain"}

    # S-326: a wall behind the zone line and one at the river's edge, as polylines with
    # the ground's height, from the shell's floor to its lid.
    walls = {w["side"]: w for w in data["invisible_walls"]}
    assert {s: w["edge_type"] for s, w in walls.items()} == {"N": "zoneline", "E": "river"}
    for w in walls.values():
        assert w["kind"] == "invisible_wall" and len(w["points"]) >= 2
        assert all(len(p) == 3 for p in w["points"])
        assert w["bottom"] < min(p[2] for p in w["points"]) < w["top"]
        assert (w["bottom"], w["top"]) == (data["invisible_shell"]["floor"],
                                           data["invisible_shell"]["lid"])

    assert data["lava"], "seed 1337 places an interior lava patch"
    assert all(r["damaging"] is True for r in data["lava"])

    intent = {r["region_id"]: r["intent"] for r in data["region_intent"]}
    assert set(intent) == {r.id for r in spec.regions}
    assert intent["zoneline_N_0"] == "playable"
    assert all(intent[r["region_id"]] == "scenic" for r in data["lava"])

    (spawn,) = [a for a in data["poi_anchors"] if a["is_spawn"]]
    assert spawn["name"] == "Spawn" and spawn["intent"] == "playable"
    assert [spawn["x"], spawn["y"], spawn["z"]] == pytest.approx(list(spec.safe_point))


def test_a_plain_karana_has_no_lava(tmp_path):
    plan = ZonePlan(name="karana", zone_type="wilderness")
    _, _, data = _build(tmp_path, plan, edges={"N": "zoneline", "E": "river"})
    assert data["lava"] == []


def test_glb_sidecar_matches_and_the_binary_carries_none_of_it(karana):
    _, result, data = karana
    # The GLB path and the standalone writer target the same file; the GLB
    # writer is handed the same keys, so both writes agree.
    assert result.glb_path is not None
    assert result.glb_path.with_suffix("").with_suffix(".zone.json") == result.sidecar_path
    blob = result.eqg_path.read_bytes()
    for marker in (b"invisible_wall", b"damaging", b"poi_anchors", b"edge_connections"):
        assert marker not in blob


def test_biome_fallback_is_recorded(tmp_path):
    """A version saved from a description that named another biome: its spec says so."""
    spec = plan_to_spec(ZonePlan(name="dunes", zone_type="wilderness"), seed=1337)
    spec.wilderness["biome_substitution"] = {"requested": "desert", "resolved": "plains"}
    data = json.loads(ZoneBuilder(spec).build(output_dir=tmp_path).sidecar_path.read_text())
    assert data["biome"] == "plains"
    assert data["biome_substitution"] == {"requested": "desert", "resolved": "plains"}


@pytest.mark.parametrize("zone_type", ["dungeon", "city"])
def test_room_graph_sidecars_gain_no_wilderness_key(tmp_path, zone_type):
    _, _, data = _build(tmp_path, ZonePlan(name="z", zone_type=zone_type))
    assert not WILD_KEYS & set(data)


# ---------------------------------------------------------------------------
# S-326 task 3: the sidecar's walls are the mesh's; the map stops at them
# ---------------------------------------------------------------------------
WALLED = {31337: {"N": "zoneline", "E": "vista"},
          224: {"S": "zoneline", "W": "vista"},
          7: {"E": "river", "N": "zoneline"}}


@pytest.fixture(scope="module", params=sorted(WALLED))
def walled(request, tmp_path_factory):
    from generators.eqmap import _read_ter
    from generators.wilderness.build import wilderness_spec
    from generators.wilderness.matrix import draw_zone_extent

    seed = request.param
    spec = wilderness_spec(f"w{seed}", seed, WALLED[seed], zone_size=draw_zone_extent("", seed))
    result = ZoneBuilder(spec).build(output_dir=tmp_path_factory.mktemp(f"w{seed}"),
                                     write_glb=False)
    ter = _read_ter(result.eqg_path.read_bytes(), spec.name.lower())
    return seed, spec, ter, json.loads(result.sidecar_path.read_text())


def _segment(p, q):
    return tuple(sorted([(round(p[0], 2), round(p[1], 2)), (round(q[0], 2), round(q[1], 2))]))


@pytest.mark.slow
def test_the_sidecars_walls_are_the_meshs(walled):
    """S-326-Req-3: every hidden face is a wall segment, the lid or the floor the sidecar
    names: each consecutive pair of a wall's points is one plumb quad from its bottom to its
    top, and the lid and floor are flat at the shell's heights."""
    from generators.textures.library import HIDDEN_MATERIAL

    seed, _, ter, data = walled
    assert {w["side"]: w["edge_type"] for w in data["invisible_walls"]} == WALLED[seed]
    shell = data["invisible_shell"]
    hidden = next(m.index for m in ter.materials if m.name == HIDDEN_MATERIAL)
    plumb, flat = {}, []
    for p in ter.polygons:
        if p.material != hidden:
            continue
        v = [ter.vertices[i] for i in (p.v1, p.v2, p.v3)]
        zs = {round(u.z, 3) for u in v}
        if len(zs) == 1:
            flat.append(zs.pop())
            continue
        xy = {(round(u.x, 2), round(u.y, 2)) for u in v}
        assert len(xy) == 2, "a wall face is plumb"
        seg = tuple(sorted(xy))
        plumb.setdefault(seg, set()).update(zs)
    want = {}
    for w in data["invisible_walls"]:
        for p, q in zip(w["points"], w["points"][1:]):
            want[_segment(p, q)] = {round(w["bottom"], 3), round(w["top"], 3)}
    assert plumb == want
    assert sorted(set(flat)) == sorted({round(shell["floor"], 3), round(shell["lid"], 3)})


@pytest.mark.slow
def test_the_map_stops_at_the_walls_and_draws_each_zone_line_there(walled):
    """S-326-Req-3: the traced outline lies inside every wall (to within the walk gate's
    reach of a face) and comes up to it; each zone line is drawn on the EQ map along its
    wall, labelled, in the zone line colour."""
    from analyzer.traverse import AgentModel
    from generators.eqmap import (ZONELINE_COLOUR, ZONELINE_TEXT, SiteMarks,
                                  build_map_file, map_to_world, zoneline_marks)
    from generators.mapgeom import extract_outline

    seed, spec, ter, data = walled
    outline = extract_outline(ter, spec.safe_point, AgentModel())
    pts = [p for pl in outline.polylines for p in pl.points]
    for w in data["invisible_walls"]:
        (x0, y0, _), (x1, y1, _) = w["points"][0], w["points"][-1]
        along = 1 if x0 == x1 else 0
        lo, hi = sorted((w["points"][0][along], w["points"][-1][along]))
        inward = 1.0 if w["side"] in ("W", "S") else -1.0
        at = x0 if along == 1 else y0
        depth = [inward * (p[1 - along] - at) for p in pts if lo <= p[along] <= hi]
        assert min(depth) >= -1e-6, (w["id"], min(depth))      # nothing past the wall
        assert min(depth) <= 1e-6, (w["id"], min(depth))       # the outline meets it

    zonelines = zoneline_marks(data)
    assert {z.wall.split("_")[1] for z in zonelines} == {
        s for s, t in WALLED[seed].items() if t == "zoneline"}
    mf = build_map_file(outline, spec, spec.name.lower(), sites=SiteMarks(zonelines=zonelines))
    lines = [l for layer in mf.layers for l in layer.lines if (l.r, l.g, l.b) == ZONELINE_COLOUR]
    labels = [b for layer in mf.layers for b in layer.labels if b.text == ZONELINE_TEXT]
    assert len(lines) == len(labels) == len(zonelines)
    walls = {w["id"]: w for w in data["invisible_walls"]}
    for z, l in zip(zonelines, lines):
        w = walls[z.wall]
        (wx, wy, _) = w["points"][0]
        ax, ay, _ = map_to_world(l.x1, l.y1, l.z1)
        bx, by, _ = map_to_world(l.x2, l.y2, l.z2)
        if w["side"] in ("N", "S"):
            assert ay == pytest.approx(wy) and by == pytest.approx(wy)
        else:
            assert ax == pytest.approx(wx) and bx == pytest.approx(wx)
    from generators.mapview import render_map_svg
    svg = render_map_svg(spec, outline=outline, sites=SiteMarks(zonelines=zonelines))
    assert svg.count('class="zoneline"') == len(zonelines)
