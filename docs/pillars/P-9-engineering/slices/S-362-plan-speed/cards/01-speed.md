# 1 — Faster plan to spec

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-362-Req-1](../requirements.md#s-362-req-1). Profile `plan_to_spec` on raced seeds 2001-2010 and plain 1-40 (cProfile, by function), find what makes 2001, 2002 and 2005 slow (a retry loop, a per-cell Python loop, a repeated layout), and fix the cause without changing any spec (LESSONS "Performance": no per-cell Python loops).

## Done when
- [x] `plan_to_spec` time per seed before and after (raced 2001-2010, plain 1-40) and the top functions, in the commit; every spec byte-identical before and after (or what moved named); the planner and layout tests in full; goldens unchanged.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 353's archive (profile scripts in its commit); LESSONS "Performance".

## Result
✔ 37436532 · quick ✔ 5151 passed; 56 geometry test files in full 2742 passed, 5 skipped; record_rooms/worlds --check clean; gate ✔ 815 passed; full ✔ 7367 passed (lead batch `95e10a91`)
