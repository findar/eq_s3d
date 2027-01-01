"""
tests/test_warm_looks.py
------------------------
Pre-built look links (step 342, S-342-Req-3): ``scripts/warm_looks.py`` turns a look link into
the generate body the page sends, with ``warm``; the server keeps that build under its warm key
and answers the same request (the user opening the link) from it, while a different seed, an
unpinned seed or a build whose files are gone builds afresh.
"""

from __future__ import annotations

import shutil
import time

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from scripts import warm_looks

LINK = ("http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=4"
        "&districts=1&district_plan=fortress:giant,,warren&edges=N:river&winding=0.5"
        "&textures=library&seed=2002&generate=1&focus=room_2")


def test_a_link_reads_as_the_page_body():
    body = warm_looks.link_body(LINK)
    assert "mode" not in body and body["seed"] == 2002 and body["warm"] is True
    assert body["textures"] == "library"
    c = body["controls"]
    assert c["zone_type"] == "dungeon" and c["room_count"] == 4 and c["winding"] == 0.5
    assert c["districts"] is True and c["edges"] == {"N": "river"}
    assert c["district_plan"] == [{"purpose": "fortress", "race": "giant"}, {"purpose": ""},
                                  {"purpose": "warren"}]
    assert "focus" not in c and "generate" not in c
    # A new link names no mode; it is the same body. One that asks in words has none.
    assert warm_looks.link_body(LINK.replace("mode=controls&", "")) == body
    with pytest.raises(ValueError, match="description"):
        warm_looks.link_body("http://x/?mode=describe&prompt=a%20crypt&seed=3&generate=1")


class _Stop(Exception):
    pass


def _key(body: dict, monkeypatch) -> str:
    """The warm key the server takes for ``body``, before any build."""
    got: list[str] = []

    def grab(key):
        got.append(key)
        raise _Stop

    monkeypatch.setattr(app_mod, "warm_answer", grab)
    try:
        app_mod._generate(app_mod.GenerateRequest(**body), "gen_key", 1)
    except _Stop:
        return got[0]
    raise AssertionError("no warm key taken")


def test_the_script_body_meets_the_page_body(monkeypatch):
    """What the page sends for a link (doGenerate: every control that applies, defaults
    spelled out) and what the script sends share the warm key, so the warm build answers."""
    link = ("http://h/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate"
            "&room_count=12&districts=1&district_relationship=intrusion"
            "&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1")
    page = {"mode": "controls", "seed": 2002, "controls": {
        "zone_type": "dungeon", "room_count": 12, "size": "", "verticality": "moderate",
        "winding": 1, "hall_length": 1, "locks": 0, "layout": "graph", "rule_set": "",
        "finish": "", "structure": "", "clutter": "", "overlay": "", "dungeon_theme": "",
        "dungeon_race": "", "decor": "none", "districts": True,
        "district_relationship": "intrusion",
        "district_plan": [{"purpose": "fortress", "race": "giant"},
                          {"purpose": "warren", "race": "goblin"}]}}
    assert _key(warm_looks.link_body(link), monkeypatch) == _key(page, monkeypatch)
    wild = "http://h/?mode=controls&zone_type=wilderness&edges=N:zoneline,E:vista&seed=31337&generate=1"
    wpage = {"mode": "controls", "seed": 31337, "controls": {
        "zone_type": "wilderness", "size": "", "decor": "none", "trees": "normal",
        "sites": "normal", "inhabitant": "",
        "edges": {"N": "zoneline", "E": "vista", "S": "mountain", "W": "mountain"}}}
    assert _key(warm_looks.link_body(wild), monkeypatch) == _key(wpage, monkeypatch)
    assert _key({**page, "seed": 2003}, monkeypatch) != _key(page, monkeypatch)


def test_a_rule_edit_misses_the_warmed_build(tmp_path, monkeypatch):
    """P-1-58: a rule file changed after a look link was warmed (a save in the rule editor, or a
    hand edit) gives a new warm key, so the link builds again instead of the stale build."""
    rules = tmp_path / "rules" / "rooms"
    rules.mkdir(parents=True)
    (rules / "scales.toml").write_text("a = 1\n", encoding="utf-8")
    monkeypatch.setattr(app_mod, "DATA_ROOTS", (tmp_path / "rules",))
    body = {"mode": "controls", "seed": 7,
            "controls": {"zone_type": "dungeon", "room_count": 3, "layout": "classic"}}
    before = _key(body, monkeypatch)
    assert _key(body, monkeypatch) == before          # nothing changed: the warm build answers
    (rules / "scales.toml").write_text("a = 22\n", encoding="utf-8")   # the rule saved
    assert _key(body, monkeypatch) != before


