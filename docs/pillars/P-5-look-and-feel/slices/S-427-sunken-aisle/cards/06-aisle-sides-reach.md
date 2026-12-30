# 6 — A raised side reaches the wall, in one piece

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
The 23 December looks ([results](../../../../../../docs/acceptance/RESULTS-2026-12-23.md), failure 2, 427.1 seed 13) found the north raised side stopping at x 363 where the wall jogs out to x 374, leaving a walkway-level slot about 10 by 30 u, and that side in two pieces (4.5 u and 7.65 u high) with no door to explain the split. Make each raised side reach its wall along jogs, in one piece unless a door splits it. The owner put this right after [step 505 task 7](../../S-505-rock-rooms/tasks.md), which edits the same file (2026-12-29); the lead lets it edit the held file.

## Done when
- [x] A check: over the sunken-aisle rooms at seeds 0-39, every raised side meets its wall with no walkway-level gap wider than a step, and is one height unless a door cuts it (counts before and after in the commit body). Its test file green.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md). Bar raiser: no loosened tests or bands; trace a corpus change before re-recording it.
- A layout change moves other looks' rooms: re-check this slice's open looks at their seeds and re-point them (LESSONS, "A layout change moves every open look's rooms").

## Result

✔ ae93df06b · quick ✔ 7235 passed; gate and full: lead batch
