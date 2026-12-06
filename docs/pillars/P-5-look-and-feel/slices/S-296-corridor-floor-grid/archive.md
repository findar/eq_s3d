# Archive — S-296 Corridor floor grid

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A built corridor's floor follows the grid of the built room at its door where that room shares its material (its from-room's when both do); natural floors keep the world grid: grids meet at 136 of 262 shared-material doors (was 0), the other 126 a far door (one grid a corridor, accepted by the lead); seams and the walk gate unchanged over 30 builds | `84507ac5`, `e9bcda68`, `26f141dc`, `35ccfc27` |

## Decisions

1. **Corridor floor grid is step 296** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A built corridor's floor runs on one room's grid** (task 1, `84507ac5`): `geometry.MeshBuilder._lay_corridor_grid`
   maps the corridor's up-facing floor faces of a material from the grid (`covered.floor_grids`) of the built room at
   its door whose floor is that material; the from-room wins when both ends are, and a part past a Seam takes the
   to-room's. Natural floors keep the world grid. Raced graph 12 and 16 (2001-2010) and dungeon 1-10: grid lines meet
   at 136 of 262 doors (was 0); the 126 left are all the to-door of a corridor whose two rooms share its material on
   different grids, where the shift stays exactly at the door line, as before. `floor_seams` classes and the walk gate
   identical in 30 of 30 builds.
3. **The goldens moved by the corridor floor UVs alone** (task 1, `e9bcda68`): 12 `.eqg` hashes, each the old hash
   again with `_lay_corridor_grid` switched off; no room or world recording moved.

## Follow-ups

- **A corridor between two built rooms of its floor material meets one door's grid only** (126 of 262 doors in the
  sweep, all at the to-door): two rooms' wall-corner grids differ, so one corridor grid can't meet both. Changing grids
  part way along the corridor would put the shift mid-floor; a threshold strip (a sill of another material on the door
  line) would give the shift a cause.
- Not looked at in 3D or the client: corridor tiles running on from their room's.
