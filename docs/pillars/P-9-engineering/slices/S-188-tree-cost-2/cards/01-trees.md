# 1 — Trees 2

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-188-Req-1](../requirements.md#s-188-req-1). Cut the per-pair work (prune pairs by box before expanding, crop the `skip` raster to the objects' boxes) and batch `_inside_solids`, keeping every placement and verdict identical.

## Done when
- [x] Dense huge wildernesses at seeds 1-5 timed before and after; step 176's 46 cases identical.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 176's archive has the scripts.

## Result
✔ 2c85a844 · quick ✔ 4195 passed; gate and full: lead batch; full ✔ 5926 passed (lead batch `d4904798`)
