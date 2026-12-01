# Archive — S-83 Headroom and seams

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A floor is standable only with a player's height (6 u) clear above it; stairs and bridges find floor by slope and check headroom themselves; a face drops only when its centre and corners are all under a low ceiling | `b146f3bf`, `28760753`, `e6bea6db` |
| 2 | Two floors join across a seam only when no wall stands between them (a short walk over the seam each way); 120 of 120 builds pass before and after | `47b0bebc`, `9008f11e` |

## Decisions

1. **Headroom and seams is step 83** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Headroom reads overhead as the Transition check does** (task 1): a standable face drops out when, over its
   centroid and each corner (10% in), a solid face wound down sits more than `HEAD_LID` (1 u, a solid's lid resting on the floor, left to the Feature
   checks) and less than the player's height less `HEAD_TOL` (0.01 u, float32 heights) above it. The connector walk
   takes floor by slope alone, since it judges a flight's headroom itself.
3. **A seam joins two floors only if one way across is clear of walls** (task 2): from the middle of where the faces
   touch, a walk 0.5 u into each floor toward its centroid, 3.5 u up (just over a step), each way; a solid face
   steeper than 45 deg it crosses, its edges included, blocks it. Both ways blocked is a wall between them.
4. **Owns widened** (tasks 1 and 2): `tests/test_properties_core.py` (M1-P4 hides low-headroom floors from the frozen
   reference and leaves the walls out of the live seam rule it compares), `tests/test_drops.py` (the alongside drop
   now walks one way) and `tests/strategies.py` (`slab_worlds` puts no wall on a side another slab meets, since such a
   wall now cuts the walk its oracles assume).

## Follow-ups

- The layout still keeps a drop corridor's low legs `DROP_SEAM_GAP` (4 u) off the lower room (step 31 decision 14,
  `generators/layout.py` `_drop_seams_clear`), a work-round for the seam rule's missing wall test; the gate no longer
  needs it (`test_drops.py` alongside case now walks one way). Retire it in a layout step.
- Headroom is judged per floor face (centroid and corners): a big floor triangle partly under a low ceiling stands
  whole, so the gate can stand on its covered part (as on a plinth's hollow, [P-2-3](../../OPEN.md#p-2-3)). Judging
  only the covered part needs the floor cut where the ceiling ends.
