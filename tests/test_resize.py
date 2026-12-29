"""
tests/test_resize.py
--------------------
The resize ops (zone-generator-edits Req 2.7, task 7): ``generators.resize.resize_room`` and
``apply_edits``' resize rows.

On task 2's four specs, every room and op: the triangles of every room and corridor outside the
Affected_Set are unchanged (umbrella 19.2), compared element by element (the polygons each
``MeshBuilder.add_room``/``add_corridor`` call adds, sorted, by material name). A clamped resize
notes the size asked for and applied (19.4); one nothing fits is rejected and the input is
unchanged. And a resized build of each zone type resize takes passes the pipeline's gate.
"""

from __future__ import annotations

import copy
import functools
import hashlib
import json
import math

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import geometry as geo
from generators.builder import ZoneBuilder, assign_texel_densities
from generators.edits import FULL, apply_edits
from generators.resize import _note, fit, redress, resize_room
from generators.routing import corridor_route
from generators.zone_spec import ZoneSpec

#: Task 2's specs: label -> (ZonePlan fields, seed).
PLANS = {
    "graph16_s2": (dict(zone_type="dungeon", room_count=16, layout="graph"), 2),
    "graph12_dramatic_s7": (dict(zone_type="dungeon", room_count=12, layout="graph",
                                 verticality="dramatic"), 7),
    "tomb_s4": (dict(zone_type="dungeon", dungeon_theme="tomb"), 4),
    "classic8_s3": (dict(zone_type="dungeon", room_count=8, layout="classic"), 3),
    "city_s5": (dict(zone_type="city"), 5),
    # A widen a ramp clamps (S-432, the climax in the deepest room and descents on the main path:
    # no room of graph16 seed 2 does now, nor of seeds 3-9; seed 10 is the first from 2 with one).
    "graph16_s10": (dict(zone_type="dungeon", room_count=16, layout="graph"), 10),
    # A junction a narrow moves (S-440, a climax trades draws with its District's biggest room
    # before placement: no corridor of graph16 seed 2 crosses another now, nor of seeds 3-48;
    # seed 49 is the first from 2 whose narrow moves a junction).
    "graph16_s49": (dict(zone_type="dungeon", room_count=16, layout="graph"), 49),
}

#: Task 2's factors, as decision 7's ``by``: x1.25, x0.75, x1.3, x0.7.
OPS = {"widen_room": 0.25, "narrow_room": 0.25, "taller_room": 0.3, "lower_room": 0.3}


@functools.lru_cache(maxsize=None)
def _doc(label: str) -> dict:
    """The saved spec of ``label`` (shared: every test checks it is left unchanged)."""
    fields, seed = PLANS[label]
    spec = plan_to_spec(ZonePlan(name=f"rs_{label}", **fields).validate(), seed=seed)
    return json.loads(json.dumps({**spec.to_dict(), "decor_layers": []}))


def _spec(doc: dict) -> ZoneSpec:
    return ZoneSpec.from_dict(json.loads(json.dumps({k: v for k, v in doc.items()
                                                     if k != "decor_layers"})))


def _parts(doc: dict) -> dict:
    """The builder's geometry stage, split per element: ``R:<id>`` / ``C:<id>`` -> a hash of
    its sorted triangles (positions, UVs, flags, material name)."""
    spec = _spec(doc)
    spans = []
    add_room, add_corridor = geo.MeshBuilder.add_room, geo.MeshBuilder.add_corridor

    def room(self, r, *a, **k):
        s = len(self.polygons)
        add_room(self, r, *a, **k)
        spans.append(("R:" + r.id, s, len(self.polygons)))

    def corridor(self, c, *a, **k):
        s = len(self.polygons)
        add_corridor(self, c, *a, **k)
        spans.append(("C:" + c.id, s, len(self.polygons)))

    geo.MeshBuilder.add_room, geo.MeshBuilder.add_corridor = room, corridor
    try:
        b = ZoneBuilder(spec)
        assign_texel_densities(spec)
        ter, backend, _ = b._build_geometry(spec.name.lower(), 2)
    finally:
        geo.MeshBuilder.add_room, geo.MeshBuilder.add_corridor = add_room, add_corridor
    assert backend == "box"
    out = {}
    for eid, s, e in spans:
        tris = []
        for p in ter.polygons[s:e]:
            vs = tuple(sorted((round(v.x, 3), round(v.y, 3), round(v.z, 3), round(v.u, 3),
                               round(v.v, 3))
                              for v in (ter.vertices[p.v1], ter.vertices[p.v2], ter.vertices[p.v3])))
            tris.append((ter.materials[p.material].name, p.flags, vs))
        out[eid] = hashlib.sha1(repr(sorted(tris)).encode()).hexdigest()
    return out


