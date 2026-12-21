"""
tests/test_versions.py
----------------------
Versions of one zone (partial-rebuild Reqs 1, 2.1, 2.2, task 2): every Server build saves
``<name>.request.json`` and ``<name>.spec.json``; ``POST /api/rebuild`` builds the next
version of the same zone from a version's saved request, and its ``.eqg`` equals a Generate
of that request with the new seed (footer aside: the PFS footer holds the write time);
``GET /api/zones/<zone>/versions`` lists them; bad bodies are 400s and unknown zones or
versions 404s; two rebuilds at once take two numbers; a failed one writes nothing.
"""

from __future__ import annotations

import json
import threading

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from tests.pbt_helpers import save_as_described
from generators.pipeline import GenerationFailed
from generators.zone_spec import ZoneSpec

#: A small decorated dungeon that passes the gate on its pinned seed, with every decor
#: and rooms seed tried here (a pinned rebuild that fails the gate is a 503).
CONTROLS = {"zone_type": "dungeon", "room_count": 5, "decor": "normal"}
SEED = 4
#: The version saved from a description: a crypt of four rooms.
CRYPT = {"zone_type": "dungeon", "room_count": 4, "dungeon_theme": "tomb"}
PROMPT = "a crypt with four rooms"


def _files(root, zone, n):
    return root / zone / f"v{n}"


def _sidecar(root, zone, n):
    return json.loads((_files(root, zone, n) / f"{zone}.zone.json").read_text(encoding="utf-8"))


def _eqg(root, zone, n):
    return (_files(root, zone, n) / f"{zone}.eqg").read_bytes()[:-4]


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    """The Server writing into its own output folder, with a v1 built from controls
    and one whose saved request is a description's."""
    mp = pytest.MonkeyPatch()
    root = tmp_path_factory.mktemp("versions") / "web"
    root.mkdir()
    mp.setattr(app_mod, "OUTPUT_DIR", root)
    mp.setattr(app_mod, "FAILURE_LOG", root.parent / "failures.jsonl")
    client = TestClient(app_mod.app)
    r = client.post("/api/generate", json={"controls": CONTROLS, "seed": SEED})
    assert r.status_code == 200, r.text
    p = client.post("/api/generate", json={"controls": CRYPT, "seed": SEED})
    assert p.status_code == 200, p.text
    save_as_described(root / p.json()["id"] / "v1", PROMPT)
    yield client, root, r.json()["id"], p.json()["id"]
    mp.undo()


def _reference(client, monkeypatch, tmp_path, zone, body):
    """A Generate of ``body`` under the same zone id in another output folder."""
    other = tmp_path / "ref"
    other.mkdir()
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", other)
    monkeypatch.setattr(app_mod, "new_zone_id", lambda: zone)
    r = client.post("/api/generate", json=body)
    assert r.status_code == 200, r.text
    return other


def test_v1_saves_its_inputs_and_has_no_version_block(server):
    _client, root, zone, _ = server
    v1 = _files(root, zone, 1)
    assert "version" not in _sidecar(root, zone, 1)
    saved = json.loads((v1 / f"{zone}.request.json").read_text(encoding="utf-8"))
    assert saved["mode"] == "controls" and saved["controls"] == CONTROLS
    assert saved["seed"] == SEED and saved["seeds"] == _sidecar(root, zone, 1)["seeds"]
    assert saved["plan"]["name"] == zone and isinstance(saved["took_ms"], int)
    spec = json.loads((v1 / f"{zone}.spec.json").read_text(encoding="utf-8"))
    assert spec.pop("decor_layers") == []
    assert json.loads(json.dumps(ZoneSpec.from_dict(spec).to_dict())) == spec


