"""
tests/test_corridor_clearance.py
--------------------------------
Corridors stay out of rooms, and corridor bends are walled (M2 task 14).

Two defects showed up when the walkable floor's outline was traced from built
box zones:

1. Rooms sat only half a corridor width apart, so a Z-corridor's full-width
   middle leg reached into both rooms; elevated, that leg is the ramp, so it ran
   under one room's floor and over the other's (stacked floors). Corridors that
   clipped a third room's corner, or crossed another corridor from the same
   room, did the same.
2. A bend square had a floor and ceiling but no walls, so the outer corner of
   every bend was a hole (a ledge in the outline).

`validate(check_corridors=True)` lives in `analyzer/traverse.py` and does not
look at room footprints; the clearance property below is the guard.

Stacked builds (step 7: moderate and dramatic graph dungeons put rooms on
several Levels) keep both checks, Level-aware: a corridor may pass over or
under a room on another storey when the Slab clears it all along (the gate's
rule, as Job B's ``_z_clear`` and ``analyzer.traverse.stacked_rooms``, here
judged piece by piece of the route), and a
build has at most one depth band per Level (bands split only floors that
stack in plan, so a Level standing clear of the others shares a band). A
build on one Level is judged exactly as before: one band (the flat cases pin
it).
"""

from __future__ import annotations

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from ai.expand import plan_to_spec
from generators.geometry import MeshBuilder
from generators.topology.embed import SLAB
from ai.schema import ZonePlan
from generators import mapgeom
from generators.backends import backend_for
from generators.geometry import build_mesh, _ensure_materials, feature_top_faces, tower_stairwells
from generators.layout import LayoutGenerator
from generators.routing import corridor_route, route_footprint
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec
from tests.pbt_helpers import build_settings, scaled
from tests.strategies import (
    box_zone_types, room_counts_wide, seeds, verticality_all,
)
from generators.layout import room_links

# _wall_point's inset: a corridor starts this far inside its room's wall.
DOOR_INSET = 2.0
TOUCH = 1e-6


def _plan_spec(zone_type, n, verticality, seed):
    plan = ZonePlan(name="clear", zone_type=zone_type, room_count=n, walls="built",
                    verticality=verticality, elevation=verticality != "flat")
    return plan_to_spec(plan, seed=seed)


def _room_rect(r):
    return (r.center_x - r.width / 2, r.center_y - r.depth / 2,
            r.center_x + r.width / 2, r.center_y + r.depth / 2)


def _overlap(a, b):
    """The intersection of two rects, or None when they only touch."""
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    if x1 - x0 > TOUCH and y1 - y0 > TOUCH:
        return (x0, y0, x1, y1)
    return None


def _doorway_slab(room, route, end, hw):
    """The part of `room` a corridor's footprint may cover at its doorway:
    the end leg's width across, `hw` + the inset deep from the wall
    (`route_footprint` grows each leg by `hw` past its end, and boxes a
    straight leg's small sideways offset between its two openings too)."""
    k = 0 if end == "from" else len(route.axes) - 1
    (ax, ay), (bx, by) = route.waypoints[k], route.waypoints[k + 1]
    ex, ey = route.waypoints[0 if end == "from" else -1]
    x0, y0, x1, y1 = _room_rect(room)
    depth = hw + DOOR_INSET + TOUCH
    w = hw + TOUCH
    if route.axes[k]:
        c0, c1 = min(ay, by) - w, max(ay, by) + w
        if ex >= room.center_x:
            return (x1 - depth, c0, x1, c1)
        return (x0, c0, x0 + depth, c1)
    c0, c1 = min(ax, bx) - w, max(ax, bx) + w
    if ey >= room.center_y:
        return (c0, y1 - depth, c1, y1)
    return (c0, y0, c1, y0 + depth)


def _inside(a, b):
    return (a[0] >= b[0] - TOUCH and a[1] >= b[1] - TOUCH
            and a[2] <= b[2] + TOUCH and a[3] <= b[3] + TOUCH)


