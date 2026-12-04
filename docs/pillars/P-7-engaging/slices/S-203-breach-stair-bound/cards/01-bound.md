# 1 — Built bound

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-203-Req-1](../requirements.md#s-203-req-1). Measure each breach stair's built route against its bound over step 187's sweep, then bound a breach stair by its built route where that keeps the pair's breach (a longer bound for a breach stair, or a seat whose built route fits), naming each pair that changes.

## Done when
- [x] Step 187's 2354-pair sweep: breach stairs over their bound and pairs with no breach before and after; every changed zone through the gate; step 120's 1440-zone sweep's changes named; `tests/test_district_races.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 187's archive has the sweep and Decision 6.

## Result
✔ cae13158 · stair breaches over bound 514 -> 351, no breach 26 -> 25 of 2354, 230 changed builds pass the gate; test_district_races + test_intrusion 45 passed; quick ✔ 4230 passed; gate and full: lead batch; full ✔ 5986 passed (lead batch `00cbfaa3`)
