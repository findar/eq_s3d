# 1 — Faces once

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-212-Req-1](../requirements.md#s-212-req-1). Bin the standable faces' centroids once per build and give each room only the faces in its box, keeping every verdict the same.

## Done when
- [x] `outline_checks` over seeds 1-5 profiled alone before and after; step 204's verdict sweep (seeds 1-40) identical; the walk-gate and outline tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 204's archive has the profile and the sweep.

## Result
✔ e1f4e3b1 · quick ✔ 4245 passed; walk-gate and outline tests 380 passed; seeds 1-40 identical; gate and full: lead batch; full ✔ 6006 passed (lead batch `da24eab6`)
