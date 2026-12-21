"""
tests/test_partial_rebuild.py
-----------------------------
Partial rebuilds (partial-rebuild Reqs 2.2, 2.3, 4.1, task 3): ``POST /api/rebuild`` with a
new ``decor_seed`` or one ``room_decor`` builds the next version from the parent's saved spec,
TER and textures (``generators.rebuild``), and the result equals a full Generate of the new
version's own ``request.json``: the ``.eqg`` byte for byte (footer aside: the PFS footer holds
the write time) and the sidecar but for its ``version`` block, for every zone type that takes
Decor. The rebuild never plans the zone or draws a texture (both are made to raise), so the
equality also proves the reused DDS are the ones a build draws.

Also: bad ``room_decor`` bodies, a gate failure on the pinned decor seed (one attempt, a 503,
no version folder), a parent whose stages are missing or stale (the full path), and the room
view's "As built" taking a room's own decor seed. Built ``.eqg`` files hold the client's art:
they live in ``tmp_path`` only.
"""

from __future__ import annotations

import json
from dataclasses import replace
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import analyzer.traverse as traverse_mod
import generators.builder as builder_mod
import generators.pipeline as pipeline_mod
import generators.rebuild as rebuild_mod
import server.app as app_mod
from analyzer.traverse import _door_strips
from exporters.eq.read import read_scene, ter_bytes_from_eqg
from generators.decor.stock import eq_path_from_env
from generators.outdoor_dungeon import outdoor_dungeon_report
from generators.to_scene import to_scene
from generators.zone_spec import ZoneSpec
from scene import Instance
from tests.test_gate_props import _door, crate

pytestmark = [pytest.mark.slow,
              pytest.mark.skipif(eq_path_from_env() is None,
                                 reason="EQ_PATH is not set (no EQ install to read)")]

#: label -> (controls, seed): pinned builds whose rebuilds below pass the gate. Each chooses
#: Decor normal (off by default since decor-off step 34): the rebuilds reroll its Props.
CASES = {
    "graph16": ({"zone_type": "dungeon", "room_count": 16, "layout": "graph", "decor": "normal"}, 2),
    "city": ({"zone_type": "city", "decor": "normal"}, 5),
    "outdoor_dungeon": ({"zone_type": "outdoor_dungeon", "room_count": 5, "decor": "normal"}, 2),
    "tomb": ({"zone_type": "dungeon", "dungeon_theme": "tomb", "decor": "normal"}, 4),
    "wilderness": ({"zone_type": "wilderness", "sites": "normal", "decor": "normal"}, 4),
    # District looks (district-looks task 2): a cave District after a fortress District, each
    # dressed from its own layers.
    "districted": ({"zone_type": "dungeon", "room_count": 12, "districts": True,
                    "district_plan": ["fortress", "cave"], "decor": "normal"}, 3),
}
DECOR_SEED = 11
ROOM_SEED = 123457


def _dir(root, zone, n):
    return root / zone / f"v{n}"


def _json(root, zone, n, ext):
    return json.loads((_dir(root, zone, n) / f"{zone}.{ext}.json").read_text(encoding="utf-8"))


def _eqg(root, zone, n):
    return (_dir(root, zone, n) / f"{zone}.eqg").read_bytes()[:-4]


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    """The Server writing into its own output folder, and a v1 per case, built once."""
    mp = pytest.MonkeyPatch()
    root = tmp_path_factory.mktemp("partial") / "web"
    root.mkdir()
    mp.setattr(app_mod, "OUTPUT_DIR", root)
    mp.setattr(app_mod, "FAILURE_LOG", root.parent / "failures.jsonl")
    client = TestClient(app_mod.app)
    zones = {}

    def v1(label):
        if label not in zones:
            controls, seed = CASES[label]
            r = client.post("/api/generate", json={"controls": controls, "seed": seed})
            assert r.status_code == 200, r.text
            zones[label] = r.json()["id"]
        return zones[label]

    yield client, root, v1
    mp.undo()


