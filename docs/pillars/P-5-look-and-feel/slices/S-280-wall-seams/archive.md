# Archive — S-280 Wall seams

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `transitions.wall_seams` rasters wall faces at 0.5 u and matches each seam to its nearest doorway (back-to-back walls are not a seam); dungeon, cave and warren graph seeds 1-10 at 12 rooms: 22 seams (357.5 u), all within 0.40 u of their door line; no fix needed | `7950e2c0`, `572700e3` |

## Decisions

1. **Wall seams is step 280** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A wall seam is measured by a 3D raster, and walls facing apart are no seam** (task 1). `transitions.wall_seams`: upright wall-material faces in 0.5 u cubes; a change between two materials more than 90 degrees apart (a corridor's wall back to back with a room's, warren 3 corr_0) is not seen together, so not counted. Each seam is given to its nearest doorway (a door, or a frame's or breach's line); on the line within 1 u.
3. **No wall seam sits off its door line** (task 1). Dungeon, cave, warren graph seeds 1-10 at 12 rooms: 22 of 22 seams (357.5 u) on a doorway's line, off at most 0.40 u; so no fix to where a wall's texture is picked, and no golden moves.

## Follow-ups

- **The sweep saw few mixed-wall corridors:** 10 corridors between wall materials over 30 builds (none in caves), as the default plans mostly build one wall style. A mixed-style sweep (the transition tests' `_mixed` plans, 16 rooms) would test the measure on more doors.