@pytest.mark.parametrize("change", [{"decor_seed": 11}, {"rooms_seed": 21}])
def test_rebuild_is_the_next_version_and_equals_a_generate(server, change, monkeypatch, tmp_path):
    client, root, zone, _ = server
    r = client.post("/api/rebuild", json={"zone": zone, "version": 1, **change})
    assert r.status_code == 200, r.text
    body = r.json()
    n = body["version"]
    assert n >= 2 and body["id"] == zone and body["glb_url"] == f"/api/zones/{zone}/v{n}/{zone}.glb"
    (key, value), = change.items()
    block = {"n": n, "parent": 1, "changed": [key], "how": "full" if key == "rooms_seed" else "partial"}
    assert body["version_info"] == block
    side = _sidecar(root, zone, n)
    assert side["version"] == block and side["seeds"][key] == value

    ref = _reference(client, monkeypatch, tmp_path, zone,
                     {"controls": CONTROLS, "seed": SEED, **change})
    assert _eqg(root, zone, n) == _eqg(ref, zone, 1)
    ref_side = _sidecar(ref, zone, 1)
    assert {k: v for k, v in side.items() if k != "version"} == ref_side


def test_a_described_version_rebuilds_from_its_saved_plan(server, monkeypatch, tmp_path):
    """S-464-Req-3: its words are never read again, and stay in the next request."""
    client, root, _, zone = server
    r = client.post("/api/rebuild", json={"zone": zone, "version": "v1", "decor_seed": 12})
    assert r.status_code == 200, r.text
    n = r.json()["version"]
    assert r.json()["plan"]["decor_seed"] == 12 and r.json()["version_info"]["how"] == "partial"
    saved = json.loads((_files(root, zone, n) / f"{zone}.request.json").read_text(encoding="utf-8"))
    assert (saved["mode"], saved["prompt"]) == ("prompt", PROMPT) and "planner" not in saved
    ref = _reference(client, monkeypatch, tmp_path, zone,
                     {"controls": CRYPT, "seed": SEED, "decor_seed": 12})
    assert _eqg(root, zone, n) == _eqg(ref, zone, 1)


def test_a_described_version_replans_and_takes_an_edit(server, monkeypatch, tmp_path):
    """The rooms again from the saved plan, then an edit of that version: both build what the
    same controls would."""
    client, root, _, zone = server
    r = client.post("/api/rebuild", json={"zone": zone, "version": 1, "rooms_seed": 21})
    assert r.status_code == 200, r.text
    v2 = r.json()["version"]
    ref = _reference(client, monkeypatch, tmp_path, zone,
                     {"controls": CRYPT, "seed": SEED, "rooms_seed": 21})
    assert _eqg(root, zone, v2) == _eqg(ref, zone, 1)
    monkeypatch.undo()
    r = client.post("/api/edit", json={"zone": zone, "version": v2,
                                       "ops": [{"op": "set_decor_level", "level": "dense"}]})
    assert r.status_code == 200 and r.json()["applied"], r.text
    n = r.json()["version"]
    saved = json.loads((_files(root, zone, n) / f"{zone}.request.json").read_text(encoding="utf-8"))
    assert saved["plan"]["decor"] == "dense" and saved["prompt"] == PROMPT
    r = client.post("/api/edit", json={"zone": zone, "version": n,
                                       "ops": [{"op": "regenerate", "seed": SEED}]})
    assert r.status_code == 200 and r.json()["applied"], r.text


def test_a_described_versions_other_choices_are_kept(server, monkeypatch):
    """What its words chose outside the plan (the trees, a swapped biome, the Sites' source,
    a disabled zone type) comes off its saved spec, and reaches the plan made again."""
    client, root, _, zone = server
    folder = root / "gen_told" / "v1"
    folder.mkdir(parents=True)
    plan = {"name": "gen_told", "zone_type": "wilderness", "room_count": 8}
    (folder / "gen_told.request.json").write_text(json.dumps(
        {"mode": "prompt", "prompt": "a jungle", "seed": 3, "plan": plan,
         "planned_zone_type": "cave"}), encoding="utf-8")
    swap = {"asked": "jungle", "used": "forest"}
    (folder / "gen_told.spec.json").write_text(json.dumps({"sites_source": "prompt", "wilderness": {
        "trees": "dense", "trees_source": "prompt", "biome_substitution": swap}}), encoding="utf-8")
    seen = {}

    class Stop(Exception):
        pass

    def grab(factory, **k):
        seen.update(k, spec=factory(3))
        raise Stop

    monkeypatch.setattr(app_mod, "generate_validated", grab)
    with pytest.raises(Stop):
        client.post("/api/rebuild", json={"zone": "gen_told", "version": 1, "rooms_seed": 5})
    spec = seen["spec"]
    assert spec.wilderness["trees"] == "dense" and spec.wilderness["trees_source"] == "prompt"
    assert spec.wilderness["biome_substitution"] == swap and spec.sites_source == "prompt"
    assert "zone_type_substituted:cave->wilderness" in seen["warnings"]
    assert seen["planned_zone_type"] == "cave"


