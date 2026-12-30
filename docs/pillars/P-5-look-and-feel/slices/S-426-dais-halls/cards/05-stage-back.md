# 5 — Seed 1's throne room gets its stage back

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
The 23 December looks ([results](../../../../../../docs/acceptance/RESULTS-2026-12-23.md), failure 3, 426.2 seed 1) found room_11 an octagon 234 by 228.5 u with an ordinary dais in its south half, not the wall-to-wall stage. Find why the stage form isn't drawn there (the octagon outline, the dais draw, or the room's size) and fix the cause. The owner put this right after [step 505 task 7](../../S-505-rock-rooms/tasks.md), which edits the same file (2026-12-29); the lead lets it edit the held file.

## Done when
- [x] A check: at the 426.2 link's settings over seeds 0-19, every room drawn with the stage form gets a dais that runs wall to wall (counts before and after in the commit body). Its test file green.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md). Bar raiser: no loosened tests or bands; trace a corpus change before re-recording it.
- A layout change moves other looks' rooms: re-check this slice's open looks at their seeds and re-point them (LESSONS, "A layout change moves every open look's rooms").

## Result

✔ 33401c8c0 · quick ✔ 7235 passed; gate and full: lead batch
