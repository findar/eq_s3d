# 1 — Own storeys

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-226-Req-1](../requirements.md#s-226-req-1). Let an intruder's rooms on a Level its host also has sit at the intruder's own storey where no breach on that Level needs them level with the host, and prefer a breach between near floors; name what changes.

## Done when
- [x] Step 120's 1440 zones: link climbs (median, p90, max, over 250 u) and breaches, links and pairs with no breach before and after, none worse; seeds 2027 and 2023 before and after; every changed zone through the gate; `tests/test_district_races.py` and `tests/test_intrusion.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 217's archive has the sweep scripts and the two failed tries.

## Result
✔ d0fb637b · quick ✔ 4342 passed; test_district_races + test_intrusion 49 passed; 191 changed zones 191/191 through the gate; gate and full: lead batch; full ✔ 6099 passed (lead batch `968bcd25`)
