# 1 — Part open

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-225-Req-1](../requirements.md#s-225-req-1). Open a well's plane only over the stretches where the floors it parts are within `SAFE_FALL`, rail the rest, and read each well's kind as stock does (whatever most of its edge is).

## Done when
- [x] Step 216's race set (`scripts/well_drop_survey.py`): open, railed and walled shares per race before and after against stock's 66/9/26; no fall past `SAFE_FALL`; every changed zone through the gate; the stair and well tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 216's archive has the survey and the numbers. Step 218's pit ramps live in the same file; touch only the well.

## Result
✔ cdb291b5, a4567dff · open/railed/walled troll 27.1/13.6/59.3 %, ogre 26.3/1.8/71.9 %, sarnak 25.0/8.9/66.1 % (were 0 % open); 58 changed zones pass the gate, deepest fall 8 u · quick ✔ 4342 passed; gate and full: lead batch
