# Archive — S-386 Door lips

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Door lips is step 386** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A wandering wall holds still along a door's plane `DOOR_RUN` (18 u, a door's width) past each end of the door** (task 1): `_door_runs` gives each door's wall line on the Box's side, `SNAP` thick, which goes in the wander's keep-still list with step 385's corner pins; nothing else reads it, and no vertex is added. Over step 355's sweep: lips by a door 116 to 13, strips 0, plain Boxes 0. The 13 left are hewn (facet) rooms, the same 13 with the wander off: the facet corner cut's shallow slant beside a collar, not the wander. Reach tried: 6 u (the collar) 112, 10 u 67, 16 u 16, 18 u 13, 22 u 13; holding only the first wall point past the collar 29. Only rough (voronoi) wanders, so only rough rooms move; hewn W11 0.662 and F9 0.098 unchanged.
3. **Goldens and recordings recaptured, no re-pins** (task 1): step 6 classic_eq, warren, ogre; walls_mixed rough; room recordings warren_kobold_rough, mine_delve_ogre_rough, outdoor_cave, cave_graph (only voronoi rooms move; corridors same).

## Follow-ups

- A hewn (facet) room's corner cut can slant in beside a door's collar at a shallow angle and read as a lip (13 of step 355's 1066 doors: 2002 room_11 E, 2006 room_11 N; graph 4 room_11 S, 15 room_6 W, 16 room_8 E, 17 room_9 S, 19 room_4 E, 23 room_4 W, 26 room_0 W, 30 room_6 E, 33 room_2 E, 36 room_7 S, 40 room_11 S). A 45 degree cut by a door, as steps 383 and 385 do for grid and voronoi corners, would likely clear them.
- Not seen in 3D by the worker: 2002 room_9 and room_7 and 2009 dramatic room_1 are measured in plan only.
