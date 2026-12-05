# 1 — Cheaper footprints

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-222-Req-1](../requirements.md#s-222-req-1). Profile `check_footprints` at huge dense seeds 1-5 and cut its coverage and label cost, keeping every case the same.

## Done when
- [x] `check_footprints` at huge dense seeds 1-5 timed alone before and after; step 211's 46 cases identical; the footprint and tree tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 211's archive has the bench and the cases.

## Result
✔ 0bfb85ff · check_footprints 0.546 to 0.383 s a call (huge dense seeds 1-5); 46 of 46 cases identical; footprint and tree tests 100 passed; quick ✔ 4281 passed; gate and full: lead batch; full ✔ 6082 passed (lead batch `33bbeb0b`)
