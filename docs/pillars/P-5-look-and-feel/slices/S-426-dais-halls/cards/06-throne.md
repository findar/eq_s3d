# 6 — A throne is what the room is about

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
Looks 426.2 and 427.3 failed (2026-12-29), as the [27 December readings](../../../../../../docs/acceptance/RESULTS-2026-12-27.md) have them. In a sarnak throne room with a stage the throne stands beside the stage's plinth, and from the door it is a small pale chair low on a tall wall. In an ogre throne room it stands 37 u off the middle of the walkway, tucked against a side, with a pillar standing in the walkway in front of it. A throne must stand where the room leads, and draw the eye from the door.

## Done when
- [x] The commit says why each of the two throne rooms came out so: what placed the throne, what took the middle, what put a pillar in the walkway.
- [x] A check over the throne rooms of the races that have one, seeds 0 to 19: on a stage or a dais the throne stands on its top, or on its plinth if it has one, on the middle line; with a sunken aisle it stands at the aisle's far end on the aisle's middle line; it faces the way in; no pillar stands in the aisle. Counts before and after are in the commit. A room where that can't be is named with its cause.
- [x] The throne's size fits who sits in it and the room: measure what the real zones do first (thrones against their rooms and their race), and say the numbers. If the throne at the real size still doesn't draw the eye, send the lead a sheet of at least five ways (size, a plinth under it, a wall piece behind it, light on it) before building one.
- [x] The two looks' rooms, seen from their doors, before and after, looked at one by one.
- [x] `python scripts/tier.py quick`, and the slow files that read what changed.

## Pitfalls
- A layout change moves other looks' rooms: re-check this slice's and step 427's open looks at their seeds and re-point them ([LESSONS](../../../../../../docs/LESSONS.md), "A layout change moves every open look's rooms").

## Result

Placed: 095172dd1 · quick ✔ 7239 passed (d1db6595, before master's merge) · gate and full: lead batch · the owner's pick (fires, banners and a runner, at the real size) is [task 7](07-throne-dressing.md).
