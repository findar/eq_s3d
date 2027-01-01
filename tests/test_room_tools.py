"""
tests/test_room_tools.py
------------------------
A room staged or viewed as built (S-57 task 1, S-57-Req-1): ``scripts/stage.py decor``,
``scripts/decor_room.py`` and ``POST /api/room_decor`` give each room the build's Props, by model
and position, with its District's layers, its own decor seed and the build's cut drops; the room
view of a Site draws its Structures.

Two builds, as the pipeline leaves them (gate off; the Props are the packs'):

- the outdoor dungeon of ``tests/test_decor_cut_drop.py`` (5 rooms, Decor normal, seed 2), whose
  build leaves one Prop of ``room_4`` out for cutting floor (since S-465 a cut said to the check,
  ``test_decor_cut_drop.said_cut``), and whose ground has Sites. Its spec
  is pinned (``fixtures/decor_cut_floor_spec.json``, as that test pins it): step 38 task 2's
  bigger stairwells moved seed 2's layout, and its build no longer cuts a Prop. Since step 349
  the spec also pins room_4's own decor seed (19), whose throne cuts the neck the old one did;
- a fortress-then-cave dungeon with Districts (``tests/test_district_decor.py``'s), one room
  keeping a decor seed of its own.

The staged chain starts from the pinned spec (``stage.py --spec``, S-69-Req-1), so it is
checked against the pinned build, cut Prop and all.
"""

from __future__ import annotations

import importlib.util
import io
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import server.app as app_module
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import CUT_FLOOR
from generators.pipeline import generate_validated
from generators.zone_spec import ZoneSpec

