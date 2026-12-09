"""
tests/test_mapview_layers.py
----------------------------
The map's layers (district races task 18, Requirement 10): on the traced map (an outline
given) every mark but the walls, corridors and room fills sits in one ``g.map-layer`` the
viewer's dialog shows and hides, and the EQ export view draws exactly what the in-client
``maps/*.txt`` carries. Case p is the step 31 prompt case (seed 2020), layout only.
"""

from __future__ import annotations

import copy
import functools
import math
import re
import xml.etree.ElementTree as ET

import pytest

from ai.expand import plan_to_spec
from ai.rule_planner import RulePlanner
from ai.schema import ZonePlan
from generators.eqmap import (STAIR_TEXT, build_map_file, format_map_layer, map_to_world,
                              parse_map_layer, stair_marks)
from generators.layout import room_links
from generators.mapgeom import DepthBand, OutlineSet, Polyline
from generators.mapview import MAP_LAYERS, render_map_svg
from generators.semantics import room_race

_NS = "{http://www.w3.org/2000/svg}"
CASE_P = "a towering giant fortress the goblins tunnelled into, with 16 rooms"


def _dbox(t):
    """A drawn District label's box (``mapview.district_label_box``): its size and lines
    (step 303: smaller, or on two lines, where a crowded region holds it so)."""
    from generators.mapview import district_label_box
    lines = len(list(t.iter(_NS + "tspan"))) or 1
    return district_label_box(float(t.get("x")), float(t.get("y")), t.get("aria-label"),
                              float(t.get("font-size")), lines)


def _outline(spec, bands=((0, 0),)):
    """A box round the rooms, one wall polyline per band (``(index, offset)``), so the EQ
    map has lines in each band's colour; the bands split Z at the rooms' median floor."""
    xs = [v for r in spec.rooms for v in (r.bounds[0][0], r.bounds[1][0])]
    ys = [v for r in spec.rooms for v in (r.bounds[0][1], r.bounds[1][1])]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    zs = sorted(r.floor_z for r in spec.rooms)
    cut = zs[len(zs) // 2] if len(bands) > 1 else math.inf
    dbs = [DepthBand(i, -math.inf if k == 0 else cut, cut if k == 0 and len(bands) > 1 else math.inf,
                     0.0, "main" if off == 0 else "above", off)
           for k, (i, off) in enumerate(bands)]
    lines = [Polyline(((x0 + 10 * k, y0, 0.0), (x1, y0 + 10 * k, 0.0), (x1, y1, 0.0), (x0, y1, 0.0)),
                      "wall", i) for k, (i, _off) in enumerate(bands)]
    return OutlineSet(tuple(lines), tuple(dbs), (x0, y0, 0.0, x1, y1, 0.0), 0, True)


@pytest.fixture(scope="module")
def case_p():
    return plan_to_spec(RulePlanner().plan(CASE_P).validate(), seed=2020)


def _layers(root):
    return {g.get("data-layer"): g for g in root.iter(_NS + "g") if g.get("class") == "map-layer"}


def test_each_layer_is_one_group_with_its_defaults(case_p):
    root = ET.fromstring(render_map_svg(case_p, outline=_outline(case_p)))
    groups = [g for g in root.iter(_NS + "g") if g.get("class") == "map-layer"]
    keys = [g.get("data-layer") for g in groups]
    assert len(keys) == len(set(keys))
    known = {k: on for k, _label, on in MAP_LAYERS}
    assert set(keys) - {"eq"} <= set(known)
    # Case p draws these; the defaults are Districts, Races, Links and Room IDs (and Sites).
    assert {"districts", "races", "links", "mixed", "gates", "ids", "eq"} <= set(keys)
    for g in groups:
        assert g.get("id") == f"layer-{g.get('data-layer')}" and g.get("data-label")
        if g.get("data-layer") != "eq":
            assert g.get("data-default") == str(int(known[g.get("data-layer")]))
            assert g.get("display") is None          # the server's file shows every layer
    assert _layers(root)["eq"].get("display") == "none"
    # The legend lists each row under its layer, base rows always.
    rows = [g.get("data-layer") for g in root.iter(_NS + "g") if g.get("class") == "legend-row"]
    assert rows.count("base") == 6 and set(rows) - {"base"} <= set(keys)


def test_races_layer_tags_every_room_and_link(case_p):
    root = ET.fromstring(render_map_svg(case_p, outline=_outline(case_p)))
    races = _layers(root)["races"]
    tags = {t.get("data-room"): t.text for t in races.iter(_NS + "text") if t.get("class") == "race-tag"}
    assert tags == {r.id: room_race(case_p, r) or "default" for r in case_p.rooms}
    assert {"giant", "goblin"} <= set(tags.values())
    links = [p for p in races.iter(_NS + "polyline") if p.get("class") == "race-link"]
    assert len(links) == len(case_p.corridors)
    # The links between Districts are marked apart, the drops with their height.
    lay = _layers(root)["links"]
    kinds = [p.get("class") for p in lay.iter(_NS + "polyline")]
    assert kinds.count("link link-threshold") == sum(c.threshold for c in case_p.corridors)
    drops = [c for c in case_p.corridors if c.drop]
    assert [t.text for t in lay.iter(_NS + "text")] == [f"{c.drop:.0f} u" for c in drops]


def test_a_zone_without_district_races_has_no_races_layer():
    spec = plan_to_spec(ZonePlan(name="m", zone_type="dungeon", room_count=8).validate(), seed=4)
    layers = _layers(ET.fromstring(render_map_svg(spec, outline=_outline(spec))))
    assert "races" not in layers and "ids" in layers and "eq" in layers
    # The plain schematic (no outline) has no layers at all.
    assert 'class="map-layer"' not in render_map_svg(spec)


def _eq_view(svg: str):
    """The EQ view's segments and labels, back in world XY (rounded to the SVG's 0.1 px)."""
    root = ET.fromstring(svg)
    a, b, s = (float(root.get(f"data-frame-{k}")) for k in "abs")
    eq = _layers(root)["eq"]
    segs, labels = [], []
    for p in eq.iter(_NS + "path"):
        rgb = tuple(int(v) for v in re.findall(r"\d+", p.get("stroke")))
        nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", p.get("d"))]
        for i in range(0, len(nums), 4):
            u1, v1, u2, v2 = nums[i:i + 4]
            segs.append((int(p.get("data-eq-layer")), rgb,
                         ((u1 - a) / s, (b - v1) / s, (u2 - a) / s, (b - v2) / s)))
    for t in eq.iter(_NS + "text"):
        labels.append((int(t.get("data-eq-layer")), t.text,
                       ((float(t.get("x")) - 4 - a) / s, (b - float(t.get("y")) + 4) / s)))
    return segs, labels, s


def test_eq_view_is_what_the_map_file_carries(case_p):
    """The EQ export view matches the ``.txt`` export: each file layer, written with
    ``format_map_layer`` and read back with ``parse_map_layer``, holds exactly the view's
    lines (in their colours) and labels, to the SVG's 0.1 px."""
    outline = _outline(case_p, bands=((0, 0), (1, 1)))
    segs, labels, s = _eq_view(render_map_svg(case_p, outline=outline))
    tol = 0.051 / s + 1e-6
    want_segs, want_labels = [], []
    for layer in build_map_file(outline, case_p, "casep").layers:
        parsed = parse_map_layer(format_map_layer(layer), layer.index)
        assert not parsed.skipped_count
        for ln in parsed.layer.lines:
            x1, y1, _ = map_to_world(ln.x1, ln.y1, ln.z1)
            x2, y2, _ = map_to_world(ln.x2, ln.y2, ln.z2)
            want_segs.append((layer.index, (ln.r, ln.g, ln.b), (x1, y1, x2, y2)))
        for lab in parsed.layer.labels:
            x, y, _ = map_to_world(lab.x, lab.y, lab.z)
            want_labels.append((layer.index, lab.text, (x, y)))
    assert {i for i, *_ in want_segs} == {0, 1}
    stairs = {STAIR_TEXT[m.shape] for m in stair_marks(case_p)}      # step 90
    # The zone-in at the entryway's dead end too (step 364).
    assert stairs and {t for _i, t, _p in want_labels} == {"Entrance", "Boss", "Zone_in"} | stairs

    def same(got, want):
        assert len(got) == len(want)
        for (gi, gk, gp), (wi, wk, wp) in zip(sorted(got, key=lambda e: e[:2]), sorted(want, key=lambda e: e[:2])):
            assert (gi, gk) == (wi, wk)
            assert all(abs(p - q) <= tol + 0.0001 * abs(q) for p, q in zip(gp, wp))

    # Order within a (layer, colour) is the file's: draw order is kept.
    same(segs, want_segs)
    same(labels, want_labels)


@pytest.mark.parametrize("traced", [True, False])
def test_the_zone_in_is_marked_on_both_maps(case_p, traced):
    """S-364-Req-1: the Map marks the zone-in (the safe point, at the entryway's dead end) with
    one symbol on the Way in layer and a ``zone in`` label that covers no other label, nor
    the legend; the in-game map has one ``Zone_in`` point there, black and size 3 as stock
    marks its zone lines. A zone without an entryway has neither."""
    from generators.eqmap import ZONE_IN_TEXT
    from generators.layout import entryway_of
    from generators.mapview import ZONE_IN_LABEL, text_box
    assert entryway_of(case_p) is not None
    outline = _outline(case_p)
    svg = render_map_svg(case_p, outline=outline) if traced else render_map_svg(case_p, outline_missing=True)
    root = ET.fromstring(svg)
    a, b, s = (float(root.get(k)) for k in ("data-frame-a", "data-frame-b", "data-frame-s"))
    sx, sy, sz = case_p.safe_point
    (mark,) = [g for g in _layers(root)["entrance"].iter(_NS + "g") if g.get("class") == "zone-in"]
    ring = next(mark.iter(_NS + "circle"))
    assert float(ring.get("cx")) == pytest.approx(a + s * sx, abs=0.06)
    assert float(ring.get("cy")) == pytest.approx(b - s * sy, abs=0.06)
    (label,) = [t for t in root.iter(_NS + "text") if t.get("class") == "zone-in-label"]
    assert label.text == ZONE_IN_LABEL
    box = text_box(label.attrib, label.text)
    hit = lambda p, q: p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]
    others = [_dbox(t) if t.get("class") == "district-label" else text_box(t.attrib, t.text or "")
              for g in _layers(root).values() if g.get("data-layer") != "eq"
              for t in g.iter(_NS + "text") if t is not label]
    assert others and not any(hit(box, o) for o in others + [_legend_box(root)])
    assert ZONE_IN_LABEL in [t.text for t in root.iter(_NS + "text")
                             if t.get("x") == "16"]                          # its legend row
    labels = [lab for layer in build_map_file(outline, case_p, "casep").layers for lab in layer.labels
              if lab.text == ZONE_IN_TEXT]
    assert len(labels) == 1
    (lab,) = labels
    assert map_to_world(lab.x, lab.y, lab.z)[:2] == pytest.approx((sx, sy), abs=1e-4)
    assert (lab.r, lab.g, lab.b, lab.size) == (0, 0, 0, 3)
    bare = copy.deepcopy(case_p)
    bare.corridors = [c for c in bare.corridors if not c.entryway]
    assert 'class="zone-in' not in render_map_svg(bare, outline=outline)
    assert not any(lab.text == ZONE_IN_TEXT for layer in build_map_file(outline, bare, "bare").layers
                   for lab in layer.labels)