def test_the_waiting_rows_name_their_acceptance_files(tmp_path, monkeypatch):
    """Its own look list: the real one is empty whenever no look waits."""
    monkeypatch.setattr(warm_looks, "ROOT", tmp_path)
    (tmp_path / "docs" / "acceptance").mkdir(parents=True)
    (tmp_path / "docs" / "acceptance" / "README.md").write_text("# How to look\n", encoding="utf-8")
    (tmp_path / "docs" / "acceptance" / "LOOKS.md").write_text(
        f"- [Link to test]({LINK})\n- [Link to test](http://x/?zone_type=dungeon)\n", encoding="utf-8")
    open_md = tmp_path / "OPEN.md"
    open_md.write_text("# Open\n\n## Waiting on the user\n\n| ID | Item |\n|---|---|\n"
                       "| x | a look ([acceptance](docs/acceptance/LOOKS.md#step-436)) |\n\n"
                       "## Next\n\n([acceptance](docs/acceptance/README.md))\n",
                       encoding="utf-8")
    files = warm_looks.waiting_files(open_md)
    assert [f.name for f in files] == ["LOOKS.md"]
    assert warm_looks.look_links(files[0]) == [LINK]


#: The request the two warm-build tests below send.
WARMED_BODY = {"mode": "controls", "seed": 7,
               "controls": {"zone_type": "dungeon", "room_count": 3, "layout": "classic"}}


def _warm_client(tmp_path, monkeypatch) -> TestClient:
    """A client of a server that writes its builds under ``tmp_path``."""
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", tmp_path / "web")
    monkeypatch.setattr(app_mod, "FAILURE_LOG", tmp_path / "failures.jsonl")
    return TestClient(app_mod.app)


def _as_the_page_sends(body: dict) -> dict:
    """``body`` with a default spelled out (size ""), as the page's own body has it."""
    return {**body, "controls": {**body["controls"], "size": ""}}


@pytest.mark.timed
def test_a_warmed_answer_comes_faster_than_the_build(tmp_path, monkeypatch):
    client = _warm_client(tmp_path, monkeypatch)

    t = time.monotonic()
    warmed = client.post("/api/generate", json={**WARMED_BODY, "warm": True})
    built = time.monotonic() - t
    assert warmed.status_code == 200, warmed.text

    t = time.monotonic()
    again = client.post("/api/generate", json=_as_the_page_sends(WARMED_BODY))
    assert again.status_code == 200
    assert time.monotonic() - t < built


def test_a_warmed_build_answers_the_same_request(tmp_path, monkeypatch):
    client = _warm_client(tmp_path, monkeypatch)
    body = WARMED_BODY

    warmed = client.post("/api/generate", json={**body, "warm": True})
    assert warmed.status_code == 200, warmed.text
    w = warmed.json()
    assert len(list((tmp_path / "warm").glob("*.json"))) == 1
    assert "warm" not in (tmp_path / "web" / w["id"] / "v1" / f"{w['id']}.request.json").read_text()

    # The page's own body spells a default out (size ""): the resolved plan is the same.
    again = client.post("/api/generate", json=_as_the_page_sends(body))
    assert again.status_code == 200 and again.json() == w

    other = client.post("/api/generate", json={**body, "seed": 8}).json()
    assert other["id"] != w["id"]
    unpinned = {k: v for k, v in body.items() if k != "seed"}
    assert client.post("/api/generate", json={**unpinned, "warm": True}).json()["id"] != w["id"]
    assert len(list((tmp_path / "warm").glob("*.json"))) == 1     # only a pinned seed keeps

    shutil.rmtree(tmp_path / "web" / w["id"])                     # its build gone: built again
    fresh = client.post("/api/generate", json=body).json()
    assert fresh["id"] != w["id"] and not list((tmp_path / "warm").glob("*.json"))