ROOT = Path(__file__).resolve().parent.parent
pytestmark = [pytest.mark.slow]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(f"{name}_s57", ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


stage = _script("stage")
decor_room = _script("decor_room")

CUT = ("rt_cut", "outdoor_dungeon", 2)          # its build cuts one Prop of room_4
CUT_ROOM = "room_4"
CUT_SPEC = ROOT / "tests" / "fixtures" / "decor_cut_floor_spec.json"   # its pinned spec
#: CUT_ROOM's own decor seed, pinned in the spec (step 349; S-355: 16): a reroll with it is the build's draw.
CUT_SEED = json.loads(CUT_SPEC.read_text(encoding="utf-8"))["room_decor_seeds"][CUT_ROOM]
DISTRICTED = ("rt_dd", "dungeon", 3)
OWN_SEED = ("room_2", 4242)                     # the districted build's one room seed


def _plan(name, zone_type):
    if zone_type == "dungeon":
        return ZonePlan(name=name, zone_type="dungeon", room_count=12, districts=True, decor="normal",
                        district_plan=[{"purpose": "fortress"}, {"purpose": "cave"}]).validate()
    return ZonePlan(name=name, zone_type=zone_type, room_count=5, decor="normal").validate()


def _build(root, name, zt, seed, pinned=False):
    """A build's (folder, sidecar): from the plan at ``seed``, or (``pinned``) CUT's pinned spec."""
    plan = _plan(name, zt)

    def factory(s, rs=None):
        if pinned:
            return ZoneSpec.from_dict(dict(json.loads(CUT_SPEC.read_text(encoding="utf-8")), name=name))
        spec = plan_to_spec(plan, seed=s, warnings=[])
        if zt == "dungeon":
            spec.room_decor_seeds = {OWN_SEED[0]: OWN_SEED[1]}
        return spec
    vb = generate_validated(factory, zone_type=zt, zone_id=name, seed=seed, output_dir=root,
                            write_glb=False, validate_enabled=False, failure_log=None)
    return vb.build_dir, json.loads((vb.build_dir / f"{name}.zone.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module", autouse=True)
def _drops_only():
    """A Prop that cuts floor drops here, as step 39 left it: the builds, the staged chain and the
    rerolls try no other spot (``placement.MOVE_TRIES`` 0), so the cut one stays the drop these
    tests follow. S-109-Req-2 moves it first: ``test_decor_cut_drop.py`` checks that.

    S-465 task 4: no fixture-pack Prop cuts floor in the pinned spec, so the cut is said
    (``test_decor_cut_drop.said_cut``): room_4's throne, where the build drew it."""
    from generators.builder import FIXTURE_PACK, PACKS_SETTING
    from generators.decor import placement
    from tests.test_decor_cut_drop import said_cut
    with pytest.MonkeyPatch.context() as mp:
        # the pinned spec's seeds were picked with the fixture pack's models
        mp.setenv(PACKS_SETTING, str(FIXTURE_PACK))
        mp.setattr(placement, "MOVE_TRIES", 0)
        said_cut(mp)
        yield


@pytest.fixture(scope="module")
def builds(tmp_path_factory):
    """Each build's (name, folder, sidecar) in an output root, as the Server keeps them."""
    root = tmp_path_factory.mktemp("s57") / "web"
    out = {name: _build(root, name, zt, seed, pinned=name == CUT[0]) for name, zt, seed in (CUT, DISTRICTED)}
    assert out[CUT[0]][1]["decor"]["cut"] == 1, "the pinned build no longer cuts a Prop"
    dd = out[DISTRICTED[0]][1]
    assert {d["theme"] for d in dd["decor"]["districts"]} == {"fortress", "cave"}
    assert next(r for r in dd["rooms"] if r["id"] == OWN_SEED[0])["decor_seed"] == OWN_SEED[1]
    return root, out


def _built_props(side) -> dict:
    """Every room's, corridor's and Site's Props as the build kept them, by context id."""
    want = {r["id"]: r.get("props", []) for r in side["rooms"] + side.get("corridors", [])}
    want.update({f"site{n}": s.get("props", []) for n, s in enumerate((side.get("sites") or {}).get("sites", []))})
    return want


def _same(got, want, where):
    assert [p["key"] for p in got] == [p["key"] for p in want], where
    for a, b in zip(got, want):
        for k in ("x", "y", "z", "yaw", "scale"):
            assert a[k] == pytest.approx(b[k], abs=0.01), (where, a["key"], k)


def _cut_drops(drops):
    return [d for d in drops if d["reason"].startswith(CUT_FLOOR)]


def _same_cuts(rooms, side):
    """Each staged room's cut drops are the build's (its sidecar's ``decor_drops``), Prop by
    Prop: the same model left out, for the same cut (S-76-Req-1)."""
    built = {r["id"]: r.get("decor_drops", []) for r in side["rooms"] + side.get("corridors", [])}
    built.update({f"site{n}": s.get("decor_drops", [])
                  for n, s in enumerate((side.get("sites") or {}).get("sites", []))})
    for r in rooms:
        assert _cut_drops(r["drops"]) == _cut_drops(built[r["id"]]), r["id"]


@pytest.mark.parametrize("which", [CUT[0], DISTRICTED[0]])
def test_stage_decor_on_a_build_gives_its_props(builds, tmp_path, which):
    """``stage.py decor`` on a build's rooms file: every room, corridor and Site has the build's
    Props, by model and position: the cut Prop left out, each District's own layers, the room
    with its own seed placed from it."""
    _root, out = builds
    build_dir, side = out[which]
    assert stage.main(["decor", str(build_dir / f"{which}.rooms.json"), "--out", str(tmp_path)]) == 0
    doc = json.loads((tmp_path / f"{which}.decor.json").read_text(encoding="utf-8"))
    want = _built_props(side)
    assert {r["id"] for r in doc["rooms"]} == set(want)
    for r in doc["rooms"]:
        _same(r["props"], want[r["id"]], (which, r["id"]))
    cut = {r["id"]: _cut_drops(r["drops"]) for r in doc["rooms"]}
    assert sum(map(len, cut.values())) == side["decor"].get("cut", 0)
    _same_cuts(doc["rooms"], side)
    if which == CUT[0]:
        assert cut[CUT_ROOM], "the build's cut Prop is a drop of its room"


def test_the_staged_chain_gives_the_builds_props(builds, tmp_path):
    """World, Attach, Rooms then Decor from the pinned spec and the hand-offs alone: the rooms
    stage writes the spec the pinned build wrote, and the decor stage's Props and cut drops are
    that build's, the Prop it cuts among them (S-69-Req-1)."""
    name = CUT[0]
    _root, out = builds
    build_dir, side = out[name]
    spec = ["--spec", str(CUT_SPEC)]
    assert stage.main(["world", name, *spec, "--out", str(tmp_path)]) == 0
    assert stage.main(["attach", str(tmp_path / f"{name}.world.json"), *spec, "--out", str(tmp_path)]) == 0
    assert stage.main(["rooms", str(tmp_path / f"{name}.attach.json"), *spec, "--out", str(tmp_path)]) == 0
    staged = json.loads((tmp_path / f"{name}.spec.json").read_text(encoding="utf-8"))
    assert staged == json.loads((build_dir / f"{name}.spec.json").read_text(encoding="utf-8"))
    assert stage.main(["decor", str(tmp_path / f"{name}.rooms.json"), "--out", str(tmp_path)]) == 0
    doc = json.loads((tmp_path / f"{name}.decor.json").read_text(encoding="utf-8"))
    want = _built_props(side)
    for r in doc["rooms"]:
        _same(r["props"], want[r["id"]], r["id"])
    cut = {r["id"]: _cut_drops(r["drops"]) for r in doc["rooms"]}
    assert sum(map(len, cut.values())) == side["decor"]["cut"] == 1
    assert cut[CUT_ROOM], "the pinned build's cut Prop is a drop of its room"
    _same_cuts(doc["rooms"], side)


@pytest.fixture
def client(builds, monkeypatch):
    root, _out = builds
    monkeypatch.setattr(app_module, "OUTPUT_DIR", root)
    monkeypatch.setattr(app_module, "_ROOM_BUILDS", {})
    monkeypatch.setattr(app_module, "_ROOM_WARM", {})
    monkeypatch.setattr(app_module, "_SHOWN_WARM", {})
    return TestClient(app_module.app)


def _view(client, zone, room, **body):
    r = client.post("/api/room_decor", json={"zone": zone, "version": 1, "room": room, **body})
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.parametrize("which", [CUT[0], DISTRICTED[0]])
def test_the_room_view_as_built_gives_the_builds_props(builds, client, which):
    """Every room, corridor and Site through the route, as built: the build's Props (the cut
    one left out, a drop with the build's reason), each District's layers."""
    _root, out = builds
    _dir, side = out[which]
    for room, want in _built_props(side).items():
        rep = _view(client, which, room)
        _same(rep["props"], want, (which, room))
    if which == CUT[0]:
        rep = _view(client, which, CUT_ROOM)
        assert rep["cut"] == 1 and len(_cut_drops(rep["drops"])) == 1
        assert sum(len(p["props"]) for p in rep["pois"]) == sum(p.get("poi") is not None for p in rep["props"])


def test_the_room_view_of_a_site_shows_it(builds, client):
    """A Site's room view: its report names the Site, and its GLB draws the Site's Structures
    standing (``structures``) beside its ground and Props."""
    import trimesh
    name = CUT[0]
    _dir, side = builds[1][name]
    assert side["sites"]["sites"], "the pinned build has no Sites"
    rep = _view(client, name, "site0")
    assert rep["room"]["source"] == "site" and rep["room"]["room_type"] == side["sites"]["sites"][0]["kind"]
    glb = client.get(rep["glb_url"])
    assert glb.status_code == 200
    scene = trimesh.load(io.BytesIO(glb.content), file_type="glb")
    assert {"room", "structures"} <= set(scene.geometry)
    assert scene.geometry["structures"].extents[2] >= app_module.SITE_STRUCTURE_HEIGHT - 0.01


def test_asked_for_layers_go_on_each_district(builds, client):
    """``decor_layers`` in the room view (``[]``: the themes' own) dresses a cave room from the
    cave District's layers, not one zone-wide list: so as built, the build's Props."""
    _root, out = builds
    name = DISTRICTED[0]
    _dir, side = out[name]
    cave = {d["theme"]: d["layers"] for d in side["decor"]["districts"]}["cave"]
    want = _built_props(side)
    rooms = [r["id"] for r in side["rooms"] if r.get("props")]
    caves = [rid for rid in rooms if _view(client, name, rid)["layers"] == cave]
    assert caves
    for rid in caves:
        rep = _view(client, name, rid, decor_layers=[])
        assert rep["layers"] == cave
        _same(rep["props"], want[rid], rid)


@pytest.mark.parametrize("which, room", [(CUT[0], CUT_ROOM), (DISTRICTED[0], OWN_SEED[0])])
def test_decor_room_on_a_build_gives_its_props(builds, tmp_path, which, room):
    """``scripts/decor_room.py`` on a build's rooms file: the room as built (its District's
    layers, its own seed, the cut Prop left out), flush on the built walls."""
    _root, out = builds
    build_dir, side = out[which]
    decor_room.main([str(build_dir / f"{which}.rooms.json"), "--room", room, "--out", str(tmp_path)])
    rep = json.loads((tmp_path / f"{which}_{room}.decor.json").read_text(encoding="utf-8"))
    _same(rep["props"], _built_props(side)[room], (which, room))
    assert rep["room_seed"] == (OWN_SEED[1] if which == DISTRICTED[0] else CUT_SEED)
    if which == CUT[0]:
        assert rep["cut"] == 1


def test_a_reroll_drops_a_prop_that_cuts_floor(builds, client, tmp_path):
    """S-59-Req-2: a reroll runs the build's floor-cut check. Rerolled with the build's own decor
    seed, the cut room draws the Prop the build left out, and the route and ``decor_room.py``
    (one redraw, ``room_view.view_room``) both drop it again: the build's Props, the cut a drop."""
    _root, out = builds
    name = CUT[0]
    build_dir, side = out[name]
    seed = CUT_SEED
    want = _built_props(side)[CUT_ROOM]
    rep = _view(client, name, CUT_ROOM, decor_seed=seed)
    assert rep["room_seed"] == seed
    _same(rep["props"], want, "route reroll")
    assert rep["cut"] == 1 and len(_cut_drops(rep["drops"])) == 1
    decor_room.main([str(build_dir / f"{name}.rooms.json"), "--room", CUT_ROOM, "--decor-seed", str(seed),
                     "--out", str(tmp_path)])
    rep = json.loads((tmp_path / f"{name}_{CUT_ROOM}.decor.json").read_text(encoding="utf-8"))
    _same(rep["props"], want, "decor_room reroll")
    assert rep["cut"] == 1


def test_opening_the_view_warms_the_floor_for_the_first_reroll(builds, client):
    """S-69-Req-2: opening a room as built warms the build's floor-cut check in the background;
    once it ends the check and its walk surface's sampled floor are kept, and the first reroll
    judges on them with the build's verdict (the cut Prop dropped)."""
    from analyzer import footprints
    _root, out = builds
    name = CUT[0]
    _view(client, name, CUT_ROOM)
    assert app_module._room_warmed(name, "v1", timeout=600)
    build = app_module._ROOM_BUILDS[(name, "v1")][1]
    check = build._check
    assert check, "the warm made the build's cut check"
    assert footprints._FLOORS.of(check.shell.surface, check.shell.reachable)._fs is not None
    rep = _view(client, name, CUT_ROOM, decor_seed=CUT_SEED)
    assert rep["cut"] == 1 and len(_cut_drops(rep["drops"])) == 1


def test_the_servers_start_warms_the_newest_build(builds, client, monkeypatch):
    """S-92-Req-1: the Server's start (``_room_view_start``, run here in the foreground) makes
    the room view's one-time loads and warms the newest build: its inputs kept, every model it
    kept read, its floor-cut check and floor made; a reroll then keeps the build's verdict."""
    import os
    from analyzer import footprints
    from generators.decor import room_view
    _root, out = builds
    name = CUT[0]
    build_dir, side = out[name]
    rooms = build_dir / f"{name}.rooms.json"
    newest = max(p.stat().st_mtime for p in _root.glob("*/v*/*.rooms.json"))
    os.utime(rooms, (newest + 1, newest + 1))
    monkeypatch.setattr(room_view, "_MESHES", {})
    app_module._room_view_start()
    assert (name, "v1") in app_module._ROOM_BUILDS
    assert app_module._room_warmed(name, "v1", timeout=0)
    build = app_module._ROOM_BUILDS[(name, "v1")][1]
    assert build._check, "the start made the build's cut check"
    assert footprints._FLOORS.of(build._check.shell.surface, build._check.shell.reachable)._fs is not None
    meshes = room_view.meshes_for()
    assert set(room_view.built_keys(side)) <= set(meshes._cache)
    rep = _view(client, name, CUT_ROOM, decor_seed=CUT_SEED)
    assert rep["cut"] == 1 and len(_cut_drops(rep["drops"])) == 1


def test_showing_a_build_warms_its_room_view(builds, client, monkeypatch):
    """S-100-Req-1: the page shows a build that isn't the newest (``POST /api/room_warm``, as
    ``roomview.ts`` sends it when a build with rooms is shown): the answer comes at once and the
    build is warmed as the start warms the newest, its inputs kept, every model it kept read,
    its floor-cut check and floor made; a reroll then keeps the build's verdict. A second show
    starts nothing new, and ids are checked as the room view checks them."""
    from analyzer import footprints
    from generators.decor import room_view
    root, out = builds
    name = CUT[0]
    build_dir, side = out[name]
    newest = max(p.stat().st_mtime for p in root.glob("*/v*/*.rooms.json"))
    rooms = build_dir / f"{name}.rooms.json"
    if rooms.stat().st_mtime >= newest:      # another test made it the newest: make it not
        other = out[DISTRICTED[0]][0] / f"{DISTRICTED[0]}.rooms.json"
        import os
        os.utime(other, (newest + 1, newest + 1))
    monkeypatch.setattr(room_view, "_MESHES", {})
    r = client.post("/api/room_warm", json={"zone": name, "version": 1})
    assert r.status_code == 202 and r.json()["warming"] is True, r.text
    app_module._SHOWN_WARM[(name, "v1")].join(600)
    assert (name, "v1") in app_module._ROOM_BUILDS
    assert app_module._room_warmed(name, "v1", timeout=0)
    build = app_module._ROOM_BUILDS[(name, "v1")][1]
    assert build._check, "showing it made the build's cut check"
    assert footprints._FLOORS.of(build._check.shell.surface, build._check.shell.reachable)._fs is not None
    assert set(room_view.built_keys(side)) <= set(room_view.meshes_for()._cache)
    warm = app_module._ROOM_WARM[(name, "v1")]
    assert client.post("/api/room_warm", json={"zone": name, "version": "v1"}).status_code == 202
    app_module._SHOWN_WARM[(name, "v1")].join(600)
    assert app_module._ROOM_WARM[(name, "v1")] is warm, "a warm build is warmed once"
    rep = _view(client, name, CUT_ROOM, decor_seed=CUT_SEED)
    assert rep["cut"] == 1 and len(_cut_drops(rep["drops"])) == 1
    assert client.post("/api/room_warm", json={"zone": "../x", "version": 1}).status_code == 400
    assert client.post("/api/room_warm", json={"zone": name, "version": "1x"}).status_code == 400
    assert client.post("/api/room_warm", json={"zone": "nobuild", "version": 1}).status_code == 404


def test_a_reroll_that_cuts_nothing_reads_only_its_rooms_floor(builds, monkeypatch):
    """S-112-Req-1: a reroll judges its room's new Props on the floor round them first
    (``footprints.cuts_nothing_new``); shown to cut nothing there, the whole floor isn't read.
    Every room of both builds, rerolled, gives the same Props and drops with that first look as
    without it (``CutCheck.LOCAL`` False), and most of them skip the whole floor."""
    from analyzer import footprints
    from generators.decor import room_view
    _root, out = builds
    calls = []
    real = footprints.check_room_props
    monkeypatch.setattr(footprints, "check_room_props", lambda *a, **k: calls.append(1) or real(*a, **k))
    rerolls = skipped = 0
    for name in (CUT[0], DISTRICTED[0]):
        build_dir, side = out[name]
        build = room_view.load_build(build_dir, name)
        for rec in side["rooms"]:
            seed = side["decor"]["seed"] + 7
            got = []
            for local in (True, False):
                monkeypatch.setattr(room_view.CutCheck, "LOCAL", local)
                calls.clear()
                _glb, rep = room_view.view_room(build, rec["id"], room_seed=seed)
                got.append((rep["props"], rep["drops"], rep.get("cut"), len(calls)))
            assert got[0][:3] == got[1][:3], (name, rec["id"])
            rerolls += 1
            skipped += got[0][3] == 0
    assert skipped * 2 > rerolls, (skipped, rerolls)