def test_a_rebuild_of_a_rebuild_keeps_its_seeds(server):
    """v<n> from a decor rebuild, rebuilt with a rooms seed, keeps that decor seed."""
    client, root, zone, _ = server
    a = client.post("/api/rebuild", json={"zone": zone, "version": 1, "decor_seed": 13}).json()
    b = client.post("/api/rebuild", json={"zone": zone, "version": a["version"], "rooms_seed": 22})
    assert b.status_code == 200, b.text
    b = b.json()
    assert b["version_info"] == {"n": b["version"], "parent": a["version"],
                                 "changed": ["rooms_seed"], "how": "full"}
    assert _sidecar(root, zone, b["version"])["seeds"] == {
        "seed": SEED, "rooms_seed": 22, "decor_seed": 13}


def test_versions_lists_every_version(server):
    """The listing names every version on disk, each with its own sidecar's block. The
    other tests share this module's zone and may have rebuilt it in any order (v2 is a
    ``rooms_seed`` rebuild, a ``full`` one, when that test ran first: P-9-27), so the
    partial version checked here is a decor rebuild of v1 this test finds or makes."""
    client, root, zone, _ = server
    decor_of_v1 = {"parent": 1, "changed": ["decor_seed"], "how": "partial"}

    def listing():
        r = client.get(f"/api/zones/{zone}/versions")
        assert r.status_code == 200, r.text
        return r.json()["versions"]

    versions = listing()
    if not any({k: v[k] for k in decor_of_v1} == decor_of_v1 for v in versions):
        made = client.post("/api/rebuild", json={"zone": zone, "version": 1, "decor_seed": 11})
        assert made.status_code == 200, made.text
        versions = listing()
    on_disk = sorted(int(d.name[1:]) for d in (root / zone).iterdir())
    assert [v["n"] for v in versions] == on_disk
    v1 = versions[0]
    assert (v1["parent"], v1["changed"], v1["how"]) == (None, [], None)
    assert any({k: v[k] for k in decor_of_v1} == decor_of_v1 for v in versions[1:])
    for v in versions[1:]:
        block = _sidecar(root, zone, v["n"])["version"]
        assert {k: v[k] for k in ("n", "parent", "changed", "how")} == block
        assert v["parent"] is not None and v["changed"] and v["how"] in ("partial", "full")
    for v in versions:
        assert isinstance(v["took_ms"], int) and v["created"]
        assert v["eqg_url"] == f"/api/zones/{zone}/v{v['n']}/{zone}.eqg"
        assert client.head(v["eqg_url"]).status_code == 200


