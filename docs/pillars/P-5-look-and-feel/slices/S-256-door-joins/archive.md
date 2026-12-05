# Archive — S-256 Door joins

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Door joins is step 256** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A corridor's walls and ceiling are cut at the wall plane in the same pass as its floor** (task 1, `_trim_door_ends`, was `_trim_door_floors`): a wall or ceiling face always, a floor face only on the room's floor. A rough or winding leg ending inside a door gets a square section on the plane (no wobble, no fall), so its walls meet the jambs and its ceiling the lintel. Dungeon seeds 1-10: faces past the plane 480 to 0, wall-to-jamb gaps 34 doors (up to 0.72 u) to 0.

## Follow-ups

- **An angled path held straight at a Seam is built at a shallower angle than its door was cut for** (cave graph seeds 3, 6, 7: the door 0.92 u wider each side than the corridor at the plane, `_corridor_openings` reads the planned 25 degree heading). Not from step 256: those paths already end on the plane.
