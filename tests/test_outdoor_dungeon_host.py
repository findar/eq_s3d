"""Step 35 task 4 (Req 5): the outdoor dungeon's host hill is sized from the plan (room
count, race) before the dungeon is laid in, and the zone grows to hold it."""

import math
from dataclasses import replace

import pytest

from generators.builder import ZoneBuilder

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer import bowl_gate
from generators import outdoor_dungeon as od
from generators.wilderness.matrix import (DEFAULT_CELL_SIZE, DEFAULT_HOST_HILL, DEFAULT_SIDES,
                                          ENTRANCE_GAP, HOST_MARGIN, HOST_SIDE_RATIO,
                                          OUTDOOR_DUNGEON_ZONE_SIZE, SCARP_FOOT, SPAWN_WALK,
                                          _SIDE_STEP, EdgeConnection, build_matrix,
                                          draw_outdoor_zone_extent, gap_cells,
                                          host_zone_size, zone_extent)


def test_default_plan_keeps_the_default_host():
    """Five human rooms fit the default hill; its zone is the least that keeps the entrance
    gap in front of it (step 42 task 2: 1800 u, grown from step 5's 1200)."""
    hill, zone = od.host_for(5, "")
    assert hill == DEFAULT_HOST_HILL
    assert zone == host_zone_size(DEFAULT_HOST_HILL) == 1800.0


@pytest.mark.parametrize("race,rooms", [("giant", 5), ("dragon", 5), ("", 30), ("ogre", 12)])
def test_host_is_stock_sized_and_inside_its_zone(race, rooms):
    """The hill region (radius + flank / 2) is the footprint plus the margin each side, at
    least 1.8 times it; the zone holds it with the default's approach and Rim (its reach
    grows the zone the same either side), in whole even cells."""
    side = od.interior_side(rooms, race)
    hill, zone = od.host_for(rooms, race)
    across = 2 * (hill.radius + hill.flank / 2)
    assert across >= max(side + 2 * HOST_MARGIN, HOST_SIDE_RATIO * side) - 1e-6
    assert (hill.relief, hill.flank) == (DEFAULT_HOST_HILL.relief, DEFAULT_HOST_HILL.flank)
    reach = hill.radius + hill.flank
    base = DEFAULT_HOST_HILL.radius + DEFAULT_HOST_HILL.flank
    assert zone / 2 - reach >= OUTDOOR_DUNGEON_ZONE_SIZE / 2 - base
    cells = zone / DEFAULT_CELL_SIZE
    assert cells == int(cells) and int(cells) % 2 == 0


def test_host_grows_with_race_and_room_count():
    assert od.host_for(5, "giant")[0].radius > od.host_for(5, "ogre")[0].radius
    assert od.host_for(12, "giant")[0].radius > od.host_for(5, "giant")[0].radius
    assert math.isclose(od.interior_side(20, "dragon") / od.interior_side(5, "dragon"), 2.0)


@pytest.mark.slow
@pytest.mark.parametrize("race,rooms,verticality,seed,zone", [
    ("", 5, "moderate", 8, 1800.0), ("troll", 8, "flat", 8, 2100.0),
    ("", 30, "flat", 4, 2700.0), ("giant", 5, "moderate", 2, 3600.0)])
def test_spawn_on_open_ground_walks_to_the_apron(tmp_path, race, rooms, verticality, seed, zone):
    """The outdoor-dungeon requirement at every host size: the Outdoor_Spawn is on open
    ground (off the hill, out past its half-relief disc) with a walkable path to the Apron:
    on the built mesh the gate walks from the Spawn through the Apron and Tunnel into the
    entrance room, and the bowl and every room pass."""
    plan = ZonePlan(name="odwalk", zone_type="outdoor_dungeon", room_count=rooms,
                    dungeon_race=race, dungeon_theme="fortress", layout="graph",
                    verticality=verticality, decor="none").validate()
    spec = plan_to_spec(plan, seed=seed)
    # ``zone`` is the host's; the zone is drawn from the plan's Size round it (step 35 task 6).
    assert od.host_for(rooms, race)[1] == zone
    drawn = draw_outdoor_zone_extent(plan.size, zone, seed)
    assert zone_extent(spec.wilderness["zone_size"]) == drawn and min(drawn) >= zone
    hill = spec.wilderness["landform"]
    sx, sy, _sz = spec.safe_point
    cx, cy = hill["centre"]
    assert math.hypot(sx - cx, sy - cy) > hill["radius"] + hill["flank"] / 2
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = bowl_gate.outdoor_dungeon_report(result.eqg_path, spec)
    assert report.passed, report.summary()
    first = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"]).room_id
    assert next(r for r in report.rooms if r.room_id == first).reachable


