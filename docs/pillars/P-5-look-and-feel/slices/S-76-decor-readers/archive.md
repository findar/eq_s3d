# Archive — S-76 Decor readers

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `decor_stage`'s tests check each staged room's cut drops are the build's, record for record (the code already matched since step 57) | `22dbac71` |
| 2 | Five survey readers take `spec=` and refuse a generated zone without it, so a Feature top is never floor | `82a7e036` |

## Decisions

1. **Decor readers is step 76** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **P-5-43 was already covered in code** (task 1): `decor_stage` took the build's room decor seeds and ran `drop_cutting_props` since S-57 task 1 (`0bfc287e`), the staged chain from the pinned spec since S-69 task 1 (`1f14ce60`). Task 1 only tightened the two tests to compare each room's cut drops with the sidecar's `decor_drops`, record for record.
3. **A generated zone's walk surface needs its spec, or the reader refuses** (task 2): `wall_survey.measure`, `room_feature_survey.measure_rooms`, `room_scale_survey.measure_scales` and `decor_survey.measure_zone` take `spec=` and raise `ValueError` with `floors_up=True`, no `faces` and no spec (`wall_survey._needs_spec`); `stock_room_shapes.py --eqg` reads `<name>.spec.json` beside the `.eqg` and stops without one. Stock reads (`floors_up=False`, or faces given) are unchanged. Measured (features sweep, median of seeds 2, 4, 7, 10): raised floor rough 0.292 to 0.261, hewn temple 0.163 to 0.098; hewn, built and built temple unchanged.
4. **Owns read as including `tests/test_gate_features.py`** (task 2): its `_report` built the surface for `outline_checks` without the spec, unlike the gate; it now passes it (one line).

## Follow-ups

1. Walk-surface readers in `generators/` (outside this slice's Owns) build without the spec: `mapgeom.extract_outline`'s fallback when no `surface` is handed in (the pipeline hands in the gate's), and the wilderness `bowl.check_bowl` and `wilderness/build._reached_faces`. Wilderness specs have no room Features today, so nothing reads wrong now; a Feature on a wilderness or the outline traced without the gate's surface would.