@pytest.mark.slow
@pytest.mark.parametrize("label", ["graph16_s2", "graph12_dramatic_s7", "tomb_s4", "classic8_s3"])
def test_nothing_outside_the_affected_set_moves(label):
    doc = _doc(label)
    base = _parts(doc)
    refused = []
    for room in [r["id"] for r in doc["rooms"]]:
        for op, by in OPS.items():
            res = resize_room(doc, room, op, by)
            if not res.applied:
                refused.append((room, op))
                continue
            keep = {"R:" + r for r in res.affected["rooms"]} | \
                   {"C:" + c for c in res.affected["corridors"]}
            assert "R:" + room in keep
            parts = _parts(res.doc)
            moved = sorted(k for k in base if parts[k] != base[k] and k not in keep)
            assert not moved, (room, op, res.notes, moved)
    # Task 2 measured two refusals, both widening across corr_3's ramp.
    # Random placement task 11 (room sizes vary): classic seed 3's room_3 has no room to widen.
    # S-397 (each race's own room height, a human's small rooms at the corridors' 2.5 H): a room
    # already as low as its corridors can't lower at all ("the room would be lower than corr_N").
    # S-416 (a clash moves a link's doors before it drops one): classic seed 3 keeps its planned
    # room_5-room_6 (swapped for room_2-room_6 before, whose corr_6 stood by room_3), so room_3
    # widens 24% now.
    # S-426 (dais rooms drawn big and tall before their sizes): graph16_s2's room_14 and
    # graph12_dramatic_s7's room_9 are dais rooms now, tall enough to lower.
    # S-432 (the climax in the deepest room, descents on the main path): graph16_s2 lays anew,
    # and room_5 and room_14 are as low as their halls, room_15 no longer (task 10 found it; the
    # corr_3 move above had hidden it).
    # S-432 task 7 (dramatic doubles only the vertical rules that open a Level):
    # graph12_dramatic_s7 lays anew: four widens across a ramp (corr_7, corr_3), four rooms as
    # low as their halls, and room_2 can't heighten (corr_8 would overlap it).
    # S-439 (wings claim grown branches, not new rooms): tomb_s4 lays anew, and room_3 is no
    # longer as low as its halls: it lowers, so the tomb refuses nothing.
    # S-440 (a climax trades draws with its District's biggest room before placement):
    # graph16_s2 lays anew, the same eight rooms as low as their halls, and room_11 can't widen
    # (corr_15 would overlap it).
    # S-440 task 7 (b60d8e13: a climax grown in place, not traded): graph16_s2 lays anew, the same
    # eight rooms as low as their halls, and room_11 widens again (with b60d8e13's
    # layout_engine.py undone, room_11's widen is refused as before).
    # S-489 (a resize leaves a bent hall room for its bends): a room the layout put a hall's width
    # and 1 u from its neighbour across a Z can't widen towards it at all. graph16_s2's room_4 and
    # room_7, the tomb's room_0 and room_1, and classic seed 3's seven rooms: the widens checked
    # here, built, left a gap or a wall across the hall.
    # S-502 (a bare hall takes pillars, and stands taller for them): graph12_dramatic_s7's room_3 is
    # no longer as low as its halls: it lowers. By task 9 of the same step more bare floors take
    # pillars: that zone's room_7 now stands taller for them and lowers too.
    low = lambda *ids: [(f"room_{k}", "lower_room") for k in ids]
    wide = lambda *ids: [(f"room_{k}", "widen_room") for k in ids]
    want = {"graph16_s2": low(1, 3) + wide(4) + low(5, 6) + wide(7) + low(8, 9, 10, 14),
            "graph12_dramatic_s7": [("room_1", "widen_room"), ("room_2", "widen_room"),
                                    ("room_2", "taller_room"), ("room_6", "widen_room")]
            + low(8)
            + [("room_9", "widen_room"), ("room_10", "lower_room")],
            "tomb_s4": wide(0, 1),
            "classic8_s3": wide(0, 1, 2, 4, 5, 6, 7)}.get(label, [])
    assert refused == want


def test_a_moved_junction_affects_the_corridor_it_crosses():
    # S-432 task 10: narrowing graph16 seed 2's room_2 moves corr_14 6 u south, and the
    # junction where corr_3 (room_11 to room_10, its spec unchanged) crosses it moves with it:
    # corr_3's legs stop at the square's edges, so corr_3 is rebuilt and in the Affected_Set.
    # Seed 49 since S-440 (a climax trades draws with its District's biggest room before
    # placement: seed 2's corridors cross nowhere): narrowing room_10 moves corr_9 11 u north,
    # and corr_14 (room_3 to room_7, its spec unchanged), which crosses it, is rebuilt.
    doc = _doc("graph16_s49")
    res = resize_room(doc, "room_10", "narrow_room", 0.25)
    assert res.applied
    assert {"corr_9", "corr_14"} <= set(res.affected["corridors"])
    old = next(c for c in doc["corridors"] if c["id"] == "corr_14")
    assert next(c for c in res.doc["corridors"] if c["id"] == "corr_14") == old
    assert "room_3" not in res.affected["rooms"] and "room_7" not in res.affected["rooms"]


def test_re_dressing_an_unchanged_spec_changes_nothing():
    # Without the saved Transition look a frame's materials move (graph16 seed 2, corr_14;
    # corr_13 until S-416).
    doc = _doc("graph16_s2")
    spec = _spec(doc)
    redress(spec)
    assert {**json.loads(json.dumps(spec.to_dict())), "decor_layers": []} == doc


def test_a_clamped_resize_notes_the_size_asked_and_applied():
    # graph16 seed 2's room_4 until S-432 (the climax in the deepest room, descents on the main
    # path: it widens in full): seed 10's room_2, by corr_0's ramp to room_3, until S-457 task 3
    # (a drop may leave no way back: corr_0 drops 19 u, so room_2 widens in full); seed 10's
    # room_10 since, the first of its rooms a ramp clamps (corr_13's, to room_11).
    doc = _doc("graph16_s10")
    before = copy.deepcopy(doc)
    # room_4 since random placement task 11 (room sizes vary: room_6 widens in full now).
    res = apply_edits(doc, [{"op": "widen_room", "target": "room_10", "by": 0.25}], 7, 1)
    assert doc == before
    assert res.how == FULL and not res.rejected
    # S-124 (stacked floors fold off their Level band's edge): 9% (grade 0.71) before. S-260: 18%
    # (grade 0.60) before; a straight ramp's run is measured between the wall planes now.
    # S-416: a clash keeps room_3-room_2 (corr_11), so room_4-room_10 is corr_14, not corr_13.
    assert res.notes == ["widened room_10 by 16% of the 25% asked; "
                         "any more and corr_13's ramp would be too steep (grade 0.67)"]
    assert res.changed == ["width", "depth"]
    room = next(r for r in res.doc["rooms"] if r["id"] == "room_10")
    old = next(r for r in doc["rooms"] if r["id"] == "room_10")
    assert 1.0 < room["width"] / old["width"] < 1.25
    assert room["floor_z"] == old["floor_z"] and room["height"] == old["height"]
    # S-256 task 2: room_10 left the Affected_Set. corr_14's ramp now starts at the wall
    # plane, so its door's top no longer moves with the hall's run, and room_10's walls stay
    # (seed 10: corr_0's room_3; corr_13's room_11 since S-457).
    # The rooms past room_10's passages are affected too since S-505 task 4: two cave mouths on a
    # short passage share its length, so widening room_10 changes the mouth at the far end,
    # and no room further off.
    assert "room_10" in res.affected_rooms
    joined = {c[end] for c in res.doc["corridors"] for end in ("from_room", "to_room")
              if "room_10" in (c["from_room"], c["to_room"])}
    assert set(res.affected_rooms) <= joined, res.affected_rooms


