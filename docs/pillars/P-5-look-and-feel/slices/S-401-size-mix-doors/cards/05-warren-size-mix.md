# 5 — A warren's size mix under the great hall

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
The 23 December looks ([results](../../../../../../docs/acceptance/RESULTS-2026-12-23.md), failure 5, 401.1 ogre warren seed 1) found the great hall standing out (2.1 times the next room) but the rooms under it flat: room_4 and room_2 are no bigger than room_7, room_3 and room_1, and six of the eleven other rooms fall in 15k to 19k u². Make the size draw give a warren a spread below the great hall (a few large halls, more small ones), as task 1 meant. Don't edit `generators/semantics.py` (held by phase 4d); if the fix needs it, stop and report.

## Done when
- [x] A check over seeds 0-19 at the 401.1 link's settings: the spread of room areas below the great hall (state the measure and the band, with before and after, in the commit body). Its test file green (`python -m pytest tests/test_size_mix_doors.py -q`, `test_an_ogre_warrens_biggest_room_under_its_hall_stands_out`: biggest over median under the hall at least 2 at every seed).
- [x] The walk gate passes the 401.1 links.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md). Bar raiser: no loosened tests or bands; trace a corpus change before re-recording it.
- A layout change moves other looks' rooms: re-check this slice's open looks at their seeds and re-point them (LESSONS, "A layout change moves every open look's rooms").

## Result
✔ 4d790616, e219cc29, f34b0f0b · quick ✔ 5924 passed; gate ✔ 889 passed, full ✔ 8328 passed (batch 31277bf5; three re-run green alone after a seed re-point)
