# 5 — Map labels stay apart and inside their rooms

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
The 23 December looks ([results](../../../../../../docs/acceptance/RESULTS-2026-12-23.md), failure 7, 378.1) found the Map still running a room's depth into its role word (room_4 reads "10hub"), and with Room types and Mixed rooms on, labels leave their rooms: room_11's "mixed: default" sits on the breach line, room_19's and room_21's crowd each other, room_8's "ritual_chamber" hangs out of its room. Keep the depth number apart from the role word, and keep each room's type and mixed tags inside its outline (shrink, wrap or drop a line before leaving the room).

## Done when
- [x] A test in the map view's tests: at the 378.1 link's settings, no room's labels run together and every label's box lies inside its room's outline. Named in the commit.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md). Bar raiser: no loosened tests or bands; trace a corpus change before re-recording it.
- A layout change moves other looks' rooms: re-check this slice's open looks at their seeds and re-point them (LESSONS, "A layout change moves every open look's rooms").

## Result
✔ f632f76f · test_the_busy_maps_labels_stay_apart_and_inside_their_rooms; quick ✔ 5901 passed; gate ✔ 889 passed, full ✔ 8328 passed (batch 31277bf5; three re-run green alone after a seed re-point). Depth numbers, type and mixed tags inside; a role and id too big for a 27 to 40 px room sit just beside it, over no other room.
