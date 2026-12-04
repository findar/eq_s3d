"""
tests/test_edits_rooms.py
-------------------------
Step 85's ``add_room`` and ``remove_room`` (S-85-Req-1, P-6-1, P-6-12): a new room hangs off
its anchor by a straight level corridor through free space; a removal takes the room, its
corridors and what stands in it, and is refused when it would cut the zone. Either way each
District's ``room_ids``, ``entrance_room``, ``climax_room`` and ``threshold_corridor`` stay true.
Through the edit route each op makes a version that passes the gate, and the parent's files are
untouched (Undo opens them). Built ``.eqg`` files hold the client's art: they live in
``tmp_path`` only.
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
from generators.edits import _walkable_both_ways, apply_edits, replay_edits, solvable
from generators.routing import corridor_route
from generators.zone_spec import CorridorSpec, DistrictSpec, RoomSpec, ZoneSpec

#: label -> (ZonePlan fields, seed): a classic and a districted graph dungeon, and a city.
PLANS = {
    "classic": (dict(zone_type="dungeon", room_count=8, layout="classic", locks=1), 3),
    "graph": (dict(zone_type="dungeon", room_count=12, layout="graph", districts=True), 2),
    "city": (dict(zone_type="city"), 5),
}


@pytest.fixture(scope="module")
def docs():
    out = {}
    for label, (fields, seed) in PLANS.items():
        spec = plan_to_spec(ZonePlan(name=f"rm_{label}", **fields).validate(), seed=seed)
        out[label] = {**spec.to_dict(), "decor_layers": []}
    return out


def _links_true(doc: dict) -> None:
    """P-6-12: every District names rooms and a corridor that are there, its own."""
    rooms = {r["id"]: r for r in doc["rooms"]}
    cors = {c["id"]: c for c in doc["corridors"]}
    for d in doc.get("districts") or ():
        mine = [r["id"] for r in doc["rooms"] if r.get("district", 0) == d["id"]]
        assert d["room_ids"] == mine and mine
        assert d["entrance_room"] in mine and d["climax_room"] in mine
        if d["id"] == 0:
            assert rooms[d["entrance_room"]]["role"] == "entrance"
        else:
            c = cors[d["threshold_corridor"]]
            ends = {rooms[c["from_room"]]["district"], rooms[c["to_room"]]["district"]}
            assert d["id"] in ends and len(ends) == 2 and c.get("threshold")
            assert d["entrance_room"] in (c["from_room"], c["to_room"])


def _sound(doc: dict) -> None:
    assert _walkable_both_ways(doc) == []
    assert solvable(doc)
    _links_true(doc)


def _depths_and_returns_true(doc: dict) -> None:
    """P-6-15: every room's ``graph_depth`` is its corridor hops from the entrance as the
    player walks them, and every ``drop_return`` corridor's District pair has other links, all
    drops."""
    from collections import deque

    from generators.edits import gate_graph
    from generators.layout import gate_adjacency
    g = gate_graph(doc)
    adj = gate_adjacency(g.edges, g.oneway)
    hops, todo = {g.entrance: 0}, deque([g.entrance])
    while todo:
        cur = todo.popleft()
        for nxt, _k in adj[cur]:
            if nxt not in hops:
                hops[nxt] = hops[cur] + 1
                todo.append(nxt)
    assert [r.get("graph_depth", 0) for r in doc["rooms"]] == [hops[i] for i in range(len(g.ids))]
    district = {r["id"]: r.get("district", 0) for r in doc["rooms"]}

    def pair(c):
        return {district[c["from_room"]], district[c["to_room"]]}

    for c in doc["corridors"]:
        if c.get("drop_return"):
            others = [o for o in doc["corridors"] if o is not c and pair(o) == pair(c)]
            assert others and all(o.get("drop", 0) > 0 for o in others), c["id"]


# ---------------------------------------------------------------------------
# The words
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, op", [
    ("add a room", {"op": "add_room", "count": 1}),
    ("add a forge room off room 2", {"op": "add_room", "target": "room_2", "count": 1,
                                     "type": "forge"}),
    ("remove room 3", {"op": "remove_room", "target": "room_3"}),
])
def test_the_room_words(text, op):
    doc = {"rooms": [{"id": f"room_{i}", "role": "standard"} for i in range(6)]}
    assert RuleEditInterpreter().interpret(text, doc)[0] == [op]


# ---------------------------------------------------------------------------
# add_room on the spec
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("label", list(PLANS))
@pytest.mark.parametrize("count", [1, 3])
def test_add_room_hangs_new_rooms_off_the_anchor(docs, label, count):
    doc = docs[label]
    # The anchor a drawn add picks: a room with free space beside it.
    anchor = apply_edits(doc, [{"op": "add_room", "count": count}], 7, 1).applied[0]["target"]
    op = {"op": "add_room", "target": anchor, "count": count}
    res = apply_edits(doc, [op], 7, 1)
    assert res.how == "full" and res.changed == ["rooms", "corridors"], res.notes
    new = res.doc["rooms"][len(doc["rooms"]):]
    assert len(new) == count and len(res.doc["corridors"]) == len(doc["corridors"]) + count
    assert [r["id"] for r in doc["rooms"]] == [r["id"] for r in res.doc["rooms"][:len(doc["rooms"])]]
    spec = ZoneSpec.from_dict({k: v for k, v in res.doc.items() if k != "decor_layers"})
    rooms = {r.id: r for r in spec.rooms}
    for room in new:
        cor = next(c for c in spec.corridors if c.to_room == room["id"])
        assert cor.from_z == cor.to_z == rooms[cor.from_room].floor_z == room["floor_z"]
        assert corridor_route(cor, rooms).kind == "straight"
        assert room["district"] == rooms[anchor].district
    assert anchor in res.affected_rooms
    assert all(r["id"] in res.affected_rooms for r in new)
    _sound(res.doc)
    _depths_and_returns_true(res.doc)
    # The applied op names its draw: replaying it (a replan) adds the same rooms.
    applied = res.applied[0]
    assert applied["target"] == anchor and isinstance(applied["seed"], int)
    assert replay_edits(doc, [applied]).doc == res.doc
    assert apply_edits(doc, [op], 7, 1).doc == res.doc


def test_add_room_with_no_anchor_draws_one_and_takes_a_purpose(docs):
    doc = docs["graph"]
    res = apply_edits(doc, [{"op": "add_room", "type": "forge"}], 7, 1)
    assert res.how == "full", res.notes
    assert res.applied[0]["target"] in {r["id"] for r in doc["rooms"]}
    assert res.doc["rooms"][-1]["semantic_type"] == "forge"
    _sound(res.doc)


def test_add_room_is_refused_on_a_wilderness():
    # An outdoor dungeon takes it since step 93 (tests/test_edits_outdoor.py).
    res = apply_edits({"zone_type": "wilderness", "rooms": [{"id": "room_0"}]},
                      [{"op": "add_room"}], 7, 1)
    assert res.how is None and "a wilderness has no rooms" in res.rejected[0]["reason"]


# ---------------------------------------------------------------------------
# remove_room on the spec
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("label", list(PLANS))
def test_every_removal_applies_soundly_or_is_refused_with_a_reason(docs, label):
    doc = docs[label]
    applied = 0
    for room in doc["rooms"]:
        res = apply_edits(doc, [{"op": "remove_room", "target": room["id"]}], 7, 1)
        if res.how is None:
            reason = res.rejected[0]["reason"]
            assert any(w in reason for w in ("is the entrance", "would cut off", "a bridge crosses",
                                             "key can't be had")), reason
            continue
        applied += 1
        ids = [r["id"] for r in res.doc["rooms"]]
        assert room["id"] not in ids and len(ids) == len(doc["rooms"]) - 1
        assert all(room["id"] not in (c["from_room"], c["to_room"]) for c in res.doc["corridors"])
        assert all(g["key_room_id"] != room["id"] for g in res.doc["gates"])
        assert room["id"] not in ((res.doc.get("layout") or {}).get("rooms") or {})
        # Every pacing group keeps a climax.
        assert any(r["role"] == "climax" for r in res.doc["rooms"])
        _sound(res.doc)
        _depths_and_returns_true(res.doc)
    assert applied


def test_each_district_record_removed_in_turn_is_picked_again(docs):
    """S-161-Req-1: an intrusion zone of three Districts whose breaches let a removal take a
    District's entrance, its climax or the far end of its Threshold. After each, every record
    names what is there, every depth is true, and a District whose records all stayed is as it
    was (P-6-Req-2)."""
    fields = dict(zone_type="dungeon", room_count=18, layout="graph", districts=True,
                  district_relationship="intrusion")
    doc = {**plan_to_spec(ZonePlan(name="rm_rec", **fields).validate(), seed=4).to_dict(),
           "decor_layers": []}
    cors = {c["id"]: c for c in doc["corridors"]}
    taken = set()
    for d in doc["districts"]:
        targets = {"entrance": d["entrance_room"], "climax": d["climax_room"]}
        if d["threshold_corridor"]:
            c = cors[d["threshold_corridor"]]
            targets["threshold"] = c["from_room"] if c["to_room"] == d["entrance_room"] \
                else c["to_room"]
        for record, rid in targets.items():
            res = apply_edits(doc, [{"op": "remove_room", "target": rid}], 7, 1)
            if res.how is None:
                continue
            taken.add(record)
            _links_true(res.doc)
            _depths_and_returns_true(res.doc)
            kept = {c["id"] for c in res.doc["corridors"]}
            for old, new in zip(doc["districts"], res.doc["districts"]):
                if rid not in (old["entrance_room"], old["climax_room"]) \
                        and old["threshold_corridor"] in kept | {None}:
                    assert {**old, "room_ids": []} == {**new, "room_ids": []}, (rid, old["id"])
    assert taken == {"entrance", "climax", "threshold"}


def test_removing_a_cut_room_or_the_entrance_is_refused(docs):
    doc = docs["graph"]
    entrance = next(r["id"] for r in doc["rooms"] if r["role"] == "entrance")
    res = apply_edits(doc, [{"op": "remove_room", "target": entrance}], 7, 1)
    assert res.how is None and "is the entrance" in res.rejected[0]["reason"]
    hub = next(r["id"] for r in doc["rooms"]
               if "would cut off" in (apply_edits(doc, [{"op": "remove_room", "target": r["id"]}],
                                                  7, 1).notes[0]))
    res = apply_edits(doc, [{"op": "remove_room", "target": hub},
                            {"op": "set_decor_level", "level": "sparse"}], 7, 1)
    assert res.rejected[0]["op"]["target"] == hub and res.how == "partial"


def _square() -> dict:
    """Four rooms in a ring: District 0 (room_0 the entrance, room_1) and District 1 (room_2 its
    entrance by the Threshold corr_1, room_3 its climax), corr_3 a second way into room_3."""
    at = [(0, 0), (200, 0), (200, 200), (0, 200)]
    rooms = [RoomSpec(id=f"room_{i}", center_x=x, center_y=y, width=100, depth=100, height=40,
                      district=0 if i < 2 else 1, graph_depth=i,
                      role={0: "entrance", 3: "climax"}.get(i, "standard"))
             for i, (x, y) in enumerate(at)]
    ends = [((48, 0), (152, 0), 0, 1), ((200, 48), (200, 152), 1, 2),
            ((152, 200), (48, 200), 2, 3), ((0, 48), (0, 152), 0, 3)]
    cors = [CorridorSpec(id=f"corr_{k}", from_x=a[0], from_y=a[1], to_x=b[0], to_y=b[1],
                         width=18, height=15, from_room=f"room_{i}", to_room=f"room_{j}",
                         threshold=k == 1)
            for k, (a, b, i, j) in enumerate(ends)]
    walls = {0: ["E", "N"], 1: ["W", "N"], 2: ["S", "W"], 3: ["E", "S"]}
    for i, r in enumerate(rooms):
        r.open_walls = walls[i]
    spec = ZoneSpec(name="sq", rooms=rooms, corridors=cors, districts=[
        DistrictSpec(id=0, entrance_room="room_0", climax_room="room_1",
                     room_ids=["room_0", "room_1"]),
        DistrictSpec(id=1, entrance_room="room_2", climax_room="room_3",
                     room_ids=["room_2", "room_3"], threshold_corridor="corr_1")])
    return spec.to_dict()


def test_a_district_whose_entrance_goes_is_entered_by_its_other_link():
    res = apply_edits(_square(), [{"op": "remove_room", "target": "room_2"}], 7, 1)
    assert res.how == "full", res.notes
    d = res.doc["districts"][1]
    assert (d["room_ids"], d["entrance_room"], d["climax_room"], d["threshold_corridor"]) == \
           (["room_3"], "room_3", "room_3", "corr_3")
    assert [c["id"] for c in res.doc["corridors"] if c.get("threshold")] == ["corr_3"]
    # The walls the gone corridors came through close again.
    walls = {r["id"]: r["open_walls"] for r in res.doc["rooms"]}
    assert walls == {"room_0": ["E", "N"], "room_1": ["W"], "room_3": ["S"]}
    _links_true(res.doc)


def test_a_removal_makes_every_depth_true_and_drops_an_orphan_return():
    """P-6-15: room_2 goes with corr_1 (a drop from room_1, District 1's one other link), so
    room_3 is one hop in by corr_3 now, and corr_3 is no drop's way back any more."""
    doc = _square()
    doc["corridors"][1]["drop"] = 6.0
    doc["corridors"][3]["drop_return"] = True
    _depths_and_returns_true({**doc, "rooms": [{**r, "graph_depth": d} for r, d
                                               in zip(doc["rooms"], (0, 1, 2, 1))]})
    res = apply_edits(doc, [{"op": "remove_room", "target": "room_2"}], 7, 1)
    assert res.how == "full", res.notes
    assert {r["id"]: r.get("graph_depth", 0) for r in res.doc["rooms"]} == \
           {"room_0": 0, "room_1": 1, "room_3": 1}
    assert not any(c.get("drop_return") for c in res.doc["corridors"])
    assert "corr_3 is no longer a drop's way back" in res.notes[0]
    _depths_and_returns_true(res.doc)


def test_a_district_whose_climax_goes_takes_its_deepest_room():
    res = apply_edits(_square(), [{"op": "remove_room", "target": "room_3"}], 7, 1)
    assert res.how == "full", res.notes
    d = res.doc["districts"][1]
    assert (d["room_ids"], d["climax_room"]) == (["room_2"], "room_2")
    assert next(r for r in res.doc["rooms"] if r["id"] == "room_2")["role"] == "climax"
    _links_true(res.doc)


# ---------------------------------------------------------------------------
# Through the edit route: the gate, and Undo
# ---------------------------------------------------------------------------

CONTROLS = {"zone_type": "dungeon", "room_count": 12, "layout": "graph", "districts": True,
            "decor": "none"}
SEED = 2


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
    root = tmp_path_factory.mktemp("edit_rooms") / "web"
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


def _edit(client, zone, body):
    r = client.post("/api/edit", json={"zone": zone, "version": 1, "seed": 11, **body})
    assert r.status_code == 200, r.text
    return r.json()


def test_add_room_builds_a_version_that_passes_the_gate_and_undo(server):
    client, root, zone = server
    v1 = _json(root, zone, 1, "spec")
    parent = _hashes(_dir(root, zone, 1))
    out = _edit(client, zone, {"text": "add two rooms"})
    assert out["applied"] and out["how"] == "full" and out["diagnostics"] == [], out
    v2 = _json(root, zone, out["version"], "spec")
    assert len(v2["rooms"]) == len(v1["rooms"]) + 2
    _sound(v2)
    side = _json(root, zone, out["version"], "zone")
    assert side["version"]["changed"] == ["rooms", "corridors"]
    assert _json(root, zone, out["version"], "request")["edits"] == out["ops"]
    assert _hashes(_dir(root, zone, 1)) == parent          # Undo opens these bytes


def test_remove_room_builds_a_version_that_passes_the_gate_and_undo(server):
    client, root, zone = server
    v1 = _json(root, zone, 1, "spec")
    parent = _hashes(_dir(root, zone, 1))
    climax = next(r["id"] for r in v1["rooms"] if r["role"] == "climax"
                  and apply_edits(v1, [{"op": "remove_room", "target": r["id"]}], 1, 1).how)
    out = _edit(client, zone, {"ops": [{"op": "remove_room", "target": climax}]})
    assert out["applied"] and out["how"] == "full" and out["diagnostics"] == [], out
    v2 = _json(root, zone, out["version"], "spec")
    assert climax not in {r["id"] for r in v2["rooms"]}
    _sound(v2)
    assert _hashes(_dir(root, zone, 1)) == parent          # Undo opens these bytes


def test_a_removal_that_cuts_the_zone_changes_nothing(server):
    client, root, zone = server
    v1 = _json(root, zone, 1, "spec")
    cut = next(r["id"] for r in v1["rooms"] if r["role"] != "entrance"
               and "would cut off" in apply_edits(
                   v1, [{"op": "remove_room", "target": r["id"]}], 1, 1).notes[0])
    before = _hashes(root)
    out = _edit(client, zone, {"ops": [{"op": "remove_room", "target": cut}]})
    assert out["applied"] is False and out["version"] is None
    assert "would cut off" in out["rejected"][0]["reason"]
    assert _hashes(root) == before
