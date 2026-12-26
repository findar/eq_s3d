"""Hidden walls (step 329, the S-325 design): a panel in a corridor's doorway, in the room's wall
texture, that a player walks through (``CorridorSpec.hidden``, ``geometry.add_hidden_wall``,
``layout._place_hidden_walls``)."""

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.rof2check import _check_collision_policy
from analyzer.traverse import AgentModel, shell_report
from core.ter import FLAG_PASSABLE
from generators import layout as L
from generators.builder import ZoneBuilder
from generators.geometry import HIDDEN_DEPTH, build_mesh, hidden_door, hidden_ends
from generators.edits import solvable
from generators.pipeline import judge_walk
from generators.zone_spec import CorridorSpec, GateSpec, HiddenWall, RoomSpec, ZoneSpec
from generators.layout import room_links


def _pair(end: str = "to", way: str = "both", drop: float = 0.0):
    """Rooms ``a`` (the entrance) and ``b`` side by side, joined by ``corr_0`` with a hidden
    wall at its ``end``."""
    a = RoomSpec("a", 50.0, 50.0, width=100.0, depth=100.0, height=60.0, floor_z=0.0)
    b = RoomSpec("b", 210.0, 50.0, width=100.0, depth=100.0, height=60.0, floor_z=0.0)
    a.role, b.role = "entrance", "deadend"
    a.open_walls, b.open_walls = ["E"], ["W"]
    cor = CorridorSpec("corr_0", 100.0, 50.0, 160.0, 50.0, to_z=drop, width=14.0, height=20.0,
                       from_room="a", to_room="b", drop=drop,
                       hidden=HiddenWall(end=end, way=way, place="drop" if drop else "secret"))
    spec = ZoneSpec(name="hidden", zone_type="dungeon", rooms=[a, b], corridors=[cor])
    spec.safe_point = (50.0, 50.0, 5.0)
    return spec


def _panel(ter):
    mats = {m.index: m.name for m in ter.materials}
    return [p for p in ter.polygons if mats[p.material].startswith("hidden_")]


def test_hidden_written_only_when_set():
    spec = _pair()
    doc = spec.to_dict()
    assert doc["corridors"][0]["hidden"] == {"end": "to", "way": "both", "place": "secret"}
    assert ZoneSpec.from_dict(doc).corridors[0].hidden == spec.corridors[0].hidden
    spec.corridors[0].hidden = None
    assert "hidden" not in spec.to_dict()["corridors"][0]


def test_the_panel_fills_the_doorway_in_the_walls_texture():
    """Two planes HIDDEN_DEPTH apart: one in b's west wall facing b, the doorway's size, one in
    the corridor facing down it; every face passable, in ``hidden_<b's wall>``."""
    spec = _pair()
    room, side, c0, c1, floor, top = hidden_door(spec.corridors[0], spec)
    assert (room.id, side, c0, c1, floor, top) == ("b", "W", 43.0, 57.0, 0.0, 20.0)
    ter = build_mesh(spec).to_ter("hidden")
    panel = _panel(ter)
    assert len(panel) == 4 and all(p.flags & FLAG_PASSABLE for p in panel)
    assert {m.name for m in ter.materials if m.name.startswith("hidden_")} == {"hidden_" + room.wall_material}
    xs = sorted({round(ter.vertices[i].x, 6) for p in panel for i in (p.v1, p.v2, p.v3)})
    assert xs == [160.0 - HIDDEN_DEPTH, 160.0]
    front = [p for p in panel if ter.vertices[p.v1].x == 160.0]
    assert all(ter.vertices[i].nx == 1.0 for p in front for i in (p.v1, p.v2, p.v3))   # faces b
    ys = [ter.vertices[i].y for p in front for i in (p.v1, p.v2, p.v3)]
    zs = [ter.vertices[i].z for p in front for i in (p.v1, p.v2, p.v3)]
    assert (min(ys), max(ys), min(zs), max(zs)) == (43.0, 57.0, 0.0, 20.0)
    assert _check_collision_policy(ter).passed


