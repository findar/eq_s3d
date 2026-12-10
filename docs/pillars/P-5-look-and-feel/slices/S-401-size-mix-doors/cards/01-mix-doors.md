# 1 — Size mix and door places by race

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-401-Req-1](../requirements.md#s-401-req-1), [S-401-Req-2](../requirements.md#s-401-req-2). Weight the size classes a raced zone draws so its size mix lands near its race's value (a great hall placed first, many small rooms); weight where a door sits along its wall so the centred share lands near its race's value, keeping step 391's corner margin. Races without a profile row (dragon) and un-raced zones keep today's draws.

## Done when
- [x] Size mix and door-centred share by race, ours before and after against stock's, over seeds 1-20 (moderate, 12 rooms), in the commit; the gate's walk and quality checks over the same draws; goldens and `python scripts/record_rooms.py` re-recorded with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 394's design (fields 2 and 7) and step 395's values; step 391's archive (door places, corner margin); step 393's (a huge room pushes the layout: hall lengths); never loosen a check or swap a seed.

## Result
✔ 668cc299 · quick ✔ 5275 passed (two goldens re-recorded after the 5273 run, their files re-run green); gate and full: lead batch; batch 6bfe19c0 gate ✔ 855 passed, full 7573 passed, 3 failed (f9 hewn plain and hewn mine_delve: P-5-307, step 404; tomb golden recaptured in ecabc05a); batch fde1f553 gate ✔ 855 passed, full ✔ 7576 passed
