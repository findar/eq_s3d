"""Step 39 task 7, then S-109-Req-2: decor moves a Prop that cuts floor (S-121-Req-1: a stacked
one or a Group's member with its whole Group), and drops it only when no other
spot its line allows keeps it (the user, 2026-11-29: "Drop the prop for now").

The pinned outdoor dungeon (5 rooms, Decor normal, seed 2) placed a Prop (the boss POI's
throne) on a neck of room_4 that cut 136 u^2 of floor (step 349: CDTHRONE101 at room_4's
pinned decor seed 19, 120 u^2; S-355: seed 16) off from the entrance, and the gate
failed ``footprint_cut``. The build judges its Props with the gate's own test
(``builder.drop_cutting_props``): that one is now tried at the next spots round its POI and
kept at the first that cuts nothing; with no spot to try (``placement.MOVE_TRIES`` 0) it drops,
recorded in its room's drops and in the build's warnings, as step 39 left it. The room view
shows it where the build kept it, as built and on a reroll with the build's seed.

The spec is that seed's, saved from master at 151f63a1 (``fixtures/decor_cut_floor_spec.json``,
``plan_to_spec(...).to_dict()``): step 38 task 2's bigger stairwells moved the seed's whole
layout by a translation, and the cutting Prop with it, so the test pins the spec, not the seed.

S-465 task 4: the build's Props are the fixture pack's, and none of them cuts floor in this spec
(no room's own decor seed of 0-39 gives a cut), so the cut is said, as for the wall and stacked
Props below (:func:`said_cut`): the cut check is told that room_4's throne cuts floor where it
was drawn. Moving it, dropping it and drawing it again in the room view are the build's own.
"""

import json
from pathlib import Path

import numpy as np
import pytest

from analyzer.traverse import validate
from generators.builder import CUT_FLOOR, CUT_WARNING, FIXTURE_PACK, PACKS_SETTING, ZoneBuilder
from generators.decor import placement
from generators.pipeline import _with_decor, generate_validated
from generators.zone_spec import ZoneSpec

FIXTURE = Path(__file__).parent / "fixtures" / "decor_cut_floor_spec.json"
ROOM = "room_4"
#: The Prop that cuts floor where it is drawn. Step 349 turned the boss's throne to face the way in
#: and kept it off the plinth, so SLTHRONE101 no longer cut at the room's own seed: the spec pins
#: room_4's decor seed (19), whose CDTHRONE101 cuts the same neck. Re-pinned by S-355 task 1 (each
#: decor line rolls its chance on a stream of its own, so the room's draws move): seed 16, the first
#: of 0-39 whose CDTHRONE101 cuts it.
THRONE = "fixture.throne"
#: The throne's model file in the ``.eqg`` (``packs``: ``prop_<pack>_<name>``).
THRONE_FILE = "prop_fixture_throne.mod"
#: room_4's own decor seed, as the spec pins it: a reroll with it is the build's draw of the room.
ROOM_SEED = json.loads(FIXTURE.read_text(encoding="utf-8"))["room_decor_seeds"][ROOM]

pytestmark = [pytest.mark.slow]


@pytest.fixture(autouse=True)
def fixture_pack(monkeypatch):
    """These builds are about the cut check, not about which packs a build reads: they take the
    fixture pack's models, which the spec's seeds were picked with."""
    monkeypatch.setenv(PACKS_SETTING, str(FIXTURE_PACK))


def said_cut(mp) -> dict:
    """Tell the cut check (``footprints.check_room_props``, through ``mp``) that ROOM's throne
    cuts floor where it was drawn: the spot the build's ``drop_cutting_props`` first sees it at,
    kept in the dict returned (``xy``). Any check after that, the build's own, a stage's or the
    room view's, finds ``footprint_cut`` for a throne placed at that spot, and nothing more. The
    room view's look at the floor round the room alone (``footprints.cuts_nothing_new``) never
    shows such a throne cutting nothing, so it judges the whole floor, as for a real cut."""
    from analyzer import footprints
    from generators import builder

    target: dict = {}
    real_drop, real_check = builder.drop_cutting_props, footprints.check_room_props
    real_local = footprints.cuts_nothing_new

    def said(q) -> bool:
        return bool(target) and q.model_name.lower() == THRONE_FILE and (q.x, q.y) == target["xy"]

    def drop(spec, ter, out, *a, **k):
        if not target:
            for ctx, d, _p in out.rooms:
                p = next((p for p in d.props if p.key == THRONE), None) if ctx.id == ROOM else None
                if p is not None:
                    target["xy"] = (float(np.float32(p.x)), float(np.float32(p.y)))
        return real_drop(spec, ter, out, *a, **k)

    def check(surf, reached, spec, placed, *a, **k):
        found = real_check(surf, reached, spec, placed, *a, **k)
        return found + [footprints.GateFailure("footprint_cut", (q.name,), "cuts floor (said)")
                        for q in placed if said(q)]

    def local(surf, reached, spec, common, old, new, *a, **k):
        return not any(said(q) for q in new) and real_local(surf, reached, spec, common, old, new, *a, **k)

    mp.setattr(builder, "drop_cutting_props", drop)
    mp.setattr(footprints, "check_room_props", check)
    mp.setattr(footprints, "cuts_nothing_new", local)
    return target


