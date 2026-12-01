"""
tests/test_edits_ops.py
-----------------------
Step 61's edit ops through the edit route (S-61-Req-1, S-61-Req-2): ``add_region`` and
``remove_region``. Each applied op makes the next version, whose saved spec differs from its
parent's only in what the op names; the parent's files are untouched, so Undo (opening the
parent) gives its bytes back; a bad argument is refused with its reason and nothing on disk
changes; and a ``rooms_seed`` rebuild of the edited version keeps the edit (step 50).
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

    # Lava: a pool volume alone; the parent's saved stages build it.
    lava = _edit(client, zone, 1, [{"op": "add_region", "target": room, "kind": "lava"}])
    assert lava["applied"] and lava["how"] == "partial", lava["notes"]
    hot = _json(root, zone, lava["version"], "spec")
    assert _diff(v1, hot) == {"regions"} and _kinds_in(hot, room) == ["lava"]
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
@pytest.mark.parametrize("op, field, reason", [
    ({"op": "add_region", "kind": "pvp"}, "invalid", "is not one of: water, lava, ice"),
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
