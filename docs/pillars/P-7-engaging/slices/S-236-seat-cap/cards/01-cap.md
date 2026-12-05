# 1 — Count by cap

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-236-Req-1](../requirements.md#s-236-req-1). Make a seat's reach count share the breach degree cap across pairs the way the breach pass will (a room counted for one pair's breach is spent for the next), then let the near-floor look reach more pairs; name what changes.

## Done when
- [x] Step 120's 1440 zones: link climbs (median, p90, max, over 250 u), breaches, links and pairs with no breach before and after, none worse; seed 2005 before and after; every changed zone through the gate; step 231's 540-zone pit sweep 0 failures; `tests/test_district_races.py` and `tests/test_intrusion.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 232's archive has the tries that lost breaches and the sweep scripts.

## Result
✔ c5c87ec0 · quick ✔ 4373 passed; gate and full: lead batch; full ✔ 6131 passed (lead batch `4cdcfc57`)