# Step 32 task 3 (followups Req 2): the map's returns come from the layout's record, and the
# District labels keep clear of the legend.
_PLAN = [{"purpose": "fortress", "race": "giant"}, {"purpose": "warren", "race": "goblin"}]


def test_a_return_is_marked_from_the_layout_record(monkeypatch):
    """Classic 24 seed 2936 with every cross link drawn to drop: a pair keeps two flush
    links, its Threshold ``corr_26`` and the breach ``corr_3``, each from a room 1 hop past
    where a link drops in: its returns (step 114, ``_mark_returns``). The map marks those
    two and no other. Since S-327 (the giants' rooms whole tiles of their 2.65 x floor) the
    seed has one return, ``corr_3`` (its pair's Threshold ``corr_8`` and ``corr_1`` drop), and
    the map marks it and no other. (Seed 2892 until step 311, with ``corr_10`` and ``corr_0``: sized in
    whole tiles, its rooms keep no return; seed 2085 until step 120
    task 1: seated on the rooms' final sizes, its intruders gained flush links, so neither
    is entered by drops alone; seed 2720 until step 149, whose judged breaches left District
    1 a flush one. Until step 295 room_6-room_19 was ``corr_25``, laid by ``_add_return``
    after the breach pass; a pair short of a later link now takes it on a detour in the
    breach pass, and it is a breach. The return ``_add_return`` lays is
    :func:`test_a_refused_drop_leaves_no_return_mark`'s.)"""
    from generators import layout as L
    from generators.districts import INTRUSION
    monkeypatch.setattr(L, "DROP_SHARE", 1.0)
    gen = L.LayoutGenerator("dungeon", seed=2936, engine="classic")
    spec = gen.generate("t", room_count=24, districts=True, district_plan=_PLAN,
                        district_relationship=INTRUSION, elevation=True)
    recorded = {f"corr_{r['edge']}" for r in gen.drop_returns}
    assert recorded == {"corr_3"}
    assert {r["edge"]: r["hops"] for r in gen.drop_returns} == {3: 1}
    flagged = {c.id for c in spec.corridors if c.drop_return}
    assert flagged == recorded
    by = {r.id: r for r in spec.rooms}
    for ret in (c for c in spec.corridors if c.drop_return):
        assert not ret.drop and by[ret.from_room].district != by[ret.to_room].district
        # Every other link of its pair drops: the intruder's only flush way out.
        pair = {by[ret.from_room].district, by[ret.to_room].district}
        assert all(c.drop for c in room_links(spec) if c is not ret
                   and {by[c.from_room].district, by[c.to_room].district} == pair)
    # Written only when set, and read back.
    doc = spec.to_dict()
    assert [c["id"] for c in doc["corridors"] if "drop_return" in c] == ["corr_3"]
    from generators.zone_spec import ZoneSpec
    assert {c.id for c in ZoneSpec.from_dict(doc).corridors if c.drop_return} == recorded
    root = ET.fromstring(render_map_svg(spec, outline=_outline(spec)))
    marked = [p.find(_NS + "title").text for p in _layers(root)["links"].iter(_NS + "polyline")
              if p.get("class") == "link link-return"]
    assert sorted(marked) == ["return (corr_3)"]
    rows = [t.text for g in root.iter(_NS + "g") if g.get("class") == "legend-row"
            for t in g.iter(_NS + "text")]
    assert "return (way back)" in rows


