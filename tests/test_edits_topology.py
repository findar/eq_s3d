"""
tests/test_edits_topology.py
----------------------------
Step 73's ``set_topology`` (S-73-Req-1): "more loops", "fewer loops" and "linear" plan the
zone again at its parent's seeds with the plan's ``topology`` set, and the layout's loop
control (``generators.layout.shape_topology``) joins the rooms that way. Each wording applies,
the loop count moves the way it asks, the parent's files are untouched (Undo opens them), and
a bad argument is refused with nothing on disk changed. Built ``.eqg`` files hold the client's
art: they live in ``tmp_path`` only.
"""

from __future__ import annotations

import hashlib
import json

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from ai.edits import RuleEditInterpreter, validate
from generators.decor.stock import eq_path_from_env
from generators.edits import apply_edits
from generators.layout import cycle_rank, shape_topology, spec_cycle_rank, trim_topology
from generators.zone_spec import RoomSpec

#: A dungeon big enough to hold loops; its seed draws two (the fixture checks it has some).
CONTROLS = {"zone_type": "dungeon", "room_count": 12, "decor": "none"}
SEED = 6


# ---------------------------------------------------------------------------
# The words and the op (no build)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text, op", [
    ("more loops", {"op": "set_topology", "shape": "looped"}),
    ("fewer loops", {"op": "set_topology", "delta": -1}),
    ("make it less loopy", {"op": "set_topology", "delta": -1}),
    ("make it linear", {"op": "set_topology", "shape": "linear"}),
    ("no loops", {"op": "set_topology", "shape": "linear"}),
])
def test_the_topology_words(text, op):
    ops, _notes, _name = RuleEditInterpreter().interpret(text, {"rooms": []})
    assert ops == [op]


@pytest.mark.parametrize("op, reason", [
    ({"op": "set_topology"}, "needs one of shape, delta"),
    ({"op": "set_topology", "delta": 0}, "delta must be -1 or 1"),
    ({"op": "set_topology", "shape": "spiral"}, "is not one of: linear, branching, looped"),
])
def test_a_bad_topology_op_is_invalid(op, reason):
    good, bad = validate([op], {"rooms": []})
    assert good == [] and bad[0]["why"] == "schema" and reason in bad[0]["reason"]


def _ring(n):
    """``n`` rooms in a row 40 u apart, joined in a chain plus one loop (0-1-2-0)."""
    rooms = [RoomSpec(id=f"room_{i}", center_x=40.0 * i, center_y=0.0,
                      width=20.0, depth=20.0, height=10.0) for i in range(n)]
    return rooms, [(i, i + 1) for i in range(n - 1)] + [(0, 2)]


def test_the_loop_control_shapes_the_graph():
    rooms, edges = _ring(8)
    assert cycle_rank(8, edges) == 1
    tree = shape_topology("linear", rooms, edges)
    assert cycle_rank(8, tree) == 0 and len(tree) == 7
    more = shape_topology("looped", rooms, edges, spare=2, reach=2.0)
    assert cycle_rank(8, more) == 3 and more[:len(edges)] == edges
    # Branching (S-432-Req-3) keeps the loop; on a line its forks would run through the room
    # between, so it leaves the line be (the zigzag below forks).
    assert shape_topology("branching", rooms, edges) == edges
    # The spares past the loops asked for come off again, the added ones only, the last first.
    added = {frozenset(e) for e in more[len(edges):]}
    trimmed = list(more)
    assert trim_topology("looped", 8, trimmed, 2, added)
    assert cycle_rank(8, trimmed) == 2 and trimmed == more[:len(trimmed)]


def test_branching_forks_dead_ends_and_hubs_and_keeps_the_loops():
    """S-432-Req-3: a room in line on a branch becomes a dead end off a fork, so dead ends and
    hubs (4 or more links) go up, the loops and the link count stay, and every room stays
    joined. ``n`` rooms on a zigzag 40 u apart, a chain plus one loop (0-1-2-0)."""
    n = 8
    rooms = [RoomSpec(id=f"room_{i}", center_x=40.0 * i, center_y=30.0 * (i % 2),
                      width=20.0, depth=20.0, height=10.0) for i in range(n)]
    edges = [(i, i + 1) for i in range(n - 1)] + [(0, 2)]
    forked = shape_topology("branching", rooms, edges)

    def degree(es):
        return [sum(i in e[:2] for e in es) for i in range(n)]
    assert cycle_rank(n, forked) == cycle_rank(n, edges) == 1 and len(forked) == len(edges)
    # Forks stop while one more would take the share past BRANCHING_DEAD (0.39 of 8: 3.12),
    # so 3 dead ends, not 4: a fork past it built some zones over their dead-end band.
    assert degree(edges).count(1) == 1 and degree(forked).count(1) == 3
    assert sum(d >= 4 for d in degree(edges)) == 0 and sum(d >= 4 for d in degree(forked)) == 1
    assert max(degree(forked)) <= 4                      # LOOP_DEGREE
    # A placement's throat stays where it is.
    held = shape_topology("branching", rooms, edges, keep=[(2, 3), (3, 4)])
    assert (2, 3) in held and (3, 4) in held


