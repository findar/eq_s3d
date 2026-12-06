# 1 — Vectorise

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-300-Req-1](../requirements.md#s-300-req-1). Replace the per-face loops in `floor_seams` (`_ground_cells` first) with numpy array work, per the LESSONS performance rule, giving the same seams.

## Done when
- [ ] The same seams (every class and middle) on step 294's sweep builds and step 297's outdoor seeds 1-5 (a check in the commit); `floor_seams` on a 30-room warren timed before and after (in the commit); the floor seam and covered tests in full.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [LESSONS](../../../../../LESSONS.md#performance); step 298's archive.

## Result
