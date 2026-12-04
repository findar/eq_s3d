# Archive — S-200 Survey roofs

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `stair_survey` keeps an EQTZ zone's stairs one by one under a solid roof (step 194's `roof_share`, shared); its defaults take the 26 EQTZ zones with a roofed stair: 53 to 73 zones, 1016 to 1236 stairs | `9d926727` |

## Decisions

1. **Survey roofs is step 200** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **`stair_survey` judges an EQTZ zone's stairs one by one** (task 1): it keeps a stair with at least `ROOFED` of its
   treads under a solid roof (`stair_well_survey.roof_share` and `stair_chains`, imported late, not copied), and its
   defaults name the 26 of 53 stock EQTZ zones that keep one (6 -> 26). Pooled: 53 -> 73 zones, 1016 -> 1236 stairs; the
   `vertical` block (`.s3d` only) didn't move.

## Follow-ups

- **The newly kept stairs weren't looked at in 3D.** Mostly outdoor zones now give stairs (dragonscale 44 of 91,
  buriedsea 26 of 62, lopingplains 2 of 82, moors 3 of 59); what roofs them (a house, a ship, maybe a tree canopy that
  isn't passable) wasn't spot-checked.
