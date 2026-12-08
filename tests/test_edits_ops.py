"""
tests/test_edits_ops.py
-----------------------
Step 61's edit ops through the edit route (S-61-Req-1, S-61-Req-2): ``add_region``,
``remove_region`` and ``set_verticality`` (``set_topology``: ``test_edits_topology.py``). Each applied op
makes the next version, whose saved spec (or, for a replan, request) differs from its parent's
only in what the op names; the parent's files are untouched, so Undo (opening the parent) gives
its bytes back; a bad argument is refused with its reason and nothing on disk changes; and a
``rooms_seed`` rebuild of the edited version keeps the edit (step 50).
Built ``.eqg`` files hold the client's art: they live in ``tmp_path`` only.
"""

from __future__ import annotations

import hashlib
import json

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from ai.edits import RuleEditInterpreter
from generators.decor.stock import eq_path_from_env
from generators.edits import _in_room
from generators.semantics import FLOOD_MATERIAL

pytestmark = pytest.mark.skipif(eq_path_from_env() is None,
                                reason="EQ_PATH is not set (no EQ install to read)")

#: A small dungeon that passes the gate on its pinned seed (test_edit_route's), no decor.
CONTROLS = {"zone_type": "dungeon", "room_count": 5, "decor": "none"}
SEED = 4
ROOMS_SEED = 9001


def _dir(root, zone, n):
    return root / zone / f"v{n}"


def _json(root, zone, n, ext):
    return json.loads((_dir(root, zone, n) / f"{zone}.{ext}.json").read_text(encoding="utf-8"))


def _eqg(root, zone, n):
    return (_dir(root, zone, n) / f"{zone}.eqg").read_bytes()[:-4]