def test_a_threshold_return_is_marked_as_both(monkeypatch):
    """Step 120 (P-7-70): classic 16 seed 2083 with every cross link drawn to drop: the
    Threshold ``corr_10`` is also its pair's return (step 114, ``_mark_returns``; ``corr_10``
    before step 120 task 1 seated the intruder on the rooms' final sizes, ``corr_8`` from then
    until step 311 sized built rooms in whole tiles, ``corr_10`` until S-327 sized the giants'
    in whole tiles of their 2.65 x floor: ``corr_12`` since). The links layer draws
    it as a Threshold and, over that, as a dashed return; the key lists both."""
    from generators import layout as L
    from generators.districts import INTRUSION
    from generators.mapview import link_kinds
    monkeypatch.setattr(L, "DROP_SHARE", 1.0)
    spec = L.LayoutGenerator("dungeon", seed=2083, engine="classic").generate(
        "t", room_count=16, districts=True, district_plan=_PLAN,
        district_relationship=INTRUSION, elevation=True)
    (cor,) = [c for c in spec.corridors if c.threshold and c.drop_return]
    assert cor.id == "corr_12"
    assert link_kinds(spec)[cor.id] == ("threshold", "return")
    root = ET.fromstring(render_map_svg(spec, outline=_outline(spec)))
    marks = [(p.get("class"), p.find(_NS + "title").text)
             for p in _layers(root)["links"].iter(_NS + "polyline")
             if p.find(_NS + "title").text.endswith(f"({cor.id})")]
    assert marks == [("link link-threshold", "threshold (corr_12)"),
                     ("link link-return", "return (corr_12)")]
    rows = [t.text for g in root.iter(_NS + "g") if g.get("class") == "legend-row"
            for t in g.iter(_NS + "text")]
    assert "threshold" in rows and "return (way back)" in rows


def test_a_refused_drop_leaves_no_return_mark(monkeypatch):
    """Classic 24 seed 2862 with every cross link drawn to drop: a District is entered by
    drops alone, so ``_add_return`` lays ``corr_26`` back out. With the drop that called for
    it refused (the strong-connection test fails the one trial after it is laid) the
    corridor is still laid, now a plain flush breach, so neither the record nor the spec nor
    the map calls it a return. (Seed 2892 until step 295, whose detour for a pair's later
    link lays its return in the breach pass; 2256 is the only seed from 2000 to 3200 where
    ``_add_return`` still lays one. Seed 2862 since S-327, the giants' rooms whole tiles of
    their 2.65 x floor: now the only seed from 2000 to 3200 where it lays one, ``corr_26``.)"""
    from generators import layout as L
    from generators.districts import INTRUSION
    monkeypatch.setattr(L, "DROP_SHARE", 1.0)
    laid, refused = [], []
    add_return, connected = L.LayoutGenerator._add_return, L.LayoutGenerator._strongly_connected

    def spy_return(self, *a, **k):
        ret = add_return(self, *a, **k)
        if ret is not None:
            laid.append(ret)
        return ret

    def refuse_after_return(*a, **k):
        if len(laid) > len(refused):
            refused.append(True)
            return False
        return connected(*a, **k)

    monkeypatch.setattr(L.LayoutGenerator, "_add_return", spy_return)
    monkeypatch.setattr(L.LayoutGenerator, "_strongly_connected", staticmethod(refuse_after_return))
    gen = L.LayoutGenerator("dungeon", seed=2862, engine="classic")
    spec = gen.generate("t", room_count=24, districts=True, district_plan=_PLAN,
                        district_relationship=INTRUSION, elevation=True)
    assert [r["edge"] for r in laid] == [26] and refused
    (cor,) = [c for c in spec.corridors if c.id == "corr_26"]
    by = {r.id: r for r in spec.rooms}
    assert not cor.drop and by[cor.from_room].district != by[cor.to_room].district
    assert 26 not in [r["edge"] for r in gen.drop_returns] and not cor.drop_return
    assert "corr_26" not in [c["id"] for c in spec.to_dict()["corridors"] if "drop_return" in c]
    svg = render_map_svg(spec, outline=_outline(spec))
    assert "return (corr_26)" not in svg


def test_a_zone_without_a_return_writes_no_flag():
    """A zone with drops but no return writes no flag. The returns are cleared here rather
    than hoped absent: since stair towers (step 118) case p lays a real return (corr_15).
    Since step 140's stair walls case p (seed 2020) lays no drop, so this is its prompt at
    seed 2033: 2023 until step 150, whose breach round another wall left it none; 2033 is
    the first seed after it with a drop (corr_2)."""
    spec = plan_to_spec(RulePlanner().plan(CASE_P).validate(), seed=2033)
    for c in spec.corridors:
        c.drop_return = False
    assert any(c.drop for c in spec.corridors)
    assert all("drop_return" not in c for c in spec.to_dict()["corridors"])
    assert "link-return" not in render_map_svg(spec, outline=_outline(spec))