def test_a_resize_a_hair_under_the_ask_reads_as_full():
    # S-181: the bisection stopped just under 20%, and the note read "by 20% of the 20% asked;
    # any more and corr_3's door would come off the wall" (step 175's sweep, 3 of 303 resizes:
    # 5 rooms seed 2 room_4 narrowed by 20%, which since S-191 slides that door 1 u instead).
    why = "corr_3's door would come off the wall"
    assert _note("narrow_room", "room_4", 0.8, 0.80006, why) == "narrowed room_4 by 20%"
    assert _note("narrow_room", "room_4", 0.8, 0.86, why) == \
        f"narrowed room_4 by 14% of the 20% asked; any more and {why}"


def test_a_narrow_slides_a_door_clear_of_another_hall():
    # S-189: any narrow moved corr_1's door on room_2's N wall onto corr_3 and was refused
    # (step 175's sweep). S-189 slid corr_1's door west, and past 5 u (13%) corr_1's stair no
    # longer fit. Since S-197 the straight corr_3 slides whole (both ends, its far door with it)
    # 6 u south instead, clear of corr_1, and the whole 20% applies. Every other hall stays put.
    # Since S-391 every door keeps a share of its wall off the wall's corners: corr_1's stair
    # door stands on room_2's S wall clear of the corner by corr_3's E wall door, and slides
    # 5 u west along it; corr_3 meets nothing and no longer slides.
    # Since S-397 (each race's own room height: the outdoor dungeon's rooms lower, its hill and
    # halls laid anew) seed 3's room_2 narrows with no slide; its room_3's corr_1 door, on the S
    # wall, slides 5 u east clear of its corner, and corr_0 and corr_3 stay put (corr_2 runs
    # from room_3, so its end moves with the narrowed wall).
    doc, res, old, new = _od_narrow(5, 3, "room_3")
    assert res.notes == ["narrowed room_3 by 20%, corr_1's door slid 5 u east along the S wall"]
    end = "from" if old["corr_1"]["from_room"] == "room_3" else "to"
    assert new["corr_1"][f"{end}_x"] == pytest.approx(old["corr_1"][f"{end}_x"] + 5.0)
    assert {k: new[k] for k in ("corr_0", "corr_3")} == {k: old[k] for k in ("corr_0", "corr_3")}


def test_a_narrow_slides_a_door_back_onto_its_shortened_wall():
    # S-191: corr_4's door on room_7's N wall came off the wall past a 3% narrow (step 175's
    # sweep). It slides east along the wall instead, and the whole 20% applies. Every other hall
    # stays put.
    spec = plan_to_spec(ZonePlan(name="od", zone_type="outdoor_dungeon", room_count=8).validate(),
                        seed=6)
    doc = {**spec.to_dict(), "decor_layers": []}
    res = apply_edits(doc, [{"op": "narrow_room", "target": "room_7", "by": 0.2}], 7, 1)
    assert res.how == FULL and not res.rejected
    # 12 u until S-391 (doors keep a share of their wall off its corners). corr_4's 7 u on the
    # N wall until S-397 (lower rooms, the zone laid anew): corr_7's door on the S wall. corr_7's 4 u
    # east on the S wall until S-432 (the climax in the deepest room, descents on the main path, the
    # zone laid anew): corr_6's door on the N wall slides 7 u east. corr_6 on the N wall until
    # S-440 (a climax trades draws with its District's biggest room before placement, the zone
    # laid anew): corr_4's door on the S wall slides 7 u east.
    assert res.notes == ["narrowed room_7 by 20%, corr_4's door slid 7 u east along the S wall"]
    # As JSON: a winding hall's path is tuples in the built spec's dict, lists in an edit's
    # (corr_5 since S-391).
    old = {c["id"]: c for c in json.loads(json.dumps(doc["corridors"]))}
    new = {c["id"]: c for c in json.loads(json.dumps(res.doc["corridors"]))}
    end = "from" if old["corr_4"]["from_room"] == "room_7" else "to"
    assert new["corr_4"][f"{end}_x"] == pytest.approx(old["corr_4"][f"{end}_x"] + 7.0)
    assert {k: v for k, v in new.items() if k != "corr_4" and "room_7" not in
            (v["from_room"], v["to_room"])} == {k: v for k, v in old.items() if k != "corr_4"
                                                and "room_7" not in (v["from_room"], v["to_room"])}


def _od_narrow(rooms: int, seed: int, room: str):
    spec = plan_to_spec(ZonePlan(name="od", zone_type="outdoor_dungeon", room_count=rooms
                                 ).validate(), seed=seed)
    doc = {**spec.to_dict(), "decor_layers": []}
    res = apply_edits(doc, [{"op": "narrow_room", "target": room, "by": 0.2}], 7, 1)
    assert res.how == FULL and not res.rejected
    return doc, res, {c["id"]: c for c in doc["corridors"]}, {c["id"]: c for c in res.doc["corridors"]}


