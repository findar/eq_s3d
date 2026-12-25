"""
tests/test_pack_request.py
--------------------------
The server's part of S-483-Req-3 (S-483 task 2): ``pack`` is a field of the ``/api/generate``
request, the way ``textures`` is.

* ``/api/controls`` lists the offered packs under ``pack``;
* a build asked for with ``pack`` draws the pack's pictures, names the pack in its answer and
  saves it with its request; a reroll and an edit keep it, and the versions listing names it;
* the same request with no ``pack`` draws the default pack, the painted one (S-501), saves no
  ``pack`` key, and is the same build: a warmed one answers either, but beside
  ``textures: library`` the asked pack is a build of its own;
* links made before S-501 open: ``pack=painted_all``, no ``pack``, and ``textures=recipe``;
* a name that is not offered is a 400 naming the offered ones.

One temple of 6 rooms is asked for with the pack once for the module (no shared build is
asked for with a pack); the tests read it and its later versions.
"""

from __future__ import annotations

import html
import json

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from server import licence_page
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


def test_the_licence_page_opens_on_a_local_server(asked):
    client, _, _ = asked
    r = client.get("/licence.html")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    text = html.unescape(r.text)
    assert (licence_page.ROOT / "LICENSE").read_text(encoding="utf-8") in text
    assert (licence_page.ROOT / "CREDITS.md").read_text(encoding="utf-8") in text
    three = licence_page.THREE_LICENCE
    notice = three.read_text(encoding="utf-8") if three.is_file() else licence_page.THREE_MISSING
    assert notice in text


def test_the_licence_page_says_when_threes_notice_is_missing(monkeypatch, tmp_path):
    monkeypatch.setattr(licence_page, "THREE_LICENCE", tmp_path / "LICENSE")
    assert html.escape(licence_page.THREE_MISSING) in licence_page.licence_page()


def test_the_controls_list_the_offered_packs(asked):
    client, _, _ = asked
    assert client.get("/api/controls").json()["pack"] == {"values": [PACK], "default": PACK}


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


def test_the_same_request_unasked_is_the_same_build(asked):
    """The asked build was kept warm: it answers its own request and one with no pack."""
    client, _, answer = asked
    for body in ({**BODY, "pack": PACK}, BODY, {**BODY, "pack": ""}):
        r = client.post("/api/generate", json=body)
        assert r.status_code == 200 and r.json()["id"] == answer["id"], r.text


@pytest.mark.parametrize("link,packs", [
    ({"pack": PACK}, {PACK}),           # a link with pack=painted_all
    ({}, {PACK}),                       # a link with no pack
    ({"textures": "recipe"}, set()),    # a link with textures=recipe
])
def test_a_link_made_before_the_painted_default_still_opens(asked, link, packs):
    client, out, _ = asked
    body = {**BODY, "seed": 2, **link}
    r = client.post("/api/generate", json=body)
    assert r.status_code == 200, r.text
    zone = r.json()["id"]
    assert _packs(out, zone) == packs
    assert ("pack" in r.json()) == ("pack" in link) == ("pack" in _saved(out, zone))


def test_library_textures_leave_the_default_pack_out(asked):
    client, out, _ = asked
    r = client.post("/api/generate", json={**BODY, "textures": "library"})
    assert r.status_code == 200, r.text
    assert _packs(out, r.json()["id"]) == set()
    req = app_mod.GenerateRequest(**BODY)
    for textures, own in (("", False), ("library", True)):
        asked_for = req.model_copy(update={"pack": PACK, "textures": textures})
        assert app_mod._own_pack(asked_for) is own


@pytest.mark.parametrize("bad", ["nope", "fixture", "Painted_All", "painted_all\n", 3])
def test_a_name_that_is_not_offered_is_a_400(asked, bad):
    client, _, _ = asked
    r = client.post("/api/generate", json={**BODY, "pack": bad})
    assert r.status_code == 400, r.text
    if isinstance(bad, str):
        assert PACK in r.text