# Step 31's acceptance cases (docs/acceptance/S-31-district-races.md): Controls
# cases (layout, rooms, relationship, seed), and the prompt case p.
_STEP31 = {"i": ("graph", 16, "intrusion", 2008), "d": ("graph", 24, "intrusion", 2044),
           "r": ("classic", 16, "intrusion", 2048), "v": ("graph", 24, "intrusion", 2013),
           "f": ("graph", 12, "factional", 2000), "p": None}


@pytest.mark.parametrize("case", sorted(_STEP31))
def test_district_labels_keep_clear_of_the_legend(case):
    from generators.mapview import district_label_box
    if _STEP31[case] is None:
        spec = plan_to_spec(RulePlanner().plan(CASE_P).validate(), seed=2027)
    else:
        layout, rooms, rel, seed = _STEP31[case]
        plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": rooms,
                                       "verticality": "moderate", "layout": layout,
                                       "districts": True, "district_plan": _PLAN,
                                       "district_relationship": rel}, [])
        spec = plan_to_spec(plan, seed=seed)
    root = ET.fromstring(render_map_svg(spec, outline=_outline(spec)))
    w = float(root.get("width"))
    (box,) = [r for r in root.iter(_NS + "rect") if r.get("class") == "legend-box"]
    x0, y0 = float(box.get("x")), float(box.get("y"))
    legend = (x0, y0, x0 + float(box.get("width")), y0 + float(box.get("height")))
    labels = [t for t in root.iter(_NS + "text") if t.get("class") == "district-label"]
    assert len(labels) == len(spec.districts) >= 2
    for t in labels:
        b = _dbox(t)
        assert not (b[0] < legend[2] and legend[0] < b[2] and b[1] < legend[3] and legend[1] < b[3]), \
            (t.text, b, legend)
        assert 0 <= b[0] and b[2] <= w


# Step 45 (P-1-21, P-4-2, P-4-3). _SANCTUM names its Districts with schema names that have
# underscores, so a raw Purpose would show.
_SANCTUM = [{"purpose": "corrupted_sanctum"}, {"purpose": "sunken_ruin"}]


def _districts_spec(layout, rooms, rel, seed, plan=_PLAN):
    return plan_to_spec(ZonePlan.from_controls(
        {"zone_type": "dungeon", "room_count": rooms, "verticality": "moderate", "layout": layout,
         "districts": True, "district_plan": plan, "district_relationship": rel}, []), seed=seed)


@pytest.mark.parametrize("traced", [True, False])
def test_the_map_names_districts_in_plain_words(traced):
    """S-45-Req-1: the map's District names are the page's (``districtLabel``): numbered from 1,
    the Purpose in plain words, never the raw schema name."""
    spec = _districts_spec("graph", 16, "intrusion", 2000, _SANCTUM)
    raw = [d.purpose for d in spec.districts if "_" in d.purpose]
    assert {"corrupted_sanctum", "sunken_ruin"} <= set(raw)
    svg = render_map_svg(spec, outline=_outline(spec) if traced else None)
    for name in raw:
        assert name not in svg
    root = ET.fromstring(svg)
    titles = sorted(t.text for p in root.iter(_NS + "path") if p.get("class") == "district"
                    for t in p.iter(_NS + "title"))
    assert titles == sorted(f"District {d.id + 1} — {d.purpose.replace('_', ' ')}" for d in spec.districts)
    assert "District 1 — corrupted sanctum" in titles
    if traced:
        labels = sorted(t.get("aria-label") for t in root.iter(_NS + "text") if t.get("class") == "district-label")
        assert labels == titles