def test_a_narrow_slides_a_straight_hall_whole():
    # S-197: corr_0's door on room_0's W wall came off the wall past a 14% narrow (step 191's
    # sweep): its to end slid alone left the built door on the from end's line, and past the
    # slack the hall turned into a Z. Both ends slide 3 u south together, the hall stays
    # straight, and the whole 20% applies. 3 u until S-391 (doors keep a share of their wall
    # off its corners).
    doc, res, old, new = _od_narrow(5, 1, "room_0")
    assert res.notes == ["narrowed room_0 by 20%, corr_0's door slid 2 u south along the W wall "
                         "with its far door"]
    for end in ("from", "to"):
        assert new["corr_0"][f"{end}_y"] == pytest.approx(old["corr_0"][f"{end}_y"] - 2.0)
    assert new["corr_0"]["from_y"] == pytest.approx(new["corr_0"]["to_y"])


def test_a_narrow_slides_each_door_in_turn():
    # S-197: room_1 narrowed by 17%, sliding corr_1's door, and then corr_0's door came off the
    # wall (step 191's sweep: a resize slid one door). corr_0's door slides 2 u north (its far
    # door with it, a straight hall's from end), then corr_1's 4 u west (6 u until S-391), and
    # the whole 20% applies.
    doc, res, old, new = _od_narrow(5, 1, "room_1")
    assert res.notes == ["narrowed room_1 by 20%, corr_0's door slid 2 u north along the E wall "
                         "with its far door, corr_1's door slid 4 u west along the N wall"]
    assert new["corr_0"]["from_y"] == pytest.approx(old["corr_0"]["from_y"] + 2.0)
    assert new["corr_1"]["from_x"] == pytest.approx(old["corr_1"]["from_x"] - 4.0)
    assert new["corr_2"]["from_x"] == old["corr_2"]["from_x"]


@pytest.mark.parametrize("rooms, seed, room, hall, note", [
    # S-207: a U hall's door came off the wall past the share step 197 reached; slid alone, its
    # middle leg shortened and its stair no longer fit, or the hall turned round. Both its ends
    # slide together, its legs and stair as they were.
    # S-391 (doors keep a share of their wall off its corners): 15 u (was 18) and 4 u (was 6).
    # S-426 (dais rooms drawn big before their sizes): 5-room seed 5's corr_1 is no U hall (seed 5's
    # room_2 until then); seed 32 is the first 5-room seed from 1 whose narrow slides a U hall whole.
    # 5-room seed 32's room_1 until S-432 (the climax in the deepest room, descents on the main
    # path: its corr_0 slides whole, its corr_1 alone): seed 44's room_1 is the first from 1 that
    # slides a U hall whole.
    # 5-room seed 44's room_1 until S-440 (a climax trades draws with its District's biggest room
    # before placement: its corr_1 slides alone, its straight corr_0 and corr_2 whole): seed 52's
    # room_1 is the first from 44 that slides a U hall whole.
    (5, 52, "room_1", "corr_1", "narrowed room_1 by 20%, corr_1's door slid 15 u east along the N "
                                "wall with its far door"),
    # 8-room seed 5's room_3 until S-432 (its corr_7 slides alone now): seed 20's room_2 is the
    # first 8-room seed from 1 that slides a U hall whole.
    (8, 20, "room_2", "corr_1", "narrowed room_2 by 20%, corr_1's door slid 4 u west along the S "
                                "wall with its far door"),
    # Seed 8 1's corr_4, a stair tower whose far door had 2 u of wall to slide along, stopped
    # room_1's and room_3's narrows at 10% and 14% (S-220) until S-391: its doors now keep a
    # share of their walls off the corners, and neither narrow slides it.
])
def test_a_narrow_slides_a_u_hall_whole(rooms, seed, room, hall, note):
    doc, res, old, new = _od_narrow(rooms, seed, room)
    assert res.notes == [note]
    routes = []
    for d in (doc, res.doc):
        spec = _spec(d)
        rooms_by = {r.id: r for r in spec.rooms}
        routes.append(corridor_route(next(c for c in spec.corridors if c.id == hall), rooms_by))
    r0, r1 = routes
    assert r0.kind == r1.kind == "u" and r0.axes == r1.axes
    # Both doors slid as far along their walls, so the middle leg (the stair's) is as it was.
    along = 1 if r0.axes[0] else 0
    assert new[hall][f"from_{'xy'[along]}"] - old[hall][f"from_{'xy'[along]}"] == pytest.approx(
        new[hall][f"to_{'xy'[along]}"] - old[hall][f"to_{'xy'[along]}"])
    assert new[hall][f"from_{'xy'[along]}"] != pytest.approx(old[hall][f"from_{'xy'[along]}"])
    mid = [abs(r.waypoints[2][along] - r.waypoints[1][along]) for r in routes]
    assert mid[1] == pytest.approx(mid[0])


