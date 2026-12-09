# 1 — Plan each route once

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-379-Req-1](../requirements.md#s-379-req-1). Profile `plan_to_spec` on raced seeds 2001-2010 (step 376's scripts), then reuse a route's plan across the seat's `reach()` counts where its inputs are the same (a cache keyed on what the plan reads), so no route is planned twice. No spec may change.

## Done when
- [x] `plan_to_spec` time per seed before and after (raced 2001-2010, plain 1-40) and the top functions, in the commit; every spec byte-identical before and after; the layout and planner tests in full; goldens unchanged.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 376's archive (its profile scripts and `_pit_fit` cache); LESSONS "Performance".

## Result
✔ 230fad46 · quick ✔ 5186 passed; gate ✔ 855 passed; full ✔ 7417 passed (lead batch `1842d90c`)
