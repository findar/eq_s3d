"""Dungeon verticality task 11 (Requirement 2.1, 3.4; design "Bridges"):
Bridges.

A Bridge is a corridor between two rooms on one Level that crosses a lower
room's footprint (``CorridorSpec.bridge`` names that room). The deck runs
at the corridor's own height, over the lower room's ceiling (a stacked
layout keeps the Slab between them), and the lower room's ceiling is cut
open in a slot under the deck and a margin either side, so the void reads
from both levels; a shaft round the slot runs from the lower ceiling to the
corridor's ceiling, and the deck has low walls (rails) on both edges
(``generators.geometry.bridge_layout``).

Here: the built geometry on a hand spec (flush at both ends, the slot cut
only under the deck, rails over the step-up, nothing of the lower room
changed but its ceiling), the gate passing it and catching a deck with a
hole, the cases ``bridge_layout`` refuses, the JSON, and built bridge
dungeons over a seed sweep passing the gate first try with the room under
every Bridge reachable on foot (a fall off a deck is one-way, so the room
it lands in must be one the walk can leave).

Not checked in the 3D viewer.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json

import numpy as np
import pytest

import analyzer.traverse as T
from ai import expand
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface
from core.ter import TerFile
from generators.builder import connector_record
from generators.geometry import (AUTO_STAIRS, RAIL_COPING_W, RAIL_END_GAP, RAIL_MIN,
                                 bridge_layout, build_mesh)
from generators.layout import LayoutGenerator
from generators.pipeline import GenerationFailed, generate_validated
from generators.topology.embed import SLAB
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec

AGENT = AgentModel()

HALL_H = 60.0
DECK_Z = 80.0       # a Slab and more over the hall's ceiling
RISE = 4.0          # the deck ramps a little: b's floor is a touch higher


def bridge_spec(*, along_x=True, jog=0.0, hall_depth=200.0, hall_height=HALL_H,
                bridge="c", steps=0):
    """Rooms a and b on the upper Level either side of a lower hall c; one
    corridor a -> b along X (or Y) over c, a Bridge over it."""
    def xy(u, v):
        return (u, v) if along_x else (v, u)

    def dims(w, d):
        return dict(width=w, depth=d) if along_x else dict(width=d, depth=w)

    spec = ZoneSpec(name="bridge", zone_type="dungeon")
    a = RoomSpec("a", *xy(-250.0, 0.0), floor_z=DECK_Z, height=40.0, **dims(100, 100))
    a.role = "entrance"
    a.open_walls = ["E" if along_x else "N"]
    c = RoomSpec("c", *xy(0.0, 0.0), floor_z=0.0, height=hall_height, **dims(300, hall_depth))
    b = RoomSpec("b", *xy(250.0, jog), floor_z=DECK_Z + RISE, height=40.0, **dims(100, 100))
    b.open_walls = ["W" if along_x else "S"]
    spec.rooms = [a, c, b]
    spec.corridors = [CorridorSpec("deck", *xy(-200.0, 0.0), *xy(200.0, jog),
                                   from_z=DECK_Z, to_z=DECK_Z + RISE, width=18.0,
                                   height=15.0, steps=steps, from_room="a",
                                   to_room="b", bridge=bridge)]
    spec.safe_point = (*xy(-250.0, 0.0), DECK_Z + 5)
    return spec


def rooms_of(spec):
    return {r.id: r for r in spec.rooms}


def tris_of(spec):
    """(triangles (n, 3, 3), unit winding normals) of the built mesh."""
    mb = build_mesh(spec)
    V = np.array([(v.x, v.y, v.z) for v in mb.vertices])
    F = np.array([(p.v1, p.v2, p.v3) for p in mb.polygons])
    T3 = V[F]
    n = np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0])
    area = np.linalg.norm(n, axis=1)
    return T3, n / np.maximum(area, 1e-12)[:, None], area / 2


def _in(P, rect, eps=1e-6):
    x0, y0, x1, y1 = rect
    return ((P[:, 0] > x0 + eps) & (P[:, 0] < x1 - eps) &
            (P[:, 1] > y0 + eps) & (P[:, 1] < y1 - eps))


@pytest.mark.parametrize("along_x", [True, False])
class TestBridgeGeometry:
    def test_layout(self, along_x):
        spec = bridge_spec(along_x=along_x)
        bl = bridge_layout(spec.corridors[0], rooms_of(spec))
        assert bl is not None
        assert bl.room == "c" and bl.ends == ("wall", "wall")
        assert (bl.s0, bl.s1) == (-150.0, 150.0)       # the hall's walls
        assert bl.margin == pytest.approx(9.0)           # one half-width
        assert min(bl.z0, bl.z1) - bl.ceiling >= SLAB
        assert bl.rail >= RAIL_MIN > AGENT.max_step_up

    def test_ceiling_open_only_under_the_deck(self, along_x):
        spec = bridge_spec(along_x=along_x)
        bl = bridge_layout(spec.corridors[0], rooms_of(spec))
        T3, n, area = tris_of(spec)
        cen = T3.mean(axis=1)
        (hx0, hy0, _), (hx1, hy1, _) = spec.rooms[1].bounds
        ceil = (n[:, 2] < -0.99) & (np.abs(cen[:, 2] - HALL_H) < 1e-6)
        ceil &= _in(cen, (hx0, hy0, hx1, hy1), eps=-1e-6)
        sx0, sy0, sx1, sy1 = bl.slot
        assert not _in(cen[ceil], bl.slot).any(), "ceiling left over the slot"
        assert area[ceil].sum() == pytest.approx(
            (hx1 - hx0) * (hy1 - hy0) - (sx1 - sx0) * (sy1 - sy0))
        # Nothing else of the hall changed: every face of the same spec
        # without the Bridge is still there, but the hall's ceiling and the
        # corridor over the slot.
        plain = dataclasses.replace(spec, corridors=[
            dataclasses.replace(spec.corridors[0], bridge="")])
        T0, n0, _ = tris_of(plain)
        have = {tuple(np.round(t, 6).ravel()) for t in T3}
        for t, nn in zip(T0, n0):
            if tuple(np.round(t, 6).ravel()) in have:
                continue
            c = t.mean(axis=0)
            hall_ceiling = nn[2] < -0.99 and abs(c[2] - HALL_H) < 1e-6
            over_slot = (_in(c[None], bl.slot, eps=-1e-6)[0] and c[2] > HALL_H)
            assert hall_ceiling or over_slot, f"face {t.tolist()} changed"

    def test_deck_flush_rails_and_open_margins(self, along_x):
        spec = bridge_spec(along_x=along_x)
        bl = bridge_layout(spec.corridors[0], rooms_of(spec))
        T3, n, _ = tris_of(spec)
        ia, ic = (0, 1) if along_x else (1, 0)
        up = n[:, 2] > 0.5

        def floor_z(s, v):
            """Up-facing floor heights over the point (s along, v across)."""
            P = np.zeros(2)
            P[ia], P[ic] = s, v
            out = []
            for t in T3[up]:
                (x0, y0), (x1, y1), (x2, y2) = t[:, :2]
                d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
                l1 = ((y1 - y2) * (P[0] - x2) + (x2 - x1) * (P[1] - y2)) / d
                l2 = ((y2 - y0) * (P[0] - x2) + (x0 - x2) * (P[1] - y2)) / d
                l3 = 1 - l1 - l2
                if min(l1, l2, l3) >= -1e-9:
                    out.append(l1 * t[0, 2] + l2 * t[1, 2] + l3 * t[2, 2])
            return sorted(set(np.round(out, 6)))

        c = bl.cross
        for s in (bl.s0, bl.s1):
            for ds in (-0.5, 0.5):
                # Over the slot the deck is the only floor above the hall's.
                zs = [z for z in floor_z(s + ds, c) if z > 1.0]
                assert zs == [pytest.approx(bl.z_at(s + ds), abs=1e-6)], (s, ds, zs)
        # The margins: no floor between the deck and the shaft walls but the
        # hall's own, far below.
        for v in (c - bl.hw - bl.margin / 2, c + bl.hw + bl.margin / 2):
            assert floor_z((bl.s0 + bl.s1) / 2, v) == [0.0]
        # Rails: a low wall stands outward from each deck edge, its inner face on the edge,
        # from under the deck to the rail's top, a little short of the deck's ends.
        side = np.abs(n[:, 2]) < 1e-6
        within = np.all((T3[:, :, ia] >= bl.s0 + RAIL_END_GAP - 1e-6)
                        & (T3[:, :, ia] <= bl.s1 - RAIL_END_GAP + 1e-6), axis=1)
        for edge, out in ((c - bl.hw, -1), (c + bl.hw, 1)):
            off = (T3[:, :, ic] - edge) * out
            rail = side & within & np.all((off > -1e-6) & (off < RAIL_COPING_W * 3), axis=1)
            assert np.abs(off[rail]).min() < 1e-6, "no slit at the deck's edge"
            assert T3[rail][:, :, 2].max() == pytest.approx(
                bl.z_at(bl.s1 - RAIL_END_GAP) + bl.rail)

    def test_gate_passes_the_deck(self, along_x):
        spec = bridge_spec(along_x=along_x)
        rooms = rooms_of(spec)
        cor = spec.corridors[0]
        surf = build_walk_surface(build_mesh(spec).to_ter("bridge"), AGENT)
        assert T.bridged_rooms(cor, {"c"}, rooms, AGENT) == {"c"}
        chk = T.check_connector(surf, cor, rooms, AGENT, bridged={"c"})
        assert chk.kind == "bridge" and chk.ok, chk.reason
        assert chk.min_headroom >= AGENT.player_height
        (res,) = T.corridor_continuity(surf, spec, AGENT)
        assert res.connected, res.reason


def test_gate_catches_a_hole_in_the_deck():
    """The built deck with a stretch of its floor taken out over the hall is
    a "gap in bridge deck", in the connector walk and the gate."""
    spec = bridge_spec()
    rooms = rooms_of(spec)
    mb = build_mesh(spec)
    ter = mb.to_ter("bridge")
    V = np.array([(v.x, v.y, v.z) for v in ter.vertices])
    keep = []
    for p in ter.polygons:
        t = V[[p.v1, p.v2, p.v3]]
        nz = np.cross(t[1] - t[0], t[2] - t[0])[2]
        c = t.mean(axis=0)
        if nz > 0 and -150.0 < c[0] < 0.0 and c[2] > HALL_H:
            continue                     # the deck's first half
        keep.append(p)
    holed = TerFile(name="holed")
    holed.vertices, holed.polygons, holed.materials = ter.vertices, keep, ter.materials
    surf = build_walk_surface(holed, AGENT)
    chk = T.check_connector(surf, spec.corridors[0], rooms, AGENT, bridged={"c"})
    assert not chk.ok and chk.reason.startswith("gap in bridge deck"), chk.reason
    (res,) = T.corridor_continuity(surf, spec, AGENT)
    assert not res.connected and res.reason.startswith("gap in bridge deck"), res.reason


@pytest.mark.parametrize("kw, why", [
    (dict(bridge=""), "not a bridge"),
    (dict(bridge="a"), "its own room"),
    (dict(steps=AUTO_STAIRS), "a stair"),
    (dict(jog=10.0), "turns over the hall"),
    (dict(hall_depth=30.0), "slot doesn't fit"),
    (dict(hall_height=DECK_Z - SLAB + 1.0), "under the Slab"),
])
def test_bridge_layout_refuses(kw, why):
    spec = bridge_spec(**kw)
    assert bridge_layout(spec.corridors[0], rooms_of(spec)) is None, why


def test_connector_record_says_bridge_and_names_the_lower_room():
    (cid, rec), = connector_record(bridge_spec()).items()
    assert rec["kind"] == "bridge" and rec["over"] == "c", (cid, rec)
    (cid, rec), = connector_record(bridge_spec(bridge="")).items()
    assert rec["kind"] != "bridge" and "over" not in rec, (cid, rec)


def test_json_carries_bridge_only_when_set():
    spec = bridge_spec()
    d = spec.to_dict()
    assert d["corridors"][0]["bridge"] == "c"
    back = ZoneSpec.from_dict(json.loads(json.dumps(d)))
    assert back.corridors[0].bridge == "c"
    plain = bridge_spec(bridge="").to_dict()
    assert "bridge" not in plain["corridors"][0]


# ---------------------------------------------------------------------------
# Built bridge dungeons
# ---------------------------------------------------------------------------

#: (verticality, room count, seed): classic_eq builds the bridge_hall rule
#: grows on; about half of this sweep grows at least one Bridge.
SWEEP = [(v, n, s) for v in ("moderate", "dramatic") for n in (8, 12, 16) for s in range(6)]


def _plan(n, verticality, rule_set="classic_eq", theme=""):
    return ZonePlan(name="br", zone_type="dungeon", room_count=n, layout="graph",
                    rule_set=rule_set, dungeon_theme=theme,
                    verticality=verticality).validate()


def _bridges(spec):
    return [c.bridge for c in spec.corridors if c.bridge]


@pytest.mark.gate
@pytest.mark.slow
@pytest.mark.parametrize("v, n, seed", SWEEP, ids=[f"{v}-{n}-{s}" for v, n, s in SWEEP])
def test_bridge_dungeons_pass_the_gate_first_try(tmp_path, v, n, seed):
    """One case of the sweep (a test each, so the sweep spreads over the workers): a
    plan that grows a Bridge passes the gate on its pinned seed, every deck connected."""
    plan = _plan(n, v)
    want = _bridges(plan_to_spec(plan, seed=seed))
    if not want:
        return
    try:
        vb = generate_validated(lambda s: plan_to_spec(plan, seed=s),
                                zone_type="dungeon", zone_id=f"br{n}_{seed}_{v}",
                                seed=seed, output_dir=tmp_path, write_glb=False,
                                max_attempts=1, failure_log=None)
    except GenerationFailed as e:
        pytest.fail(f"{(v, n, seed)}: {str(e)[:300]}")
    assert _bridges(vb.spec) == want
    # A fall off a deck lands in the room under it: that room must be
    # one the walk reaches on foot from the spawn.
    reach = {r.room_id: r.reachable for r in vb.report.rooms}
    assert all(reach[h] for h in want), (v, n, seed, want)
    res = {r.corridor_id: r for r in vb.report.corridors}
    for c in vb.spec.corridors:
        if c.bridge:
            assert res[c.id].connected, (c.id, res[c.id].reason)


@pytest.mark.slow
def test_a_third_of_the_sweep_grows_a_bridge(monkeypatch):
    """The sweep above reaches Bridges: at least a third of its plans grow one (planning
    only; the builds are the per-case tests'). The plans are read until a third have
    grown one (step 88: the same check, without planning the rest), the kinds that grew
    the most a second of planning in step 88's count first; the order only sets how soon
    the scan stops.

    Each plan is laid out but its rooms are not dressed (step 95): the layout marks every
    Bridge (``LayoutGenerator._mark_bridges``), and the dressing after it (Scales, wall
    outlines, Features) never sets or clears a corridor's ``bridge``, so the count reads
    the same Bridges without the dressing that was most of each plan's time."""
    monkeypatch.setattr(expand, "_dress_rooms", lambda *a, **k: None)
    first = [("dramatic", 8), ("moderate", 16), ("dramatic", 16), ("moderate", 12)]
    scan = sorted(SWEEP, key=lambda c: (first + [(c[0], c[1])]).index((c[0], c[1])))
    assert sorted(scan) == sorted(SWEEP)
    need, grown = len(SWEEP) // 3, []
    for k, (v, n, s) in enumerate(scan):
        if _bridges(plan_to_spec(_plan(n, v), seed=s)):
            grown.append((v, n, s))
            if len(grown) >= need:
                break
    print(f"\nbridges grown in {len(grown)} of the first {k + 1}/{len(SWEEP)} builds")
    assert len(grown) >= need, grown


@pytest.mark.parametrize("n, seed", [(12, s) for s in range(6)])
def test_built_bridges_are_recorded_as_bridges(n, seed):
    spec = plan_to_spec(_plan(n, "dramatic"), seed=seed)
    rec = connector_record(spec)
    for c in spec.corridors:
        assert (rec[c.id]["kind"] == "bridge") == bool(c.bridge), c.id
        assert rec[c.id].get("over", "") == c.bridge, c.id


def _hash(spec) -> str:
    return hashlib.sha256(json.dumps(spec.to_dict(), sort_keys=True).encode()).hexdigest()


@pytest.mark.parametrize("rule_set, n, seed", [
    ("classic_eq", 12, 0), ("classic_eq", 16, 3), ("warren", 12, 1), ("warren", 16, 4),
])
def test_marking_bridges_moves_nothing_else(monkeypatch, rule_set, n, seed):
    """Job B's Bridge pass changes only the corridors it bridges (their
    ``bridge`` and, when it straightens one, its door points); a stacked
    build without a Bridge is the same with the pass or without it."""
    plan = _plan(n, "moderate", rule_set)
    with_pass = plan_to_spec(plan, seed=seed)
    monkeypatch.setattr(LayoutGenerator, "_mark_bridges", lambda *a, **k: None)
    without = plan_to_spec(plan, seed=seed)
    if not _bridges(with_pass):
        assert _hash(with_pass) == _hash(without)
        return
    d1, d0 = with_pass.to_dict(), without.to_dict()
    for c1, c0 in zip(d1.pop("corridors"), d0.pop("corridors")):
        if c1.get("bridge"):
            for k in ("from_x", "from_y", "to_x", "to_y", "bridge"):
                c1.pop(k, None)
                c0.pop(k, None)
        assert c1 == c0
    assert d1 == d0


def _doors_plan():
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 30, "verticality": "moderate",
                                   "layout": "graph", "dungeon_theme": "cave", "winding": 2}, [])
    plan.name = "doors"
    return plan


