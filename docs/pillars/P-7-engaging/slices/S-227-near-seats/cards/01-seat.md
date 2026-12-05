# 1 — Seat by floors

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-227-Req-1](../requirements.md#s-227-req-1). Make the seat prefer a place whose breaches climb near floors (a stair's reach weighed by its climb in the intruder's storeys), keeping each pair's breach count; name what changes.

## Done when
- [x] Step 120's 1440 zones: link climbs (median, p90, max, over 250 u), breaches, links and pairs with no breach before and after, none worse; seeds 2023 and 2034 before and after; every changed zone through the gate; `tests/test_district_races.py` and `tests/test_intrusion.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 226's archive has the sweep scripts and why the breach order can't reach these.

## Result
✔ bdb12388 · quick ✔ 4358 passed; gate and full: lead batch; full ✔ 6109 passed (lead batch `4606bc31`)