def _inside(pt, loops) -> bool:
    """Even-odd: is ``pt`` inside ``loops``?"""
    x, y = pt
    c = False
    for loop in loops:
        for (x1, y1), (x2, y2) in zip(loop, loop[1:] + loop[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
    return c


def _near(p, loops, d) -> bool:
    """Is ``p`` within ``d`` of an edge of ``loops``?"""
    for loop in loops:
        for (x1, y1), (x2, y2) in zip(loop, loop[1:] + loop[:1]):
            dx, dy = x2 - x1, y2 - y1
            ll = dx * dx + dy * dy or 1.0
            t = max(0.0, min(1.0, ((p[0] - x1) * dx + (p[1] - y1) * dy) / ll))
            if math.hypot(p[0] - x1 - t * dx, p[1] - y1 - t * dy) < d:
                return True
    return False


def _floor_points(loops, inset=3.0, n=12):
    """Points on a room's floor (inside ``loops``) at least ``inset`` from its walls, on an
    ``n`` by ``n`` grid over its box."""
    xs = [x for loop in loops for x, _ in loop]
    ys = [y for loop in loops for _, y in loop]

    grid = [(min(xs) + (max(xs) - min(xs)) * (i + 0.5) / n, min(ys) + (max(ys) - min(ys)) * (j + 0.5) / n)
            for i in range(n) for j in range(n)]
    return [p for p in grid if _inside(p, loops) and not _near(p, loops, inset)]


def _regions(root):
    """Each District's drawn region, back in world units: id -> loops."""
    a, b, s = (float(root.get(k)) for k in ("data-frame-a", "data-frame-b", "data-frame-s"))
    out = {}
    for p in root.iter(_NS + "path"):
        if p.get("class") != "district":
            continue
        loops = []
        for chunk in p.get("d").split("M ")[1:]:
            nums = [float(v) for v in chunk.replace("L", " ").replace("Z", " ").split()]
            loops.append([((u - a) / s, (b - v) / s) for u, v in zip(nums[0::2], nums[1::2])])
        out[int(p.get("data-district"))] = loops
    return out


# District builds whose convex hulls covered another District's rooms (the step 45 scan:
# graph and classic, 12 to 30 rooms, 2 and 3 Districts, seeds 2000-2009). The 3-District
# ones have rooms of different Districts stacked on different Levels; the last four are
# wide (4,600 to 6,300 u, a 12 to 16 u cell), where a centre-only grid lost and took floor;
# the last has a room whose 7 u lobe holds no cell centre.
_WRAPPING = [("classic", 12, "intrusion", 2001, _PLAN), ("classic", 24, "intrusion", 2000, _PLAN),
             ("graph", 24, "factional", 2001, _PLAN), ("classic", 16, "intrusion", 2002, _PLAN),
             ("graph", 24, "intrusion", 2001, _SANCTUM + [{"purpose": "tomb"}]),
             ("graph", 24, "intrusion", 2002, _SANCTUM + [{"purpose": "tomb"}]),
             ("graph", 24, "intrusion", 2006, _SANCTUM + [{"purpose": "tomb"}]),
             ("graph", 30, "rivals", 2004, _PLAN), ("classic", 30, "intrusion", 2003, _PLAN),
             ("classic", 24, "intrusion", 2007, _PLAN), ("graph", 30, "intrusion", 2008, _PLAN)]


@pytest.mark.parametrize("case", _WRAPPING, ids=lambda c: f"{c[0]}{c[1]}-{c[2]}-{c[3]}-{len(c[4])}d")
def test_a_district_region_covers_only_its_own_rooms(case):
    """S-45-Req-2: each District's region covers the floor of every room of its own and none of
    another District's room. The region is traced on a grid, so its edge steps by one cell
    (``region.cell``): where two Districts' rooms come within a cell of each other, or stack
    on different Levels (both own that plan area), that cell may go either way. And the map
    draws one region per District, with no District label in the legend's box."""
    from generators.mapgeom import district_regions
    from generators.mapview import _room_loops, district_label_box, district_pieces
    spec = _districts_spec(*case)
    regions = district_regions(district_pieces(spec))
    assert sorted(regions) == sorted(d.id for d in spec.districts)
    for did, region in regions.items():
        own = [_room_loops(r) for r in spec.rooms if r.district == did]
        others = [_room_loops(r) for r in spec.rooms if r.district != did]
        near = lambda p, rooms: any(_inside(p, o) or _near(p, o, region.cell) for o in rooms)
        for r in spec.rooms:
            pts = _floor_points(_room_loops(r))
            assert pts, r.id
            if r.district == did:
                lost = [p for p in pts if not _inside(p, region.loops) and not near(p, others)]
                assert not lost, (did, r.id, lost[:3])
            else:
                over = [p for p in pts if _inside(p, region.loops) and not near(p, own)]
                assert not over, (did, r.id, r.district, over[:3])
    root = ET.fromstring(render_map_svg(spec, outline=_outline(spec)))
    assert sorted(_regions(root)) == sorted(regions)
    (box,) = [r for r in root.iter(_NS + "rect") if r.get("class") == "legend-box"]
    x0, y0 = float(box.get("x")), float(box.get("y"))
    legend = (x0, y0, x0 + float(box.get("width")), y0 + float(box.get("height")))
    for t in root.iter(_NS + "text"):
        if t.get("class") == "district-label":
            b = _dbox(t)
            assert not (b[0] < legend[2] and legend[0] < b[2] and b[1] < legend[3] and legend[1] < b[3])


def test_a_label_the_legend_crowds_goes_under_it():
    """S-45-Req-2: a label over the legend, in a map too narrow to set it beside the legend
    and over a region too short to set it under, still goes under the legend."""
    from generators.mapview import _place_label, district_label_box
    legend = (100.0, 6.0, 400.0, 200.0)
    text = "District 1 — corrupted sanctum"
    x, y, _form = _place_label(250.0, 30.0, text, 120.0, 410.0, legend)
    b = district_label_box(x, y, text)
    assert not (b[0] < legend[2] and legend[0] < b[2] and b[1] < legend[3] and legend[1] < b[3])
    assert 0 <= b[0] and b[2] <= 410.0


# District builds whose labels overlapped before step 48 (P-4-6; the step 48 scan: graph and
# classic, 12 to 30 rooms, intrusion/factional/rivals, 2 and 3 Districts, seeds 2000-2003: 30
# of 288 had two labels overlapping, the regions' tops lining up).
_CROWDED = [("graph", 16, "factional", 2002, _PLAN), ("graph", 24, "intrusion", 2001, _SANCTUM),
            ("graph", 30, "intrusion", 2002, _PLAN), ("classic", 12, "intrusion", 2000, _SANCTUM),
            ("classic", 24, "intrusion", 2001, _SANCTUM + [{"purpose": "tomb"}]),
            ("classic", 30, "intrusion", 2003, _SANCTUM + [{"purpose": "tomb"}])]


@pytest.mark.parametrize("case", _CROWDED, ids=lambda c: f"{c[0]}{c[1]}-{c[2]}-{c[3]}-{len(c[4])}d")
def test_district_labels_stay_apart(case):
    """S-48-Req-2: no two District labels on the map overlap, none covers the legend, and each
    stays on the map."""
    from generators.mapview import district_label_box
    spec = _districts_spec(*case)
    root = ET.fromstring(render_map_svg(spec, outline_missing=True))
    w, h = float(root.get("width")), float(root.get("height"))
    (box,) = [r for r in root.iter(_NS + "rect") if r.get("class") == "legend-box"]
    x0, y0 = float(box.get("x")), float(box.get("y"))
    legend = (x0, y0, x0 + float(box.get("width")), y0 + float(box.get("height")))
    boxes = [_dbox(t) for t in root.iter(_NS + "text") if t.get("class") == "district-label"]
    assert len(boxes) == len(spec.districts)
    hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    for i, a in enumerate(boxes):
        assert 0 <= a[0] and a[2] <= w and 0 <= a[1] and a[3] <= h, a
        assert not hit(a, legend), a
        for b in boxes[i + 1:]:
            assert not hit(a, b), (a, b)


def test_a_label_moves_off_a_placed_one():
    """S-48-Req-2: a label whose spot another label already holds moves just beside it (the
    nearest clear spot), not over it, and still clear of the legend."""
    from generators.mapview import _place_label, district_label_box
    legend = (500.0, 6.0, 700.0, 120.0)
    first = district_label_box(250.0, 40.0, "District 1 — fortress")
    text = "District 2 — warren"
    x, y, _form = _place_label(260.0, 42.0, text, 300.0, 720.0, legend, [first])
    b = district_label_box(x, y, text)
    hit = lambda a, c: a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
    assert not hit(b, first) and not hit(b, legend)
    assert (x, y) == (260.0, first[3] + 12.0 + 4.0)      # just under the first: the nearest


def _other_label_boxes(root):
    """The boxes (``mapview.text_box``) of every map label but the District labels: each
    ``<text>`` in a map layer other than Districts and the EQ export view."""
    from generators.mapview import text_box
    return [(t.get("class") or g.get("data-layer"), text_box(t.attrib, t.text or ""))
            for g in root.iter(_NS + "g") if g.get("class") == "map-layer"
            and g.get("data-layer") not in ("districts", "eq")
            for t in g.iter(_NS + "text")]


def test_a_crowded_label_moves_inside_its_own_region():
    """S-152-Req-1: a District label whose spot another map label holds moves to the nearest
    clear spot inside its own region, not just beside the other label."""
    from generators.mapview import _place_label, district_label_box
    region = [[(100.0, 100.0), (500.0, 100.0), (500.0, 400.0), (100.0, 400.0)]]
    other = (250.0, 80.0, 350.0, 101.0)                    # a room id over the region's top edge
    text = "District 1 — fortress"
    x, y, form = _place_label(300.0, 94.0, text, 400.0, 720.0, None, [], [other], region, 720.0)
    assert form == (13.0, 1)                               # room for it at full size
    b = district_label_box(x, y, text)
    assert not (b[0] < other[2] and other[0] < b[2] and b[1] < other[3] and other[1] < b[3])
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    assert 100 <= cx <= 500 and 100 <= cy <= 400
    # The nearest such spot: straight down, just clear of the other label (on a 1 px grid
    # on its region since step 303).
    assert x == 300.0 and y == 94.0 + math.ceil(other[3] + 12.0 - 94.0)


def _inside_box(b, loops):
    """A label box on its region (``mapview._free_spot``): its centre, or the point just under
    it, inside."""
    return _inside(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), loops) or _inside(((b[0] + b[2]) / 2, b[3] + 4), loops)


@pytest.mark.parametrize("gap, form", [((90.0, 151.5, 410.0, 165.5), (11.0, 1)),
                                       ((150.0, 110.0, 240.0, 150.0), (13.0, 2))],
                         ids=["a-short-gap-takes-a-smaller-size", "a-narrow-gap-takes-two-lines"])
def test_a_crowded_small_region_fits_its_label_smaller_or_on_two_lines(gap, form):
    """S-303-Req-1: a small region whose other labels leave no room for its District label at
    full size takes it smaller, then on two lines, on the region and clear of every label,
    before it puts it off the region. A 14 px tall strip holds the label at 11 px, not 13; a
    90 px wide gap holds "District 1" over "fortress" and no one-line form."""
    from generators.mapview import _place_label, district_label_box
    region = [[(100.0, 100.0), (400.0, 100.0), (400.0, 200.0), (100.0, 200.0)]]
    # Room labels covering the region's every spot but the gap.
    gx0, gy0, gx1, gy1 = gap
    others = [(0.0, 0.0, 720.0, gy0), (0.0, gy1, 720.0, 720.0), (0.0, gy0, gx0, gy1), (gx1, gy0, 720.0, gy1)]
    text = "District 1 — fortress"
    x, y, got = _place_label(250.0, 94.0, text, 200.0, 720.0, None, [], others, region, 720.0)
    assert got == form
    b = district_label_box(x, y, text, *got)
    hit = lambda a, c: a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
    assert not any(hit(b, o) for o in others), b
    assert _inside_box(b, region)


def test_a_label_that_cannot_fit_goes_off_its_region_at_full_size():
    """S-303-Req-1: where no form has a clear spot on its region, the label goes, full size,
    to the clear spot nearest it, still covering no label (step 152)."""
    from generators.mapview import _place_label, district_label_box
    region = [[(100.0, 100.0), (400.0, 100.0), (400.0, 200.0), (100.0, 200.0)]]
    others = [(90.0, 90.0, 410.0, 215.0)]
    text = "District 1 — fortress"
    x, y, got = _place_label(250.0, 94.0, text, 200.0, 720.0, None, [], others, region, 720.0)
    assert got == (13.0, 1)
    b = district_label_box(x, y, text)
    assert not (b[0] < 410 and 90 < b[2] and b[1] < 215 and 90 < b[3])


def test_a_label_off_its_region_points_to_it():
    """S-309-Req-1: a District label that no form fits on its region (graph 16-room intrusion,
    seed 2003, in step 45's scan) has a leader line in its District's colour from its box to
    its region's edge; a label on its region has none."""
    from generators.mapview import _district_leader, _on_region, _region_distance
    import numpy as np
    spec = _districts_spec("graph", 16, "intrusion", 2003)
    root = ET.fromstring(render_map_svg(spec, outline=_outline(spec)))
    a, b, s = (float(root.get(k)) for k in ("data-frame-a", "data-frame-b", "data-frame-s"))
    regions = {d: [[(a + s * x, b - s * y) for x, y in loop] for loop in loops]
               for d, loops in _regions(root).items()}
    leaders = {ln.get("data-district"): ln for ln in root.iter(_NS + "line") if ln.get("class") == "district-leader"}
    assert leaders
    for t, box in _label_boxes(root):
        did = t.get("data-district")
        loops = regions[int(did)]
        lines = len(list(t.iter(_NS + "tspan"))) or 1
        on = _on_region(float(t.get("x")), float(t.get("y")), t.get("aria-label"), loops,
                        float(t.get("font-size")), lines)
        # Off its region, a label has a leader unless its box already meets the region
        # (``_district_leader``'s None, within 2 px): S-355's Outlines set seed 2003's District 1
        # label just touching its region.
        meets = not on and _district_leader(box, loops) is None
        assert (did in leaders) == (not on and not meets), did
        if did in leaders:
            ln = leaders[did]
            x1, y1, x2, y2 = (float(ln.get(k)) for k in ("x1", "y1", "x2", "y2"))
            assert box[0] - 0.1 <= x1 <= box[2] + 0.1 and box[1] - 0.1 <= y1 <= box[3] + 0.1
            assert _region_distance(np.array([x2]), np.array([y2]), loops)[0] < 0.2
            assert ln.get("stroke") == t.get("fill")


def test_the_region_test_by_rows_matches_the_point_by_point_one():
    """S-353-Req-1: the label search's region test, a row of spots at a time, says what the
    even-odd test spot by spot says (a region with a hole, spots on its vertices' rows and
    off them), and a spot off the region is its nearest edge's distance away (0 on an edge)."""
    import numpy as np
    from generators.mapview import _region_distance, _region_inside
    rng = np.random.default_rng(353)
    ang = np.sort(rng.uniform(0, 2 * np.pi, 40))
    rad = rng.uniform(60, 140, 40)
    star = [(float(200 + r * np.cos(a)), float(200 + r * np.sin(a))) for a, r in zip(ang, rad)]
    hole = [(180.0, 180.0), (220.0, 180.0), (220.0, 220.0), (180.0, 220.0)]
    loops = [star, hole]
    X, Y = np.meshgrid(np.arange(40.0, 361.0, 2.5), np.r_[np.arange(40.0, 361.0, 3.0), 180.0, 220.0])
    X, Y = X.ravel(), Y.ravel()
    got = _region_inside(X, Y, loops)
    assert got.tolist() == [_inside((x, y), loops) for x, y in zip(X, Y)]
    d = _region_distance(X, Y, loops)
    assert (d[got] == 0).all()
    for i in rng.choice(np.flatnonzero(~got), 50, replace=False):
        best = min(math.dist((X[i], Y[i]), (x1 + t * (x2 - x1), y1 + t * (y2 - y1)))
                   for loop in loops for (x1, y1), (x2, y2) in zip(loop, loop[1:] + loop[:1])
                   for t in [min(1.0, max(0.0, ((X[i] - x1) * (x2 - x1) + (Y[i] - y1) * (y2 - y1))
                                           / ((x2 - x1) ** 2 + (y2 - y1) ** 2)))])
        assert d[i] == pytest.approx(best, abs=1e-9)


def test_a_label_takes_a_yielding_labels_spot_before_it_leaves_its_region():
    """S-309-Req-1: where only a lesser label (a room's depth number, which moves after) holds
    the region's last spot, the District label takes that spot, on its region, still clear
    of every label that does not yield; with nothing yielding it goes off its region."""
    from generators.mapview import _place_label, _on_region, district_label_box
    region = [[(100.0, 100.0), (400.0, 100.0), (400.0, 200.0), (100.0, 200.0)]]
    gap = (150.0, 140.0, 350.0, 160.0)                     # the one spot a label fits
    gx0, gy0, gx1, gy1 = gap
    others = [(0.0, 0.0, 720.0, gy0), (0.0, gy1, 720.0, 720.0), (0.0, gy0, gx0, gy1), (gx1, gy0, 720.0, gy1)]
    depth = (245.0, 145.0, 255.0, 155.0)                   # a depth number in the gap
    text = "District 1 — fortress"
    x, y, got = _place_label(250.0, 94.0, text, 200.0, 720.0, None, [], others + [depth], region, 720.0)
    assert not _on_region(x, y, text, region, *got)        # nothing yields: off its region
    x, y, got = _place_label(250.0, 94.0, text, 200.0, 720.0, None, [], others, region, 720.0, [depth])
    b = district_label_box(x, y, text, *got)
    hit = lambda a, c: a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
    assert not any(hit(b, o) for o in others), b
    assert _on_region(x, y, text, region, *got) and hit(b, depth)


# District builds of step 45's scan (graph and classic, 12 to 30 rooms, intrusion/factional/
# rivals, 2 and 3 Districts, seeds 2000-2009) whose District labels covered another map
# label before step 152 (4540 pairs in 475 of 480 builds: over the depth and role labels,
# race tags, room types, room ids, stairs, mixed tags and drop heights); the worst two too.
_COVERING = [("graph", 12, "factional", 2007, _PLAN), ("graph", 12, "intrusion", 2002, _PLAN),
             ("classic", 16, "intrusion", 2000, _PLAN), ("classic", 24, "factional", 2008, _PLAN)]


@pytest.mark.parametrize("case", _COVERING, ids=lambda c: f"{c[0]}{c[1]}-{c[2]}-{c[3]}-{len(c[4])}d")
@pytest.mark.parametrize("traced", [True, False])
def test_district_labels_keep_off_every_other_label(case, traced):
    """S-152-Req-1: no District label covers another map label, nor another District's."""
    spec = _districts_spec(*case)
    svg = render_map_svg(spec, outline=_outline(spec)) if traced else render_map_svg(spec, outline_missing=True)
    root = ET.fromstring(svg)
    labels = [b for _t, b in _label_boxes(root)]
    others = _other_label_boxes(root)
    assert len(labels) == len(spec.districts) and others
    hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    for i, a in enumerate(labels):
        for b in labels[i + 1:]:
            assert not hit(a, b), (a, b)
        for kind, b in others:
            assert not hit(a, b), (kind, a, b)


# Step 67 (S-67-Req-1, S-67-Req-2): districted seeds 1-40, each with a layout, a room count,
# a relationship and a District plan drawn from its seed (two or three Districts, named or
# left to the relationship).
_SWEEP_PLANS = (_PLAN, _SANCTUM, _SANCTUM + [{"purpose": "tomb"}], [])
_SWEEP_RELS = ("intrusion", "factional", "sequential", "abandoned_vs_active")


@functools.lru_cache(maxsize=None)
def _sweep_spec(seed):
    import random
    rng = random.Random(seed)
    return _districts_spec(rng.choice(("graph", "classic")), rng.choice((12, 16, 24, 30)),
                           rng.choice(_SWEEP_RELS), seed, rng.choice(_SWEEP_PLANS))


def _label_boxes(root):
    return [(t, _dbox(t)) for t in root.iter(_NS + "text") if t.get("class") == "district-label"]


def _legend_box(root):
    (box,) = [r for r in root.iter(_NS + "rect") if r.get("class") == "legend-box"]
    x0, y0 = float(box.get("x")), float(box.get("y"))
    return (x0, y0, x0 + float(box.get("width")), y0 + float(box.get("height")))


@pytest.mark.parametrize("seed", range(1, 41))
def test_sweep_labels_keep_apart_and_name_districts_as_the_page(seed):
    """S-67-Req-1, over districted seeds 1-40: on the traced map and on a failed trace's, no
    two District labels overlap, none meets the legend, each stays on the map, and each reads
    as the page names that District (``districtLabel``: "District <id + 1> — " and the
    Purpose as ``/api/controls`` words it)."""
    from server.app import list_controls
    words = list_controls()["words"]
    spec = _sweep_spec(seed)
    assert len(spec.districts) >= 2
    want = sorted(f"District {d.id + 1} — {words[d.purpose]}" for d in spec.districts)
    hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    for svg in (render_map_svg(spec, outline=_outline(spec)), render_map_svg(spec, outline_missing=True)):
        root = ET.fromstring(svg)
        w, h = float(root.get("width")), float(root.get("height"))
        legend = _legend_box(root)
        labels = _label_boxes(root)
        assert sorted(t.get("aria-label") for t, _b in labels) == want
        boxes = [b for _t, b in labels]
        others = _other_label_boxes(root)
        for i, a in enumerate(boxes):
            assert 0 <= a[0] and a[2] <= w and 0 <= a[1] and a[3] <= h, a
            assert not hit(a, legend), (a, legend)
            for b in boxes[i + 1:]:
                assert not hit(a, b), (a, b)
            for kind, b in others:                       # step 152: nor any other map label
                assert not hit(a, b), (kind, a, b)


@pytest.mark.parametrize("seed", range(1, 41))
def test_sweep_district_regions_never_overlap(seed):
    """S-67-Req-2, over districted seeds 1-40: no plan point is in two Districts' regions.
    Every region is traced on one grid (its edges on the cell lines), so each is filled at
    that grid's cell centres and no cell may be filled twice. Before step 67 14 of 38 such
    builds (seeds 1-2) had two regions sharing cells: two margins in a gap between rooms, a
    corridor along another District's margin, or rooms stacked on different Levels."""
    import numpy as np
    from generators.mapgeom import _fill_loops, district_regions
    from generators.mapview import district_pieces
    spec = _sweep_spec(seed)
    regions = district_regions(district_pieces(spec))
    assert sorted(regions) == sorted(d.id for d in spec.districts)
    cell = {r.cell for r in regions.values()}
    assert len(cell) == 1
    cell = cell.pop()
    pts = [p for r in regions.values() for loop in r.loops for p in loop]
    x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
    nx = int(round((max(p[0] for p in pts) - x0) / cell)) + 1
    ny = int(round((max(p[1] for p in pts) - y0) / cell)) + 1
    count = np.zeros((ny, nx), dtype=int)
    for r in regions.values():
        m = np.zeros((ny, nx), dtype=bool)
        _fill_loops(m, (x0, y0, cell), r.loops)
        assert m.any()
        count += m
    assert not (count > 1).any(), int((count > 1).sum())
    root = ET.fromstring(render_map_svg(spec, outline=_outline(spec)))
    assert sorted(_regions(root)) == sorted(regions)


def test_a_failed_trace_keeps_the_layers_and_says_so(case_p):
    """S-45-Req-3: no outline, told the trace failed: every layer that doesn't need the
    walls, a note that the outline is missing, no EQ export view and no wall rows."""
    from generators.mapview import OUTLINE_MISSING
    traced = _layers(ET.fromstring(render_map_svg(case_p, outline=_outline(case_p))))
    root = ET.fromstring(render_map_svg(case_p, outline_missing=True))
    layers = _layers(root)
    assert set(layers) == set(traced) - {"eq"} and {"districts", "races", "links", "ids"} <= set(layers)
    (note,) = [t for t in root.iter(_NS + "text") if t.get("class") == "outline-missing"]
    assert note.text == OUTLINE_MISSING
    rows = [t.text for g in root.iter(_NS + "g") if g.get("class") == "legend-row" for t in g.iter(_NS + "text")]
    assert "wall" not in rows and "ledge" not in rows and "entrance" in rows
    assert "outline-missing" not in render_map_svg(case_p)


@pytest.mark.parametrize("upper", [0, 1])
def test_a_stacked_spot_goes_to_the_upper_district(upper):
    """S-78-Req-1, S-164-Req-1: two Districts' rooms stacked on different Levels: the spot both
    cover goes to the upper room's District (what a top-down map shows), whichever id it has,
    right to its room's edge: the grid cells its edge crosses too, whose centre is outside it
    (before step 164 the lower District kept those, a gap round its edge here: its sides are
    off the 0.5 u cell lines); the lower District keeps the rest of its room."""
    from generators.mapgeom import DistrictPiece, district_regions
    sq = lambda h: ((((-h, -h), (h, -h), (h, h), (-h, h)),),)
    big, small = sq(60.0), sq(30.2)
    lower = 1 - upper
    pieces = {upper: DistrictPiece(small, (), (40.0,)), lower: DistrictPiece(big, (), (0.0,))}
    regions = district_regions(pieces)
    rim = [q for t in (-30.1, 0.0, 30.1) for q in [(t, 30.1), (t, -30.1), (30.1, t), (-30.1, t)]]
    for p in [(0.0, 0.0), (20.0, -20.0), (-25.0, 25.0)] + rim:
        assert _inside(p, regions[upper].loops) and not _inside(p, regions[lower].loops), p
    for p in [(50.0, 0.0), (0.0, -50.0), (30.6, 0.0), (0.0, -30.6)]:
        assert _inside(p, regions[lower].loops) and not _inside(p, regions[upper].loops), p


# Step 155: District builds of step 45's scan whose room labels (depth, role, id, race tag,
# type, mixed tag) covered each other most before step 155 (97444 pairs in 489 of 510 builds
# with 30 dungeon, city and wilderness builds; the first two the worst at 675 and 695 pairs).
_ROOMS_CROWDED = [("classic", 30, "intrusion", 2009, _PLAN), ("classic", 30, "factional", 2009, _PLAN),
                  ("graph", 30, "intrusion", 2001, _PLAN), ("graph", 12, "factional", 2007, _PLAN),
                  # Step 160: before it, 14 depth numbers met each other here, the most of the scan;
                  # and 5 met each other and 7 met a stair label here.
                  ("classic", 30, "factional", 2008, _PLAN), ("graph", 30, "factional", 2005, _PLAN)]
_ROOM_LAYERS = ("gates", "ids", "types", "races", "mixed")


@pytest.mark.parametrize("case", _ROOMS_CROWDED, ids=lambda c: f"{c[0]}{c[1]}-{c[2]}-{c[3]}")
@pytest.mark.parametrize("traced", [True, False])
def test_a_rooms_labels_stack_apart(case, traced):
    """S-155-Req-1, S-160-Req-1: no room label (depth, role, boss star, id, type, race tag,
    mixed tag) covers another, its own room's or any other's, two depth numbers of
    neighbouring tiny rooms included (step 160). Every one carries its room's id, every room
    keeps its id label and its depth number, and a label a tiny room shortens reads as the
    full one's last word ("+race" for a mixed tag)."""
    from generators.mapview import text_box
    spec = _districts_spec(*case)
    svg = render_map_svg(spec, outline=_outline(spec)) if traced else render_map_svg(spec, outline_missing=True)
    layers = _layers(ET.fromstring(svg))
    labels = []
    for key in _ROOM_LAYERS:
        for t in layers[key].iter(_NS + "text") if key in layers else ():
            depth = key == "gates" and t.get("font-size") == "12"     # a depth number
            labels.append((t.get("data-room"), key, t.text, depth, text_box(t.attrib, t.text)))
    hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    for i, (ra, ka, ta, _da, a) in enumerate(labels):
        for rb, kb, tb, _db, b in labels[i + 1:]:
            assert not hit(a, b), (ra, ka, ta, rb, kb, tb)
    # Nor a stair label or a drop height (step 160: a depth number moves off one too).
    others = [(t.text, text_box(t.attrib, t.text)) for key in ("stairs", "links") if key in layers
              for t in layers[key].iter(_NS + "text")]
    for rid, key, text, _d, a in labels:
        for other, b in others:
            assert not hit(a, b), (rid, key, text, other)
    rooms = {r.id: r for r in spec.rooms}
    assert sorted(rid for rid, key, *_ in labels if key == "ids") == sorted(rooms)
    assert sorted((rid, text) for rid, _k, text, depth, _b in labels if depth) ==         sorted((r.id, str(r.graph_depth)) for r in spec.rooms)
    for rid, key, text, *_ in labels:
        assert rid in rooms, (key, text)
        if key == "ids":
            assert text == rid
        if key == "types":
            assert text in (rooms[rid].semantic_type, rooms[rid].semantic_type.rsplit("_", 1)[-1]), (rid, text)
        if key == "mixed":
            assert text.startswith(("mixed: ", "+")), (rid, text)