def _bridge_doors_on_one_wall(seed):
    """Seed ``seed``'s layout of :func:`_doors_plan`: assert no two doors on one wall
    clash; return the Bridges standing beside another door on one wall."""
    import itertools

    spec = plan_to_spec(_doors_plan(), seed=seed, warnings=[])
    found = []
    for r in spec.rooms:
        cs = [c for c in spec.corridors if r.id in (c.from_room, c.to_room)]
        for a, b in itertools.combinations(cs, 2):
            da, db = LayoutGenerator._door_on_wall(a, r), LayoutGenerator._door_on_wall(b, r)
            if not (da and db and da[0] == db[0] and abs(da[1] - db[1]) > 1e-6):
                continue
            assert not LayoutGenerator._doors_clash(a, b, r), (seed, r.id, a.id, b.id)
            if a.bridge or b.bridge:
                found.append((seed, r.id, a.id, b.id))
    return found


#: The layouts the door-clash sweep scans. Seed 84 joined in S-416: unraced clashes now move
#: a link instead of dropping it, so seed 5's room_0-room_3 (the sweep's only case in 1-20 on
#: master e333a689) lost its Bridge to a kept link's shaft; from 21, seed 84 is the first case.
#: Seed 21 in place of 84 since step 439 (wings claim grown branches): no layout of 1-20 or 84
#: has the case any more; from 21, seed 21 is the first (room_26: Bridge corr_1 beside corr_31).
#: Seed 39 in place of 21 since step 440 task 1 (the climax takes its District's big draw):
#: seed 21 lost the case, and from 21, seed 39 is the first (room_17: corr_9 beside corr_14).
#: Seed 21 in place of 39 since step 440 task 7 (b60d8e13: the climax grown in place, not
#: traded): seed 39 lost the case (with b60d8e13's layout_engine.py undone it holds it), none
#: of 1-20 has it, and from 21, seed 21 is the first again (room_26: Bridge corr_1 beside corr_31).
DOOR_SEEDS = tuple(range(1, 21)) + (21,)


