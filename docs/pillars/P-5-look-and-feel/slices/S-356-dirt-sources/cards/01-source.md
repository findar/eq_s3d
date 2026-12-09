# 1 — Dirt by source

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-356-Req-1](../requirements.md#s-356-req-1). Weight each built floor's dirt by its distance (walked, through doors) from the nearest dirt source, a door to a natural floor, with a fast log fall to a low floor level; drop the even whole-room cover's strength (room_9 at seed 2031); keep step 343's every-level share at a low level.

## Done when
- [x] Seed 2031 rooms 8, 9 and 11 and the stair towers: mean and peak dirt by distance from the nearest source, before and after (falls by half within a few metres after, room_9's mean down), in the commit; the covered tests in full; goldens and records recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 343's archive; LESSONS "blend by material" (a spill is the cause).

## Result
✔ 00012d5c · quick ✔ 5134 passed; covered/geometry files in full 2720 passed, 5 skipped; records clean; gate ✔ 815 passed; full ✔ 7333 passed (lead batch `2db70742`)
