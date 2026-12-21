"""Hall length task 3 (Requirement 4): the Hall length through the server's Controls."""

import json

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod


@pytest.fixture
def client(tmp_path, monkeypatch):
    out = tmp_path / "web_out"
    out.mkdir()
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", out)
    monkeypatch.setattr(app_mod, "FAILURE_LOG", tmp_path / "failures.jsonl")
    return TestClient(app_mod.app)


def _build(client, hall_length):
    r = client.post("/api/generate", json={
        "mode": "controls", "seed": 4,
        "controls": {"zone_type": "dungeon", "room_count": 5, "hall_length": hall_length}})
    assert r.status_code == 200, r.text
    body = r.json()
    spec = json.loads((app_mod.OUTPUT_DIR / body["id"] / "v1"
                          / f"{body['id']}.spec.json").read_text(encoding="utf-8"))
    return body, spec


@pytest.mark.parametrize("hall_length", [0.5, 2.5])
def test_the_controls_value_reaches_the_spec(client, hall_length):
    body, spec = _build(client, hall_length)
    assert body["plan"]["hall_length"] == hall_length
    assert spec["hall_length"] == hall_length


@pytest.mark.parametrize("bad", ["long", "nan", True, None])
def test_a_bad_value_falls_back_to_1(client, bad):
    body, spec = _build(client, bad)
    # 1 is the default, which the plan and spec leave out.
    assert "hall_length" not in body["plan"]
    assert "hall_length" not in spec
