# 1 — Walk surface

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-157-Req-1](../requirements.md#s-157-req-1). Profile `build_walk_surface` on seeds 1-5 and vectorise its slowest part, with no per-face Python loop, keeping the surface identical.

## Done when
- [x] Its time on seeds 1-5 before and after, profiled; the surface identical on step 138's sweep (the count named); `-m gate` unchanged in the lead's batch.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 153's archive has the profile scripts.

## Result
✔ 32910cce · build_walk_surface 1.56 to 0.74 s, 80/80 surfaces and 40/40 reports identical · quick ✔ 4143 passed; gate and full: lead batch; full ✔ 5869 passed (lead batch `d3cb5b54`)
