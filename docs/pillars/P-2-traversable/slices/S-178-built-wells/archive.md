# Archive — S-178 Built wells

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Built wells is step 178** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A turning stair's well is drawn walled, railed or open at stock's share** (task 1, `geometry.well_pick`,
   `WELL_SHARE` from `styles/dungeon.json` `stair_wells.all.share`, `RAIL_H`, `StairLayout.well`,
   `MeshBuilder._well_walls`). The draw hashes the route's waypoints (blake2b: a CRC of the same key followed
   `spiral_pick`). Walled keeps step 140's divider; railed and open lay the lanes side by side, and the plane between
   them is open wherever both lanes' spaces meet, a zero-thick 4.25 u (human) rail over the higher floor where railed.
   A water column's stair stays walled. Same stairs as before over the 240 builds (the stairwells only shrink).
3. **The gate reads an open well's falls** (task 1): `find_drops` finds every step off the upper lane onto the lower
   (4-8 u for a human, up to 48 u for a giant: under a corridor's height); the lanes are one walk, so none strands a
   room. Owns widened to `tests/test_stair_geometry.py` `check_walls` (it lets the open well's plane drop).

## Follow-ups

- **The railed and open wells are not looked at in 3D.** Dungeon 240-build sweep: 56 open and 6 railed towers; any
  open one shows the plane between the lanes.
- **No fall-damage check.** An open well in a giant's tower falls up to 48 u (under its corridor's height); the gate
  reads it as a walk, not as damage.
