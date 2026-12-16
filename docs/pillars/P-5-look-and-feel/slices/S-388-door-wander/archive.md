# Archive — S-388 Door wander

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A rough wall by a door holds still only to its collar, takes a knee and a free step past it, and goes back on the plane only where it would leave a lip; a Core side under `SLIVER` off a jamb moves onto it (no lava corner seam) | `b9b9efa3`, `ca5bdaf3` |
| 2 | Acceptance: [step 388](../../../../acceptance/S-388-door-wander.md) | `9234d177` |

## Decisions

1. **Door wander is step 388** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A Core side under `SLIVER` off a door's jamb moves onto it** (task 1, S-388-Req-2): `_snap_core`. The Core and a door's Throat both cut the Cells, and 0.046 u apart (lava seed 1 room_4) they left a hairline Cell whose near-parallel fan edges the lava rim crossed 0.00002 u apart. Every complex; it moves hewn ice_keep_dragon_hewn room_0's floor and ceiling grid by a hair.
3. **A rough wall holds still only to its door's collar, gets a free step 3 u past it, and goes back on the plane only where it would leave a lip** (task 1, S-388-Req-1): `DOOR_RUN` 6 u (the collar's end); `_door_knees` adds the knee there and a step `DOOR_STEP` 3 u on; `_door_steps` reads the wall's depth in each door's 22 u lip window and, while it lies 0.4 to 2.6 u in along 3.5 u or a floor corner is under `SPIKE_ANGLE`, puts back the wander's point whose return clears most. Step 355's sweep, before 386 / at 386 / after: lips 116 / 13 / 13 (the same 13 hewn doors); rough door sides on the plane 0.448 / 0.534 / 0.450; straight run past a door's end, mean 15.9 / 19.1 / 14.8 u, median 12.2 / 14.9 / 7.8 u. Putting back nearest-the-knee first instead: share 0.483.
4. **Goldens and recordings recaptured, no re-pins** (task 1): step 6 classic_eq, warren, ogre (voronoi rooms only); walls_mixed rough; room recordings warren_kobold_rough, mine_delve_ogre_rough, outdoor_cave, cave_graph, outdoor_tomb_goblin (rough rooms) and ice_keep_dragon_hewn (room_0's grid, the Core snap). Corridors unchanged; record_worlds unchanged.

## Follow-ups

- Rough rooms with small Boxes wander shallowly everywhere (`WOBBLE_SHARE` caps them near 5 u), so their door windows are often put back whole; a wall there still reads straighter by its doors than away from them.
- Not seen in 3D by the worker: seed 2002 room_9 and room_7 are measured in plan only.
