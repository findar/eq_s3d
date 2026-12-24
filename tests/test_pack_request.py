"""
tests/test_pack_request.py
--------------------------
The server's part of S-483-Req-3 (S-483 task 2): ``pack`` is a field of the ``/api/generate``
request, the way ``textures`` is.

* ``/api/controls`` lists the offered packs under ``pack``;
* a build asked for with ``pack`` draws the pack's pictures, names the pack in its answer and
  saves it with its request; a reroll and an edit keep it, and the versions listing names it;
* the same request with no ``pack`` draws none and saves no ``pack`` key, and a warmed build
  with the pack is not its answer;
* a name that is not offered is a 400 naming the offered ones.

One temple of 6 rooms is asked for with the pack once for the module (no shared build is
asked for with a pack); the tests read it and its later versions.
"""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from tests.test_pack_setting import PACK, _plain

BODY = {"mode": "controls", "seed": 1,
        "controls": {"zone_type": "dungeon", "dungeon_theme": "temple", "room_count": 6}}


def _packs(out, zone: str, n: int = 1) -> set:
    """The packs version ``n``'s sidecar says drew its materials (none: an empty set)."""
    side = json.loads((out / zone / f"v{n}" / f"{zone}.zone.json").read_text(encoding="utf-8"))
    assert side["textures"]
    return {e["pack"] for e in side["textures"] if e["texture_mode"] == "pack"}


def _saved(out, zone: str, n: int = 1) -> dict:
    return json.loads((out / zone / f"v{n}" / f"{zone}.request.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def asked(tmp_path_factory):
    """(client, the output folder, the answer of the temple asked for with the pack, kept
    warm)."""
    root = tmp_path_factory.mktemp("pack_request")
    out = root / "web"
    out.mkdir()
    with pytest.MonkeyPatch.context() as mp:
        _plain(mp)
        mp.setattr(app_mod, "OUTPUT_DIR", out)
        mp.setattr(app_mod, "FAILURE_LOG", root / "failures.jsonl")
        client = TestClient(app_mod.app)
        r = client.post("/api/generate", json={**BODY, "pack": PACK, "warm": True})
        assert r.status_code == 200, r.text
        yield client, out, r.json()


def test_the_controls_list_the_offered_packs(asked):
    client, _, _ = asked
    assert client.get("/api/controls").json()["pack"] == {"values": [PACK], "default": ""}


def test_an_asked_build_draws_names_and_saves_the_pack(asked):
    _, out, answer = asked
    assert answer["pack"] == PACK       # an answer with a pack names it
    assert _packs(out, answer["id"]) == {PACK}
    assert _saved(out, answer["id"])["pack"] == PACK


def test_a_reroll_and_an_edit_keep_the_pack(asked):
    client, out, answer = asked
    zone = answer["id"]
    r = client.post("/api/rebuild", json={"zone": zone, "version": 1, "rooms_seed": 12345})
    assert r.status_code == 200, r.text
    reroll = r.json()
    assert reroll["pack"] == PACK and _packs(out, zone, reroll["version"]) == {PACK}
    r = client.post("/api/edit", json={"zone": zone, "version": 1, "ops": [
        {"op": "set_decor_level", "level": "sparse"}]})
    assert r.status_code == 200, r.text
    edit = r.json()
    assert edit["applied"] is True, edit
    assert _packs(out, zone, edit["version"]) == {PACK}
    assert _saved(out, zone, edit["version"])["pack"] == PACK
    listing = client.get(f"/api/zones/{zone}/versions").json()["versions"]
    assert len(listing) == 3 and {v["pack"] for v in listing} == {PACK}


def test_the_same_request_unasked_draws_no_pack(asked):
    """Sent after the asked build, on the same server: nothing of it is left behind. The
    asked build was kept warm, and it is the answer to its own request only."""
    client, out, answer = asked
    again = client.post("/api/generate", json={**BODY, "pack": PACK})
    assert again.status_code == 200 and again.json()["id"] == answer["id"]     # the warm build
    for body in (BODY, {**BODY, "pack": ""}):
        r = client.post("/api/generate", json=body)
        assert r.status_code == 200, r.text
        plain = r.json()
        # An answer without a pack has no ``pack`` key: it is the answer it always was.
        assert plain["id"] != answer["id"] and "pack" not in plain
        assert _packs(out, plain["id"]) == set()
        assert "pack" not in _saved(out, plain["id"])
        listing = client.get(f"/api/zones/{plain['id']}/versions").json()["versions"]
        assert [v["pack"] for v in listing] == [""]


@pytest.mark.parametrize("bad", ["nope", "fixture", "Painted_All", "painted_all\n", 3])
def test_a_name_that_is_not_offered_is_a_400(asked, bad):
    client, _, _ = asked
    r = client.post("/api/generate", json={**BODY, "pack": bad})
    assert r.status_code == 400, r.text
    if isinstance(bad, str):
        assert PACK in r.text