def _dressed_room(root, zone, n=1):
    """A room of version ``n`` that has Props (not left bare)."""
    rooms = _json(root, zone, n, "zone")["rooms"]
    return next(r["id"] for r in rooms if r.get("props") and not r.get("bare"))


def _no_planning_or_drawing(monkeypatch):
    def boom(*_a, **_k):
        raise AssertionError("a partial rebuild planned the zone or drew a texture")
    monkeypatch.setattr(app_mod, "plan_to_spec", boom)
    monkeypatch.setattr(builder_mod, "texture_with_mode", boom)


def _rebuild(client, monkeypatch, body):
    with monkeypatch.context() as m:
        _no_planning_or_drawing(m)
        return client.post("/api/rebuild", json=body)


def _generate_saved(client, monkeypatch, tmp_path, zone, saved):
    """A Generate of a version's ``request.json`` under the same zone id in another folder."""
    other = tmp_path / "ref"
    other.mkdir()
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", other)
    monkeypatch.setattr(app_mod, "new_zone_id", lambda: zone)
    r = client.post("/api/generate", json=saved)
    assert r.status_code == 200, r.text
    return other


@pytest.mark.parametrize("change", ["decor_seed", "room_decor"])
@pytest.mark.parametrize("label", list(CASES))
def test_partial_rebuild_equals_a_full_generate(server, label, change, monkeypatch, tmp_path):
    client, root, v1 = server
    zone = v1(label)
    if change == "decor_seed":
        body, changed = {"decor_seed": DECOR_SEED}, ["decor_seed"]
    elif label == "wilderness":
        # Only rooms take a room decor seed (decision 6); a wilderness has none.
        r = client.post("/api/rebuild", json={"zone": zone, "version": 1,
                                              "room_decor": {"room": "room_0", "decor_seed": 7}})
        assert r.status_code == 404, r.text
        return
    else:
        room = _dressed_room(root, zone)
        body = {"room_decor": {"room": room, "decor_seed": ROOM_SEED}}
        changed = ["room_decor_seeds"]

    r = _rebuild(client, monkeypatch, {"zone": zone, "version": 1, **body})
    assert r.status_code == 200, r.text
    n = r.json()["version"]
    block = {"n": n, "parent": 1, "changed": changed, "how": "partial"}
    assert r.json()["version_info"] == block
    side = _json(root, zone, n, "zone")
    assert side["version"] == block
    saved = _json(root, zone, n, "request")
    if change == "decor_seed":
        assert saved["decor_seed"] == DECOR_SEED and side["seeds"]["decor_seed"] == DECOR_SEED
    else:
        assert saved["controls"]["room_decor_seeds"] == {room: ROOM_SEED}
        assert side["seeds"]["room_decor_seeds"] == {room: ROOM_SEED}
        assert next(x for x in side["rooms"] if x["id"] == room)["decor_seed"] == ROOM_SEED
    assert _eqg(root, zone, n) != _eqg(root, zone, 1)        # the Props did change

    ref = _generate_saved(client, monkeypatch, tmp_path, zone, saved)
    assert _eqg(root, zone, n) == _eqg(ref, zone, 1)
    assert {k: v for k, v in side.items() if k != "version"} == _json(ref, zone, 1, "zone")


@pytest.mark.parametrize("room_decor, extra, status", [
    ({"room": "nope", "decor_seed": 7}, {}, 404),
    ({"room": "../x", "decor_seed": 7}, {}, 400),
    ({"room": "room_0\n", "decor_seed": 7}, {}, 400),
    ({"room": "room_0", "decor_seed": -1}, {}, 400),
    ({"room": "room_0", "decor_seed": "7"}, {}, 400),
    ({"room": "room_0"}, {}, 400),
    ({"room": "room_0", "decor_seed": 7, "x": 1}, {}, 400),
    ({"room": "room_0", "decor_seed": 7}, {"rooms_seed": 9}, 400),
])
def test_bad_room_decor_bodies(server, room_decor, extra, status):
    client, root, v1 = server
    zone = v1("city")
    before = sorted(p.name for p in root.rglob("*"))
    r = client.post("/api/rebuild", json={"zone": zone, "version": 1,
                                          "room_decor": room_decor, **extra})
    assert r.status_code == status, r.text
    assert sorted(p.name for p in root.rglob("*")) == before


