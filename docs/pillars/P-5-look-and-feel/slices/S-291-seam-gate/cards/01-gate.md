# 1 — Move and prove

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-291-Req-1](../requirements.md#s-291-req-1). Move `floor_seams` from the test into `analyzer/` (beside the walk gate's helpers) so a sweep can report it, and find a build that has a slope-break seam (a raced cave District beside a laid one) to pin the `slope` class.

## Done when
- [x] The check's results unchanged on step 284's seeds (counts in the commit); a real build with a slope seam named and pinned (a test); the covered floor and analyzer tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 284's archive (task 3).

## Result
✔ c380d13c · quick ✔ 4851 passed; related files ✔ 67 passed; gate and full: lead batch; full ✔ 6665 passed (lead batch `375f5ffe`)
