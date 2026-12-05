# 1 — Measure then build

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-233-Req-1](../requirements.md#s-233-req-1). Measure stock's railed wells (highkeep and any other `EQTZ` or `.eqg` zone the survey reads): does a railed well open over its shallow stretches, and how long is its rail? Build what stock shows (open safe stretches of a railed well, or leave it whole) and name why.

## Done when
- [x] Stock's railed wells measured (rail length, open stretches, drop at each); our railed share and the open stretches per race before and after against stock; no fall past `SAFE_FALL`; every changed zone through the gate; the stair and well tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 225 waits on the user's look at part-open wells; keep the change to what stock's railed wells show. Step 216's archive has the survey.

## Result
✔ b1d841b6 · stock leaves railed wells whole (highkeep rails its 2-6 u drops too), no geometry change · quick ✔ 4369 passed; stair and well tests 96 passed; gate and full: lead batch; full ✔ 6098 passed (lead batch `6dfe1554`)