@pytest.mark.slow
@pytest.mark.parametrize("seed", DOOR_SEEDS)
def test_straightening_keeps_off_a_door_already_on_the_wall(seed):
    """Cave graph moderate 30 rooms, seed 432395022, Winding 2 (winding-control task 4):
    straightening room_6-room_2 into a Bridge moved its door onto room_2's west wall 14 u
    from the stair to room_8's door, both 18 u wide; the overlapping openings left an open
    seam. ``_straight_cor`` judged the new route only against corridors leaving neither
    room. It now judges every corridor and keeps two doors on one wall a width and a pier
    (``U_DOOR_MARGIN``) apart. Pinned to a seed twice and moved twice (cave clumps task 3,
    vertical travel task 2), so it finds its own case now: over seeds 1-21 at least one
    layout has a Bridge and another corridor leaving one room by the same wall, and in
    every layout scanned no two doors on one wall clash (``_doors_clash``: they overlap, or
    stand closer than the pier). One layout per test, so the 20 spread over the workers
    (about 2 s each); :func:`test_the_door_sweep_finds_a_bridge_beside_a_door` asks
    that the sweep holds a case."""
    _bridge_doors_on_one_wall(seed)


@pytest.mark.slow
def test_the_door_sweep_finds_a_bridge_beside_a_door():
    """At least one layout of the door-clash sweep has a Bridge and another corridor
    leaving one room by the same wall (scanned in seed order, up to the first found)."""
    assert any(_bridge_doors_on_one_wall(seed) for seed in DOOR_SEEDS), \
        "no Bridge beside another door on one wall in the sweep"


