# 1 — Hang them, thin the rocks

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-366-Req-1](../requirements.md#s-366-req-1), [S-366-Req-2](../requirements.md#s-366-req-2). Retire the column mode (step 348's scale-to-ceiling, step 357's buried ends, step 359's column fits): a stalactite model hangs from the ceiling at stock's scale, its length capped at 75% of the room's height at its spot (keep step 357's 1 u wall clearance and step 359's floor sink for floor stalagmites). Measure stock's rocks and rubble per floor area by decor level and cap normal decor to it (cave seed 9 room_1).

## Done when
- [x] Cave and fortress seeds 1-40 at decor normal and dense: columns (none after), hanging props by length over room height (all at most 0.75 after), and rocks per 1000 u² against stock's at normal, before and after, in the commit; the decor tests in full, `test_decor_bands` included; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 348, 357 and 359 archives; never loosen a decor band to pass.

## Result
✔ ef666d6b · quick ✔ 5189 passed (test_version_reports_loaded_build stale mid-run from a commit, passes alone); 13 decor files in full 603 passed; record_rooms/worlds --check clean, no golden moved; gate and full: lead batch
