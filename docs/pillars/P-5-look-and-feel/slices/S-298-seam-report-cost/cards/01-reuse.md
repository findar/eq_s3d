# 1 — Reuse the mesh

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-298-Req-1](../requirements.md#s-298-req-1). Have the sweeps' seam report use the mesh the build already made for the walk gate instead of building it again.

## Done when
- [x] The sweep over dungeon, cave and warren seeds 1-5 prints the same seam counts as step 294's (in its commit) and runs faster per build (times before and after in the commit); the sweep tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 294's archive.

## Result
✔ 621486b0 · quick ✔ 4863 passed; gate and full: lead batch; full ✔ 6674 passed (lead batch `90db38d5`)
