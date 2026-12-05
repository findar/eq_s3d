# 1 — Cap everywhere

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-214-Req-1](../requirements.md#s-214-req-1). Measure a link's planned route against the hall cap on unstacked builds too, and name why each of the 3 remaining `link_over_cap` refusals happens; free those a next breach can, naming each pair that changes.

## Done when
- [x] Step 208's sweep (step 120's 1440 zones): `link_over_cap` refusals, links, breaches and pairs with no breach before and after; every changed zone through the gate; `tests/test_district_races.py` and `tests/test_intrusion.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 208's archive has the sweep.

## Result
✔ 43bb2203, cdc11ff8 · quick ✔ 4266 passed; gate and full: lead batch; full ✔ 6010 passed (lead batch `3b1e7d2b`)
