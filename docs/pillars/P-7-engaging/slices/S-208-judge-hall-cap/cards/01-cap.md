# 1 — Cap in the judge

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-208-Req-1](../requirements.md#s-208-req-1). Make the breach judge see the hall cap (`link_over_cap`) a Draw is refused for, and where a breach would push a Threshold stair past it try the pair's next breach instead, so seed 2002 keeps its links and seed 2006 its breach; name each pair that changes.

## Done when
- [x] Step 203's sweep (step 120's 1440 zones): Draws refused for `link_over_cap`, links, breaches and pairs with no breach before and after; every changed zone through the gate; a test on seed 2002 that fails on master; `tests/test_district_races.py` and `tests/test_intrusion.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 203's archive has the sweep and what was tried.

## Result
✔ 9de42db1 · quick ✔ 4246 passed; gate and full: lead batch; full ✔ 6006 passed (lead batch `da24eab6`)