def _piece_heights(cor, route):
    """The floor's (lowest, highest) z on each ``route_footprint`` rectangle:
    one per leg, then one per interior corner."""
    wps = list(route.waypoints)
    zs, _ = MeshBuilder._waypoint_zs(wps, None if route.carry < 0 else route.carry,
                                     cor.from_z, cor.to_z)
    legs = [(min(zs[k], zs[k + 1]), max(zs[k], zs[k + 1])) for k in range(len(wps) - 1)]
    return legs + [(zs[i], zs[i]) for i in range(1, len(wps) - 1)]


def _slab_clear(cor, lo, hi, room) -> bool:
    """The corridor's tube (floor to floor + height) lies wholly under the
    room's floor or over its ceiling with the Slab between."""
    return (hi + cor.height + SLAB <= room.floor_z + 1e-6
            or lo >= room.floor_z + room.height + SLAB - 1e-6)


def clearance_violations(spec):
    """Every place a corridor's floor footprint lies inside a room beyond its
    doorway, unless that piece of the corridor passes over or under the room
    with the Slab between (another storey of a stacked build):
    [(corridor id, room id, overlap rect)]."""
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for cor in spec.corridors:
        hw = cor.width / 2
        route = corridor_route(cor, rooms)
        rects = route_footprint(route, hw)
        heights = _piece_heights(cor, route)
        for r in spec.rooms:
            ends = [e for e, rid in (("from", cor.from_room), ("to", cor.to_room))
                    if rid == r.id]
            slabs = [_doorway_slab(r, route, e, hw) for e in ends]
            for rect, (lo, hi) in zip(rects, heights):
                ov = _overlap(rect, _room_rect(r))
                if ov is not None and not any(_inside(ov, s) for s in slabs):
                    if _slab_clear(cor, lo, hi, r):
                        continue
                    out.append((cor.id, r.id, tuple(round(v, 2) for v in ov)))
    return out


def _ter(spec):
    _ensure_materials(spec)
    return backend_for(spec.zone_type).build(spec, "ter_clear", 2)


def _level_count(spec) -> int:
    """The build's Levels: 1 unless its layout block names more."""
    levels = (spec.layout or {}).get("levels") or {}
    return len(set(levels.values())) or 1


def _bands_ok(spec, bands) -> bool:
    """One band on one Level; on several, at least one and at most one per
    Level."""
    n = _level_count(spec)
    return len(bands) == 1 if n == 1 else 1 <= len(bands) <= n


def _bands(spec):
    ter = _ter(spec)
    V, F = mapgeom._arrays(ter)
    tris = V[F[mapgeom.floor_faces(ter)]]
    # A Feature's up-facing sides (a block's top, a pillar's ledges, step 497) draw but aren't
    # floor: the build's own bands are read without them too (``extract_outline(spec=)``).
    tris = tris[~feature_top_faces(tris, np.ones(len(tris), bool), spec)]
    return mapgeom.depth_bands(mapgeom.FloorSet(tris), spec.safe_point[2],
                               stairwells=tower_stairwells(spec))


# The seeds the defects were found on (M2 tasks 4 and 5).
FOUND_ON = [
    ("dungeon", 12, "moderate", 1955208177),
    ("dungeon", 12, "flat", 1516796975),
    ("dungeon", 12, "moderate", 678358326),
    # Seed 7 clipped a third room's corner with a stair's stub until step 7
    # task 12; seed 9 stood in for it after task 11.
    ("dungeon", 30, "moderate", 7),
    ("dungeon", 30, "moderate", 9),
]


@settings(max_examples=scaled(25), deadline=None)
@given(s=seeds, zone_type=box_zone_types, n=room_counts_wide,
       verticality=verticality_all)
def test_corridor_floor_stays_out_of_rooms(s, zone_type, n, verticality):
    """No corridor's floor overlaps a room footprint beyond its doorway inset,
    flat or elevated: not its own two rooms, not a third room."""
    spec = _plan_spec(zone_type, n, verticality, s)
    bad = clearance_violations(spec)
    assert not bad, (f"seed={s} {zone_type} rooms={n} {verticality}: "
                     f"corridor floor inside a room: {bad[:5]}")