def _hashes(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def _diff(a: dict, b: dict) -> set:
    return {k for k in set(a) | set(b) if a.get(k) != b.get(k)}


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    mp = pytest.MonkeyPatch()
    root = tmp_path_factory.mktemp("edit_ops") / "web"
    root.mkdir()
    mp.setattr(app_mod, "OUTPUT_DIR", root)
    mp.setattr(app_mod, "FAILURE_LOG", root.parent / "failures.jsonl")
    mp.setattr(app_mod, "get_edit_interpreter", RuleEditInterpreter)
    client = TestClient(app_mod.app)
    r = client.post("/api/generate", json={"controls": CONTROLS, "seed": SEED})
    assert r.status_code == 200, r.text
    yield client, root, r.json()["id"]
    mp.undo()


def _edit(client, zone, n, ops):
    r = client.post("/api/edit", json={"zone": zone, "version": n, "ops": ops})
    assert r.status_code == 200, r.text
    return r.json()


def _plain_room(spec: dict) -> dict:
    """A room off the entrance with no region in it."""
    return next(r for r in spec["rooms"] if r.get("role") != "entrance"
                and not any(_in_room(x, r) for x in spec["regions"]))


def _kinds_in(spec: dict, room_id: str) -> list:
    room = next(r for r in spec["rooms"] if r["id"] == room_id)
    return sorted(x["kind"] for x in spec["regions"] if _in_room(x, room))


@pytest.mark.slow
def test_region_ops_change_only_the_regions_and_undo_gives_the_parent_back(server):
    client, root, zone = server
    v1 = _json(root, zone, 1, "spec")
    room = _plain_room(v1)["id"]
    parent = _hashes(_dir(root, zone, 1))

    # Water: a region filling the room and the water surface's material; built in full.
    out = _edit(client, zone, 1, [{"op": "add_region", "target": room, "kind": "water"}])
    assert out["applied"] and out["how"] == "full", out["notes"]
    assert out["affected"] == {"rooms": [room], "corridors": []}
    wet = _json(root, zone, out["version"], "spec")
    assert _diff(v1, wet) == {"regions", "materials"}
    assert _kinds_in(wet, room) == ["water"]
    assert set(wet["materials"]) - set(v1["materials"]) == {FLOOD_MATERIAL}
    assert _eqg(root, zone, out["version"]) != _eqg(root, zone, 1)
    assert _hashes(_dir(root, zone, 1)) == parent          # Undo opens these bytes

    # Lava: a pool sunk in the floor, its pit and material too (step 246); built in full.
    lava = _edit(client, zone, 1, [{"op": "add_region", "target": room, "kind": "lava"}])
    assert lava["applied"] and lava["how"] == "full", lava["notes"]
    hot = _json(root, zone, lava["version"], "spec")
    assert _diff(v1, hot) == {"regions", "materials"} and set(_kinds_in(hot, room)) == {"lava"}
    assert _eqg(root, zone, lava["version"]) != _eqg(root, zone, 1)
    assert _hashes(_dir(root, zone, 1)) == parent

    # Draining the water: the parent's spec again, and its zone byte for byte.
    wet_n = out["version"]
    wet_files = _hashes(_dir(root, zone, wet_n))
    dry = _edit(client, zone, wet_n, [{"op": "remove_region", "target": room, "kind": "water"}])
    assert dry["applied"] and dry["how"] == "full", dry["notes"]
    drained = _json(root, zone, dry["version"], "spec")
    assert _diff(wet, drained) == {"regions", "materials"}
    assert drained == v1
    assert _eqg(root, zone, dry["version"]) == _eqg(root, zone, 1)
    assert _hashes(_dir(root, zone, wet_n)) == wet_files


@pytest.mark.slow
@pytest.mark.parametrize("kind", ["basin", "slime", "fissure"])
def test_each_pool_kind_is_built_and_taken_out_again(server, kind):
    """S-332-Req-1: a basin, a slime pool or a fissure (step 328's floor pools) added by an
    edit is built in full and kept by the build; taking it out gives the parent's spec and
    zone back byte for byte."""
    from generators.edits import POOL_KINDS, _edit_kind
    client, root, zone = server
    v1 = _json(root, zone, 1, "spec")
    parent = _hashes(_dir(root, zone, 1))
    room = _plain_room(v1)["id"]
    out = _edit(client, zone, 1, [{"op": "add_region", "target": room, "kind": kind}])
    assert out["applied"] and out["how"] == "full", out["notes"]
    added = _json(root, zone, out["version"], "spec")
    assert _diff(v1, added) == {"regions", "materials"}
    box = next(r for r in added["rooms"] if r["id"] == room)
    mine = [x for x in added["regions"] if _in_room(x, box)]
    assert mine and {(_edit_kind(x), x["kind"]) for x in mine} == {(kind, POOL_KINDS[kind])}
    assert _eqg(root, zone, out["version"]) != _eqg(root, zone, 1)
    assert _hashes(_dir(root, zone, 1)) == parent          # Undo opens these bytes

    back = _edit(client, zone, out["version"],
                 [{"op": "remove_region", "target": room, "kind": kind}])
    assert back["applied"] and back["how"] == "full", back["notes"]
    assert _json(root, zone, back["version"], "spec") == v1
    assert _eqg(root, zone, back["version"]) == _eqg(root, zone, 1)


@pytest.mark.slow
@pytest.mark.parametrize("op, field, reason", [
    ({"op": "add_region", "kind": "pvp"}, "invalid", "is not one of: water, lava, ice, basin, slime, fissure"),
    ({"op": "add_region"}, "invalid", "missing parameter kind"),
    ({"op": "remove_region"}, "rejected", "has no region"),
    ({"op": "remove_region", "kind": "lava"}, "rejected", "has no lava"),
])
def test_a_bad_region_edit_is_refused_and_changes_nothing(server, op, field, reason):
    client, root, zone = server
    room = _plain_room(_json(root, zone, 1, "spec"))["id"]
    before = _hashes(root)
    out = _edit(client, zone, 1, [{**op, "target": room}])
    assert out["applied"] is False and out["version"] is None
    assert reason in out[field][0]["reason"], out
    assert _hashes(root) == before


@pytest.mark.slow
def test_a_rooms_seed_rebuild_keeps_the_region_edit(server):
    client, root, zone = server
    room = _plain_room(_json(root, zone, 1, "spec"))["id"]
    out = _edit(client, zone, 1, [{"op": "add_region", "target": room, "kind": "water"}])
    assert out["applied"], out["notes"]
    v2 = out["version"]
    assert _json(root, zone, v2, "request")["edits"] == out["ops"]
    r = client.post("/api/rebuild", json={"zone": zone, "version": v2, "rooms_seed": ROOMS_SEED})
    assert r.status_code == 200, r.text
    assert not any(w.startswith("edit_not_replayed") for w in r.json()["warnings"])
    spec = _json(root, zone, r.json()["version_info"]["n"], "spec")
    assert spec["rooms_seed"] == ROOMS_SEED and "water" in _kinds_in(spec, room)
    assert FLOOD_MATERIAL in spec["materials"]


# ---------------------------------------------------------------------------
# set_verticality: the request planned again at the parent's seeds
# ---------------------------------------------------------------------------

def _floors(spec: dict) -> set:
    return {round(float(r["floor_z"]), 1) for r in spec["rooms"]}


@pytest.mark.slow
def test_set_verticality_plans_again_at_the_parents_seeds_and_keeps_its_edits(server):
    client, root, zone = server
    v1 = _json(root, zone, 1, "spec")
    assert _json(root, zone, 1, "request")["plan"]["verticality"] == "moderate"
    assert len(_floors(v1)) > 1, "the fixture needs a zone with more than one floor height"
    room = _plain_room(v1)["id"]
    was = next(r for r in v1["rooms"] if r["id"] == room).get("semantic_type")
    kind = "forge" if was != "forge" else "vault"
    pur = _edit(client, zone, 1, [{"op": "set_purpose", "target": room, "type": kind}])
    assert pur["applied"], pur["notes"]
    v2 = pur["version"]
    parent = _hashes(_dir(root, zone, v2))

    out = _edit(client, zone, v2, [{"op": "set_verticality", "delta": -1}])
    assert out["applied"] and out["how"] == "full", out["notes"]
    assert out["ops"] == [{"op": "set_verticality", "level": "flat"}]
    v3 = out["version"]
    # The request: only the verticality differs; the seeds and the kept edits are the parent's.
    req2, req3 = _json(root, zone, v2, "request"), _json(root, zone, v3, "request")
    assert _diff(req2["plan"], req3["plan"]) == {"verticality"}
    assert req3["plan"]["verticality"] == req3["controls"]["verticality"] == "flat"
    assert req3["seed"] == req2["seed"] and req3["edits"] == req2["edits"]
    # The build: the same zone's seeds and rooms, on one floor, the purpose replayed.
    flat = _json(root, zone, v3, "spec")
    assert {k: flat.get(k) for k in ("seed", "rooms_seed", "zone_type", "dungeon_theme")} == \
        {k: v1.get(k) for k in ("seed", "rooms_seed", "zone_type", "dungeon_theme")}
    assert len(_floors(flat)) == 1
    assert next(r for r in flat["rooms"] if r["id"] == room)["semantic_type"] == kind
    assert _hashes(_dir(root, zone, v2)) == parent          # Undo opens these bytes

    # Back up a step: the parent's plan again, so its zone byte for byte.
    back = _edit(client, zone, v3, [{"op": "set_verticality", "level": "moderate"}])
    assert back["applied"], back["notes"]
    assert _json(root, zone, back["version"], "spec") == _json(root, zone, v2, "spec")
    assert _eqg(root, zone, back["version"]) == _eqg(root, zone, v2)

    # A rooms reroll of the flat version stays flat (the level rides in the request).
    r = client.post("/api/rebuild", json={"zone": zone, "version": v3, "rooms_seed": ROOMS_SEED})
    assert r.status_code == 200, r.text
    assert len(_floors(_json(root, zone, r.json()["version_info"]["n"], "spec"))) == 1


@pytest.mark.slow
@pytest.mark.parametrize("op, field, reason", [
    ({"op": "set_verticality", "level": "moderate"}, "rejected", "the zone is already moderate"),
    ({"op": "set_verticality", "delta": 0}, "invalid", "delta must be -1 or 1"),
    ({"op": "set_verticality", "level": "steep"}, "invalid",
     "is not one of: flat, moderate, dramatic"),
])
def test_a_bad_verticality_edit_is_refused_and_changes_nothing(server, op, field, reason):
    client, root, zone = server
    before = _hashes(root)
    out = _edit(client, zone, 1, [op])
    assert out["applied"] is False and out["version"] is None
    assert reason in out[field][0]["reason"], out
    assert _hashes(root) == before