@pytest.mark.parametrize("race,rooms,seed", [("", 12, 4), ("giant", 12, 9), ("giant", 12, 1),
                                             ("dragon", 12, 1), ("giant", 12, 17),
                                             pytest.param("dragon", 30, 15, marks=pytest.mark.slow)])
def test_tunnel_runs_no_further_than_the_flank(race, rooms, seed):
    """Step 35 task 13: the layout is moved toward the approach side, so the Tunnel from
    the entrance room's wall to the portal runs no more than the hill's flank plus two
    terrain cells (it crossed the giant hilltop, 430-1813 u). The hill is not reshaped.
    Seed 1's giant and dragon hosts have a scarp on an east approach (step 36 task 1: its
    face built a cell past the hill's reach, and the Tunnels ran 395 and 492 u). Giant 12
    seed 17 and dragon 30 seed 15 lay out much wider across than deep, so at the first
    facing their side rooms met the round footprint short of the way in (397 and 1081 u):
    a later try that reaches it is taken."""
    plan = ZonePlan(name="odrun", zone_type="outdoor_dungeon", room_count=rooms,
                    dungeon_race=race, dungeon_theme="fortress", layout="graph",
                    verticality="moderate", decor="none").validate()
    spec = plan_to_spec(plan, seed=seed)
    e = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"])
    terrain = od.area_world(spec).terrain
    portal = terrain.origin[e.axis] + (e.portal + 0.5) * terrain.res
    hill = spec.wilderness["landform"]
    assert hill["radius"] == od.host_for(rooms, race)[0].radius
    assert (portal - e.wall) * e.outward <= hill["flank"] + 2 * terrain.res


def test_no_plan_stands_past_the_bar():
    """Step 101 (P-7-65): the approach band bounds the Apron by the bar, so no plan keeps a
    Tunnel past it. Dragon 30 seed 3's every try planned a cliff opening past it (413 u at
    best); its smallest try's Mouth runs 116 u, and stands. Giant 5 seed 21's every try's
    Tunnel, cliff opening or Mouth, ran past the bar (396 u at best), and step 101 refused
    it: another room, nearer the way in than its entrance room, held the layout back from
    the flank. Step 107 lays it out again moved across the approach, the other way, before
    refusing it: a cliff opening within the bar (363 u). Step 260 (ramps capped on their run
    between the wall planes) moved dragon 30 seed 3's floors: its plan's cliff opening now
    runs 152 u, within the bar (380 u), and stands."""
    for seed, rooms, race, kind in ((3, 30, "dragon", od.KIND_CLIFF),
                                    (21, 5, "giant", od.KIND_CLIFF)):
        spec = od.outdoor_dungeon_spec("odbar", seed, room_count=rooms, dungeon_race=race)
        world = od.area_world(spec)
        hill = next(s for s in world.sockets if s.kind == "hillside")
        e = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"])
        bar = hill.ground["landform"]["flank"] + 2 * world.terrain.res
        assert e.kind == kind
        assert od.tunnel_run(od.socket_grid(hill, world.terrain), e) <= bar
        assert len(spec.rooms) == rooms


@pytest.mark.slow
def test_retry_plans_the_nearer_tries_first(monkeypatch):
    """Step 37 task 1: giant 30 at seed 139951793 (an unpinned generate's job rng 10)
    lays out wide, and its first plan's Tunnel runs 618 u. Planning the later tries in
    turn laid out 38 layouts (80 s); the tries that reach nearer the way in go first now,
    and a short Tunnel is found after a handful."""
    calls = []
    real = od.layout_in_envelope
    monkeypatch.setattr(od, "layout_in_envelope", lambda *a, **k: calls.append(1) or real(*a, **k))
    plan = ZonePlan.from_controls({"zone_type": "outdoor_dungeon", "dungeon_race": "giant",
                                   "room_count": 30}, [])
    spec = plan_to_spec(plan, seed=139951793)
    e = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"])
    terrain = od.area_world(spec).terrain
    portal = terrain.origin[e.axis] + (e.portal + 0.5) * terrain.res
    hill = spec.wilderness["landform"]
    assert len(spec.rooms) == 30
    assert (portal - e.wall) * e.outward <= hill["flank"] + 2 * terrain.res
    assert len(calls) <= 8


@pytest.mark.parametrize("verticality,rooms,theme,seed,most", [
    ("moderate", 19, "", 481985981, 4),
    pytest.param("dramatic", 27, "lava_forge", 1019623287, 8, marks=pytest.mark.slow)])
