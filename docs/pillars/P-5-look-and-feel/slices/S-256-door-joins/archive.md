# Archive — S-256 Door joins

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_trim_door_ends` ends a corridor's walls and ceiling at its room's wall plane as well as its floor; rough and winding legs hold square to the plane: faces inside rooms 480 to 0, wall-to-jamb gaps 34 to 0 (dungeon seeds 1-10) | `0aab15e7` |
| 2 | A ramp's or rough corridor's slope starts at the wall plane: doors off the room's floor 22 (to 0.66 u) to 0, open edge on the plane 4414 u to 0; steepest changed grade 0.495, under the cap; door rows and frames follow the slope (`sqlexport.py`, `transitions.py`) | `0ede4854`, `093207d9`, `420cc514` |
| 2 (fix) | A route line whose strip ends off its door (warren dragon seed 139951793) keeps its walls and ceiling there (`_door_planes` `fits`): the open seam the batch's full run found; GATED and TOMB recaptured | `6d1c000d` |

## Decisions

1. **Door joins is step 256** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A corridor's walls and ceiling are cut at the wall plane in the same pass as its floor** (task 1, `_trim_door_ends`, was `_trim_door_floors`): a wall or ceiling face always, a floor face only on the room's floor. A rough or winding leg ending inside a door gets a square section on the plane (no wobble, no fall), so its walls meet the jambs and its ceiling the lintel. Dungeon seeds 1-10: faces past the plane 480 to 0, wall-to-jamb gaps 34 doors (up to 0.72 u) to 0.
3. **A rising ramp, rough or winding leg is flat from its door point to the wall plane and slopes only between the planes** (task 2): `_add_straight_leg` lays a flat piece there (trimmed away), `_add_rough_leg` holds its knots flat, a winding leg's whole-line rise is re-spread by length between the planes. A planned stair's leg (steps < 0, also its ramp fallback) and a Bridge's deck keep the old slope. `_corridor_openings` (so the lintel) and `sqlexport.corridor_openings` (door rows) read the door's floor as the end's own; a Seam's split height and a Transition line's height (`transitions._legs`, `_on_leg`) follow the same slope (`geometry.slope_share`, `slope_z`). Editing `generators/sqlexport.py`, `generators/transitions.py` and the resize test widened task 2's Owns: the door rows, the frames and the Affected_Set must follow the geometry (bridge sweep moderate-12-2 and dramatic-16-1 failed the gate until the Bridge's deck legs and the Seam's split height did). Dungeon seeds 1-10: floor at the plane 22 doors off by up to 0.66 u to 0; steepest ramp 0.332 to 0.363.

## Follow-ups

- **An angled path held straight at a Seam is built at a shallower angle than its door was cut for** (cave graph seeds 3, 6, 7: the door 0.92 u wider each side than the corridor at the plane, `_corridor_openings` reads the planned 25 degree heading). Not from step 256: those paths already end on the plane.
- **A route line's strip can end off the door `_corridor_openings` cuts for it** (warren 8 rooms dragon seed 139951793 corr_1: a straight route between doors off each other's line, its path leaning 7.5 u, the door cut on the route's first-end line). Step 256 leaves such an end uncut (`_door_planes` `fits`, its walls and ceiling run on as before); cutting the door where the strip crosses the plane moves the outline rooms' throats (tried: 'door without a throat'). 0 of 806 doors in cave and warren graph seeds 1-10.
- **The layout, edit and resize grade caps still measure a straight ramp's run door point to door point** (`LayoutGenerator._elevation_run`, `edits._ramp_run`, `resize._carry_run`), 4 u more than the slope now has: a rise at the cap would ramp at 0.5 L / (L - 4). Measured: steepest changed corridor 0.363 (dungeon seeds 1-10), 0.495 (cave graph), 0.478 (warren graph), all under 0.5.
- **A Bridge's deck still starts its slope at the door point** (warren graph seed 8 corr_19: 1.01 u off the room's floor at the plane, grade 0.505); starting it at the plane would steepen it to about 0.61, so it needs the run measure above first.
