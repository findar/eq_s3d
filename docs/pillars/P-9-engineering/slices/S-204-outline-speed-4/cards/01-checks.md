# 1 — Cheaper checks

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-204-Req-1](../requirements.md#s-204-req-1). Vectorise `_in_fans`' pair test and cut `_local_reach`'s pair building, keeping every verdict the same; leave the topology import where it is unless it can move without changing a verdict.

## Done when
- [x] `outline_checks` over seeds 1-5 profiled alone before and after; step 186's verdict sweep identical; the walk-gate tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 186's archive has the profile and the sweep.

## Result
✔ 9728c726 · quick ✔ 4238 passed; gate and full: lead batch; full ✔ 5986 passed (lead batch `00cbfaa3`)
