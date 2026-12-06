# 1 — Report seams

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-294-Req-1](../requirements.md#s-294-req-1). Make the build sweeps print each build's floor seam counts by class (door, cover, slope, off), flagging any `off` seam, without changing what the walk gate passes.

## Done when
- [x] A sweep over dungeon, cave and warren seeds 1-5 prints the seam classes per build (the output in the commit); a test on the summary helper; the analyzer and sweep tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 291's archive.

## Result
✔ 08ae57e2 · quick ✔ 4859 passed; seam tests full 80 passed; sweep 15/15, off 0; gate and full: lead batch; full ✔ 6670 passed (lead batch `0d4c9e78`)
