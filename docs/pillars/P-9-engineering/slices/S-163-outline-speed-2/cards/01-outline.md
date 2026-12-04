# 1 — Outline checks

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-163-Req-1](../requirements.md#s-163-req-1). Profile `outline_checks` on seeds 1-5 and vectorise or prune its slowest part (step 138 named `_local_adjacency` and scipy's first import in `_label_free`), keeping every verdict.

## Done when
- [x] Its time on seeds 1-5 before and after, profiled; gate reports identical on step 138's 40 seeds; `-m gate` unchanged in the lead's batch.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 153, 157 and 159's archives have the profile and equivalence scripts.

## Result
✔ 13a878db · quick ✔ 4157 passed; gate and full: lead batch; full ✔ 5876 passed (lead batch `751c3811`)
