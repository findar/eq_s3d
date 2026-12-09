# 1 — Doors meet the wall

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-355-Req-1](../requirements.md#s-355-req-1). At raced seed 2009 dramatic (room_1 to room_11's strip, room_1 to room_4's lip in the giant room) and seed 2002 (room_4 to room_1) find what the link changes in its room (the Throat, a sill, a floor cut) and keep the room's box: a door's floor reaches the wall (step 350's collar for every door, if that is the cause), and a link never adds a lip.

## Done when
- [x] Raced seeds 2001-2010 and 2009 dramatic, and graph moderate 12 seeds 1-40: every door's strip length and every lip a link adds to a room, before and after (none after), in the commit; the walk gate reaches what it did; the outline, wall style and geometry tests in full; goldens and records recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 350's archive (the collar); keep every door walkable.

## Result
✔ 88911260, d0079192, d4123451, 2daa55bf, a27ba8c8, 0bea7b0d, b872ba9d, 4d36b252, fcd7343e, 2250c7b2, d77a58d8, 9916ee2a · quick ✔ 5189 passed; decor and outline files ✔ 3962 passed; test_decor_bands ✔ 253 passed (every dungeon band in at four salts); gate and full: lead batch
