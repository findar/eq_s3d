"""Step 39 task 7: decor leaves out a Prop that cuts floor (the user, 2026-11-29: "Drop the
prop for now").

The pinned outdoor dungeon (5 rooms, Decor normal, seed 2) placed a Prop on a neck of room_4
that cut 136 u^2 of floor off from the entrance, and the gate failed ``footprint_cut``. The
build now judges its Props with the gate's own test (``builder.drop_cutting_props``) and leaves
that one out, recorded in its room's drops and in the build's warnings.
"""

import json
import os

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import validate
from generators.builder import CUT_FLOOR, CUT_WARNING, ZoneBuilder
from generators.pipeline import _with_decor

pytestmark = [pytest.mark.slow,
              pytest.mark.skipif(not os.environ.get("EQ_PATH"),
                                 reason="EQ_PATH is not set (no EQ install to read)")]


def test_a_prop_that_cuts_floor_is_left_out(tmp_path):
    plan = ZonePlan.from_controls({"zone_type": "outdoor_dungeon", "room_count": 5, "decor": "normal"}, [])
    spec = _with_decor(plan_to_spec(plan, seed=2, warnings=[]))
    res = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    assert f"{CUT_WARNING}: 1" in res.warnings
    side = json.loads(res.sidecar_path.read_text(encoding="utf-8"))
    assert side["decor"]["cut"] == 1
    drops = [d for r in side["rooms"] if r["id"] == "room_4" for d in r.get("decor_drops", [])]
    assert any(d["reason"].startswith(CUT_FLOOR) for d in drops), drops
    report = validate(res.eqg_path, spec=spec)
    assert report.passed and all(o.ok for o in report.outlines), [o.reason for o in report.outlines if not o.ok]
