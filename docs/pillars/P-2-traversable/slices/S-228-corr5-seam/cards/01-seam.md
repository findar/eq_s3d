# 1 — Close the seam

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-228-Req-1](../requirements.md#s-228-req-1). Find why corr_5's frame leaves an open seam at seed 2003 (where, which faces, what geometry case) and close it at the root, then look for the same case across a sweep.

## Done when
- [ ] Seed 2003 passes the gate; the seam's cause named; step 218's 540-zone sweep and step 120's 1440 zones gated, failures before and after; a test on the case; the corridor tests in full.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Fix the geometry, not the gate (`AGENTS.md`: prefer a root cause over loosening a test).

## Result
