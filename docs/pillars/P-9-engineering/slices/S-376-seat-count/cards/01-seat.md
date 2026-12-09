# 1 — Count seats without pits

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-376-Req-1](../requirements.md#s-376-req-1). Profile `plan_to_spec` on raced seeds 2001-2010 (cProfile, by function), then make the intruder seat count each seat from what it compares (the pit's cells or bounds, not its drawn sections and slope), drawing pits once for the chosen seat. No spec may change.

## Done when
- [x] `plan_to_spec` time per seed before and after (raced 2001-2010, plain 1-40) and the top functions, in the commit; every spec byte-identical before and after; the layout and planner tests in full; goldens unchanged.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 362's archive (its profile scripts and Follow-up 1); LESSONS "Performance".

## Result
✔ 486e9f4b · quick ✔ 5178 passed; layout/geometry/planner files in full ✔ 4143 passed, 8 skipped; specs 60/60 identical; gate and full: lead batch