@pytest.mark.slow
def test_a_slot_keeps_off_a_door_on_the_bridged_rooms_wall():
    """Cave graph moderate 27 rooms, Winding 2 (winding-control task 10): at seed 2071938654
    corr_8 bridged room_5 with a slot reaching its west wall, where corr_12's straight door
    runs 2 u into the room; that piece's side wall stood in the slot's Throat ("wall across
    throat"). A jittered build now makes no Bridge whose slot meets a door's in-room piece.
    Re-pinned by random placement task 1 (the offsets salt with the build's seed): at seed
    782009009 the rule refuses two Bridges, and corr_24's slot in room_22 comes within 2.5 u
    of the north wall, where corr_2 has its door. Re-pinned by random placement task 10
    (caves at any bearing; 782009009 now makes no Bridge): at seed 1001 corr_19's slot in
    room_21 comes within 2.5 u of the west wall, where corr_8 has its door. Re-pinned by random
    placement task 11 (room sizes vary): at seed 1013 corr_21's slot in room_17 reaches the west
    wall, where corr_17 has its door. Re-pinned by cave clumps task 3 (throats moved the cave's
    rooms; seed 1013 bridges nothing near a door now): at seed 1040 corr_19's slot in room_17
    comes within 2.5 u of the north wall, where corr_15 has its door. Re-pinned by S-426 (dais rooms
    drawn big before their sizes; seed 1040 bridges nothing near a door now): no slot of seeds
    1000-1199 comes nearer a door's wall than 4.5 u (1040's came 2.9 u); seed 1031 is the first
    that does, corr_18's slot in room_24 4.5 u off the south wall, where corr_17 has its door.
    Re-pinned by S-432 (the climax at the deep end, the way down on the main path; seed 1031
    bridges nothing beside a door now): no slot of seeds 1000-1033 comes nearer a door's wall
    than 6.48 u; seed 1034 is the first within 4.5 u, corr_27's slot in room_5 4.5 u off the
    east wall, where corr_25 has its door. Re-pinned by the cave's wings (den and pools, laid
    out whole): seed 1001 is the first from 1000 within 4.5 u, corr_30's slot in room_5 reaching
    the south wall, where corr_21 has its door. Seed 1010 since step 439 (wings claim grown
    branches): 1001 lost its slot by a door (its nearest, corr_17's in room_10, stays 5.21 u off
    corr_9's east wall); 1010 is the first seed from 1001 within 4.5 u, corr_17's slot in room_14
    reaching the west wall, where corr_5 has its door. Seed 1020 since caves grow fungus wings:
    1010 bridges nothing beside a door; 1020 is the first seed from 1010 within 4.5 u (1018's
    nearest stays 4.83 u off, 1019's 4.89 u), corr_13's slot in room_24 reaching the north wall,
    where corr_3 has its door."""
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 27, "verticality": "moderate",
                                   "layout": "graph", "dungeon_theme": "cave", "winding": 2}, [])
    plan.name = "slots"
    # 1031 until S-432, 1034 until the wings, 1001 until 439, 1010 until the fungus wings
    spec = plan_to_spec(plan, seed=1020, warnings=[])
    rooms = {r.id: r for r in spec.rooms}
    room_24 = rooms["room_24"]
    assert any((LayoutGenerator._door_on_wall(c, room_24) or ("",))[0] == "N" for c in spec.corridors
               if c.id == "corr_3"), "the layout moved: re-pin"
    assert any(c.id == "corr_13" and c.bridge == "room_24" for c in spec.corridors), "the layout moved: re-pin"
    checked = 0
    for cor in spec.corridors:
        bl = bridge_layout(cor, rooms) if cor.bridge else None
        if bl is None:
            continue
        hall = rooms[cor.bridge]
        (x0, y0, _), (x1, y1, _) = hall.bounds
        s = bl.slot
        for other in spec.corridors:
            at = LayoutGenerator._door_on_wall(other, hall)
            if other is cor or at is None:
                continue
            wall, c = at
            hw = other.width / 2
            p = {"W": (x0, c - hw, x0 + 2, c + hw), "E": (x1 - 2, c - hw, x1, c + hw),
                 "S": (c - hw, y0, c + hw, y0 + 2), "N": (c - hw, y1 - 2, c + hw, y1)}[wall]
            checked += 1
            assert (min(s[2], p[2]) - max(s[0], p[0]) <= 1e-6
                    or min(s[3], p[3]) - max(s[1], p[1]) <= 1e-6), (cor.id, other.id, hall.id)
    assert checked


