# 1 — Third link on one Level

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-245-Req-1](../requirements.md#s-245-req-1). Find why a one-pair zone's third link climbs a giant storey when both Districts have rooms on one Level, and lay it there where it can (a breach between rooms on the same floor before one across storeys), without losing a breach, a link or a pair's reach. Name what changes.

## Done when
- [x] Step 120's 1440 zones: link climbs (median, p90, max, over 250 u), breaches, links and pairs with no breach before and after, none worse; every changed zone through the gate; step 231's 540-zone pit sweep 0 failures; `tests/test_district_races.py` and `tests/test_intrusion.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 236's archive has the sweep scripts and the tries that made zones worse.

## Result
✔ a5055073 · quick ✔ 4391 passed; gate and full: lead batch; full ✔ 6359 passed (lead batch `92df35ba`)
