# 1 — Cheaper clear

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-234-Req-1](../requirements.md#s-234-req-1). Profile `check_features` over rough seeds 1-5 and cut the grid's `_clear_at` (and `contains_grid`'s per-pair overhead if it pays), keeping every answer and verdict the same.

## Done when
- [x] `check_features` over rough seeds 1-5 profiled alone before and after; step 230's identity checks (32.5 M grid points, 290 verdicts over seeds 1-40) identical; the outline and walk-gate tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 221 and 230's archives have the benches.

## Result
✔ ba59b2b8 · check_features 103-105 to 89 ms; 32.5 M grid points and 290 verdicts identical · quick ✔ 4369 passed; gate and full: lead batch; full ✔ 6098 passed (lead batch `6dfe1554`)
