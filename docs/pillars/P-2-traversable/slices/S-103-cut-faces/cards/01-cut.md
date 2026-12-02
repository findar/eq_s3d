# 1 — Cut at the ceiling's edge

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-103-Req-1](../requirements.md#s-103-req-1). Where a low ceiling covers part of a floor face, split the face along the ceiling's outline, keep the clear pieces and drop the covered ones.

## Done when
- [ ] A test with one big floor face half under a plinth: only the covered half drops; gate verdicts over step 83's 120 builds and the 160 temple and stacked builds before and after (all must pass); the gate's time on a 30-room temple before and after.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 97's archive Decision 3 has the failed per-face rules and the seeds they broke.

## Result
