"""
tests/test_edits_rebuild.py
---------------------------
A ``rooms_seed`` or ``decor_seed`` rebuild of an edited version keeps its edits (S-50-Req-1,
S-293-Req-1, P-6-2). A ``decor_seed`` one builds from the saved spec; a ``rooms_seed`` one
plans the zone again from the version's request, which keeps the edit's purposes and locks
(``edits``), and replays them on the new rooms (``generators.rebuild.replay``). The same
rebuild of the unedited version has neither, so the edits are what put them there.
"""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from ai.edits import RuleEditInterpreter
from generators.decor.stock import eq_path_from_env
from generators.edits import _tree, _way_in, apply_edits, gate_graph

pytestmark = pytest.mark.skipif(eq_path_from_env() is None,
                                reason="EQ_PATH is not set (no EQ install to read)")

#: A small dungeon that passes the gate on its pinned seed (test_edit_route's), no decor.
CONTROLS = {"zone_type": "dungeon", "room_count": 5, "decor": "none"}
SEED = 4
ROOMS_SEED = 9001
DECOR_SEED = 9002


def _json(root, zone, n, ext):
    return json.loads((root / zone / f"v{n}" / f"{zone}.{ext}.json").read_text(encoding="utf-8"))


def _purpose_and_lock(spec: dict):
    """A purpose edit on one room and a lock on another this spec takes (deepest first)."""
    rooms = sorted((r for r in spec["rooms"] if r.get("role") != "entrance"),
                   key=lambda r: -int(r.get("graph_depth") or 0))
    for lock in rooms:
        if apply_edits(spec, [{"op": "add_lock", "target": lock["id"]}], 0, 0).applied:
            break
    else:
        pytest.fail("no room of the fixture takes a lock")
    purpose = next(r for r in rooms if r["id"] != lock["id"])
    kind = "forge" if purpose.get("semantic_type") != "forge" else "vault"
    return [{"op": "set_purpose", "target": purpose["id"], "type": kind},
            {"op": "add_lock", "target": lock["id"]}]


def _locked_way_in(spec: dict, room: str) -> bool:
    g = gate_graph(spec)
    parent, _order, _children = _tree(g)
    way_in = _way_in(g, parent, g.ids.index(room))
    return way_in is not None and any(x.get("corridor_id") == way_in for x in spec.get("gates") or ())


def test_a_rooms_seed_rebuild_keeps_the_purpose_and_lock_edits(tmp_path, monkeypatch):
    root = tmp_path / "web"
    root.mkdir()
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", root)
    monkeypatch.setattr(app_mod, "FAILURE_LOG", tmp_path / "failures.jsonl")
    monkeypatch.setattr(app_mod, "get_edit_interpreter", RuleEditInterpreter)
    client = TestClient(app_mod.app)
    r = client.post("/api/generate", json={"controls": CONTROLS, "seed": SEED})
    assert r.status_code == 200, r.text
    zone = r.json()["id"]

    ops = _purpose_and_lock(_json(root, zone, 1, "spec"))
    (purpose, kind), lock = (ops[0]["target"], ops[0]["type"]), ops[1]["target"]
    r = client.post("/api/edit", json={"zone": zone, "version": 1, "ops": ops})
    assert r.status_code == 200, r.text
    edited = r.json()
    assert edited["applied"] and edited["ops"] == ops, edited["notes"]
    v2 = edited["version"]
    assert _json(root, zone, v2, "request")["edits"] == ops

    r = client.post("/api/rebuild", json={"zone": zone, "version": v2, "rooms_seed": ROOMS_SEED})
    assert r.status_code == 200, r.text
    v3 = r.json()["version_info"]["n"]
    assert r.json()["version_info"]["how"] == "full"
    spec3 = _json(root, zone, v3, "spec")
    assert spec3["rooms_seed"] == ROOMS_SEED
    assert not any(w.startswith("edit_not_replayed") for w in r.json()["warnings"]), r.json()["warnings"]
    assert next(x for x in spec3["rooms"] if x["id"] == purpose)["semantic_type"] == kind
    assert _locked_way_in(spec3, lock)
    # A rebuild of the rebuilt version still carries them.
    assert _json(root, zone, v3, "request")["edits"] == ops

    # A ``decor_seed`` rebuild of the edited version keeps its rooms and both edits (S-293-Req-1).
    r = client.post("/api/rebuild", json={"zone": zone, "version": v2, "decor_seed": DECOR_SEED})
    assert r.status_code == 200, r.text
    nd = r.json()["version_info"]["n"]
    spec_d = _json(root, zone, nd, "spec")
    assert spec_d["decor_seed"] == DECOR_SEED
    assert [(x["center_x"], x["center_y"]) for x in spec_d["rooms"]] == \
        [(x["center_x"], x["center_y"]) for x in _json(root, zone, v2, "spec")["rooms"]]
    assert next(x for x in spec_d["rooms"] if x["id"] == purpose)["semantic_type"] == kind
    assert _locked_way_in(spec_d, lock)
    assert _json(root, zone, nd, "request")["edits"] == ops

    # The same rebuild of the unedited version: new rooms, and neither edit.
    r = client.post("/api/rebuild", json={"zone": zone, "version": 1, "rooms_seed": ROOMS_SEED})
    assert r.status_code == 200, r.text
    plain = _json(root, zone, r.json()["version_info"]["n"], "spec")
    assert [(x["center_x"], x["center_y"]) for x in plain["rooms"]] == \
        [(x["center_x"], x["center_y"]) for x in spec3["rooms"]]
    assert [(x["center_x"], x["center_y"]) for x in plain["rooms"]] != \
        [(x["center_x"], x["center_y"]) for x in _json(root, zone, v2, "spec")["rooms"]]
    assert next(x for x in plain["rooms"] if x["id"] == purpose)["semantic_type"] != kind
    assert not _locked_way_in(plain, lock)
    assert "edits" not in _json(root, zone, r.json()["version_info"]["n"], "request")

    # An edited room the replan no longer has: a warning, and the other edits still apply.
    path = root / zone / f"v{v2}" / f"{zone}.request.json"
    saved = json.loads(path.read_text(encoding="utf-8"))
    saved["edits"] = [{"op": "set_purpose", "target": "room_99", "type": "vault"}] + ops
    path.write_text(json.dumps(saved), encoding="utf-8")
    r = client.post("/api/rebuild", json={"zone": zone, "version": v2, "rooms_seed": ROOMS_SEED})
    assert r.status_code == 200, r.text
    gone = [w for w in r.json()["warnings"] if w.startswith("edit_not_replayed:")]
    assert len(gone) == 1 and "room_99" in gone[0], r.json()["warnings"]
    spec5 = _json(root, zone, r.json()["version_info"]["n"], "spec")
    assert next(x for x in spec5["rooms"] if x["id"] == purpose)["semantic_type"] == kind
    assert _locked_way_in(spec5, lock)