def test_a_gate_failure_on_the_pinned_decor_seed_is_reported(server, monkeypatch):
    """One attempt (never a reroll), a 503, and no version folder."""
    client, root, v1 = server
    zone = v1("city")
    builds = []
    real_build = builder_mod.ZoneBuilder.build

    def counted(self, *a, **k):
        builds.append(k.get("saved"))
        return real_build(self, *a, **k)

    def failing(eqg_path, spec, agent, **_kw):
        return pipeline_mod._plan_failure_report(spec.name, ValueError("forced"))

    before = sorted(p.name for p in (root / zone).iterdir())
    monkeypatch.setattr(builder_mod.ZoneBuilder, "build", counted)
    monkeypatch.setattr(pipeline_mod, "_traversal_report", failing)
    r = client.post("/api/rebuild", json={"zone": zone, "version": 1, "decor_seed": 99})
    assert r.status_code == 503, r.text
    assert len(builds) == 1 and builds[0] is not None
    assert sorted(p.name for p in (root / zone).iterdir()) == before
    assert not (root / ".attempts").exists()


@pytest.mark.parametrize("fault", ["missing", "stale"])
def test_missing_or_stale_stages_take_the_full_path(server, monkeypatch, fault):
    client, root, v1 = server
    zone = v1("city")

    def stages(parent_dir, name):
        if fault == "missing":
            raise rebuild_mod.NoSavedStages("gone")
        return builder_mod.SavedStages(b"not this ter", {}, {})

    monkeypatch.setattr(rebuild_mod, "saved_stages", stages)
    r = client.post("/api/rebuild", json={"zone": zone, "version": 1, "decor_seed": 12})
    assert r.status_code == 200, r.text
    n = r.json()["version"]
    assert r.json()["version_info"]["how"] == "full"
    assert _json(root, zone, n, "zone")["version"]["how"] == "full"


def test_room_seeds_through_versions_and_the_room_view(server, monkeypatch):
    """Use in zone keeps a room's seed; the room view's As built takes it; a new decor seed
    clears it (and says so)."""
    client, root, v1 = server
    zone = v1("city")
    room = _dressed_room(root, zone)
    a = _rebuild(client, monkeypatch, {"zone": zone, "version": 1,
                                       "room_decor": {"room": room, "decor_seed": ROOM_SEED}})
    assert a.status_code == 200, a.text
    n = a.json()["version"]
    zone_decor = _json(root, zone, 1, "zone")["seeds"]["decor_seed"]

    view = client.post("/api/room_decor", json={"zone": zone, "version": n, "room": room})
    assert view.status_code == 200, view.text
    rep = view.json()
    assert (rep["seed"], rep["room_seed"], rep["zone_seed"]) == (ROOM_SEED, ROOM_SEED, zone_decor)
    built = next(x for x in _json(root, zone, n, "zone")["rooms"] if x["id"] == room)
    assert len(rep["props"]) == len(built["props"])

    reroll = client.post("/api/room_decor", json={"zone": zone, "version": 1, "room": room,
                                                  "decor_seed": 5})
    assert reroll.status_code == 200, reroll.text
    assert (reroll.json()["seed"], reroll.json()["zone_seed"]) == (5, zone_decor)

    same = client.post("/api/rebuild", json={"zone": zone, "version": n,
                                             "room_decor": {"room": room, "decor_seed": ROOM_SEED}})
    assert same.status_code == 400, same.text                   # nothing changes

    b = _rebuild(client, monkeypatch, {"zone": zone, "version": n, "decor_seed": DECOR_SEED + 1})
    assert b.status_code == 200, b.text
    m = b.json()["version"]
    assert b.json()["version_info"]["changed"] == ["decor_seed", "room_decor_seeds"]
    assert "room_decor_seeds" not in _json(root, zone, m, "request")["controls"]
    assert "room_decor_seeds" not in _json(root, zone, m, "zone")["seeds"]


