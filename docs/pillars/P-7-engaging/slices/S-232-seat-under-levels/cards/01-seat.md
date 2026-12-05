# 1 — Seat by height

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-232-Req-1](../requirements.md#s-232-req-1). Let a seat's clash check read heights (a room clears another Level's room when their floor and ceiling bands keep the Slab gap), and weigh what a move costs other pairs' reach, so seed 2034's warren can sit near the floors it breaks into; name what changes.

## Done when
- [x] Step 120's 1440 zones: link climbs (median, p90, max, over 250 u), breaches, links and pairs with no breach before and after, none worse; seed 2034 before and after; every changed zone through the gate; step 231's 540-zone pit sweep 0 failures; `tests/test_district_races.py` and `tests/test_intrusion.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 227's archive has the sweep scripts and why the guard is needed.

## Result
✔ 45f8f091 · quick ✔ 4369 passed; gate and full: lead batch; full ✔ 6098 passed (lead batch `6dfe1554`)