@pytest.mark.parametrize("zone_type,n,verticality,seed", FOUND_ON)
def test_found_on_seeds_clear_and_one_band(zone_type, n, verticality, seed):
    spec = _plan_spec(zone_type, n, verticality, seed)
    assert clearance_violations(spec) == []
    bands = _bands(spec)
    assert _bands_ok(spec, bands), (
        f"seed {seed}: {len(bands)} depth bands, {_level_count(spec)} Levels")


#: (room count, verticality, seed): the 240 dungeon builds of the clearance sweep.
CLEARANCE_SWEEP = [(n, v, s) for n in (12, 20, 30)
                   for v in ("moderate", "dramatic") for s in range(40)]


@pytest.mark.slow
@pytest.mark.parametrize("n, v, seed", CLEARANCE_SWEEP,
                         ids=[f"{n}-{v}-{s}" for n, v, s in CLEARANCE_SWEEP])
def test_no_corridor_clips_a_room_over_the_sweep(n, v, seed):
    """One case of the sweep (a test each, so it spreads over the workers): a
    stacked edge a third room blocks on every route, after its one split, is
    dropped or swapped (step 7 task 12). It used to be kept, its stub in that
    room's corner: 4 of these 240 builds, all at 30 rooms."""
    bad = clearance_violations(_plan_spec("dungeon", n, v, seed))
    assert not bad, (n, v, seed, bad[:5])


#: (rule set, room count, seed index): the 32 stacked builds, a test each (step 88).
STACKED_SWEEP = [(r, n, s) for r in ("classic_eq", "warren") for n in (15, 30) for s in range(8)]


@pytest.mark.slow
@pytest.mark.parametrize("rule_set, n, s", STACKED_SWEEP,
                         ids=[f"{r}-{n}-{s}" for r, n, s in STACKED_SWEEP])
def test_stacked_corridors_clear_each_other_on_their_final_floors(monkeypatch, rule_set, n, s):
    """Job B's last word on a stacked build: on the floors it builds, no two
    corridors clash, restored edges included (step 7 task 12). One build a test,
    so the 32 spread over the workers."""
    clashes = []
    build = LayoutGenerator._build_corridors

    def checked(self, spec, rooms, edges):
        if self._stack is not None:
            clashes.extend((a, b) for k, a in enumerate(edges) for b in edges[k + 1:]
                           if self._clash_3d(rooms, a, b))
        return build(self, spec, rooms, edges)

    monkeypatch.setattr(LayoutGenerator, "_build_corridors", checked)
    plan = ZonePlan(name="clear", zone_type="dungeon", room_count=n, layout="graph",
                    rule_set=rule_set, verticality="dramatic").validate()
    plan_to_spec(plan, seed=1000 * n + s)
    assert not clashes, (n, s, clashes)


@pytest.mark.slow
@build_settings(15)
@given(s=seeds, zone_type=box_zone_types, n=room_counts_wide,
       verticality=st.sampled_from(["moderate", "dramatic"]))
def test_elevated_box_builds_have_one_band(s, zone_type, n, verticality):
    """A box build stacks floors only by Levels: at most one depth band per
    Level (one for a build on one Level), elevated or not."""
    spec = _plan_spec(zone_type, n, verticality, s)
    bands = _bands(spec)
    assert _bands_ok(spec, bands), (
        f"seed={s} {zone_type} rooms={n} {verticality}: "
        f"{len(bands)} depth bands, {_level_count(spec)} Levels")


def _ledges(spec):
    ter = _ter(spec)
    outline = mapgeom.extract_outline(ter, spec.safe_point)
    return [p for p in outline.polylines if p.kind == "ledge"]


def test_bends_walled_on_flat_seed():
    """A flat zone whose walls are complete has no ledge in its outline; the
    open outer corner of each bend used to show up as one."""
    spec = _plan_spec("dungeon", 12, "flat", 1516796975)
    for room in spec.rooms:
        room.features = []          # a dais's edge is a real ledge; this is about bends
    led = _ledges(spec)
    assert not led, [(p.points[0], round(p.length, 1)) for p in led[:5]]


