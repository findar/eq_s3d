# 7 — Re-pin the layout-pinned tests

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal

Tasks 1 and 2 move room types, sizes and Levels in nearly every graph zone, so the tests that pin a seed's layout lose their case: 59 failed in the quick tier on the first try (`F:\Dev Projects\eq_s3d-scratch\s432\quick1.log`: `test_edit_interpreter`, `test_bridges`, `test_ladders_build` seed 33, `test_shafts`, `test_intrusion`, `test_resize`, `test_lava_set`, `test_floor_pools`, the step-6 goldens in `test_topology_levels`, and others). Apply tasks 1 and 2 on top of step 430's merged junctions, then re-pin every case once. Where a test needs "a zone with X", find the seed by a scan and say in the commit body that the old seed lost X under the new climax or descent (assertions unchanged). Re-record goldens only for the intended change.

**Split (the lead, 2026-12-15), on the branch head after tasks 1 and 2 (`cbc96c3b` plus master), one commit per group, each by a worker in its own worktree forked from `agent/s432`:**

- **7a:** `test_edit_interpreter` and `test_llm_edits` (the tomb fixture), `test_resize`, `test_covered_floors`, `test_floor_pools`, `test_lava_pools`, `test_lava_set`, `test_water_below_doors`.
- **7b:** `test_intrusion`, `test_transition_rules`, `test_shafts`, `test_ladders_build`, `test_door_width_ceiling`, `test_bridges`, `test_edits_outdoor`, `test_edits_rooms`, `test_junctions`, `test_corridor_clearance`, and the rest: `test_eqmap`, `test_floor_cuts`, `test_walls_mixed`, `test_hidden_walls`, `test_gate_props`, `test_district_decor`, `test_edit_tint`, `test_edits_topology`, `test_floor_joins`, `test_room_layouts`, `test_rough_corridors`, `test_survey_sky`, `test_outdoor_dungeon_host`, `test_layout_engine` goldens.

The first pass's proofs and scan scripts can be reused (`F:\Dev Projects\eq_s3d-scratch\s432\task7_repins_against_c57ce7e7.patch`, `scan_*.py`).

## Done when
- [ ] The quick tier, `-m gate` and the slow files that pin layouts pass, each re-pin's proof in its commit body; no assertion loosened; `record_rooms --check` and `record_worlds --check` clean.
- [ ] Walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`.

## Pitfalls
- [`docs/LESSONS.md`](../../../../../LESSONS.md). Batch the re-pins by file; run the quick tier under the heavy lock (the machine is shared).

## Result

✔ b46c571d · quick ✔ 5795 passed on cb51a50e, the one failure (a roof fall judged by the lifted height) fixed in b46c571d, its file 24 passed; gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