@pytest.mark.parametrize("way", ["both", "one_way"])
def test_the_walk_gate_walks_through_a_panel(way):
    """The flood and corridor continuity pass through the panel (b reached, corr_0
    connected), a one-way one's solid far face too (step 340: the room graph holds its way);
    the same panel made a plain solid wall shuts b off, so it does fill the doorway."""
    agent = AgentModel()
    spec = _pair(way=way)
    ter = build_mesh(spec).to_ter("hidden")
    shell = shell_report(ter, spec, agent, True)
    assert all(r.reachable for r in shell.rooms)
    assert all(c.connected for c in shell.corridors)
    wall = next(i for i, m in enumerate(ter.materials) if m.name == spec.rooms[1].wall_material)
    for p in _panel(ter):
        p.flags &= ~FLAG_PASSABLE
        p.material = wall
    rooms = {r.room_id: r for r in shell_report(ter, spec, agent).rooms}
    assert rooms["a"].reachable and not rooms["b"].reachable


def test_none_places_no_panel_and_keeps_the_spec():
    """The control at ``none`` (the default) draws nothing: the spec is the one it was."""
    gen = L.LayoutGenerator("dungeon", seed=4, engine="graph")
    assert gen.hidden_walls == "none"
    spec = gen.generate("t", room_count=12)
    assert not any(c.hidden for c in spec.corridors)


@pytest.mark.parametrize("seed", [6, 10, 11])
def test_a_panel_is_never_the_only_way(seed):
    """At ``many`` on graph 12-room layouts: every panel is on an eligible corridor at the end
    its place names, no entrance corridor holds one, and with every panel's corridor taken
    out every room but the secret rooms still reaches and is reached from the entrance."""
    gen = L.LayoutGenerator("dungeon", seed=seed, engine="graph")
    gen.hidden_walls = "many"
    spec = gen.generate("t", room_count=12)
    rooms = spec.rooms
    entrance = next(i for i, r in enumerate(rooms) if r.role == "entrance")
    cands = {cid: (place, end, secret) for place, cid, end, secret in
             L.hidden_candidates(spec, rooms, entrance)}
    hidden = {c.id: c.hidden for c in spec.corridors if c.hidden is not None}
    assert hidden, "no panel placed: the case proves nothing"
    behind = set()
    for cid, h in hidden.items():
        place, end, secret = cands[cid]
        assert h.place == place
        if h.way == "both":
            assert h.end == end
        else:                           # one way: drawn from the room nearer the entrance
            assert place in L.ONE_WAY_PLACES
        if secret:
            behind.add(secret)
    assert L.hidden_ways(spec, rooms, entrance, {k: (h.end, h.way) for k, h in hidden.items()}, behind)
    assert not L.hidden_ways(spec, rooms, entrance, {k: (h.end, h.way) for k, h in hidden.items()},
                             set()) or not behind


# ---------------------------------------------------------------------------
# One way (task 2, the S-325 design section 4)
# ---------------------------------------------------------------------------

def _planes(ter):
    """A panel's faces by plane: x -> (passable, facing +x) of each face there."""
    out = {}
    for p in _panel(ter):
        x = round(ter.vertices[p.v1].x, 6)
        out.setdefault(x, set()).add((bool(p.flags & FLAG_PASSABLE), ter.vertices[p.v1].nx > 0))
    return out


def test_a_one_way_panel_is_the_wall_from_both_sides_and_solid_once_through():
    """Step 340 (the user: "a one way wall usually looks like a solid wall once you pass
    through"): walked a -> b into b, the slab's two planes both drawn in b's wall: the one
    facing the corridor (the way in) passable, the one facing b (the far face) solid."""
    ter = build_mesh(_pair(way="one_way")).to_ter("hidden")
    assert _planes(ter) == {160.0 - HIDDEN_DEPTH: {(True, False)}, 160.0: {(False, True)}}
    assert _check_collision_policy(ter).passed
    # Its end at a (walked b -> a, into a): the plane facing the corridor passable, a's solid.
    ter = build_mesh(_pair(end="from", way="one_way")).to_ter("hidden")
    assert _planes(ter) == {100.0: {(False, False)}, 100.0 + HIDDEN_DEPTH: {(True, True)}}
    # Two ways: both planes passable.
    assert _planes(build_mesh(_pair()).to_ter("hidden")) == {
        160.0 - HIDDEN_DEPTH: {(True, False)}, 160.0: {(True, True)}}