@pytest.mark.parametrize("body, status", [
    ({"version": 1}, 400),                                      # names no change
    ({"version": 1, "decor_seed": SEED}, 400),                  # the seed it already has
    ({"version": 1, "decor_seed": -1}, 400),
    ({"version": 1, "decor_seed": "7"}, 400),
    ({"version": 1, "decor_seed": True}, 400),
    ({"version": "1", "decor_seed": 7}, 400),
    ({"version": "v1\n", "decor_seed": 7}, 400),
    ({"version": "../v1", "decor_seed": 7}, 400),
    ({"version": 0, "decor_seed": 7}, 400),
    ({"version": 99, "decor_seed": 7}, 404),
    ({"zone": "gen_nope", "version": 1, "decor_seed": 7}, 404),
    ({"zone": "..", "version": 1, "decor_seed": 7}, 400),
    ({"zone": "a/b", "version": 1, "decor_seed": 7}, 400),
    ({"zone": "gen_x\n", "version": 1, "decor_seed": 7}, 400),
    ({"zone": 5, "version": 1, "decor_seed": 7}, 400),
])
def test_bad_rebuilds(server, body, status):
    client, root, zone, _ = server
    before = sorted(p.name for p in root.rglob("*"))
    r = client.post("/api/rebuild", json={"zone": zone, **body})
    assert r.status_code == status, r.text
    assert sorted(p.name for p in root.rglob("*")) == before


def test_versions_of_unknown_or_bad_zones(server):
    client, _root, _, _ = server
    assert client.get("/api/zones/gen_nope/versions").status_code == 404
    assert client.get("/api/zones/../versions").status_code in (400, 404)
    assert client.get("/api/zones/a%0A/versions").status_code == 400


def test_a_version_without_a_saved_request_is_404(server, tmp_path):
    client, root, zone, _ = server
    old = root / "gen_old" / "v1"
    old.mkdir(parents=True)
    for f in _files(root, zone, 1).iterdir():
        if f.is_file() and not f.name.endswith(".request.json"):
            (old / f.name.replace(zone, "gen_old")).write_bytes(f.read_bytes())
    r = client.post("/api/rebuild", json={"zone": "gen_old", "version": 1, "decor_seed": 7})
    assert r.status_code == 404 and "saved request" in r.text


def test_two_rebuilds_at_once_take_two_numbers(server, monkeypatch):
    """Both rebuilds hold their numbers before either finishes (a gate in the build).

    The gate waits on events, not a clock: each build waits until the other rebuild has
    reached its build too, or has returned without one (then the asserts say why). A
    timed barrier failed once on a loaded machine (P-9-30) and, broken, hid the reason."""
    client, root, zone, _ = server
    real = app_mod.generate_validated
    gate = threading.Condition()
    state = {"built": 0, "returned": 0}

    def gated(*a, **k):
        with gate:
            state["built"] += 1
            gate.notify_all()
            gate.wait_for(lambda: state["built"] + state["returned"] >= 2)
        return real(*a, **k)

    monkeypatch.setattr(app_mod, "generate_validated", gated)
    results = {}

    def run(seed):
        try:
            results[seed] = client.post("/api/rebuild", json={"zone": zone, "version": 1,
                                                              "decor_seed": seed})
        finally:
            with gate:
                state["returned"] += 1
                gate.notify_all()

    threads = [threading.Thread(target=run, args=(s,)) for s in (11, 12)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert all(r.status_code == 200 for r in results.values()), [r.text for r in results.values()]
    assert state["built"] == 2              # both were at their builds at once
    numbers = {r.json()["version"] for r in results.values()}
    assert len(numbers) == 2
    for seed, r in results.items():
        assert _sidecar(root, zone, r.json()["version"])["seeds"]["decor_seed"] == seed
    assert not (root / ".attempts").exists()


def test_a_failed_rebuild_writes_nothing(server, monkeypatch):
    client, root, zone, _ = server

    def fails(*_a, **k):
        raise GenerationFailed(k["zone_id"], k["zone_type"], [], pinned=True)

    before = sorted(p.name for p in (root / zone).iterdir())
    with monkeypatch.context() as m:
        m.setattr(app_mod, "generate_validated", fails)
        r = client.post("/api/rebuild", json={"zone": zone, "version": 1, "decor_seed": 7})
    assert r.status_code == 503
    assert sorted(p.name for p in (root / zone).iterdir()) == before
    nxt = max(int(n[1:]) for n in before) + 1
    assert app_mod._take_version(zone, root / zone) == nxt     # the number was given back
    app_mod._release_version(zone, nxt)
