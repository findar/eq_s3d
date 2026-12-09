# 1 — Sink like stock

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-359-Req-1](../requirements.md#s-359-req-1), [S-359-Req-2](../requirements.md#s-359-req-2). Measure each catalogue model's foot depth in stock (its height over the floor where stock places it), record it in the catalogue, and sink floor props by it, keeping their visible height in the room's band. For columns, try the shorter models at a sink that hides the point (a scale no more than stock uses) before dropping them, so caves get back toward step 348's column count.

## Done when
- [x] Cave and fortress seeds 1-40 (decor normal): floor stalagmites by foot depth (stock's range after), columns placed (before 357, at 357, after), props within 1 u of a wall (still none), in the commit; the decor tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 357's archive (the column's buried ends, the wall clearance); never place a prop into a wall.

## Result
✔ d289701f, 2e0fd115 · quick 5145 passed (the 1 failure, the LROCK308 outline test, fixed and its file rerun); the decor test files in full 601 (5 fixed: TOMB golden recaptured, floor-prop tests take the sink); record_rooms and record_worlds --check same; gate and full: lead batch
