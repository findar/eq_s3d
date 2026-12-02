# 1 — Cut at the ceiling's edge

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-103-Req-1](../requirements.md#s-103-req-1). Where a low ceiling covers part of a floor face, split the face along the ceiling's outline, keep the clear pieces and drop the covered ones.

## Done when
- [x] A test with one big floor face half under a plinth: only the covered half drops; gate verdicts over step 83's 120 builds and the 160 temple and stacked builds before and after (all must pass); the gate's time on a 30-room temple before and after.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 97's archive Decision 3 has the failed per-face rules and the seeds they broke.

## Result
✔ de23443f, ec9acd57, 1ee6d87e · quick ✔ 4043 passed; gate and full: lead batch. 280 builds 280/280 before and after (fresh builds); 30-room temple gate 1.35 s -> 1.43 s; full ✔ 5755 passed (lead batch `8f3e9e2a`)
