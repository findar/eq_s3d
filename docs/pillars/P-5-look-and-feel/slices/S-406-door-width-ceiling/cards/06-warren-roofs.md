# 6 — A warren's roofs rise and fall

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
The 23 December looks ([results](../../../../../../docs/acceptance/RESULTS-2026-12-23.md), failure 4, 406.3 gnoll warren seed 1) found only room_3's roof rising and falling (36% of it below 0.85 of the peak); room_2 has 9% and room_8 1%, so both read flat. Make every warren room's ceiling relief vary as task 2 meant. Don't edit `generators/semantics.py` (held by phase 4d); if the fix needs it, stop and report.

## Done when
- [x] A check over the gnoll and ogre warren seeds the 406 looks use: in every gnoll room and every domed ogre room (narrowed by the lead, 2026-12-23: an ogre room with no dome stays flat until `DOME_CHANCE` in the held `generators/semantics.py` is free; archive Notes), at least the share you set of the roof lies below 0.85 of its peak, with headroom still at least the race's minimum (the measure and band, before and after, in the commit body). Its test file green (`python -m pytest tests/test_door_width_ceiling.py -q`, `test_a_warrens_race_roofs_rise_and_fall`: 0.25 at seed 1).
- [x] The walk gate passes the 406 links.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md). Bar raiser: no loosened tests or bands; trace a corpus change before re-recording it.
- A layout change moves other looks' rooms: re-check this slice's open looks at their seeds and re-point them (LESSONS, "A layout change moves every open look's rooms").

## Result
✔ 21c5f7da, 889a0a16, 7403e4cc · quick ✔ 5924 passed; gate ✔ 889 passed, full ✔ 8328 passed (batch 31277bf5; three re-run green alone after a seed re-point)