def _spec(name="cutfloor"):
    return _with_decor(ZoneSpec.from_dict(dict(json.loads(FIXTURE.read_text(encoding="utf-8")), name=name)))


def _cut_drops(rec):
    return [d for d in rec.get("decor_drops", []) if d["reason"].startswith(CUT_FLOOR)]


def test_a_prop_that_cuts_floor_is_moved(tmp_path, monkeypatch):
    from generators.decor.room_view import load_build, view_room

    target = said_cut(monkeypatch)
    vb = generate_validated(lambda s, rs=None: _spec(), zone_type="outdoor_dungeon", zone_id="cutfloor",
                            seed=2, output_dir=tmp_path, write_glb=False, max_attempts=1, failure_log=None)
    assert vb.validated
    side = json.loads((vb.build_dir / "cutfloor.zone.json").read_text(encoding="utf-8"))
    assert side["decor"].get("moved") == 1 and "cut" not in side["decor"], side["decor"]
    rec = next(r for r in side["rooms"] if r["id"] == ROOM)
    assert THRONE in [p["key"] for p in rec["props"]] and not _cut_drops(rec)
    assert target and not any((float(np.float32(p["x"])), float(np.float32(p["y"]))) == target["xy"]
                              for p in rec["props"] if p["key"] == THRONE), "moved off the said spot"

    # The room view: as built, and a reroll with the build's own seed, show it where it was kept.
    build = load_build(vb.build_dir, "cutfloor")
    want = [(p["key"], p["x"], p["y"], p["z"]) for p in rec["props"]]
    for seed in (None, ROOM_SEED):
        _glb, rep = view_room(build, ROOM, room_seed=seed)
        got = [(p["key"], p["x"], p["y"], p["z"]) for p in rep["props"]]
        assert [g[0] for g in got] == [w[0] for w in want], seed
        for g, w in zip(got, want):
            assert g[1:] == pytest.approx(w[1:], abs=0.01), (seed, g, w)
        assert not rep.get("cut"), seed

    # S-121-Req-2: the reroll's move is judged on the floor round the room first; the throne's
    # spot shown to cut nothing there skips the whole floor's second look, with the same Props.
    from analyzer import footprints
    from generators.decor import room_view
    calls = []
    real = footprints.check_room_props
    got = []
    try:
        footprints.check_room_props = lambda *a, **k: calls.append(1) or real(*a, **k)
        for local in (True, False):
            room_view.CutCheck.LOCAL = local
            calls.clear()
            _glb, rep = view_room(build, ROOM, room_seed=ROOM_SEED)
            got.append(([(p["key"], p["x"], p["y"], p["z"]) for p in rep["props"]], rep["drops"], len(calls)))
    finally:
        footprints.check_room_props = real
        room_view.CutCheck.LOCAL = True
    assert got[0][:2] == got[1][:2]
    assert got[0][2] < got[1][2], (got[0][2], got[1][2])


def test_with_no_spot_to_try_it_drops(tmp_path, monkeypatch):
    monkeypatch.setattr(placement, "MOVE_TRIES", 0)
    said_cut(monkeypatch)
    spec = _spec()
    res = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    assert f"{CUT_WARNING}: 1" in res.warnings
    side = json.loads(res.sidecar_path.read_text(encoding="utf-8"))
    assert side["decor"]["cut"] == 1 and "moved" not in side["decor"]
    assert [d["what"] for d in _cut_drops(next(r for r in side["rooms"] if r["id"] == ROOM))] == [THRONE]
    report = validate(res.eqg_path, spec=spec)
    assert report.passed and all(o.ok for o in report.outlines), [o.reason for o in report.outlines if not o.ok]