def test_a_narrow_bends_a_straight_hall_whose_far_door_runs_out_of_wall():
    # S-209: room_0 stopped at 18%: corr_0 slid whole took its far door off room_1's W wall
    # (3 u of wall to spare), and its near end slid alone left the built door on the far end's
    # line. Its far door slides the 3 u it has, its near one 8 u, and the hall bends into a Z,
    # each stub running east as its one leg did; the whole 20% applies. Seed 2's room_0 until
    # S-391 (doors keep a share of their wall off its corners): seed 30's room_3, whose corr_2
    # slides 7 u south, its far door the 2 u it has.
    doc, res, old, new = _od_narrow(5, 30, "room_3")
    assert res.notes == ["narrowed room_3 by 20%, corr_2's door slid 7 u south along the W wall "
                         "with its far door 2 u"]
    near = "to" if old["corr_2"]["to_room"] == "room_3" else "from"
    far = "from" if near == "to" else "to"
    assert new["corr_2"][f"{near}_y"] == pytest.approx(old["corr_2"][f"{near}_y"] - 7.0)
    assert new["corr_2"][f"{far}_y"] == pytest.approx(old["corr_2"][f"{far}_y"] - 2.0)
    r0, r1 = (corridor_route(next(c for c in _spec(d).corridors if c.id == "corr_2"),
                             {r.id: r for r in _spec(d).rooms}) for d in (doc, res.doc))
    assert (r0.kind, r1.kind) == ("straight", "z") and r1.axes[0] == r0.axes[0]
    run = r0.waypoints[1][0] - r0.waypoints[0][0]
    for k in (0, 2):
        assert (r1.waypoints[k + 1][0] - r1.waypoints[k][0]) * run > 0


@pytest.mark.parametrize("rooms, seed, room, note", [
    # S-209: a U stair tower slid whole took its far door off the far room's wall (17% and 18%
    # before). Its far door slides the 2 u it has, the middle leg grows, and the stair still
    # fits.
    # (8 3 room_1 too until S-391, whose doors keep a share of their wall off its corners.)
    # 8 5 room_4 until S-432 (the climax in the deepest room, descents on the main path: it narrows
    # with no slide): 8 35 room_3, the first from 1 whose U stair tower's far door slides part of
    # the way.
    (8, 35, "room_3", "narrowed room_3 by 20%, corr_2's door slid 4 u south along the W wall with "
                      "its far door, corr_6's door slid 4 u west along the S wall with its far door "
                      "2 u"),
    # A straight hall bent into a Z, before another hall's door (10% before: the search
    # followed only the nearest slide that handed the failure on, corr_0's door alone). 5 2
    # room_1 until S-391 (doors keep a share of their wall off its corners).
    (5, 9, "room_1", "narrowed room_1 by 20%, corr_0's door slid 8 u south along the E wall "
                     "with its far door 3 u, corr_1's door slid 4 u east along the N wall"),
    # A straight hall bent into a Z, beside another hall's door (16% before). 8 6 room_3 until
    # S-391, 8 28 room_3 until S-397 (lower rooms: its corr_2 slides alone); and one bent alone.
    (8, 30, "room_5", "narrowed room_5 by 20%, corr_1's door slid 52 u west along the N wall "
                      "with its far door 2 u, corr_3's door slid 22 u west along the N wall"),
    # 8 8 room_5 until S-432 (its corr_1 slides whole now): 8 1 room_7, the first from 1 that bends
    # one hall alone. 8 1 room_7 until S-440 task 7 (a climax grown, not traded: room_7's corr_6
    # slides alone, no far door): 8 8 room_1, the first from 1 that bends one hall alone.
    (8, 8, "room_1", "narrowed room_1 by 20%, corr_2's door slid 8 u east along the S wall with "
                     "its far door 3 u"),
])
def test_a_narrow_slides_a_far_door_part_of_the_way(rooms, seed, room, note):
    _doc_, res, _old, _new = _od_narrow(rooms, seed, room)
    assert res.notes == [note]


def test_a_bent_ramp_keeps_its_grade_on_a_longer_jog():
    # S-220: room_4 stopped at 15%: corr_3, a straight ramp, bent into a Z climbs on its jog,
    # and its far door's 10 u of wall the way its near door went left the jog too short for
    # the rise. Its far door goes 30 u the other way, the jog long enough for the grade. Seed 3's
    # room_4 until S-391 (doors keep a share of their wall off its corners): seed 17's room_0,
    # whose corr_0 (a 9.6 u rise) slides 4 u east, its far door 34 u the other way. Since S-397
    # (lower rooms: the hill meets room_0 at 7%) seed 17's room_1, whose corr_0 (a 9.6 u rise)
    # slides 14 u west, its far door 24 u the other way, and climbs on an east-west jog.
    doc, res, old, new = _od_narrow(5, 17, "room_1")
    assert res.notes == ["narrowed room_1 by 20%, corr_0's door slid 14 u west along the S wall "
                         "with its far door 24 u the other way"]
    spec = _spec(res.doc)
    c = next(c for c in spec.corridors if c.id == "corr_0")
    r1 = corridor_route(c, {r.id: r for r in spec.rooms})
    assert r1.kind == "z"
    jog = 0 if r1.axes[1] else 1        # the jog's own axis: x when its leg runs along x
    assert abs(c.to_z - c.from_z) / (abs(r1.waypoints[2][jog] - r1.waypoints[1][jog]) - c.width)         <= 0.5 + 1e-6


def test_a_bridge_that_no_longer_fits_slides_its_hall():
    # S-220: room_1 stopped at 13%: every slide that freed corr_5's and corr_6's doors left
    # corr_2's Bridge slot (over room_4) too near room_1's shortened wall, and only a door off
    # the wall or a hall meeting another slid a hall. corr_2 slides 4 u south now, its Bridge
    # still there; the narrow stops a hair under the ask, where corr_5 can slide no further.
    # S-391 (doors keep a share of their wall off its corners): the whole 20% applies, corr_2
    # sliding 3 u south with its Bridge still there. Since S-397 (lower rooms: seed 6 lays no
    # Bridge on corr_2) seed 22's room_1, whose corr_2 slides 2 u west over room_2 with its
    # Bridge still there.
    doc, res, old, new = _od_narrow(8, 22, "room_1")
    assert res.notes == [
        "narrowed room_1 by 20%, corr_1's door slid 4 u west along the N wall, corr_2's door slid "
        "2 u west along the S wall with its far door, corr_0's door slid 1 u south along the W "
        "wall with its far door"]
    spec = _spec(res.doc)
    c = next(c for c in spec.corridors if c.id == "corr_2")
    assert c.bridge == "room_2" and geo.bridge_layout(c, {r.id: r for r in spec.rooms}) is not None


