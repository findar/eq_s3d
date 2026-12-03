# 1 — Way in

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-148-Req-1](../requirements.md#s-148-req-1). Take a POI's way in from the door the room is entered by (the entrance side of the room graph, or the nearest door to the POI where that is ambiguous) instead of the doors' mean.

## Done when
- [x] temple_altar_on_spine (step 145's fixture) and one more opposite-door room: the Flank's side against the way in, before and after; `test_decor_placement.py` passes; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 145's archive has the fixture.

## Result
✔ 93a0d59d · quick ✔ 4127 passed; gate and full: lead batch (TOMB golden recaptured); full ✔ 5845 passed (lead batch `943f9eea`)
