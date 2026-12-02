"""Step 39 task 7, then S-109-Req-2: decor moves a Prop that cuts floor, and drops it only when
no other spot its line allows keeps it (the user, 2026-11-29: "Drop the prop for now").

The pinned outdoor dungeon (5 rooms, Decor normal, seed 2) placed a Prop (the boss POI's
throne) on a neck of room_4 that cut 136 u^2 of floor off from the entrance, and the gate
failed ``footprint_cut``. The build judges its Props with the gate's own test
(``builder.drop_cutting_props``): that one is now tried at the next spots round its POI and
kept at the first that cuts nothing; with no spot to try (``placement.MOVE_TRIES`` 0) it drops,
recorded in its room's drops and in the build's warnings, as step 39 left it. The room view
shows it where the build kept it, as built and on a reroll with the build's seed.

The spec is that seed's, saved from master at 151f63a1 (``fixtures/decor_cut_floor_spec.json``,
``plan_to_spec(...).to_dict()``): step 38 task 2's bigger stairwells moved the seed's whole
layout by a translation, and the cutting Prop with it, so the test pins the spec, not the seed.
"""

import json
import os
from pathlib import Path

import pytest

from analyzer.traverse import validate
from generators.builder import CUT_FLOOR, CUT_WARNING, ZoneBuilder
from generators.decor import placement
from generators.pipeline import _with_decor, generate_validated
from generators.zone_spec import ZoneSpec

FIXTURE = Path(__file__).parent / "fixtures" / "decor_cut_floor_spec.json"
ROOM = "room_4"
THRONE = "SLTHRONE101"                      # the Prop that cut floor where it was drawn

pytestmark = [pytest.mark.slow,
              pytest.mark.skipif(not os.environ.get("EQ_PATH"),
                                 reason="EQ_PATH is not set (no EQ install to read)")]


def _spec(name="cutfloor"):
    return _with_decor(ZoneSpec.from_dict(dict(json.loads(FIXTURE.read_text(encoding="utf-8")), name=name)))


def _cut_drops(rec):
    return [d for d in rec.get("decor_drops", []) if d["reason"].startswith(CUT_FLOOR)]


def test_a_prop_that_cuts_floor_is_moved(tmp_path):
    from generators.decor.room_view import load_build, view_room
    from generators.decor.stock import eq_path_from_env

    vb = generate_validated(lambda s, rs=None: _spec(), zone_type="outdoor_dungeon", zone_id="cutfloor",
                            seed=2, output_dir=tmp_path, write_glb=False, max_attempts=1, failure_log=None)
    assert vb.validated
    side = json.loads((vb.build_dir / "cutfloor.zone.json").read_text(encoding="utf-8"))
    assert side["decor"].get("moved") == 1 and "cut" not in side["decor"], side["decor"]
    rec = next(r for r in side["rooms"] if r["id"] == ROOM)
    assert THRONE in [p["key"] for p in rec["props"]] and not _cut_drops(rec)

    # The room view: as built, and a reroll with the build's own seed, show it where it was kept.
    eq = eq_path_from_env()
    build = load_build(vb.build_dir, "cutfloor")
    want = [(p["key"], p["x"], p["y"], p["z"]) for p in rec["props"]]
    for seed in (None, side["decor"]["seed"]):
        _glb, rep = view_room(build, ROOM, eq_path=eq, room_seed=seed)
        got = [(p["key"], p["x"], p["y"], p["z"]) for p in rep["props"]]
        assert [g[0] for g in got] == [w[0] for w in want], seed
        for g, w in zip(got, want):
            assert g[1:] == pytest.approx(w[1:], abs=0.01), (seed, g, w)
        assert not rep.get("cut"), seed


def test_with_no_spot_to_try_it_drops(tmp_path, monkeypatch):
    monkeypatch.setattr(placement, "MOVE_TRIES", 0)
    spec = _spec()
    res = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    assert f"{CUT_WARNING}: 1" in res.warnings
    side = json.loads(res.sidecar_path.read_text(encoding="utf-8"))
    assert side["decor"]["cut"] == 1 and "moved" not in side["decor"]
    assert _cut_drops(next(r for r in side["rooms"] if r["id"] == ROOM))
    report = validate(res.eqg_path, spec=spec)
    assert report.passed and all(o.ok for o in report.outlines), [o.reason for o in report.outlines if not o.ok]