# ---------------------------------------------------------------------------
# The kept shell (task 4, Reqs 4.2-4.5)
# ---------------------------------------------------------------------------

def _v1_spec(root, zone):
    doc = rebuild_mod.saved_spec(_dir(root, zone, 1), zone)
    layers = tuple(doc.pop("decor_layers", None) or ())
    return builder_mod.with_decor_layers(ZoneSpec.from_dict(doc), layers)


def _over_a_throat(spec, scene):
    """Stand a Prop in ``scene`` filling a room's first door but for a gap
    narrower than the clear width: the room gate's ``throat_narrow``."""
    rid = next(r.id for r in spec.rooms if _door_strips(r, spec))
    _side, c0, c1, at, yaw = _door(spec, rid)
    made = to_scene(spec, crate(c1 - c0 - 2.0), textures={}).world
    scene.models.append(replace(made, name="props_crate", kind="prop"))
    scene.instances.append(Instance("decor_forced", "props_crate", at, yaw=yaw))


@pytest.mark.parametrize("force", [False, True], ids=["passes", "prop_fails"])
@pytest.mark.parametrize("label", [k for k in CASES if k != "wilderness"])
def test_kept_shell_gives_the_full_gates_verdict(server, label, force):
    """The gate a partial rebuild runs (the Props judged against a kept shell) equals the
    full gate on the same build, failures included, and so does the stage it blames."""
    client, root, v1 = server
    zone = v1(label)
    eqg = _dir(root, zone, 1) / f"{zone}.eqg"
    spec = _v1_spec(root, zone)
    scene = read_scene(eqg)
    if force:
        _over_a_throat(spec, scene)
    built = SimpleNamespace(ter_bytes=ter_bytes_from_eqg(eqg)[0])

    if label == "outdoor_dungeon":
        full = outdoor_dungeon_report(scene, spec, None)
    else:
        full = traverse_mod.validate(scene, spec=spec, check_corridors=True)
    assert full.passed is not force, full.summary()
    if force:
        assert any(not o.ok and o.reason.startswith("throat_narrow") and "decor_forced" in o.reason
                   for o in full.outlines), full.summary()

    rebuild_mod.SHELLS.clear()
    first = pipeline_mod._traversal_report(scene, spec, None, reuse=True, built=built)     # none kept: made
    kept = rebuild_mod.SHELLS.shell(first.shell.key)
    assert kept is first.shell
    again = pipeline_mod._traversal_report(scene, spec, None, reuse=True, built=built)     # the kept one
    assert again.shell is kept
    for rep in (first, again):
        assert rep == full
        assert rep.summary() == full.summary()
        assert (rep.passed, rep.corridors_passed) == (full.passed, full.corridors_passed)

    bare = pipeline_mod._report_without_props(scene, spec, None, again)
    bare_full = pipeline_mod._report_without_props(scene, spec, None, replace(full, shell=None))
    assert bare == bare_full and bare.passed is bare_full.passed


def test_shells_are_keyed_by_the_ter_and_bounded(server, monkeypatch):
    """Two versions with one TER find one shell and one outline; a rebuild reuses both (no
    walk surface built, no outline traced); the cache holds at most its size."""
    client, root, v1 = server
    zone = v1("city")
    first = _rebuild(client, monkeypatch, {"zone": zone, "version": 1, "decor_seed": 31})
    assert first.status_code == 200, first.text
    n = first.json()["version"]

    def boom(*_a, **_k):
        raise AssertionError("the kept shell or outline was not reused")

    with monkeypatch.context() as m:
        m.setattr(pipeline_mod, "shell_report", boom)
        m.setattr(pipeline_mod, "extract_outline", boom)
        r = _rebuild(client, monkeypatch, {"zone": zone, "version": n, "decor_seed": 32})
    assert r.status_code == 200, r.text
    assert r.json()["version_info"]["how"] == "partial"

    cache = rebuild_mod.ShellCache(size=2)
    for k in range(3):
        cache.keep_outline((str(k),), object())
    assert len(cache) == 2 and cache.outline(("0",)) is None and cache.outline(("2",)) is not None


