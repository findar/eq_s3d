"""
tests/test_edits_outdoor.py
---------------------------
Step 93's outdoor dungeon edits (S-93-Req-1, P-6-11, P-6-14): ``set_topology``, ``add_room``
and ``remove_room`` apply to the rooms under an outdoor dungeon's hill. A new room stays inside
the hill's Envelope and clear of the Tunnel and the Apron; the entrance room keeps the Tunnel's
door when the walls are drawn again; the plan's topology reaches the layout under the hill. A
wilderness has no rooms and refuses each with a reason. A resized room keeps to the hill
too (step 99, S-99-Req-2). Through the edit route each op makes a
version that passes the gate, and the parent's files are untouched (Undo opens them). Built
``.eqg`` files hold the client's art: they live in ``tmp_path`` only.
"""

from __future__ import annotations

import hashlib
import json

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from ai.edits import RuleEditInterpreter
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.decor.stock import eq_path_from_env
from generators.edits import (_hill, _hit, _spec, _walkable_both_ways, apply_edits, replay_edits,
                              solvable)
from generators.layout import LayoutGenerator, spec_cycle_rank
from generators.outdoor_dungeon import tunnel_doors

#: An 8-room outdoor dungeon (no loops as drawn; "more loops" fits one). Seed 2 until S-426 (dais
#: rooms drawn big before their sizes), when its room_6 filled the hill and couldn't widen; 4 is
#: the first from 2 whose every room takes every resize.
CONTROLS = {"zone_type": "outdoor_dungeon", "room_count": 8, "decor": "none"}
SEED = 4


def _plan(**fields) -> ZonePlan:
    return ZonePlan.from_controls({**CONTROLS, **fields}).validate()


@pytest.fixture(scope="module")
def outdoor():
    plan = _plan()
    return {**plan_to_spec(plan, seed=SEED).to_dict(), "decor_layers": []}, plan.to_dict()


def _sound(doc: dict) -> None:
    assert _walkable_both_ways(doc) == []
    assert solvable(doc)


# ---------------------------------------------------------------------------
# On the spec
# ---------------------------------------------------------------------------

def test_a_wilderness_refuses_the_room_ops_with_a_reason():
    doc = {"zone_type": "wilderness", "rooms": [{"id": "room_0"}], "corridors": []}
    for op, why in [({"op": "add_room"}, "a wilderness has no rooms to add to or take out"),
                    ({"op": "remove_room", "target": "room_0"},
                     "a wilderness has no rooms to add to or take out"),
                    ({"op": "set_topology", "shape": "looped"},
                     "a wilderness has no rooms to join another way")]:
        res = apply_edits(doc, [op], 7, 1, {})
        assert res.how is None and why in res.rejected[0]["reason"], res.notes


def test_drawing_the_walls_again_keeps_the_tunnel_door(outdoor):
    doc, _plan_dict = outdoor
    from generators.edits import _redress
    spec = _spec(doc)
    _redress(spec)
    assert json.loads(json.dumps(spec.to_dict())) == json.loads(json.dumps(
        {k: v for k, v in doc.items() if k != "decor_layers"}))


@pytest.mark.slow
def test_add_room_stays_under_the_hill(outdoor):
    doc, _plan_dict = outdoor
    hill = _hill(_spec(doc))
    added = 0
    for anchor in [r["id"] for r in doc["rooms"]]:
        op = {"op": "add_room", "target": anchor}
        res = apply_edits(doc, [op], 7, 1)
        if res.how is None:
            assert "no free space" in res.rejected[0]["reason"], res.notes
            continue
        added += 1
        spec = _spec(res.doc)
        assert LayoutGenerator.fits(spec, hill.envelope), anchor
        new = spec.rooms[-1]
        (x0, y0, _), (x1, y1, _) = new.bounds
        assert not any(_hit((x0, y0, x1, y1), box) for _k, box in hill.keep_off)
        _sound(res.doc)
        assert tunnel_doors(spec) == tunnel_doors(_spec(doc))
        assert replay_edits(doc, res.applied).doc == res.doc
    assert added