@pytest.mark.parametrize("dy", [20.0, 60.0, 200.0])
def test_bend_walls_when_jog_is_short_or_long(dy):
    """A Z-corridor whose jog is shorter than its width has two overlapping
    bend squares; their walls must not close the corridor or leave holes."""
    a = RoomSpec("a", center_x=0, center_y=0, width=200, depth=300, height=90)
    b = RoomSpec("b", center_x=320, center_y=dy, width=200, depth=300,
                 height=90)
    a.open_walls.append("E")
    b.open_walls.append("W")
    spec = ZoneSpec(name="t", zone_type="dungeon")
    spec.rooms.extend([a, b])
    spec.corridors.append(CorridorSpec(
        "c", from_x=98, from_y=0, to_x=222, to_y=dy, width=50, height=60,
        from_room="a", to_room="b"))
    spec.safe_point = (0.0, 0.0, 5.0)
    assert corridor_route(spec.corridors[0], {"a": a, "b": b}).kind == "z"
    _ensure_materials(spec)
    ter = build_mesh(spec).to_ter("t")
    outline = mapgeom.extract_outline(ter, spec.safe_point)
    assert not [p for p in outline.polylines if p.kind == "ledge"]
    # Both rooms are reachable: the walls did not seal the corridor.
    pts = np.array([q for p in outline.polylines for q in p.points])
    assert pts[:, 0].max() > 400.0


def stair_or_ramp_violations(spec, gen):
    """Corridors that break the walkable rise: a ramp steeper than run x 0.5
    (``_elevation_run``), or a planned stair (step 7, between Levels) whose
    risers exceed ``RISER_CAP`` or that is built cramped (treads stretched
    under the planned depth)."""
    from generators.geometry import RISER_CAP, is_auto_stair, stair_layout
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for c in room_links(spec):
        if is_auto_stair(c):
            sl = stair_layout(c, rooms)
            if sl is None or sl.plan.riser > RISER_CAP + 1e-6 or sl.cramped:
                out.append((c.id, "stair"))
            continue
        run = gen._elevation_run(rooms[c.from_room], rooms[c.to_room])
        if abs(c.from_z - c.to_z) > run * 0.5 + 0.01:
            out.append((c.id, "ramp"))
    return out


@pytest.mark.slow
@pytest.mark.parametrize("layout", ["classic", "graph"])
def test_tight_bands_stay_within_grade_cap(layout):
    # Seed 22, 22 dramatic rooms: zero-run Z jogs pin their rooms level, and the
    # relax clamp stalled at a conflicting-neighbours midpoint, leaving corr_0
    # 0.03 u over run * 0.5. The exact projection fallback must clear it.
    # Classic is one Level (every corridor a ramp); the graph build stacks
    # (step 7), its stairs judged by their risers.
    plan = ZonePlan(name="grade22", zone_type="dungeon", room_count=22,
                    elevation=True, verticality="dramatic", layout=layout,
                    dungeon_theme="sunken_ruin", dungeon_race="froglok")
    spec = plan_to_spec(plan, seed=22)
    gen = LayoutGenerator("dungeon")
    gen.race = "froglok"        # the run is measured at the froglok's corridor width
    gen._apply_room_scale(22)
    assert stair_or_ramp_violations(spec, gen) == []
    if layout == "classic":
        assert _level_count(spec) == 1 and all(c.steps >= 0 for c in spec.corridors)


