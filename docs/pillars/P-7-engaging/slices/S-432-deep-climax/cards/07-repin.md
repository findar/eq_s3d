# 7 — Re-pin the layout-pinned tests

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal

Tasks 1 and 2 move room types, sizes and Levels in nearly every graph zone, so the tests that pin a seed's layout lose their case: 59 failed in the quick tier on the first try (`F:\Dev Projects\eq_s3d-scratch\s432\quick1.log`: `test_edit_interpreter`, `test_bridges`, `test_ladders_build` seed 33, `test_shafts`, `test_intrusion`, `test_resize`, `test_lava_set`, `test_floor_pools`, the step-6 goldens in `test_topology_levels`, and others). Apply tasks 1 and 2 on top of step 430's merged junctions, then re-pin every case once. Where a test needs "a zone with X", find the seed by a scan and say in the commit body that the old seed lost X under the new climax or descent (assertions unchanged). Re-record goldens only for the intended change.

## Done when
- [ ] The quick tier, `-m gate` and the slow files that pin layouts pass, each re-pin's proof in its commit body; no assertion loosened; `record_rooms --check` and `record_worlds --check` clean.
- [ ] Walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`.

## Pitfalls
- [`docs/LESSONS.md`](../../../../../LESSONS.md). Batch the re-pins by file; run the quick tier under the heavy lock (the machine is shared).

## Result