def test_every_removal_applies_soundly_or_is_refused(outdoor):
    doc, _plan_dict = outdoor
    removed = 0
    for room in doc["rooms"]:
        res = apply_edits(doc, [{"op": "remove_room", "target": room["id"]}], 7, 1)
        if res.how is None:
            reason = res.rejected[0]["reason"]
            assert any(w in reason for w in ("is the entrance", "would cut off",
                                              "a bridge crosses", "key can't be had")), reason
            continue
        removed += 1
        assert room["id"] not in {r["id"] for r in res.doc["rooms"]}
        _sound(res.doc)
    assert removed


@pytest.mark.slow
def test_a_resize_under_the_hill_keeps_to_it(outdoor):
    # Step 99 (S-99-Req-2, P-6-17): every room, every resize op, applies inside the hill or
    # is refused with a reason; the entrance room keeps the Tunnel's wall (since step 175 it
    # grows and shrinks in plan from it, S-175-Req-1). Here every one applies, but a room that
    # already stands as low as its halls (S-397: a human's small rooms at the corridors' 2.5 H)
    # can't lower, and says so.
    doc, _plan_dict = outdoor
    hill = _hill(_spec(doc))
    halls = {}
    for c in doc["corridors"]:
        for end in (c["from_room"], c["to_room"]):
            halls[end] = max(halls.get(end, 0.0), c["height"])
    applied = 0
    for room in doc["rooms"]:
        for op in ("widen_room", "narrow_room", "taller_room", "lower_room"):
            res = apply_edits(doc, [{"op": op, "target": room["id"], "by": 0.25}], 7, 1)
            if op == "lower_room" and room["height"] <= halls.get(room["id"], 0.0) + 1e-6:
                assert res.how is None and "can't lower" in res.notes[0] and \
                    "would be lower than corr_" in res.notes[0], (room["id"], res.notes)
                continue
            assert res.how is not None, (room["id"], op, res.rejected)
            applied += 1
            spec = _spec(res.doc)
            assert LayoutGenerator.fits(spec, hill.envelope), (room["id"], op)
            _sound(res.doc)
            assert tunnel_doors(spec) == tunnel_doors(_spec(doc))
            assert replay_edits(doc, res.applied).doc == res.doc
    assert applied


def test_the_plans_topology_reaches_the_layout_under_the_hill():
    plan = _plan(room_count=12)
    drawn = spec_cycle_rank(plan_to_spec(plan, seed=1).to_dict())
    assert drawn > 0
    for shape, check in (("linear", lambda n: n == 0), ("looped", lambda n: n > drawn)):
        p = ZonePlan.from_dict({**plan.to_dict(), "topology": shape})
        assert check(spec_cycle_rank(plan_to_spec(p, seed=1).to_dict())), shape


def test_more_loops_on_an_outdoor_dungeon(outdoor):
    doc, plan_dict = outdoor
    res = apply_edits(doc, [{"op": "set_topology", "shape": "looped"}], 1, 1, plan_dict)
    assert res.how == "full" and res.plan == {"topology": "looped"}, res.notes
    # Step 180 (S-180-Req-1, P-6-18, P-6-19): a 5-room hill no replan adds a loop to (a hub
    # and two rooms on the top Level, two a Level down) gets a stair cut between two rooms on
    # different floors, as a builder would: the zone as it stands, one loop more, inside the
    # hill and clear of the Tunnel, the Tunnel's door kept.
    plan = _plan(room_count=5)
    small = plan_to_spec(plan, seed=2).to_dict()
    res = apply_edits(small, [{"op": "set_topology", "shape": "looped"}], 1, 1, plan.to_dict())
    assert res.how == "full" and res.plan == {}, res.notes
    assert spec_cycle_rank(res.doc) == spec_cycle_rank(small) + 1, res.notes
    new = next(c for c in res.doc["corridors"]
               if c["id"] not in {c0["id"] for c0 in small["corridors"]})
    assert new["steps"] < 0 and abs(new["to_z"] - new["from_z"]) > 50, new
    spec, hill = _spec(res.doc), _hill(_spec(small))
    assert LayoutGenerator.fits(spec, hill.envelope)
    _sound(res.doc)
    assert tunnel_doors(spec) == tunnel_doors(_spec(small))
    assert [r["id"] for r in res.doc["rooms"]] == [r["id"] for r in small["rooms"]]


