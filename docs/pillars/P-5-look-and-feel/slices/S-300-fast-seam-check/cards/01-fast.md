# 1 — Vectorise

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-300-Req-1](../requirements.md#s-300-req-1). Replace the per-face loops in `floor_seams` (`_ground_cells` first) with numpy array work, per the LESSONS performance rule, giving the same seams.

## Done when
- [x] The same seams (every class and middle) on step 294's sweep builds and step 297's outdoor seeds 1-5 (a check in the commit); `floor_seams` on a 30-room warren timed before and after (in the commit); the floor seam and covered tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [LESSONS](../../../../../LESSONS.md#performance); step 298's archive.

## Result
✔ 5917385b · 41/41 builds same seams, cells bit for bit; 30 rooms 0.4-4.6 s to 0.07-0.20 s (worst found 6.9 s to 0.29 s); floor seam files 85 passed (full); quick ✔ 4868 passed; gate and full: lead batch; full ✔ 6681 passed (lead batch `9263ff64`)
