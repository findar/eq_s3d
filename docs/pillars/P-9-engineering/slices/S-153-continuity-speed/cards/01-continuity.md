# 1 — Continuity

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-153-Req-1](../requirements.md#s-153-req-1). Profile `corridor_continuity` on seeds 1-5 and vectorise or batch its slowest part, keeping every verdict.

## Done when
- [ ] Its time on seeds 1-5 before and after, profiled; the same verdicts over step 138's sweep (the count named); `-m gate` unchanged in the lead's batch.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 138's archive has the profile scripts.

## Result
