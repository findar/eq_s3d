# Archive — S-191 Door slide

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A narrow that would leave a door off its shortened wall slides it along the wall (step 189's slide), doors judged as built: narrows stopped by a door 42 to 25 of 78, 29 changed, 19 now the full 20%, each passing the gate | `71be75b7` |
| 1 | A narrow that would leave a door off its shortened wall slides that door along the wall (step 189's slide), and doors are judged as built: narrows clamped by a door 42 to 25 of 78, 29 changed (19 now the full 20%), each passing the gate | `71be75b7` |

## Decisions

1. **Door slide is step 191** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A door off the wall slides too, and doors are judged as built (task 1).** `resize._slides` takes "X's door would come off the wall" as well as step 189's overlap: that one door, slid in whole 1 u steps to the nearest place back on the wall that passes every check. The off-the-wall check now reads each door as `geometry._corridor_openings` builds it (the end leg's line), not the corridor's end point: a straight route's one leg runs on its `from` end's line, so a slid `to` end left the built door where it was (5 rooms seed 1 room_0 passed the check and failed the gate, "door without a throat"), and a slid `from` end moves the far room's door too, which is now judged where it moved.
3. **The sweep (task 1).** Step 175's resize sweep (outdoor dungeons of 5 and 8 rooms, seeds 1-6, 312 resizes): narrows clamped by a door off the wall 42 of 78 before, 25 after; 29 narrows changed, none less than before (19 now the full 20%, e.g. 8 rooms seed 6 room_7 3% to 20%), each built through the gate in one attempt; refused 8 before and after, none a narrow.

## Follow-ups

1. Of the 25 narrows still clamped by a door off the wall, 10 are a straight hall's door: a slid `to` end leaves the built door on the `from` end's line, and past the route's slack it turns into a Z ("would route another way"). Sliding both ends of a straight hall together (its far room's door with it) would free them (5 rooms seed 1 room_0 stays at 14%).
2. Of the 11 that slid a door, 7 then stop at a second door coming off the wall (a resize slides one door): sliding each such door in turn would free more. The rest stop where a stair or Bridge no longer fits, or the slid door reaches its wall's end.