def _spec(zone_type="dungeon", loops=True):
    rooms, edges = _ring(5)
    if not loops:
        edges = edges[:-1]
    return {"zone_type": zone_type, "rooms": [{"id": r.id} for r in rooms],
            "corridors": [{"id": f"corr_{k}", "from_room": f"room_{a}", "to_room": f"room_{b}"}
                          for k, (a, b) in enumerate(edges)]}


@pytest.mark.parametrize("plan, op, why", [
    ({"topology": "looped"}, {"op": "set_topology", "delta": 1}, "already looped"),
    ({"topology": "branching"}, {"op": "set_topology", "shape": "branching"},
     "already branching"),
    ({"topology": "linear"}, {"op": "set_topology", "delta": -1}, "no loops to take away"),
    (None, {"op": "set_topology", "shape": "looped"}, "no saved plan"),
])
def test_a_topology_edit_that_changes_nothing_is_rejected(plan, op, why):
    res = apply_edits(_spec(), [op], 1, 1, plan)
    assert res.how is None and why in res.rejected[0]["reason"]


def test_fewer_loops_on_a_zone_with_none_and_a_wilderness_are_rejected():
    res = apply_edits(_spec(loops=False), [{"op": "set_topology", "delta": -1}], 1, 1, {})
    assert "no loops to take away" in res.rejected[0]["reason"]
    # An outdoor dungeon takes it since step 93 (tests/test_edits_outdoor.py).
    res = apply_edits(_spec("wilderness"), [{"op": "set_topology", "shape": "looped"}],
                      1, 1, {})
    assert "a wilderness has no rooms to join another way" in res.rejected[0]["reason"]


@pytest.mark.parametrize("plan, op, shape", [
    ({}, {"op": "set_topology", "shape": "looped"}, "looped"),
    ({}, {"op": "set_topology", "delta": 1}, "looped"),
    ({}, {"op": "set_topology", "delta": -1}, "linear"),
    ({"topology": "looped"}, {"op": "set_topology", "delta": -1}, "branching"),
])
def test_a_topology_edit_replans(plan, op, shape):
    res = apply_edits(_spec(), [op], 1, 1, plan)
    assert res.how == "full" and res.plan == {"topology": shape}
    assert res.applied == [{"op": "set_topology", "shape": shape}] and res.changed == ["topology"]


# ---------------------------------------------------------------------------
# Through the edit route
# ---------------------------------------------------------------------------

def _dir(root, zone, n):
    return root / zone / f"v{n}"


def _json(root, zone, n, ext):
    return json.loads((_dir(root, zone, n) / f"{zone}.{ext}.json").read_text(encoding="utf-8"))