def _wall_cut_build(tmp_path, monkeypatch, sub):
    """A dungeon whose cut check is told that its first wall Prop cuts floor where it was drawn
    (S-112-Req-2: no wall Prop cut floor in seeds 1-40 of dungeon, temple, city and outdoor
    dungeon, so the cut is said, not met). Returns (the sidecar, the spec, the build, that
    Prop's model file and spot)."""
    from analyzer import footprints
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators import builder

    target = {}
    real_drop, real_check = builder.drop_cutting_props, footprints.check_room_props

    def drop(spec, ter, out, *a, **k):
        f, p = next((f, p) for f, p in out.placed if p.mount == "wall")
        target.update(file=f.lower(), xy=(float(np.float32(p.x)), float(np.float32(p.y))), key=p.key)
        return real_drop(spec, ter, out, *a, **k)

    def check(surf, reached, spec, placed, *a, **k):
        found = real_check(surf, reached, spec, placed, *a, **k)
        if target:
            for q in placed:
                if q.model_name.lower() == target["file"] and (q.x, q.y) == target["xy"]:
                    found = found + [footprints.GateFailure("footprint_cut", (q.name,), "cuts floor (said)")]
        return found

    monkeypatch.setattr(builder, "drop_cutting_props", drop)
    monkeypatch.setattr(footprints, "check_room_props", check)
    spec = _with_decor(plan_to_spec(ZonePlan(name="wallcut", zone_type="dungeon", decor="normal").validate(),
                                    seed=3))
    res = ZoneBuilder(spec).build(output_dir=tmp_path / sub, write_glb=False)
    monkeypatch.setattr(footprints, "check_room_props", real_check)
    return json.loads(res.sidecar_path.read_text(encoding="utf-8")), spec, res, target


def test_a_wall_prop_that_cuts_floor_is_moved_along_the_wall(tmp_path, monkeypatch):
    side, spec, res, target = _wall_cut_build(tmp_path, monkeypatch, "a")
    assert side["decor"].get("moved") == 1 and "cut" not in side["decor"], side["decor"]
    walls = [p for r in side["rooms"] + side.get("corridors", []) for p in r.get("props", [])
             if p["mount"] == "wall" and p["key"] == target["key"]]
    assert walls and not any(abs(p["x"] - target["xy"][0]) <= 0.01 and abs(p["y"] - target["xy"][1]) <= 0.01
                             for p in walls), (target, walls)
    report = validate(res.eqg_path, spec=spec)
    assert report.passed and all(o.ok for o in report.outlines), [o.reason for o in report.outlines if not o.ok]
    again, *_ = _wall_cut_build(tmp_path, monkeypatch, "b")       # same seed, same Props
    assert [r.get("props") for r in again["rooms"]] == [r.get("props") for r in side["rooms"]]


def _group_cut_build(tmp_path, monkeypatch, sub, movable=True):
    """A city whose cut check is told that a stacked Prop (one on its Group's anchor) cuts
    floor where it was drawn (S-121-Req-1: the cut is said, as for the wall move). ``movable``:
    the first stacked Prop whose Group has a spot to move to (the build's own
    ``builder.moved_props`` call, so the move is the build's), else the first whose Group has none.
    Returns (the sidecar, the spec, the build, the Group's members as drawn)."""
    from analyzer import footprints
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators import builder

    target = {}
    real_drop, real_check = builder.drop_cutting_props, footprints.check_room_props

    def has_spot(out, imported, catalogue, mesh, i):
        cat = catalogue if catalogue is not None else builder._decor_data()[1]
        k = next(k for k, (_c, d, _) in enumerate(out.rooms) if any(q is out.placed[i][1] for q in d.props))
        ctx, d, _ = out.rooms[k]
        room = [(f, p) for f, p in out.placed if any(q is p for q in d.props)]
        j = next(j for j, (_f, p) in enumerate(room) if p is out.placed[i][1])
        return bool(builder.moved_props(ctx, room, j, cat, imported, str(out.seed), mesh))

    def drop(spec, ter, out, imported, ter_bytes=None, catalogue=None, mesh=None):
        raised = [i for i, (_f, p) in enumerate(out.placed) if p.mount == "raised"]
        if movable:
            i = next((i for i in raised if has_spot(out, imported, catalogue, mesh, i)), None)
            assert i is not None, "no stacked Prop in the build has a spot its Group can move to"
        else:   # S-355: the first stacked Prop drawn (raised[0]) was the case until a city's
            # centre groups took spots their whole plan fits; its Group now has one to move to
            i = next((i for i in raised if not has_spot(out, imported, catalogue, mesh, i)), None)
            assert i is not None, "no stacked Prop in the build whose Group has no spot to move to"
        p = out.placed[i][1]
        d = next(d for _c, d, _ in out.rooms if any(q is p for q in d.props))
        members = [q for q in d.props if q.group == p.group]
        target.update(file=out.placed[i][0].lower(), xy=(float(np.float32(p.x)), float(np.float32(p.y))),
                      members=[(q.key, q.x, q.y, q.z, q.yaw) for q in members])
        return real_drop(spec, ter, out, imported, ter_bytes, catalogue, mesh)

    def check(surf, reached, spec, placed, *a, **k):
        found = real_check(surf, reached, spec, placed, *a, **k)
        if target:
            for q in placed:
                if q.model_name.lower() == target["file"] and (q.x, q.y) == target["xy"]:
                    found = found + [footprints.GateFailure("footprint_cut", (q.name,), "cuts floor (said)")]
        return found

    monkeypatch.setattr(builder, "drop_cutting_props", drop)
    monkeypatch.setattr(footprints, "check_room_props", check)
    # Seed 1 since S-355 task 1 (per-line chance streams): seed 3's dense city stacks no Prop now;
    # seed 1's had one whose Group has a spot to move to and others whose Groups have none. With
    # the fixture pack's Props (S-465 task 4) seed 1's stacked Props all have a spot; seed 17,
    # the first of 1-20 with a stacked Prop whose Group has none, is the unmovable case.
    spec = _with_decor(plan_to_spec(ZonePlan(name="groupcut", zone_type="city", decor="dense").validate(),
                                    seed=1 if movable else 17))
    res = ZoneBuilder(spec).build(output_dir=tmp_path / sub, write_glb=False)
    monkeypatch.setattr(footprints, "check_room_props", real_check)
    return json.loads(res.sidecar_path.read_text(encoding="utf-8")), spec, res, target


