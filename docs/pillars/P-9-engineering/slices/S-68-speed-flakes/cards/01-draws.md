# 1 — Outdoor Draws and landings

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-68-Req-1](../requirements.md#s-68-req-1). Find why landings' stairwells miss the first Sites' envelopes (step 38's measure) and fix that cause so the planner stops retrying Sites.

## Done when
- [ ] Outdoor graph Draws over 600 seeds: total, p99 and worst before and after in the commit, worst back near 26 s; a test pins seed 1019623287's time.
- [ ] Plans byte-identical where no stairwell met a Site (count in the commit).
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