@pytest.mark.parametrize("way", ["both", "one_way"])
def test_a_back_door_is_disguised_at_both_ends(way):
    """Step 340 (the user: "if it's a backdoor into the room it should be disguised on both
    ends of the corridor"): a shortcut's panel fills a's door and b's. One way a -> b (``end``
    b): through a's door from a, through b's from the corridor; solid behind each."""
    from generators.eqmap import build_map_file, world_to_map
    from generators.geometry import hidden_ends, hidden_records
    spec = _pair(way=way)
    spec.corridors[0].hidden.place = "shortcut"
    assert hidden_ends(spec.corridors[0]) == ("from", "to")
    ter = build_mesh(spec).to_ter("hidden")
    planes = _planes(ter)
    if way == "both":
        assert planes == {100.0: {(True, False)}, 100.0 + HIDDEN_DEPTH: {(True, True)},
                          160.0 - HIDDEN_DEPTH: {(True, False)}, 160.0: {(True, True)}}
    else:
        assert planes == {100.0: {(True, False)}, 100.0 + HIDDEN_DEPTH: {(False, True)},
                          160.0 - HIDDEN_DEPTH: {(True, False)}, 160.0: {(False, True)}}
    recs = hidden_records(spec)
    assert [(r["room"], r["end"]) for r in recs] == [("a", "from"), ("b", "to")]
    if way == "one_way":
        assert all((r["from"], r["to"]) == ("a", "b") for r in recs)
    outline = _traced(spec)
    lines = {((ln.x1, ln.y1), (ln.x2, ln.y2)) for layer in build_map_file(outline, spec, "h").layers
             for ln in layer.lines}
    for x in (100.0, 160.0):
        ends = [world_to_map(x, 43.0, 0.0)[:2], world_to_map(x, 57.0, 0.0)[:2]]
        assert tuple(ends) in lines or tuple(ends[::-1]) in lines
    # A secret room's panel stays at its one end.
    spec.corridors[0].hidden.place = "secret"
    assert len(hidden_records(spec)) == 1


def test_a_one_way_panel_over_a_drop_stands_in_its_upper_end_both_ways():
    """Kind 1: a drops 20 u into b; the panel fills a's door (the drop's upper end), drawn
    both ways, and the gate still walks a -> b one way only."""
    spec = _pair(end="from", way="one_way", drop=20.0)
    room, side, *_ = hidden_door(spec.corridors[0], spec)
    assert (room.id, side) == ("a", "E")
    ter = build_mesh(spec).to_ter("hidden")
    panel = _panel(ter)
    assert len(panel) == 4
    assert {round(ter.vertices[i].x, 6) for p in panel for i in (p.v1, p.v2, p.v3)} == {100.0, 100.0 + HIDDEN_DEPTH}
    rooms = {r.room_id: r for r in shell_report(ter, spec, AgentModel()).rooms}
    assert rooms["a"].reachable and rooms["b"].reachable is False      # dropped into, trapped
    assert rooms["b"].reason.startswith("trapped")


def test_gate_oneway_takes_a_one_way_panel():
    """``panel_arc``: found from the corridor's other room into its end's; a drop wins."""
    spec = _pair(end="to", way="one_way")
    assert L.panel_arc(spec.corridors[0], 0, 1) == (0, 1)
    assert L.panel_arc(spec.to_dict()["corridors"][0], 0, 1) == (0, 1)
    assert L.gate_oneway([(0, 1)], [0.0], [0.0, 0.0], [(1, 0)]) == {0: (1, 0)}
    assert L.gate_oneway([(0, 1)], [12.0], [0.0, 0.0], [(1, 0)]) == {0: (0, 1)}
    assert L.panel_arc(_pair().corridors[0], 0, 1) is None


