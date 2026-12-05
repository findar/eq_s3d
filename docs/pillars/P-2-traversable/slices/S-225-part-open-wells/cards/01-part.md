# 1 — Part open

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-225-Req-1](../requirements.md#s-225-req-1). Open a well's plane only over the stretches where the floors it parts are within `SAFE_FALL`, rail the rest, and read each well's kind as stock does (whatever most of its edge is).

## Done when
- [ ] Step 216's race set (`scripts/well_drop_survey.py`): open, railed and walled shares per race before and after against stock's 66/9/26; no fall past `SAFE_FALL`; every changed zone through the gate; the stair and well tests in full.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 216's archive has the survey and the numbers. Step 218's pit ramps live in the same file; touch only the well.

## Result
