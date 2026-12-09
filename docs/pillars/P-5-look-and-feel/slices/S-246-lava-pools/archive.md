# Archive — S-246 Lava pools

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Design, with stock lava measured (`scripts/lava_survey.py`) | `bcaaf7f3` |
| 2 | Lava pools and channels sunk below the floor with a vent for their source; the room's grid stops at the rim | `e339ccb9`, `4d64990e`, `9c472140` |
| 3 | Acceptance: [step 246](../../../../acceptance/S-246-lava-pools.md) | `679866ee` |

## Decisions

1. **Lava pools is step 246** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Task 1 added `scripts/lava_survey.py`** (outside its Owns, a new file): the stock measurements are re-run from it. Stock dungeon lava is a passable sheet sunk 10 to 24 u under the floor, its region from the surface down to a bed about 15 u under it, pools and channels half and half, a quarter to three fifths of the floor round it.
3. **The source is a vent cone in the pool** with a lava crack down it, not a wall seep: it needs no wall without a door, which the Outline decides only after the lava is seated (design "The build").
4. **Task 2 touched three files outside its Owns, each minimally:** `generators/room_layouts.py` (`apply_features` takes the pools' boxes as slots, so no Feature stands in the lava), `generators/edits.py` (lava edits seat a pool, record every box, build in full, find a room's lava down to `LAVA_DEEPEST`; `tests/test_edits.py` and `tests/test_edits_ops.py` now expect that), and `analyzer/traverse.py` (`check_outline` holds seam edges on or inside a pool's rim; the one gate change).
5. **A pool may reach into a Throat; the vent stays under 2.5 u over the floor** so it is no wall there. Keeping the lava out of Throats left most rooms no place for it (seeds 1, 5, 7).
6. **Placement reads the ways a corridor wide, not the Spine** (`_wide_ways`), tries middles over the whole room, falls a channel back to a pool, and reads each corridor leg as its own box under the pool: over seeds 1-20 every forge room (48) seats a pool.
7. **`doors_stay_joined` binds only where the bare room passes it:** an odd Outline can fail it bare (seed 11 room_1), and the wide ways still hold there.
8. **`RoomGrid`'s floor stops at each pool's rim** (fix-forward of the batch full run; Owns widened to one call in `generators/room_context.py`): the grid's floor was the Outline's alone, so the Spine's door paths ran straight over the lava (lava_forge_giant_built room_3: 1792 Spine cells off the floor). `RoomGrid(..., lava=lava_rims(room, spec))` takes out the rim the floor is cut by (the convex hull of the pool's region boxes, not their bounding box), so the paths go round on the walkway; a pair with no way round falls back to the Outline's floor, cut back to the floor. The bounding-box slot stays taken. Over seeds 1-20, Features or POIs move in 6 of 19 lava_forge lava rooms and 3 of 11 mine_delve, and in no room without lava.

## Follow-ups

- A wall seep, a fall from a crack in the wall or a forge's sluice (needs a doorless wall, decided after the lava is seated).
- Channels that cross the room under a bridge, or run wall to wall.
- An emissive lava look in the viewer's GLB.
- A resize (`generators/resize.py`) moves rooms without their regions: water and lava both.
- The pit's bed meets its sides at the rim's corners only (a T-junction under the opaque lava, never seen).