def test_solvable_refuses_a_key_fetched_only_through_a_wall_seen_from_the_wrong_side():
    """e and k joined twice: corr_0 a one-way panel drawn from e's side (seen as wall from
    e), corr_1 locked with its key in k. With the panel two-way the key is walked to; one way,
    from e the player sees only wall and a locked door."""
    e = RoomSpec("e", 50.0, 50.0, width=100.0, depth=100.0, height=60.0)
    k = RoomSpec("k", 210.0, 50.0, width=100.0, depth=100.0, height=60.0)
    e.role = "entrance"
    cors = [CorridorSpec("corr_0", 100.0, 30.0, 160.0, 30.0, from_room="e", to_room="k",
                         hidden=HiddenWall(end="from", way="one_way", place="shortcut")),
            CorridorSpec("corr_1", 100.0, 70.0, 160.0, 70.0, from_room="e", to_room="k")]
    gate = GateSpec("gate_0", "corr_1", 100.0, 70.0, 0.0, "k", 210.0, 50.0, 0.0)
    spec = ZoneSpec(name="g", zone_type="dungeon", rooms=[e, k], corridors=cors, gates=[gate])
    assert not solvable(spec.to_dict())
    cors[0].hidden.way = "both"
    assert solvable(spec.to_dict())


@pytest.mark.parametrize("seed,raced", [(10, False), (17, False), (2003, True), (2012, True)])
def test_every_one_way_panel_has_a_way_back(seed, raced):
    """At ``many``: each one-way panel's corridor taken out of the graph the player finds
    (``hidden_ways``' graph, the other panels as placed), whoever went through it still walks
    back: its ``to`` room reaches its ``from`` room. Never a trap."""
    from collections import deque
    from generators.districts import INTRUSION
    gen = L.LayoutGenerator("dungeon", seed=seed, engine="graph")
    gen.hidden_walls = "many"
    kw = dict(districts=True, district_plan=[{"purpose": "fortress", "race": "giant"},
                                              {"purpose": "warren", "race": "goblin"}],
              district_relationship=INTRUSION, elevation=True) if raced else {}
    spec = gen.generate("t", room_count=12, **kw)
    rooms = spec.rooms
    index = {r.id: i for i, r in enumerate(rooms)}
    by = {r.id: r for r in rooms}
    ones = []
    for c in spec.corridors:
        if c.hidden is None or c.hidden.way != "one_way":
            continue
        mine = c.to_room if c.hidden.end == "to" else c.from_room
        other = c.from_room if mine == c.to_room else c.to_room
        if c.drop:                                   # walked down, as the drop is
            lo = c.to_room if by[c.from_room].floor_z >= by[c.to_room].floor_z else c.from_room
            ones.append({"corridor": c.id, "from": other if lo == mine else mine, "to": lo})
        else:                                        # found from the other side
            ones.append({"corridor": c.id, "from": other, "to": mine})
    assert ones, "no one-way panel placed: the case proves nothing"
    for rec in ones:
        fwd = {}
        for c in room_links(spec):
            i, j = index[c.from_room], index[c.to_room]
            if c.id == rec["corridor"]:
                continue
            if c.hidden is not None:
                if c.hidden.way != "one_way" or c.drop:
                    continue
                arcs = [(i, j) if c.hidden.end == "to" else (j, i)]
            elif c.drop:
                arcs = [L.drop_arc(c.drop, i, j, rooms[i].floor_z, rooms[j].floor_z)]
            else:
                arcs = [(i, j), (j, i)]
            for u, v in arcs:
                fwd.setdefault(u, []).append(v)
        start, goal = index[rec["to"]], index[rec["from"]]
        seen, q = {start}, deque([start])
        while q:
            for v in fwd.get(q.popleft(), ()):
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        assert goal in seen, rec


