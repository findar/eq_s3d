# Archive — S-164 Stacked Districts

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An upper District keeps its stacked room's edge cells where its floor is higher (step 78 had given it the cells whose centre is inside): edge-cell gaps 273 to 0 over the districted seeds 1-40 | `616adf5d` |

## Decisions

1. **Stacked Districts is step 164** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Step 78 had already done most of this** (task 1, checked against the code): `DistrictPiece.floors` and the
   upper owner for a room's centre-in cells landed in `60c9536f`. What was left: the cells an upper room's edge crosses
   (centre outside it) still went to the lower District, 273 cells on seeds 19, 21, 32 and 33 of the districted sweep
   1-40; now 0. `district_regions` keeps each District's highest floor over every cell its rooms touch, and
   `_split_shared` takes those touch cells as a District's own room. `generators/mapview.py` untouched; no golden changed.

## Follow-ups