def test_a_digging_races_joined_stair_is_dug():
    # Step 306 (S-306-Req-1, P-2-91): the stair "more loops" cuts is flagged a pit ramp where
    # either room's race digs, as the layout flags its own climbs (step 218), and takes a hall
    # that holds its pit; a race that doesn't dig keeps a built flight. Goblin seed 36 since
    # S-401 (goblin rooms small under one great hall): seed 7's loop is a level hall now, and
    # 36 is the first from 7 whose loop is such a stair. Goblin seed 43 since S-411 (the great
    # hall grows as a hub): seed 36's replan fits a loop, so "more loops" plans the rooms again
    # instead of cutting a hall, and 43 is the first from 36 that cuts such a stair. Seed 46
    # since S-413 (a clash moves a link's doors before it drops one): seed 43's replan keeps
    # its loop, and 46 is the first from 43 that cuts such a stair. Eight rooms, seed 1, since
    # S-415 (the great hall's ways drawn first): every six-room warren's den has a third way,
    # and a looped replan always fits a loop (six rooms, seeds 46-400, and five, 46-297, all
    # plan the rooms again); eight rooms, seed 1, is the first plan found that cuts such a stair.
    # Seed 64 since step 439 (wings claim grown branches): seed 1's replan fits a loop, so "more
    # loops" plans the rooms again; 64 is the first seed from 1 that cuts such a stair (97.9 u).
    # Seed 155 since warrens' infested wings claim a branch by chance: seed 64's cut hall climbs
    # 6.4 u; of seeds 65-154 the cut stairs (70, 123, 136, 140) climb under 50 u, the other cut
    # halls take no stair and the rest plan the rooms again; 155 is the first from 64 that cuts
    # such a stair (106.2 u).
    from generators import geometry as geo
    for race, verticality, rooms, seed, dug in (("goblin", "dramatic", 8, 155, True),
                                                ("", "moderate", 5, 2, False)):
        plan = _plan(room_count=rooms, verticality=verticality, dungeon_race=race)
        small = plan_to_spec(plan, seed=seed).to_dict()
        res = apply_edits(small, [{"op": "set_topology", "shape": "looped"}], 1, 1,
                          plan.to_dict())
        assert res.how == "full" and res.plan == {}, res.notes
        spec = _spec(res.doc)
        by_id = {r.id: r for r in spec.rooms}
        old = {c["id"] for c in small["corridors"]}
        new = next(c for c in spec.corridors if c.id not in old)
        assert new.steps < 0 and abs(new.to_z - new.from_z) > 50, new
        laid = [c for c in spec.corridors if c.id in old and c.steps < 0]
        assert laid and all(c.pit == dug for c in laid), race
        assert new.pit == dug and geo.stair_layout(new, by_id).pit == dug, race
        _sound(res.doc)


