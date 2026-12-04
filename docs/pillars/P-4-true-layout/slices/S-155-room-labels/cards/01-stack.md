# 1 — Stack room labels

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-155-Req-1](../requirements.md#s-155-req-1). Lay a room's labels out as one block (stacked lines, or fewer words where the room is small) so none covers another, and keep District labels clear of them as step 152 does.

## Done when
- [x] Step 152's sweep: room-label pairs overlapping before and after, and District labels off their region before and after; a test that fails on master; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 152's archive has the sweep scripts.

## Result
✔ 6514d439 · quick ✔ 4150 passed; gate and full: lead batch. Step 45's scan (480 District builds) + 30 dungeon/city/wilderness: room-label pairs 97444 → 806 (all two depth numbers at their rooms' centres), room label over another label 3965 → 622 (all depth numbers), District over any label 0 → 0, District off its region 820 → 418 of 1308; no goldens hold the layered map, none recaptured; full ✔ 5869 passed (lead batch `d3cb5b54`)