# ---------------------------------------------------------------------------
# Step 73 (S-73-Req-2): the shell key reads the regions; a moved shaft takes its water along
# ---------------------------------------------------------------------------

def _water(rid, x):
    from generators.zone_spec import RegionSpec
    return RegionSpec(id=rid, kind="water", center_x=x, center_y=0.0, center_z=0.0,
                      extent_x=5.0, extent_y=5.0, extent_z=5.0)


def test_a_shell_is_never_reused_across_differing_regions():
    """P-2-17: the key holds the spec's regions, so one TER with other water asks again."""
    from generators.zone_spec import RoomSpec
    spec = ZoneSpec(name="k", zone_type="dungeon", seed=1,
                    rooms=[RoomSpec(id="room_0", center_x=0.0, center_y=0.0)])
    key = rebuild_mod.ShellCache.key(b"ter", spec, None)
    same = replace(spec, regions=[])
    assert rebuild_mod.ShellCache.key(b"ter", same, None) == key
    wet = replace(spec, regions=[_water("pool", 0.0)])
    moved = replace(spec, regions=[_water("pool", 40.0)])
    keys = {key, rebuild_mod.ShellCache.key(b"ter", wet, None),
            rebuild_mod.ShellCache.key(b"ter", moved, None)}
    assert len(keys) == 3


#: A dungeon with a water column (``corr_6``) whose stairwell moves when ``room_7`` widens.
#: Seed 13's corr_4 and room_4 until S-454 (the rules tag which stairs are columns): seed 13
#: has none now, and 20 is the first after it with the case.
SHAFT_PLAN = {"zone_type": "dungeon", "room_count": 8, "verticality": "dramatic",
              "decor": "none"}
SHAFT_SEED, SHAFT_CORR, SHAFT_ROOM = 20, "corr_6", "room_7"


def test_a_rerouted_shafts_water_sits_on_its_new_corridor(tmp_path):
    """P-2-23: a resize that moves a water column's stairwell builds its ``shaft_<id>`` region
    over the new stairwell (``rebuild.build_spec``, ``layout.move_shaft_regions``); a spec whose
    stairwells didn't move keeps its regions as saved."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators import geometry, shafts
    from generators.edits import apply_edits

    spec = plan_to_spec(ZonePlan.from_controls(SHAFT_PLAN), seed=SHAFT_SEED)
    assert next(c for c in spec.corridors if c.id == SHAFT_CORR).shaft
    parent = spec.to_dict()
    (tmp_path / "z.spec.json").write_text(json.dumps(parent), encoding="utf-8")

    def built(doc):
        return rebuild_mod.build_spec(tmp_path, doc, zone_id="z", stages=False,
                                      generate=lambda factory, **_k: factory(doc["seed"]))

    def region(s):
        return next(r for r in s.regions if r.id == f"shaft_{SHAFT_CORR}")

    assert built(parent).to_dict()["regions"] == parent["regions"]     # nothing moved
    res = apply_edits(parent, [{"op": "widen_room", "target": SHAFT_ROOM, "by": 0.25}], 1, 1)
    assert res.applied, res.notes
    out = built(res.doc)
    cor = next(c for c in out.corridors if c.id == SHAFT_CORR)
    lay = geometry.stair_layout(cor, {r.id: r for r in out.rooms})
    assert cor.shaft and region(out) == shafts.shaft_region(f"shaft_{SHAFT_CORR}", lay)
    assert region(out) != region(spec)
    # The replay of a rooms_seed rebuild moves it the same way.
    again = rebuild_mod.replay(spec, res.applied)
    assert region(again) == region(out)