def test_stairwells_dont_hold_the_move_back(monkeypatch, verticality, rooms, theme, seed, most):
    """Step 68 task 1 (P-9-28): the move toward the way in keeps the rooms and corridor
    legs on the footprint, not the centred layout's stairwells; the layout laid out again
    there picks its own. Held to them since step 38's landings, the first size's Tunnel ran
    past the bar and the retry planned every size and facing: the step 38 sweep's worst
    outdoor graph Draw, seed 1019623287, took 26 s before the landings and 95 s after (91
    layouts here); seed 481985981 went from 5 layouts to 36. Both plan their first try under
    the bar again, in a handful of layouts (their time, pinned machine-free)."""
    calls = []
    real = od.layout_in_envelope
    monkeypatch.setattr(od, "layout_in_envelope", lambda *a, **k: calls.append(1) or real(*a, **k))
    c = {"zone_type": "outdoor_dungeon", "room_count": rooms, "verticality": verticality,
         "layout": "graph"}
    if theme:
        c["dungeon_theme"] = theme
    plan = ZonePlan.from_controls(c, [])
    plan.name = "sweep"
    spec = plan_to_spec(plan, seed=seed, warnings=[])
    e = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"])
    terrain = od.area_world(spec).terrain
    portal = terrain.origin[e.axis] + (e.portal + 0.5) * terrain.res
    hill = spec.wilderness["landform"]
    assert len(spec.rooms) == rooms
    assert (portal - e.wall) * e.outward <= hill["flank"] + 2 * terrain.res
    assert len(calls) <= most


def test_no_tunnel_crosses_a_stairwell():
    """Step 94 task 1 (P-7-57): ``_plan_entrance_at`` held the Tunnel off rooms and corridor
    legs, not a Switchback's stairwell, which stands beside its carry leg off the leg's
    footprint. Over step 68's 600 outdoor graph Draws three Tunnels ran through one in plan,
    this Draw's through corr_6's; the stairwells are blockers now, as every other clash
    check reads them (the Slab rule for a stacked dungeon as for a room)."""
    from generators.geometry import stair_layout

    plan = ZonePlan.from_controls({"zone_type": "outdoor_dungeon", "room_count": 13,
                                   "verticality": "dramatic", "layout": "graph",
                                   "dungeon_theme": "war_city"}, [])
    plan.name = "sweep"
    spec = plan_to_spec(plan, seed=817127984, warnings=[])
    world = od.area_world(spec)
    socket = next(s for s in world.sockets if s.kind == "hillside")
    grid = od.socket_grid(socket, world.terrain)
    e = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"])
    g = od.mouth_geometry(grid, e)
    c0, c1 = grid.coord(1 - e.axis, e.cross), grid.coord(1 - e.axis, e.cross + 1)
    strips = [od._strip_rect(e.axis, e.wall, g.portal, c0, c1)]
    if e.mouth is not None:
        strips.append(od._strip_rect(e.axis, g.throat, g.portal, *e.mouth))
    low = min(e.room_floor, e.floor)
    stacked = bool((spec.layout or {}).get("levels"))
    rooms = {r.id: r for r in spec.rooms}
    wells = 0
    for c in spec.corridors:
        lay = stair_layout(c, rooms)
        if lay is None or lay.stairwell is None:
            continue
        wells += 1
        top = max(c.from_z, c.to_z) + c.height
        assert not (any(od._overlaps(s, tuple(lay.stairwell)) for s in strips)
                    and (not stacked or top + od.SLAB > low + 1e-6)), c.id
    assert wells