def test_a_clamped_narrow_names_the_check_at_the_clamp():
    # S-209: room_4 narrows 4%: past it corr_2's Bridge over the room no longer fits. The note
    # named corr_6's door, the check the full 20% fails. Seed 6's room_4 until S-397 (lower
    # rooms: it narrows the whole 20%): seed 22's room_2 narrows 3%.
    _doc_, res, _old, _new = _od_narrow(8, 22, "room_2")
    assert res.notes == ["narrowed room_2 by 3% of the 20% asked; any more and corr_2's bridge "
                         "would no longer fit"]


def test_a_full_resize_scales_about_the_centre():
    doc = _doc("graph16_s2")
    res = apply_edits(doc, [{"op": "taller_room", "target": "room_0", "by": 0.3}], 7, 1)
    assert res.notes == ["heightened room_0 by 30%"] and res.changed == ["height"]
    room = next(r for r in res.doc["rooms"] if r["id"] == "room_0")
    old = next(r for r in doc["rooms"] if r["id"] == "room_0")
    assert room["height"] == pytest.approx(old["height"] * 1.3)
    assert (room["center_x"], room["center_y"], room["floor_z"], room["width"]) == \
           (old["center_x"], old["center_y"], old["floor_z"], old["width"])


def test_a_resize_nothing_fits_is_rejected():
    doc = _doc("graph12_dramatic_s7")
    before = copy.deepcopy(doc)
    res = apply_edits(doc, [{"op": "widen_room", "target": "room_1"},
                            {"op": "set_decor_level", "level": "sparse"}], 7, 1)
    assert doc == before
    assert [r["op"]["op"] for r in res.rejected] == ["widen_room"]
    assert res.notes[0] == ("widen_room: can't widen room_1 at all (25% asked): "
                            "corr_7's ramp would be too steep (grade 0.64)")  # corr_3 0.95 before S-432 task 7, 0.80 before task 11, 0.82 before S-260
    assert res.changed == ["decor"]                 # the rest still apply
    alone = resize_room(doc, "room_1", "widen_room", 0.25)
    assert not alone.applied and alone.doc == before and alone.affected == {"rooms": [],
                                                                            "corridors": []}


def test_lower_stops_where_the_room_is_no_taller_than_its_corridors():
    # room_1 until S-397: a human's small room now stands at the corridors' 2.5 H already and
    # can't lower at all; room_0 (3 H) stops a sixth of the way down. room_0-room_1 is corr_12
    # since S-416 (a clash keeps room_3-room_2, corr_11), corr_11 before. corr_5 since S-432 (the
    # climax in the deepest room, descents on the main path: the corridors renumbered), room_0 and
    # its stop as they were. corr_4 since S-440 (a climax trades draws with its District's biggest
    # room before placement: the corridors renumbered), room_0 and its stop as they were. corr_5
    # again since S-440 task 7 (a climax grown in place, not traded), room_0 and its stop the same.
    # room_4 and corr_13 since S-502 task 9: room_0 takes pillars, stands taller for them and
    # lowers all the way; room_4 now stops a sixth of the way down.
    doc = _doc("graph16_s2")
    spec, got, why = fit(doc, "room_4", "lower_room", 0.7)
    assert spec is not None and 0.83 < got < 0.84 and why == "the room would be lower than corr_13"


def test_rooms_under_a_hill_need_the_hills_check():
    # The edit passes the hill (``generators.edits._hill_check``, step 99); alone, resize
    # knows no hill and refuses.
    doc = {**_doc("graph16_s2"), "zone_type": "outdoor_dungeon"}
    res = resize_room(doc, "room_1", "narrow_room", 0.25)
    assert not res.applied and res.notes == [
        "narrow_room: rooms under a hill can't be resized without the hill"]


@pytest.mark.slow
@pytest.mark.parametrize("label, room, op", [
    ("graph16_s2", "room_3", "widen_room"),
    ("graph16_s2", "room_7", "lower_room"),     # room_6 until S-397: now as low as its halls
    ("graph12_dramatic_s7", "room_0", "taller_room"),  # room_2 until S-432 task 7: corr_8 now
                                                        # would overlap it
    ("tomb_s4", "room_2", "lower_room"),        # room_3 until S-397: now as low as its halls
    ("classic8_s3", "room_3", "narrow_room"),
    ("city_s5", "room_1", "widen_room"),
])
def test_a_resized_build_passes_the_gate(tmp_path, label, room, op):
    from generators.pipeline import generate_validated
    doc = _doc(label)
    res = apply_edits(doc, [{"op": op, "target": room, "by": OPS[op]}], 7, 1)
    assert res.how == FULL and not res.rejected, res.notes
    text = json.dumps({k: v for k, v in res.doc.items() if k != "decor_layers"})
    vb = generate_validated(lambda s: ZoneSpec.from_dict(json.loads(text)),
                            zone_type=doc["zone_type"], zone_id=f"rs_{label}", seed=doc["seed"],
                            output_dir=tmp_path, write_glb=False, max_attempts=1,
                            failure_log=None)
    assert vb.attempts == 1