def test_a_spring_layouts_slot_keeps_off_a_door_too():
    """District races task 10 (fortress giant + goblin warren intrusion, Graph moderate 24,
    seed 1773177717): breach corr_24 bridged room_13 with a slot reaching its east wall,
    where corr_11's door runs 2 u into the room; that piece's side wall stood in the slot
    ("wall across throat"). The rule held only for a jittered build; it holds for every
    layout now. Re-pinned at task 17 to seed 7, at step 32 task 1 (the intruder seat) to
    seed 10, and at step 120 task 1 (seats on the rooms' final sizes) to seed 62, the first
    seed from 0 where a slot meets a door without the rule: without ``_slot_meets_door``
    corr_3 bridges room_2 with a slot over corr_6's west door. (Seed 10 had no Bridge left
    on master, so it had stopped testing the rule.) Re-pinned at S-327 (the giants' rooms
    whole tiles of their 2.65 x floor; seed 62's corr_6 door moved) to seed 18, the first
    seed from 0 where a slot meets a door without the rule and a Bridge is left with it
    (seed 13 is the first without the rule, but builds no Bridge with it): without
    ``_slot_meets_door`` corr_13 bridges room_15 with a slot over corr_21's north door.
    S-393 (giant Districts' halls no longer run 3x) moved seed 18's corridors: without
    ``_slot_meets_door`` corr_12 bridges room_15 with a slot over corr_20's north door.
    Re-pinned at S-416 (a clash moves a link's doors before it drops one) to seed 60: seed 18's
    links were renumbered, and without the rule no slot of it meets a door (none did on
    master at e333a689 either); seed 60 is the first from 0 where one does and a Bridge is
    left with it: without ``_slot_meets_door`` corr_16 bridges room_12 with a slot over
    corr_24's north door. S-422 (a clashing pair moves through the corridors in its way)
    keeps one more link before them, so the same two are corr_17 and corr_25. Re-pinned at S-426
    (dais rooms drawn big before their sizes) to seed 4: seed 60 was laid anew and room_12 has no
    corr_25; seed 4 is the first from 0 where a slot meets a door without the rule and a Bridge
    is left with it: without ``_slot_meets_door`` corr_7 bridges room_1 with a slot over corr_8's
    west door. Re-pinned at S-432 (the climax at the deep end, the way down on the main path) to
    seed 23: without the rule no slot of seed 4 meets a door now; seed 23 is the first from 0
    where one does and a Bridge is left with it: without ``_slot_meets_door`` corr_21 bridges
    room_11 with a slot over corr_0's west door. S-456 (the District cut keeps its loops)
    renumbered seed 23: without the rule corr_7 bridges room_11 with a slot over corr_27's north
    door."""
    plan = ZonePlan.from_controls({
        "zone_type": "dungeon", "room_count": 24, "verticality": "moderate", "layout": "graph",
        "districts": True, "district_relationship": "intrusion",
        "district_plan": [{"purpose": "fortress", "race": "giant"},
                          {"purpose": "warren", "race": "goblin"}]}, [])
    plan.name = "slots"
    spec = plan_to_spec(plan, seed=23, warnings=[])
    rooms = {r.id: r for r in spec.rooms}
    # corr_21 at room_15 (north) until S-393; seed 18's corr_20 there until S-416; corr_24
    # until S-422; seed 60's corr_25 at room_12 (north) until S-426; seed 4's corr_8 at room_1
    # (west) until S-432; corr_0 at room_11 (west) until S-456
    assert any(c.id == "corr_27" and (LayoutGenerator._door_on_wall(c, rooms["room_11"]) or ("",))[0] == "N"
               for c in spec.corridors), "the layout moved: re-pin"
    assert any(c.bridge for c in spec.corridors), "no Bridge left: re-pin"
    for cor in spec.corridors:
        bl = bridge_layout(cor, rooms) if cor.bridge else None
        if bl is None:
            continue
        assert not LayoutGenerator._slot_meets_door(bl.slot, rooms[cor.bridge], spec.corridors,
                                                    spec.corridors.index(cor)), (cor.id, cor.bridge)