def test_raced_clash_moves_a_door_instead_of_dropping_the_link():
    """S-413 (P-5-325): in a froglok home zone (seed 33, 12 rooms, moderate), room_7's and
    room_8's corridors left room_3 round one corner and the conflict pass dropped
    room_7-room_3. Now one of them moves its doors along the facing walls (or takes a
    detour) and both links are built, clear of every room. Since S-415 (the great hall's
    ways grow first) seed 33 grows another graph with the same clash: room_1-room_4 against
    room_4-room_6, and with the moves turned off the pass drops room_1-room_4. The froglok home's
    wing layers (drowned and crypt) moved seed 33's graph; of seeds 0-119, seed 28 is the first
    (seed 2 until the wings were laid out whole) whose pass drops a link (room_7-room_10) with the
    moves (``_shift_ways``, ``_detour_ways``) turned off and builds every link with them. Seed 34
    since step 439 (wings claim grown branches): seed 28's pass drops no link with the moves off;
    34 is the first seed from 28 whose pass drops links (room_9-room_11, room_5-room_7) with them
    off and builds every link with them."""
    plan = ZonePlan(name="m", zone_type="dungeon", dungeon_race="froglok", room_count=12,
                    verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=34)
    built = {frozenset((c.from_room, c.to_room)) for c in spec.corridors}
    assert {frozenset(("room_9", "room_11")), frozenset(("room_5", "room_7"))} <= built
    assert spec.layout["edge_fidelity"] == 1.0
    assert clearance_violations(spec) == []



@pytest.mark.parametrize("race, seed, pair", [
    ("goblin", 59, (("room_1", "room_0"), ("room_1", "room_6"))),
    ("kobold", 59, (("room_1", "room_0"), ("room_0", "room_3")))])
def test_raced_clash_moves_both_corridors_or_a_stair_round_them(race, seed, pair):
    """S-414 (P-5-326): in a raced home zone (12 rooms, moderate) a clash no single move
    cleared dropped a link. Goblin 59: room_1-room_0 met the stair room_1-room_6, and
    now the stair takes another route while room_1-room_0's doors move (both moved
    together). Kobold 59: room_1-room_0 and room_0-room_3 met stairs with no clear
    route, and now a stair goes round the corridors in its way, moving them. Every
    planned link is built, clear of every room and corridor."""
    plan = ZonePlan(name="m", zone_type="dungeon", dungeon_race=race, room_count=12,
                    verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=seed)
    built = {frozenset((c.from_room, c.to_room)) for c in spec.corridors}
    assert {frozenset(e) for e in pair} <= built
    assert spec.layout["edge_fidelity"] == 1.0
    assert clearance_violations(spec) == []


def test_unraced_clash_moves_a_stair_round_the_links_in_its_way():
    """S-416 (P-5-333): in an unraced warren (seed 3, 12 rooms, moderate), the stair
    room_7-room_3 clashed with room_6-room_3, and every other route of the stair met
    room_4-room_7's stair; the conflict pass dropped room_7-room_3. Unraced zones now take the
    moves raced ones do: the stair takes another route and the stair in its way moves too,
    and every link is built, clear of every room and corridor. Seed 111 since S-496 laid the
    warrens anew (the warren's own stone): the first from 49 where a stair goes round a link
    in its way and every link is built: the stair room_2-room_6 goes round room_2-room_5,
    which takes another route. Before it, seed 49 since warrens grow
    infested wings: seed 3 is laid anew and no stair there goes round a link; of unraced warren
    seeds 4-49 a stair goes round the links in its way in 6, 13 and 49, and 49 is the first with
    every link built: the stair room_1-room_4 clashed with room_1-room_6, and takes another
    route while room_1-room_6 and the stair room_9-room_4 move clear of it. Found by logging
    which move of ``_resolve_conflicts`` clears each clash."""
    plan = ZonePlan(name="m", zone_type="dungeon", dungeon_theme="warren", room_count=12,
                    verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=111)    # 3 until the warren's wings, 49 until S-496
    built = {frozenset((c.from_room, c.to_room)) for c in spec.corridors}
    assert {frozenset(("room_2", "room_6")), frozenset(("room_2", "room_5"))} <= built
    assert spec.layout["edge_fidelity"] == 1.0
    assert clearance_violations(spec) == []


@pytest.mark.parametrize("race, theme, seed, link", [
    ("kobold", "", 4201, ("room_2", "room_7"))])  # 51 until step 439, 385 then 1980 at 459