def test_a_digging_races_short_joined_climb_is_a_dug_ramp():
    # Step 310 (S-310-Req-1, P-2-117): a joined stair too short for a pit (13u here) was a
    # built flight under its pit flag; it builds as step 304's dug straight ramp now. Seed 3
    # (10 u): step 311's whole-tile rooms left seed 1's joined pair level. Seed 5 (3.5 u) since
    # S-401 (goblin rooms small under one great hall): seed 3's rooms take no loop under the
    # hill, and seed 5 is the first from 3 with a short joined climb. Seed 56 since S-413 (a
    # clash moves a link's doors before it drops one): from seed 5 on, the replan keeps a loop
    # (no hall is cut) until 56, the first with a short joined climb. Seed 431 since S-416 (the
    # door moves before a U-route, facing rooms kept straight): from 56 to 430 the replan keeps
    # a loop but at 90, 125 and 394, whose cut halls make no short joined climb; 431 is the
    # first from 56 with one (19.9 u). Seed 453 since S-426 (dais rooms drawn big before their
    # sizes): from 431 to 452 the replan keeps a loop, but at 433, whose join is refused; 453 is the
    # first from 431 with a short joined climb (15.7 u). Eight rooms, seed 198, since step 439
    # (wings claim grown branches): five rooms lost the case, as six did at S-415 (seeds 453-1499
    # all plan the rooms again or refuse the join, but 1259, whose cut hall is level); 198 is the
    # first eight-room seed from 1 with a short joined climb (16.3 u). Seed 206 since warrens'
    # infested wings claim a branch by chance: of seeds 198-205 the cut halls (201, 204) take no
    # stair and the rest plan the rooms again; 206 is the first from 198 with a short joined
    # climb (5.5 u).
    from generators import geometry as geo
    plan = _plan(room_count=8, verticality="dramatic", dungeon_race="goblin")
    # 5 rooms: 56 to S-416, 431 to S-426, 453 to 439; 8 rooms: 198 to the warren's wings
    small = plan_to_spec(plan, seed=206).to_dict()
    res = apply_edits(small, [{"op": "set_topology", "shape": "looped"}], 1, 1, plan.to_dict())
    assert res.how == "full" and res.plan == {}, res.notes
    spec = _spec(res.doc)
    old = {c["id"] for c in small["corridors"]}
    new = next(c for c in spec.corridors if c.id not in old)
    assert new.steps < 0 and new.pit and 2 < abs(new.to_z - new.from_z) < 24, new
    lay = geo.stair_layout(new, {r.id: r for r in spec.rooms})
    assert lay.pit and lay.dug_ramp, lay
    _sound(res.doc)


def test_a_joined_loop_survives_a_replan():
    # Step 184 (S-184-Req-1, P-6-23): the applied op names the pair it joined, so a replan
    # (the same plan again, or "flatter") cuts the hall again; "no loops" drops it. Seed 2's loop
    # joins room_1-room_4 again since S-440 task 7 (a climax grown in place, not traded), as before
    # S-440 task 1 (a climax traded draws with its District's biggest room before placement, the
    # rooms laid anew), when it joined room_2-room_3.
    plan = _plan(room_count=5)
    small = plan_to_spec(plan, seed=2).to_dict()
    res = apply_edits(small, [{"op": "set_topology", "shape": "looped"}], 1, 1, plan.to_dict())
    op = res.applied[0]
    assert sorted(op["join"]) == ["room_1", "room_4"], op
    assert replay_edits(small, res.applied).doc == res.doc
    flat = plan_to_spec(_plan(room_count=5, verticality="flat"), seed=2).to_dict()
    again = replay_edits(flat, res.applied)
    assert again.rejected == [] and spec_cycle_rank(again.doc) == spec_cycle_rank(flat) + 1
    _sound(again.doc)
    # A pair a replan joins already (or draws apart) gives its loop to the nearest other pair.
    c0 = small["corridors"][0]
    taken = {**op, "join": [c0["from_room"], c0["to_room"]]}
    other = replay_edits(small, [taken])
    assert spec_cycle_rank(other.doc) == spec_cycle_rank(small) + 1, other.notes
    assert "a corridor joins them already" in other.notes[0]
    a, b = taken["join"]
    c, d = other.applied[0]["join"]
    assert [r["reason"] for r in other.rejected] == [
        f"set_topology: the loop joining {a} and {b} is cut between {c} and {d} instead: "
        "a corridor joins them already"], other.rejected
    linear = {"op": "set_topology", "shape": "linear"}
    assert replay_edits(small, res.applied + [linear]).doc == small


