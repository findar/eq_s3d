# 1 — One call

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-215-Req-1](../requirements.md#s-215-req-1). Test a build's rooms' faces against their Outlines in one batched call, and give `check_features` the run's `_StandCentroids`, keeping every verdict and generator build the same.

## Done when
- [x] The room pass and `check_features` over rough seeds 1-5 profiled alone before and after; step 212's identity check (seeds 1-40, rooms and verdicts) identical; the walk-gate and outline tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 212's archive has the profile and the sweep.

## Result
✔ 96a82561 · walk-gate and outline tests 349 passed; quick ✔ 4266 passed; gate and full: lead batch; full ✔ 6010 passed (lead batch `3b1e7d2b`)
