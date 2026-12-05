# 1 — Cheaper features

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-221-Req-1](../requirements.md#s-221-req-1). Profile `check_features` over rough seeds 1-5 and cut `_clear_at` and `_label_free` (vectorise, label once a room, skip work a verdict doesn't need), keeping every verdict the same.

## Done when
- [x] `check_features` over rough seeds 1-5 profiled alone before and after; step 215's identity check (seeds 1-40, 290 feature verdicts) identical; the walk-gate tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 215's archive has the bench and the identity check.

## Result
✔ 0c8db0dc · check_features 221-226 to 126 ms (rough seeds 1-5, alone); seeds 1-40: 290 verdicts identical; walk-gate 349 passed; quick ✔ 4269 passed; gate and full: lead batch; full ✔ 6082 passed (lead batch `33bbeb0b`)