@pytest.mark.slow
def test_a_moved_loop_is_a_rebuild_warning():
    # Step 192 (S-192-Req-1, P-6-24): a rooms_seed rebuild that re-cuts the loop on another
    # pair (step 184's 5/5: room_2-room_3 would cross room_1 on the new rooms) says so in the
    # version's warnings, naming both pairs; one that cuts the same pair (5/2) says nothing.
    # Seed 3 since S-432 (the climax at the deep end, the way down on the main path): seed 5's
    # "more loops" plans the rooms again and joins no pair; 3 is the first seed from 1 whose
    # loop moves on the rebuild (room_2-room_3 to room_1-room_4). Seed 4 since S-440 (a climax
    # trades draws with its District's biggest room before placement): seed 2's loop moves on the
    # rebuild now (room_2-room_3 to room_1-room_4); 4 is the first seed from 2 whose rebuild cuts
    # the same pair (room_3-room_4).
    import dataclasses
    from generators.rebuild import replay
    for seed, moved in ((3, True), (4, False)):            # (5, True) until S-432, (2, False) until S-440
        plan = _plan(room_count=5)
        doc = plan_to_spec(plan, seed=seed).to_dict()
        res = apply_edits(doc, [{"op": "set_topology", "shape": "looped"}], 1, 1, plan.to_dict())
        a, b = res.applied[0]["join"]
        again = plan_to_spec(dataclasses.replace(plan, rooms_seed=7), seed=seed)
        c, d = replay_edits(again.to_dict(), res.applied).applied[0]["join"]
        out = replay(again, res.applied)
        said = [w for w in out.notes if w.startswith("edit_not_replayed:")]
        assert ({a, b} != {c, d}) == moved, (a, b, c, d)
        if moved:
            assert len(said) == 1 and (f"the loop joining {a} and {b} is cut between {c} and "
                                       f"{d} instead: no hall fits") in said[0], said
        else:
            assert said == [], said


# ---------------------------------------------------------------------------
# Through the edit route: the gate, and Undo
# ---------------------------------------------------------------------------

def _dir(root, zone, n):
    return root / zone / f"v{n}"


def _json(root, zone, n, ext):
    return json.loads((_dir(root, zone, n) / f"{zone}.{ext}.json").read_text(encoding="utf-8"))


def _hashes(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()}


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    if eq_path_from_env() is None:
        pytest.skip("EQ_PATH is not set (no EQ install to read)")
    mp = pytest.MonkeyPatch()
    root = tmp_path_factory.mktemp("edit_outdoor") / "web"
    root.mkdir()
    mp.setattr(app_mod, "OUTPUT_DIR", root)
    mp.setattr(app_mod, "FAILURE_LOG", root.parent / "failures.jsonl")
    mp.setattr(app_mod, "get_edit_interpreter", RuleEditInterpreter)
    mp.setattr(app_mod, "EDIT_CANDIDATES", 1)      # the first placement must pass the gate
    client = TestClient(app_mod.app)
    r = client.post("/api/generate", json={"controls": CONTROLS, "seed": SEED})
    assert r.status_code == 200, r.text
    yield client, root, r.json()["id"]
    mp.undo()


def _removable(v1):
    return next(r["id"] for r in v1["rooms"]
                if apply_edits(v1, [{"op": "remove_room", "target": r["id"]}], 1, 1).how)


@pytest.mark.parametrize("label", ["add a room", "remove a room", "more loops", "a bigger room"])
def test_each_op_builds_a_version_that_passes_the_gate_and_undo(server, label):
    client, root, zone = server
    v1 = _json(root, zone, 1, "spec")
    parent = _hashes(_dir(root, zone, 1))
    body = {"add a room": {"text": "add a room"},
            "remove a room": {"ops": [{"op": "remove_room", "target": _removable(v1)}]},
            "more loops": {"text": "more loops"},
            "a bigger room": {"ops": [{"op": "widen_room", "target": "room_1", "by": 0.25}]}}[label]
    r = client.post("/api/edit", json={"zone": zone, "version": 1, "seed": 11, **body})
    assert r.status_code == 200, r.text
    out = r.json()
    assert out["applied"] and out["how"] == "full" and out["diagnostics"] == [], out
    v2 = _json(root, zone, out["version"], "spec")
    _sound(v2)
    if label == "add a room":
        assert len(v2["rooms"]) == len(v1["rooms"]) + 1
    elif label == "remove a room":
        assert len(v2["rooms"]) == len(v1["rooms"]) - 1
    elif label == "a bigger room":
        w = {r["id"]: r["width"] for r in v1["rooms"]}
        assert next(r["width"] for r in v2["rooms"] if r["id"] == "room_1") > w["room_1"]
    else:
        assert spec_cycle_rank(v2) > spec_cycle_rank(v1)
        assert _json(root, zone, out["version"], "request")["plan"]["topology"] == "looped"
    assert _hashes(_dir(root, zone, 1)) == parent          # Undo opens these bytes