def test_draws_missed_early_lay_out_as_before(monkeypatch):
    """Step 37 task 1: an Envelope draw whose rooms miss the Envelope is rejected before
    its corridors (``LayoutGenerator._rooms_fit_envelope``), and the engine keeps the
    graphs it grew by the rng state. Giant 12 seed 20 rejects two draws that way; laid out
    with every draw run through and every graph grown again, the plan is the same. Seed 20
    since S-411 (the great hall grows as a hub): seed 2 rejects no draw early now, and 20 is
    the first from 2 that does. Seed 41 since S-415 (the great hall's ways grow first and it
    is drawn the biggest room): seeds 20 to 40 reject no draw early, and 41 is the first from
    20 that does. Seed 43 since the wing layers (a fortress takes a garrison, cells and a
    treasury): seed 41 rejects no draw early now, and 43 is the first from 41 that does. Seed 50
    since step 439 (wings claim grown branches): seed 43 rejects no draw early now, and 50 is the
    first from 43 that does (four)."""
    from generators.layout import LayoutGenerator
    from generators.layout_engine import GraphEngine
    plan = ZonePlan(name="odearly", zone_type="outdoor_dungeon", room_count=12,
                    dungeon_race="giant", dungeon_theme="fortress", layout="graph",
                    verticality="moderate", decor="none").validate()
    missed = []
    early = LayoutGenerator._rooms_fit_envelope
    monkeypatch.setattr(LayoutGenerator, "_rooms_fit_envelope",
                        lambda self, *a: early(self, *a) or missed.append(1) or False)
    quick = plan_to_spec(plan, seed=50).to_dict()
    assert missed
    grow = GraphEngine.generate

    def regrow(self, *a, **k):
        self._grown.clear()
        return grow(self, *a, **k)

    monkeypatch.setattr(LayoutGenerator, "_rooms_fit_envelope", lambda self, *a: True)
    monkeypatch.setattr(GraphEngine, "generate", regrow)
    assert plan_to_spec(plan, seed=50).to_dict() == quick


@pytest.mark.parametrize("race,seed", [("giant", 1), ("giant", 5), ("dragon", 6)])
def test_big_race_keeps_every_room(race, seed):
    """Seeds that dropped rooms on the default hill (giants 3 of 5, dragons 3) keep all
    five, and the spec records the hill and zone it was built on (the World key)."""
    plan = ZonePlan(name="odhost", zone_type="outdoor_dungeon", room_count=5,
                    dungeon_race=race, layout="graph").validate()
    spec = plan_to_spec(plan, seed=seed)
    assert len(spec.rooms) == 5
    hill, zone = od.host_for(5, race)
    # The zone is drawn from the plan's Size round the host's (step 35 task 6); past stock's
    # largest it stays square, never under an in-range host's at that Size (step 72 task 1).
    drawn = draw_outdoor_zone_extent(plan.size, zone, seed)
    assert zone_extent(spec.wilderness["zone_size"]) == drawn and drawn[0] == drawn[1] >= zone
    assert spec.wilderness["landform"]["radius"] == hill.radius
    assert od.area_world(spec) is getattr(spec, od.AREA_ATTR)


@pytest.mark.parametrize("race,rooms,size", [("", 5, ""), ("", 5, "small"), ("", 12, "huge"),
                                             ("giant", 5, "")])
def test_way_in_keeps_the_entrance_gap_and_the_spawn_stands_out_on_it(race, rooms, size):
    """Step 42 task 2: straight out from the way in, the level ground runs at least
    ``ENTRANCE_GAP`` (stock's outdoor dungeons' p50) to the Rim's foot, whichever side the
    approach is on, and the Spawn stands out on the approach about ``SPAWN_WALK`` from it
    (stock's p50 walk from the safe point), or at its far end when it is shorter."""
    plan = ZonePlan.from_controls({"zone_type": "outdoor_dungeon", "room_count": rooms,
                                   "dungeon_race": race, "size": size}, [])
    slope = math.tan(math.radians(40.0))
    sides = set()
    for seed in range(1, 7):
        spec = plan_to_spec(plan, seed=seed)
        e = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"])
        sides.add(e.side)
        t = od.area_world(spec).terrain
        h, res = t.heights, t.res
        line = h[:, e.cross] if e.axis == 0 else h[e.cross, :]
        k = e.portal + 2 * e.outward             # off the Apron's lip
        while 0 <= k + e.outward < len(line) and abs(line[k + e.outward] - line[k]) <= slope * res:
            k += e.outward
        gap = abs(k - e.portal) * res
        assert gap >= ENTRANCE_GAP, (seed, e.side, gap)
        portal = t.origin[e.axis] + e.portal * res
        out = (spec.safe_point[e.axis] - portal) * e.outward
        # within a cell and a half of it: the Spawn stands on a matrix cell's middle
        assert 0 < out <= gap and out >= min(SPAWN_WALK, gap) - 1.5 * 4 * res, (seed, out, gap)
    assert len(sides) > 1


#: Rim edges with no mountain behind any approach (step 66 task 2, P-7-49): every side an
#: exit, and a pinned approach whose opposite is a zoneline.
UNBACKED = [({s: "zoneline" for s in DEFAULT_SIDES}, None),
            ({"N": "river", "E": "river", "S": "zoneline", "W": "zoneline"}, None),
            ({"S": "zoneline"}, "N")]


