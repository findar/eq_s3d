# 1 — Cap the inner edge

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-265-Req-1](../requirements.md#s-265-req-1). Cap a bending corridor's rise by its inner edge's run (the shortest path along the strip), not its centre line, so every floor face it lays stays at or under the 0.5 grade.

## Done when
- [x] Cave, warren and dungeon graph seeds 1-10 at 12 and 20 rooms, moderate and dramatic: no corridor floor face over grade 0.5 (a check named in the commit; cave seed 3 corr_2 named); the layout, corridor and walk-gate tests in full; goldens recaptured with what moved named; `python scripts/heavy.py run -- python -m pytest tests/ -q -m gate` once.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [docs/LESSONS.md](../../../../../LESSONS.md) on bounding elevation by the run; step 260's archive.

## Result
✔ 08e5dc30 · gate 815 passed; quick ✔ 4687 passed (1 golden recaptured, its file then passing); full: lead batch; full ✔ 6461 passed (lead batch `20684bc1`)
