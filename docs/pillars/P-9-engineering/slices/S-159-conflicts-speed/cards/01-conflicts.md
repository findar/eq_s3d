# 1 — Conflicts

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-159-Req-1](../requirements.md#s-159-req-1). Profile `corridor_conflicts` on seeds 1-5 and vectorise or prune its slowest part, keeping every verdict.

## Done when
- [x] Its time on seeds 1-5 before and after, profiled; gate reports identical on step 138's 40 seeds; `-m gate` unchanged in the lead's batch.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 153 and 157's archives have the profile and equivalence scripts.

## Result
✔ 7f711278 · quick ✔ 4152 passed; gate and full: lead batch; full ✔ 5874 passed (lead batch `095e9248`)
