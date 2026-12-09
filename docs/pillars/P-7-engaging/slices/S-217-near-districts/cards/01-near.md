# 1 — Near heights

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-217-Req-1](../requirements.md#s-217-req-1). Measure, over step 120's sweep, the height gap between each intrusion District's rooms and the host rooms they link to; then place an intrusion's rooms near the host rooms they break into (within about one storey of the room it breaches), keeping each District's own rise and fall under the verticality asked, and name what changes.

## Done when
- [x] Step 120's 1440 zones: the gap between linked rooms of different Districts (median, p90, max) and the rise of each link between Districts before and after; breaches, links and pairs with no breach not worse; seed 2033's heights before and after; every changed zone through the gate; `tests/test_district_races.py` and `tests/test_intrusion.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 214's archive has the sweep. Step 218 changes how a goblin climb is built at the same time; touch only the heights.

## Result
✔ 828ed6de · quick ✔ 4267 passed; test_district_races + test_intrusion 48 passed; 224 changed zones 224/224 through the gate; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