def _hashes(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def _diff(a: dict, b: dict) -> set:
    return {k for k in set(a) | set(b) if a.get(k) != b.get(k)}


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    if eq_path_from_env() is None:
        pytest.skip("EQ_PATH is not set (no EQ install to read)")
    mp = pytest.MonkeyPatch()
    root = tmp_path_factory.mktemp("edit_topology") / "web"
    root.mkdir()
    mp.setattr(app_mod, "OUTPUT_DIR", root)
    mp.setattr(app_mod, "FAILURE_LOG", root.parent / "failures.jsonl")
    mp.setattr(app_mod, "get_edit_interpreter", RuleEditInterpreter)
    client = TestClient(app_mod.app)
    r = client.post("/api/generate", json={"controls": CONTROLS, "seed": SEED})
    assert r.status_code == 200, r.text
    zone = r.json()["id"]
    assert spec_cycle_rank(_json(root, zone, 1, "spec")) > 0, "the fixture needs a zone with loops"
    yield client, root, zone
    mp.undo()


def _edit(client, zone, n, text):
    r = client.post("/api/edit", json={"zone": zone, "version": n, "text": text})
    assert r.status_code == 200, r.text
    return r.json()


def _replanned(root, zone, parent, out, shape):
    """The edit's version: only the plan's topology differs from its parent's request, at
    the parent's seeds."""
    assert out["applied"] and out["how"] == "full", out["notes"]
    assert out["ops"] == [{"op": "set_topology", "shape": shape}]
    req0, req1 = _json(root, zone, parent, "request"), _json(root, zone, out["version"], "request")
    assert _diff(req0["plan"], req1["plan"]) == {"topology"}
    assert req1["plan"]["topology"] == req1["controls"]["topology"] == shape
    assert req1["seed"] == req0["seed"]
    return _json(root, zone, out["version"], "spec")


@pytest.mark.slow
def test_more_then_fewer_loops_and_undo(server):
    client, root, zone = server
    v1 = _json(root, zone, 1, "spec")
    parent = _hashes(_dir(root, zone, 1))

    more = _edit(client, zone, 1, "more loops")
    looped = _replanned(root, zone, 1, more, "looped")
    assert spec_cycle_rank(looped) > spec_cycle_rank(v1)
    assert looped["seed"] == v1["seed"] and len(looped["rooms"]) == len(v1["rooms"])
    assert _hashes(_dir(root, zone, 1)) == parent          # Undo opens these bytes

    # Fewer loops on the looped version: branching, v1's loops as drawn, its side ways forked
    # into dead ends where one forks (S-432-Req-3; this zone's rooms in line are all on its
    # main way or its loops, so none does), on v1's rooms at v1's seed.
    n = more["version"]
    kept = _hashes(_dir(root, zone, n))
    fewer = _edit(client, zone, n, "fewer loops")
    back = _replanned(root, zone, n, fewer, "branching")
    assert spec_cycle_rank(back) == spec_cycle_rank(v1) < spec_cycle_rank(looped)
    assert back["seed"] == v1["seed"] and len(back["rooms"]) == len(v1["rooms"])
    assert _dead_ends(back) >= _dead_ends(v1)
    assert _hashes(_dir(root, zone, n)) == kept


def _dead_ends(spec):
    """The rooms with one link (the way in from outside is no link)."""
    links = [c for c in spec["corridors"] if not c.get("entryway")]
    return sum(sum(r["id"] in (c["from_room"], c["to_room"]) for c in links) == 1
               for r in spec["rooms"])


@pytest.mark.slow
@pytest.mark.parametrize("text", ["make it linear", "fewer loops"])
def test_linear_and_fewer_loops_take_every_loop_out(server, text):
    client, root, zone = server
    v1 = _json(root, zone, 1, "spec")
    parent = _hashes(_dir(root, zone, 1))
    out = _edit(client, zone, 1, text)
    linear = _replanned(root, zone, 1, out, "linear")
    assert spec_cycle_rank(linear) == 0 < spec_cycle_rank(v1)
    links = [c for c in linear["corridors"] if not c.get("entryway")]   # step 346's way in is no link
    assert len(links) == len(linear["rooms"]) - 1
    assert _hashes(_dir(root, zone, 1)) == parent          # Undo opens these bytes


@pytest.mark.slow
@pytest.mark.parametrize("ops, field, reason", [
    ([{"op": "set_topology", "shape": "looped", "join": ["room_0", "room_1"]}], "rejected",
     "only a hill's rooms are joined"),
    ([{"op": "set_topology", "delta": 0}], "invalid", "delta must be -1 or 1"),
    ([{"op": "set_topology", "shape": "spiral"}], "invalid",
     "is not one of: linear, branching, looped"),
])
def test_a_bad_topology_edit_is_refused_and_changes_nothing(server, ops, field, reason):
    client, root, zone = server
    before = _hashes(root)
    r = client.post("/api/edit", json={"zone": zone, "version": 1, "ops": ops})
    assert r.status_code == 200, r.text
    out = r.json()
    assert out["applied"] is False and out["version"] is None
    assert reason in out[field][0]["reason"], out
    assert _hashes(root) == before


# ---------------------------------------------------------------------------
# No room for a loop (S-85-Req-2, P-6-10)
# ---------------------------------------------------------------------------

#: A 5-room graph dungeon whose rooms take no new loop (P-6-10: seeds 1-6 all take none). Seed 2
#: since S-416: a clash now moves a link's doors before it drops one, so a loop fits seed 1's
#: rooms (and 3, 4 and 5's); 2 is the first from 1 whose rooms take none. Seed 6 since S-440 (a
#: climax trades draws with its District's biggest room before placement): a loop fits seed 2's
#: rooms (and 3, 4 and 5's); 6 is the first from 2 whose rooms take none.
SMALL = {"zone_type": "dungeon", "room_count": 5, "decor": "none"}
SMALL_SEED = 6                     # 1 until S-416, 2 until S-440


def test_more_loops_with_no_room_for_one_is_refused_on_the_spec():
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    plan = ZonePlan(name="small", zone_type="dungeon", room_count=5).validate()
    doc = plan_to_spec(plan, seed=SMALL_SEED).to_dict()
    res = apply_edits(doc, [{"op": "set_topology", "shape": "looped"}], 1, 1, plan.to_dict())
    assert res.how is None and res.plan == {}
    assert res.rejected[0]["reason"] == ("set_topology: no more loops fit these rooms "
                                         "(0 as drawn); the zone is unchanged")


def test_more_loops_on_a_small_zone_makes_no_version(tmp_path, monkeypatch):
    if eq_path_from_env() is None:
        pytest.skip("EQ_PATH is not set (no EQ install to read)")
    root = tmp_path / "web"
    root.mkdir()
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", root)
    monkeypatch.setattr(app_mod, "FAILURE_LOG", tmp_path / "failures.jsonl")
    monkeypatch.setattr(app_mod, "get_edit_interpreter", RuleEditInterpreter)
    client = TestClient(app_mod.app)
    r = client.post("/api/generate", json={"controls": SMALL, "seed": SMALL_SEED})
    assert r.status_code == 200, r.text
    zone = r.json()["id"]
    before = _hashes(root)
    out = _edit(client, zone, 1, "more loops")
    assert out["applied"] is False and out["version"] is None and out["build"] is None
    assert "no more loops fit these rooms" in out["rejected"][0]["reason"], out
    assert _hashes(root) == before