# ---------------------------------------------------------------------------
# Maps, sidecar and words (task 3, the S-325 design section 5)
# ---------------------------------------------------------------------------

def _traced(spec):
    from generators.mapgeom import extract_outline
    ter = build_mesh(spec).to_ter("hidden")
    return extract_outline(ter, spec.safe_point, spec=spec)


def test_the_in_game_map_draws_the_wall_across_a_panel():
    """The EQ map keeps the secret: a line on b's west wall plane from y 43 to 57 at the
    doorway's floor, in its band's wall colour; with no panel there is none."""
    from generators.eqmap import build_map_file, world_to_map
    spec = _pair()

    def across(mf):
        want = {world_to_map(160.0, 43.0, 0.0), world_to_map(160.0, 57.0, 0.0)}
        return [ln for layer in mf.layers for ln in layer.lines
                if {(ln.x1, ln.y1, ln.z1), (ln.x2, ln.y2, ln.z2)} == want]
    outline = _traced(spec)
    (line,) = across(build_map_file(outline, spec, "hidden"))
    walls = {(ln.r, ln.g, ln.b) for layer in build_map_file(outline, spec, "hidden").layers
             for ln in layer.lines}
    assert len(walls) == 1 and (line.r, line.g, line.b) in walls
    spec.corridors[0].hidden = None
    assert not across(build_map_file(outline, spec, "hidden"))


def test_the_map_view_has_a_hidden_walls_layer():
    """A dashed line across the doorway, titled by its corridor; a one-way one an arrow."""
    import xml.etree.ElementTree as ET
    from generators.mapview import _ONE_WAY_STROKE, MAP_LAYERS, render_map_svg
    assert ("hidden", "Hidden walls", True) in MAP_LAYERS
    ns = "{http://www.w3.org/2000/svg}"
    for way, arrows in (("both", 0), ("one_way", 1)):
        spec = _pair(way=way)
        root = ET.fromstring(render_map_svg(spec, outline=_traced(spec)))
        (layer,) = [g for g in root.iter(ns + "g") if g.get("data-layer") == "hidden" and g.get("class") == "map-layer"]
        assert layer.get("data-default") == "1"
        lines = [e for e in layer.iter(ns + "line") if e.get("class") == "hidden-wall"]
        assert len(lines) == 1 and "corr_0" in lines[0].find(ns + "title").text
        arrow = [e for e in layer.iter(ns + "polygon") if e.get("class") == "hidden-way"]
        assert len(arrow) == arrows
        # Step 340: a one-way one in its own colour and legend row, its arrow pointing a -> b
        # (b lies east of the wall, so the tip is right of the line).
        one = way == "one_way"
        assert (lines[0].get("stroke") == _ONE_WAY_STROKE) == one
        rows = [t.text for t in root.iter(ns + "text") if t.text and "hidden wall" in t.text]
        assert any(r.startswith("one-way hidden wall") for r in rows) == one
        if one:
            tip_x = float(arrow[0].get("points").split()[0].split(",")[0])
            assert tip_x > float(lines[0].get("x1"))


def test_the_sidecar_lists_the_panels(tmp_path):
    """``hidden_walls`` in the sidecar is ``hidden_records``: one per panel, its doorway's
    rectangle, a secret room's an advisory ``hidden`` gate; a zone with none has no key."""
    import json
    from generators.builder import ZoneBuilder
    from generators.geometry import hidden_records
    spec = _pair()
    recs = hidden_records(spec)
    assert recs == [{"corridor": "corr_0", "room": "b", "end": "to", "way": "both", "place": "secret",
                     "rect": [160.0, 43.0, 0.0, 160.0, 57.0, 20.0], "gate": "hidden", "behind": ["a"]}]
    res = ZoneBuilder(spec).build(tmp_path / "a", write_glb=False)
    assert json.loads(res.sidecar_path.read_text())["hidden_walls"] == recs
    one = hidden_records(_pair(way="one_way"))[0]
    assert (one["from"], one["to"]) == ("a", "b")
    spec.corridors[0].hidden = None
    res = ZoneBuilder(spec).build(tmp_path / "b", write_glb=False)
    assert "hidden_walls" not in json.loads(res.sidecar_path.read_text())