def test_clashing_pair_moves_through_the_corridors_in_its_way(race, theme, seed, link):
    """S-422 (P-5-334, P-5-343): a stair and a link out of one room clashed, and every
    place for the pair clear of each other met a third corridor, so the conflict pass
    dropped the link (kobold home zone 51: room_0-room_1 beside the stair out of room_1;
    unraced fortress 4: room_1-room_4 under the stair from room_1 up to room_2, which
    stands over it). Now the pair moves together and the corridors still in its way move
    clear too, and every planned link is built, clear of every room and corridor. Unraced
    fortress 319 since S-426 (dais rooms drawn big before their sizes): seed 4's rooms stand on
    one floor and its stair is gone. Of unraced fortress seeds 0-599, 319 is the first where the
    pair moves through a corridor in its way and every link is built: room_1-room_4 out of the
    room the stair room_4-room_8 (98.8 u down) leaves. A pair moves in 10 of those 600, 5 with
    every link built; none in war_city, tomb, wizard_lair, warren or temple seeds 1-60. Unraced
    fortress 572 since S-432 (the climax at the deep end, the way down on the main path): seed
    319's pair no longer moves through a corridor. Of unraced fortress seeds 0-699 a pair moves
    through one in 6 (178, 277, 432, 466, 572, 662), 2 with every link built, 572 the first:
    room_1-room_4 out of the room the stair room_1-room_2 (95.8 u up) leaves, moved with it
    through room_1-room_0. Unraced fortress 173 since the fortress's wing (garrison) was laid
    out whole: seed 572's pair no longer moves. Of unraced fortress seeds 0-699 a pair moves
    through a corridor in 16, 10 with every link built, 173 the first: room_1-room_3 out of the
    room the stair room_1-room_2 (97.8 u up) leaves. Kobold seed 385 since step 439 (wings
    claim grown branches): seed 51's pair no longer moves through a corridor and it drops a link;
    385 is the first kobold seed from 51 where a stair and a link out of one room (room_3-room_6,
    room_3-room_8) move through a corridor in their way and every link is built (110, 238 and 364
    move two stairs; 250 and 281 drop a link). Unraced fortress 301 since step 439: seed 173's one
    clash (the stair room_3-room_6 against room_6-room_8) is cleared by ``_reroute_stair`` and no
    pair moves through a corridor. Of unraced fortress seeds 174-773 a pair moves through one in 6
    (280, 301, 394, 432, 594, 664), 2 with every link built, 301 the first: room_0-room_1 and the
    stair room_1-room_4 (96.0 u down) out of room_1, moved together through the stair
    room_1-room_3. Kobold seed 1980 since step 459 (themes set their hall length): seed 385's
    pair no longer moves and it drops a link; of kobold seeds 386-1980 a stair and a link out of
    one room move through a corridor in 4, 1980 the first with every link built (1135, 1322 and
    1933 drop a link): room_5-room_3 and the stair room_3-room_6 (92.0 u up) out of room_3,
    moved together through room_5-room_9. The unraced fortress case went at step 459: with its
    shorter halls no fortress seed in 302-4501 moves a pair (the conflict pass clears every
    clash by rerouting a stair, or none arises), so seed 301 no longer tested the move. Kobold seed
    4201 since step 459 (rooms adjoin): seed 1980's pair no longer moves; of kobold seeds
    1981-4201 with every link built, 4201 is the first where a stair and a link out of one room
    move through a corridor (others move two links or two stairs, or two links not out of one
    room): room_2-room_7 and the stair room_2-room_6 (92.0 u down) out of room_2, moved together
    through room_7-room_11. Found by logging which move of ``_resolve_conflicts``
    clears each clash."""
    plan = ZonePlan(name="m", zone_type="dungeon", dungeon_race=race, dungeon_theme=theme,
                    room_count=12, verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=seed)
    built = {frozenset((c.from_room, c.to_room)) for c in spec.corridors}
    assert frozenset(link) in built
    assert spec.layout["edge_fidelity"] == 1.0
    assert clearance_violations(spec) == []
