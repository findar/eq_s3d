# Archive — S-202 Survey reach

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `stair_survey` keeps a roofed EQTZ stair only where a player reaches it (step 201's `Reach`, shared): valdeholm 225 to 51, EQTZ stairs 569 to 180, EQTZ zones 26 to 20; pooled 1236 to 847 stairs, the `vertical` block unchanged | `e5f21a15` |

## Decisions

1. **Survey reach is step 202** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **`stair_survey` keeps a roofed EQTZ stair only where a player reaches it** (task 1): `roofed_stairs` takes
   `floor_info`'s floor and `stair_well_survey.Reach` (imported late, as `roof_share` is; shared, not copied). EQTZ
   stairs 569 -> 180 (valdeholm 225 -> 51, thalassius 76 -> 5, shardslanding 49 -> 10, elddar 32 -> 9), EQTZ zones with a
   stair 26 -> 20. The default `EQG_ZONES` drops the six that reach none (lopingplains, monkeyrock, moors,
   oldbloodfield, oldfieldofbone, oldfieldofboneb), as step 200 named only zones that keep one: pooled 73 -> 67 zones
   (68 -> 62 with stairs), 1236 -> 847 stairs; the `vertical` block (`.s3d` only) unchanged.

## Follow-ups

- **The dropped stairs weren't looked at in 3D**, nor thalassius's 76 -> 5 and pellucid's 9 -> 2 (zones step 200 kept
  whole): the reach's own limits (no drops, sky read at a face's middle) may drop a real stair there.
