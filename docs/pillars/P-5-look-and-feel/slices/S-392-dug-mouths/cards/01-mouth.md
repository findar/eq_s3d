# 1 — Dig the mouth out of the wall

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-392-Req-1](../requirements.md#s-392-req-1), [S-392-Req-2](../requirements.md#s-392-req-2). Build seed 2002 room_11 and corr_2 and find (a) what makes the stepped frame: the hewn cut's plane, the corridor's first wall segment, its wander or width at the mouth, and (b) the gap at the top (which edges stay open). Then make the mouth read dug: for instance the cut by a door flares straight into the corridor's walls (its angle and width matching the corridor's first segment), or the corridor's mouth widens to the cut. Close the gap. Keep step 387's no-lip result and step 388's rough walls, low poly; measure on step 355's sweep.

## Done when
- [x] The gap's cause and fix, and the mouths with a stepped frame (a measure you define: e.g. a plane break over N degrees within the mouth) before and after on step 355's sweep, in the commit; lips beside doors stay 0 of 1066; the walk gate on the sweep; the outline and covered-floor tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 387's and 388's archives (`FACET_DOOR_RUN`, `DOOR_RUN`, the s388 `sweep.py`); [`docs/LESSONS.md`](../../../../../LESSONS.md).

## Result
✔ 92b9bf05 · quick ✔ 5241 passed; gate and full: lead batch; batch 443b160f gate ✔ 855 passed, full ✔ 7470 passed (1 golden recaptured in 8f89960a)