@pytest.mark.parametrize("edges,approach", UNBACKED, ids=["zonelines", "rivers", "pinned"])
@pytest.mark.parametrize("race,rooms", [("", 5), ("", 12), ("", 30), ("giant", 5)])
def test_an_unbacked_approach_keeps_the_entrance_gap(edges, approach, race, rooms):
    """Step 66 task 2 (P-7-49): with no mountain behind it the hill stays centred (moving it
    back runs it into the exit behind), so the zone grows instead: ``host_zone_size`` on the
    Rim's edges keeps ``gap_cells`` level cells (relief under ``SCARP_FOOT``) between the
    Rim and the hill straight out along the approach, as a backed hill's zone does. On the
    backed zone the same matrix left 1 or 2 (measured on built terrain, 160-320 u from the
    way in to the Rim's ring)."""
    hill = od.host_for(rooms, race)[0]
    if approach:
        hill = replace(hill, approach=approach)
    zone = host_zone_size(hill, edges=edges)
    assert zone > host_zone_size(hill)
    ecs = [EdgeConnection(side=s, edge_type=t) for s, t in edges.items()]
    for seed in range(1, 5):
        m = build_matrix("plains", ecs, seed, zone_size=zone, landform=hill)
        lf = m.landform
        assert lf.centre == (0.0, 0.0)                   # unbacked: centred
        di, dj = _SIDE_STEP[lf.approach]
        si, sj = m.nx // 2, m.ny // 2
        level = 0
        for k in range(1, max(m.nx, m.ny)):              # in from the Rim's ring
            i = (k if di < 0 else m.nx - 1 - k) if di else si
            j = (k if dj < 0 else m.ny - 1 - k) if dj else sj
            if m.cells[i, j].relief > SCARP_FOOT:
                break
            level += 1
        assert level >= gap_cells(), (seed, lf.approach, level)


@pytest.mark.parametrize("rooms,seed", [(12, 1), (12, 3)])
def test_a_built_unbacked_zone_keeps_its_open_ground(tmp_path, rooms, seed):
    """Step 66 task 2 (P-7-49): an outdoor dungeon whose Rim is all zonelines (no mountain
    behind any approach) is sized for it (``outdoor_dungeon_spec`` passes its edges to
    ``host_zone_size``). On the host's own zone (no Size), human 12 seeds 1 and 3 left 320 u
    of open ground straight out from the way in to where the ground rises past 40 degrees,
    and 160 u to the Rim's ring, on the 2100 u backed zone; on the 2700 u unbacked zone both
    keep stock's ``ENTRANCE_GAP``, and the build passes the gate."""
    edges = {s: "zoneline" for s in DEFAULT_SIDES}
    spec = od.outdoor_dungeon_spec("odunbacked", seed, edges=edges, room_count=rooms)
    hill = od.host_for(rooms, "")[0]
    assert spec.wilderness["zone_size"] == host_zone_size(hill, edges=edges) == 2700.0
    e = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"])
    t = od.area_world(spec).terrain
    line = t.heights[:, e.cross] if e.axis == 0 else t.heights[e.cross, :]
    slope = math.tan(math.radians(40.0))
    k = e.portal + 2 * e.outward             # off the Apron's lip
    while 0 <= k + e.outward < len(line) and abs(line[k + e.outward] - line[k]) <= slope * t.res:
        k += e.outward
    assert abs(k - e.portal) * t.res >= ENTRANCE_GAP
    to_edge = (len(line) - 1 - e.portal) if e.outward > 0 else e.portal
    assert to_edge * t.res - 4 * t.res >= ENTRANCE_GAP          # less the Rim's ring cell
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = bowl_gate.outdoor_dungeon_report(result.eqg_path, spec)
    assert report.passed, report.summary()


def test_a_plan_past_the_bar_is_refused(monkeypatch):
    """Step 111 (P-7-69): no plan stands with its Tunnel past the bar. No stock plan reaches
    the refusal since step 107, so every Tunnel is made to run past it here: ``plan_dungeon``
    raises ``EntranceError`` (the pipeline then draws a fresh seed) rather than keep the
    shortest long plan."""
    from generators.wilderness.build import build_wilderness_ter, wilderness_spec

    host = wilderness_spec("hill", 0, None, landform=DEFAULT_HOST_HILL, zone_size=OUTDOOR_DUNGEON_ZONE_SIZE)
    ter = build_wilderness_ter(host, "hill", 1)
    envelope = od.host_envelope(host, ter)
    od.plan_dungeon(host, ter, envelope, "d", 1)        # plans under the bar as it stands
    monkeypatch.setattr(od, "tunnel_run", lambda grid, e: 1e6)
    with pytest.raises(od.EntranceError, match="within the bar"):
        od.plan_dungeon(host, ter, envelope, "d", 1)
