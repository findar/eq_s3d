"""S-124-Req-2 (P-2-4): the three gate failures step 23's cave and warren sweep left over, each a
footprint cut, pass the gate. Each is built the way that sweep (and a controls generate) draws it,
``ZonePlan.from_controls`` then ``plan_to_spec``, at Decor normal, and judged with the walk gate
(``validate(check_corridors=True)``: every room reached, every outline whole, every corridor
continuous) and the RoF2 Format_Checker.

- warren classic flat 23 s490919952, room_3: a decor alley between Props;
- warren classic flat 26 s1205085953, room_19: a Prop-to-wall gap;
- cave classic moderate 8 s1728424002, room_2: a door jamb missing from decor's room data.
"""

import os
from pathlib import Path

import pytest

pytestmark = [pytest.mark.slow,
              pytest.mark.skipif(not os.environ.get("EQ_PATH"),
                                 reason="EQ_PATH is not set (no EQ install to read)")]

CASES = [
    ("warren", "classic", "flat", 23, 490919952, "room_3"),
    ("warren", "classic", "flat", 26, 1205085953, "room_19"),
    ("cave", "classic", "moderate", 8, 1728424002, "room_2"),
]


@pytest.mark.parametrize("theme,layout,verticality,rooms,seed,room", CASES,
                         ids=[f"{c[0]}-{c[1]}-{c[2]}-{c[3]}-s{c[4]}" for c in CASES])
def test_gate_residual_passes(tmp_path: Path, theme, layout, verticality, rooms, seed, room):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from analyzer.rof2check import check_eqg
    from analyzer.traverse import validate
    from generators.builder import ZoneBuilder
    from generators.pipeline import _with_decor

    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": theme,
                                   "room_count": rooms, "verticality": verticality,
                                   "layout": layout, "decor": "normal"}, [])
    plan.name = f"residual_{seed}"
    spec = _with_decor(plan_to_spec(plan, seed=seed, warnings=[]))
    assert room in {r.id for r in spec.rooms}
    res = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = validate(res.eqg_path, spec=spec, check_corridors=True)
    bad = [f"{r.room_id}: {r.reason or 'unreachable'}" for r in report.rooms if not r.reachable]
    bad += [f"{o.room_id}: {o.reason}" for o in report.outlines if not o.ok]
    bad += [f"corridor {c.corridor_id}: {c.reason}" for c in report.corridors if not c.connected]
    bad += [f"conflict {c}" for c in report.conflicts]
    assert report.passed and report.corridors_passed, bad
    fmt = check_eqg(res.eqg_path, spec)
    assert fmt.passed, fmt.failed_checks