def test_a_stacked_prop_that_cuts_floor_moves_with_its_group(tmp_path, monkeypatch):
    side, spec, res, target = _group_cut_build(tmp_path, monkeypatch, "a")
    members = target["members"]
    assert len(members) >= 2
    assert side["decor"].get("moved") == len(members) and "cut" not in side["decor"], side["decor"]
    kept = [p for r in side["rooms"] for p in r.get("props", [])]
    for key, x, y, z, _yaw in members:          # none where it was drawn
        assert not any(p["key"] == key and abs(p["x"] - x) <= 0.01 and abs(p["y"] - y) <= 0.01 for p in kept)
    raised = [p for p in kept if p["mount"] == "raised" and p["key"] in {m[0] for m in members}]
    assert raised, "the stacked Prop is kept, on its anchor"
    report = validate(res.eqg_path, spec=spec)
    assert report.passed and all(o.ok for o in report.outlines), [o.reason for o in report.outlines if not o.ok]
    again, *_ = _group_cut_build(tmp_path, monkeypatch, "b")      # same seed, same Props
    assert [r.get("props") for r in again["rooms"]] == [r.get("props") for r in side["rooms"]]


def test_a_stacked_prop_whose_group_has_no_spot_drops_alone(tmp_path, monkeypatch):
    """A stacked Prop whose Group has no spot to move to (the first such; was the first crate
    stack, its wall full: 48 faces tried, 1 legal = its own spot): the stacked Prop drops, its base
    stays."""
    side, spec, res, target = _group_cut_build(tmp_path, monkeypatch, "a", movable=False)
    # The Group's anchor (its first member) and the stacked Prop said to cut (a laid table's Group
    # has chairs round it too, since S-355 task 1 re-pinned the city).
    base, bx, by = target["members"][0][:3]
    top, tx, ty = next(m[:3] for m in target["members"]
                       if (float(np.float32(m[1])), float(np.float32(m[2]))) == target["xy"])
    assert side["decor"].get("cut") == 1 and "moved" not in side["decor"], side["decor"]
    assert f"{CUT_WARNING}: 1" in res.warnings
    rooms = [r for r in side["rooms"] if any(d["what"] == top for d in _cut_drops(r))]
    assert len(rooms) == 1 and len(_cut_drops(rooms[0])) == 1
    kept = rooms[0]["props"]
    assert any(p["key"] == base and abs(p["x"] - bx) <= 0.01 and abs(p["y"] - by) <= 0.01 for p in kept)
    assert not any(p["key"] == top and abs(p["x"] - tx) <= 0.01 and abs(p["y"] - ty) <= 0.01 for p in kept)
    report = validate(res.eqg_path, spec=spec)
    assert report.passed and all(o.ok for o in report.outlines), [o.reason for o in report.outlines if not o.ok]