#: Plans of the sweep above whose Bridges end at a doorway (step 260): seeds 1-10.
DECK_SEEDS = [(v, n, s) for v, n in (("moderate", 12), ("dramatic", 16)) for s in range(1, 11)]


@pytest.mark.parametrize("v, n, seed", DECK_SEEDS, ids=[f"{v}-{n}-{s}" for v, n, s in DECK_SEEDS])
def test_a_deck_meets_its_rooms_floor_at_the_wall_plane(v, n, seed):
    """Step 260 (S-260-Req-1): a Bridge's leg is flat from its door point to the room's wall
    plane and slopes between the planes, as a ramp's (step 256), so at a doorway the deck
    stands on the room's floor (it stood up to 1 u off: warren graph dramatic 20, seed 8,
    corr_19); and the slope's grade is at most ``max_grade`` (that corridor, straightened off
    its U-route onto a 19 u run for an 11.6 u rise, isn't made a Bridge now)."""
    spec = plan_to_spec(_plan(n, v), seed=seed)
    rooms = {r.id: r for r in spec.rooms}
    for cor in spec.corridors:
        bl = bridge_layout(cor, rooms) if cor.bridge else None
        if bl is None:
            continue
        pa, za, pb, zb = bl.slope
        assert abs(zb - za) <= 0.5 * abs(pb - pa) + 1e-6, (cor.id, za, zb, pa, pb)
        for s, kind in zip((bl.s0, bl.s1), bl.ends):
            if kind != "door":
                continue
            room = next(r for r in (rooms[cor.from_room], rooms[cor.to_room])
                        if any(abs(w - s) < 1e-6 for w in ((r.bounds[0][0], r.bounds[1][0]) if bl.along_x
                                                         else (r.bounds[0][1], r.bounds[1][1]))))
            assert bl.z_at(s) == pytest.approx(room.floor_z, abs=0.05), (cor.id, room.id)
