# 1 — Fix both

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-330-Req-1](../requirements.md#s-330-req-1), [S-330-Req-2](../requirements.md#s-330-req-2). Reproduce each (the gate's reason and place), find the cause in the geometry (not the gate's tolerance), and fix it; recheck P-5-168 first, as the lava corner fix may have closed it.

## Done when
- [x] Each case's gate reason before and after (in the commit); mine_delve and lava_forge seeds 1-40 walk-gated first try before and after (counts); a regression test per real fix; the geometry and traverse tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- The step 328 archive; the lava corner fix `e7dfc906`.

## Result
✔ 6fd58f8b · quick ✔ 5041 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