@pytest.mark.parametrize("level", ["none", "few", "many"])
def test_the_plan_leaves_out_no_hidden_walls(level):
    from ai.schema import ZonePlan
    plan = ZonePlan(hidden_walls=level).validate()
    assert ("hidden_walls" in plan.to_dict()) == (level != "none")


def test_the_control_reaches_the_layout_and_the_server_checks_it():
    from fastapi import HTTPException
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from server.app import _require_layout
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 12, "layout": "graph",
                                   "hidden_walls": "many"}, [])
    spec = plan_to_spec(plan, seed=6, warnings=[])
    assert any(c.hidden for c in spec.corridors)
    with pytest.raises(ValueError):
        ZonePlan(hidden_walls="lots").validate()
    c = {"hidden_walls": " Few "}
    _require_layout(c, "dungeon")
    assert c["hidden_walls"] == "few"
    for bad, zone in (({"hidden_walls": "lots"}, "dungeon"), ({"hidden_walls": "few"}, "wilderness")):
        with pytest.raises(HTTPException):
            _require_layout(bad, zone)


def test_a_zone_line_is_never_behind_a_hidden_wall():
    from generators.layout import unhide_zonelines
    from generators.zone_spec import RegionSpec
    spec = _pair()
    spec.regions.append(RegionSpec("zoneline_0", "zoneline", 50.0, 50.0, 5.0))   # in a
    assert unhide_zonelines(spec) == ["corr_0"] and spec.corridors[0].hidden is None


def test_a_kept_shell_does_not_hide_a_panel_that_ships_as_a_plain_wall(tmp_path):
    """The decor stage's shell stands in for the gate's walk only when the scene ships its mesh,
    materials too: a one-way panel whose scene lost its name is a wall nobody walks through."""
    spec = plan_to_spec(ZonePlan(name="hidden_shell", room_count=10, dungeon_theme="wizard_lair",
                                 topology="looped", hidden_walls="many", decor="sparse"), seed=20)
    assert any(c.hidden and c.hidden.way == "one_way" for c in spec.corridors)
    r = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = judge_walk(r, spec)
    assert report.passed and report.corridors_passed
    assert report.shell is r.shell, "the kept shell wasn't used: the case proves nothing"

    names = [m.name for m in r.scene.world.materials]
    material = r.scene.world.mesh.material
    for i, name in enumerate(names):
        if name.startswith("hidden_"):
            material[material == i] = names.index(name[len("hidden_"):])
    report = judge_walk(r, spec)
    assert not (report.passed and report.corridors_passed)


@pytest.mark.parametrize("fields, seed", [(dict(), 7), (dict(dungeon_theme="corrupted_sanctum"), 4),
                                          (dict(dungeon_theme="temple"), 1)],
                         ids=["no_theme", "corrupted_sanctum", "temple"])
def test_a_hidden_doorway_gets_no_frame_and_no_threshold(fields, seed):
    """S-325, S-494: from the room a hidden wall's doorway reads as unbroken wall, so no stone
    frame outlines it and, with no frame there, no threshold is laid in front of it."""
    plan = ZonePlan(zone_type="dungeon", room_count=12, layout="graph", hidden_walls="many", **fields).validate()
    spec = plan_to_spec(plan, seed=seed)
    mb = build_mesh(spec)
    hidden = {(cor.id, end) for cor in spec.corridors for end in hidden_ends(cor)}
    assert hidden and mb.ctx.reveals, "the case has hidden doorways and framed ones"
    assert not hidden & set(mb.ctx.reveals), sorted(hidden & set(mb.ctx.reveals))