def _bend_clearance(spec: ZoneSpec, cor) -> float:
    """How far the bend squares of ``cor``'s route stand from the walls of the rooms they leave
    (u), measured from the rooms' boxes: under 0, a square runs past a wall. ``inf`` for a
    straight route, which has no bend."""
    rooms = {r.id: r for r in spec.rooms}
    route = corridor_route(cor, rooms)
    if len(route.axes) == 1:
        return math.inf
    clear = math.inf
    for rid, (x, y) in ((cor.from_room, route.waypoints[1]), (cor.to_room, route.waypoints[-2])):
        if rid in rooms:        # the entryway's far end is in no room
            (x0, y0, _), (x1, y1, _) = rooms[rid].bounds
            off = math.hypot(max(x0 - x, x - x1, 0.0), max(y0 - y, y - y1, 0.0))
            clear = min(clear, off - cor.width / 2)
    return clear


def test_a_widened_room_leaves_its_bent_halls_room_for_their_bends():
    # Step 489: forge seed 2's room_2 widened 25% kept to its S wall left corr_0, a Z hall,
    # less than its width between its two rooms: each bend's square ran past the far wall, and
    # a gap stayed beside the door. No layout puts rooms that near (``_room_gap``), so a resize
    # doesn't either. Builds nothing: the routes of the resized specs are enough.
    docs = [_doc("classic8_s3"), _doc("tomb_s4"), _region_doc("forge_s2")]
    near = []
    for doc in docs:
        before = _spec(doc)
        was = {c.id: min(0.5, _bend_clearance(before, c)) for c in before.corridors}
        for room in before.rooms:
            for anchor in (None, "N", "S", "E", "W"):
                spec = fit(doc, room.id, "widen_room", 1.25, anchor=anchor)[0]
                if spec is None:
                    continue
                near += [(doc["name"], room.id, anchor, c.id) for c in spec.corridors
                         if _bend_clearance(spec, c) < was[c.id] - 1e-6]
    assert near == []


# -- the room's regions (step 250, S-250-Req-1) --------------------------------------------------

#: A sunken ruin's flooded rooms and a lava forge's forge rooms (each region kind a resize
#: carries): label -> (ZonePlan fields, seed).
REGION_PLANS = {
    # Seed 4: step 318 keeps a flood's water under every door, which leaves seed 1's rooms dry.
    "ruin_s4": (dict(zone_type="dungeon", dungeon_theme="sunken_ruin", room_count=10,
                     layout="graph"), 4),
    "forge_s2": (dict(zone_type="dungeon", dungeon_theme="lava_forge", room_count=10,
                      layout="graph"), 2),
    "forge_s1": (dict(zone_type="dungeon", dungeon_theme="lava_forge", room_count=10,
                      layout="graph"), 1),
    # Seed 7 since step 439 (wings claim grown branches): 4 lost a pool that stops a narrow (room_2
    # has no pool now; room_1, room_3, room_4 narrow 25% or stop at a door); 7 is the first seed
    # from 4 that has one.
    "forge_s7": (dict(zone_type="dungeon", dungeon_theme="lava_forge", room_count=10,
                      layout="graph"), 7),
}


@functools.lru_cache(maxsize=None)
def _region_doc(label: str) -> dict:
    fields, seed = REGION_PLANS[label]
    spec = plan_to_spec(ZonePlan(name=f"rg_{label}", **fields).validate(), seed=seed)
    return json.loads(json.dumps({**spec.to_dict(), "decor_layers": []}))


def _pools(spec: ZoneSpec, rid: str) -> list:
    from generators.semantics import lava_pools
    return [p for p in lava_pools(spec) if p.room == rid]


#: (label, room, op, anchor): bigger, smaller, and moved (a plan resize kept to one wall moves
#: the room's middle, as an outdoor dungeon's entrance room's does).
#: Since step 439 (wings claim grown branches) ruin_s4's only flooded room is room_3 (room_1,
#: room_4 and room_6 were; room_1 holds a pool now), and forge_s2's room_3 has no pool (room_6 has
#: its pool back).
#: Since step 440 (a small zone's always-on wing takes a smaller claim) forge_s2's room_1 widened
#: kept to its S wall moves its middle where its pool, drawn again there, no longer seats; room_2,
#: the next pool room, is carried kept to it: it widens 21% of the 25%, where corr_0 would be too
#: short for its bends (step 489: the full 25% left a gap beside its door).
CARRIES = [
    ("ruin_s4", "room_3", "widen_room", None),
    ("ruin_s4", "room_3", "narrow_room", None),
    ("ruin_s4", "room_3", "widen_room", "W"),
    ("ruin_s4", "room_3", "taller_room", None),
    ("forge_s2", "room_1", "widen_room", None),
    ("forge_s2", "room_6", "narrow_room", None),     # room_3 while the wings were laid out whole
    ("forge_s2", "room_2", "widen_room", "S"),      # room_1 until step 440's small-zone wings
    ("forge_s2", "room_1", "lower_room", None),
]


@pytest.mark.parametrize("label, room, op, anchor", CARRIES)
def test_a_resize_carries_its_rooms_regions(label, room, op, anchor):
    # P-5-95: a resize moved rooms without their regions, so a room's water and lava stayed
    # where they were. Its flood fits it again, its lava pool sits in it again, and every other
    # room's regions stay as they were.
    doc = _region_doc(label)
    before = copy.deepcopy(doc)
    res = resize_room(doc, room, op, OPS[op], anchor=anchor)
    assert doc == before
    assert res.applied, res.notes
    old, new = _spec(doc), _spec(res.doc)
    r0 = next(r for r in old.rooms if r.id == room)
    r1 = next(r for r in new.rooms if r.id == room)
    if anchor is not None:
        assert (r1.center_x, r1.center_y) != (r0.center_x, r0.center_y)
    line = geo.room_water_line(r0, old)
    pools0 = _pools(old, room)
    assert line is not None or pools0
    if line is not None:
        assert geo.room_water_line(r1, new) == pytest.approx(line)
    (x0, y0, _), (x1, y1, _) = r1.bounds
    pools1 = _pools(new, room)
    assert [p.stem for p in pools1] == [p.stem for p in pools0]
    for p in pools1:
        assert all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in p.rim)
        assert p.bed < p.surface < r1.floor_z
    for rid in [r.id for r in old.rooms if r.id not in res.affected["rooms"]]:
        assert _pools(new, rid) == _pools(old, rid), rid
    flood = [rg.id for rg in old.regions if geo.room_water_line(r0, old) is not None
             and rg.kind == "water" and (rg.center_x, rg.center_y) == (r0.center_x, r0.center_y)]
    others = [rg for rg in doc["regions"] if rg["kind"] != "lava" and rg["id"] not in flood]
    assert all(rg in res.doc["regions"] for rg in others)


