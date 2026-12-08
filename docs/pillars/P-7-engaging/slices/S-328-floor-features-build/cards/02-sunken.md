# 2 — Sunken floors and pits

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-328-Req-2](../requirements.md#s-328-req-2). Add the `sunken` and `pit` Features: a sunken floor 0.6 to 1.3 H down with steps on one side, a pit 2 to 3 H deep with a ramp out, at the design's room types and chances.

## Done when
- [x] Sunken floors and pits over seeds 1-40 (counts by room type, in the commit); every one walked into and out of by the walk gate (a test); the feature and traverse tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 first (shared files).

## Result
✔ 4f1ff745 · quick ✔ 5006 passed; feature and traverse files in full 672 passed; gate and full ✔ 7223 passed (lead batch `7956c972`)
