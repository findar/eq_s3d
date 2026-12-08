# 1 — Warm on show

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-100-Req-1](../requirements.md#s-100-req-1). Start the floor warm when the page shows a build, not only for the newest at start.

## Done when
- [x] Timings: an older build's open and a reroll sent at once, before and after, on a fresh server; a test that showing a build starts its warm.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 90cd0eb6 · older build shown 3 s before: open 0.42 to 0.13 s, reroll at once 2.07 to 0.32 s · quick ✔ 4021 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