#: Lava forge seed 4, room_4 narrowed 25%: past 17% its pool has no place left that keeps the
#: ways between its doors open (step 255). Seed 1's room_4 until step 311, whose whole tile
#: rooms left that pool room to narrow the full 25%; seed 4's room_1 until S-355, whose doors'
#: Cells, floor whole, left its pool room to narrow the full 25% too. 18% and 5 u until S-355's
#: fix-forward (a collar cuts no Cells; room_4's Outline moves). corr_8's door slid 4 u until
#: S-391 (doors keep a share of their wall off its corners). 17% and 3 u until S-426 (dais rooms
#: drawn big before their sizes): room_4 is as it was (56.2 x 84.3 u), but its neighbours moved
#: corr_8's door, so the pool lets it narrow further before it stops it. 24% with corr_8's door slid
#: 5 u until S-432 (the climax in the deepest room, descents on the main path, the zone laid anew):
#: room_4 is as it was, but its pool now stops it at 7%, before any door needs to slide. room_2
#: at 12% since the lava forge's wings (forgeworks, workings) were laid out whole: room_4 has no
#: pool now, and room_2 is seed 4's pool room that stops short. Seed 7's room_4 at 9% since step
#: 439 (wings claim grown branches): seed 4's room_2 has no pool now and narrows the full 25%.
POOL_CLAMP_LABEL, POOL_CLAMP_ROOM, POOL_CLAMP_BY = "forge_s7", "room_4", 0.09
POOL_CLAMP = ("narrowed room_4 by 9% of the 25% asked; any more and room_4's lava pool would no "
              "longer fit")


@pytest.mark.slow
def test_a_pool_that_no_longer_fits_clamps_the_narrow():
    # P-6-38: step 250 refused the narrow outright; it now goes as far as the pool allows, and
    # the note names the pool as what stops it.
    doc = _region_doc(POOL_CLAMP_LABEL)
    before = copy.deepcopy(doc)
    res = resize_room(doc, POOL_CLAMP_ROOM, "narrow_room", 0.25)
    assert doc == before
    assert res.applied and res.notes == [POOL_CLAMP]
    old, new = _spec(doc), _spec(res.doc)
    r0 = next(r for r in old.rooms if r.id == POOL_CLAMP_ROOM)
    r1 = next(r for r in new.rooms if r.id == POOL_CLAMP_ROOM)
    assert r1.width == pytest.approx(r0.width * (1 - POOL_CLAMP_BY)) and r1.depth == pytest.approx(r0.depth * (1 - POOL_CLAMP_BY))
    (x0, y0, _), (x1, y1, _) = r1.bounds
    pools = _pools(new, POOL_CLAMP_ROOM)
    assert [p.stem for p in pools] == [p.stem for p in _pools(old, POOL_CLAMP_ROOM)]
    for p in pools:
        assert all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in p.rim)
        assert p.bed < p.surface < r1.floor_z
    edit = apply_edits(doc, [{"op": "narrow_room", "target": POOL_CLAMP_ROOM, "by": 0.25}], 7, 1)
    assert not edit.rejected and POOL_CLAMP in edit.notes


@pytest.mark.slow
def test_a_narrow_clamped_to_its_pool_passes_the_gate(tmp_path):
    from generators.pipeline import generate_validated
    doc = _region_doc(POOL_CLAMP_LABEL)
    res = resize_room(doc, POOL_CLAMP_ROOM, "narrow_room", 0.25)
    assert res.applied and res.notes == [POOL_CLAMP], res.notes
    text = json.dumps({k: v for k, v in res.doc.items() if k != "decor_layers"})
    vb = generate_validated(lambda s: ZoneSpec.from_dict(json.loads(text)),
                            zone_type=doc["zone_type"], zone_id="rg_pool_clamp", seed=doc["seed"],
                            output_dir=tmp_path, write_glb=False, max_attempts=1,
                            failure_log=None)
    assert vb.attempts == 1
    assert all(r.reachable for r in vb.report.rooms)


@pytest.mark.slow
@pytest.mark.parametrize("label, room, op, anchor", [CARRIES[1], CARRIES[2], CARRIES[4],
                                                     CARRIES[5], CARRIES[6]])
def test_a_resized_room_with_regions_passes_the_gate(tmp_path, label, room, op, anchor):
    from generators.pipeline import generate_validated
    doc = _region_doc(label)
    res = resize_room(doc, room, op, OPS[op], anchor=anchor)
    assert res.applied, res.notes
    text = json.dumps({k: v for k, v in res.doc.items() if k != "decor_layers"})
    vb = generate_validated(lambda s: ZoneSpec.from_dict(json.loads(text)),
                            zone_type=doc["zone_type"], zone_id=f"rg_{label}", seed=doc["seed"],
                            output_dir=tmp_path, write_glb=False, max_attempts=1,
                            failure_log=None)
    assert vb.attempts == 1
    assert all(r.reachable for r in vb.report.rooms)
