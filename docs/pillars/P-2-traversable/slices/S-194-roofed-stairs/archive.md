# Archive — S-194 Roofed stairs

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The well survey keeps an EQTZ zone's stairs one by one under a solid roof (`roof_share`): EQTZ dungeons 17 to 26, their stairs 36 to 77, the well shares unchanged; `stair_survey`'s defaults add 6 indoor EQTZ zones | `2f1d7e85` |

## Decisions

1. **Roofed stairs is step 194** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **An EQTZ stair is indoor under a solid roof** (task 1, `stair_well_survey.roof_share`): at least `ROOFED` (0.9) of
   its tread area under a face not passable, not upright and not its own tread, 6 u or more up. No zone-wide test gates a
   text zone any more; it counts as a dungeon when one stair of any shape is roofed (17 -> 26 zones). Houses in outdoor
   zones (elddar, steamfontmts, toxxulia) count: their stairs are indoor.
3. **`stair_survey` takes a text zone only when its stairs are indoor** (task 1): at least `ROOFED` of them roofed
   (arcstone, arthicrex, elddar, pellucid, thalassius, valdeholm). Its `vertical` block is `.s3d` only, so it didn't move.

## Follow-ups

- **The roofed stairs weren't looked at in 3D.** Spot checks read the roof faces' materials (brick, thatch, rock, the
  terrain) only.
- **`stair_survey` judges a zone whole.** Shardslanding (49 of 70 roofed), steamfontmts and toxxulia hold indoor stairs
  it leaves out; a per-stair roof there would take them (its Owns this step were the zone list only).
- **Valdeholm's 225 stairs are mostly stacked stone slabs deep under the terrain** (250-350 u at three of four spot
  checks): roofed, but maybe buried art no player reaches; a reachability test (a terrain hole or an opening to the sky) would tell.
