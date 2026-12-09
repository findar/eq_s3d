# Archive — S-78 District map

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A stacked District spot goes to the upper room's District (`DistrictPiece.floors`) | `60c9536f` |
| 2 | The extra depth band traced to a zero-area Cell from `outline._weld`; step 79 drops it, seeds 142 and 175 back to 3 bands on 3 Levels | `2bf8c22e`, `ab4f5cc3` |
| 3 | Acceptance: [step 78](../../../../acceptance/S-78-district-map.md) | `3e51e5d3` |

## Decisions

1. **District map is step 78** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A stacked spot goes to the higher room** (task 1): `DistrictPiece.floors` carries each room's floor height and
   `mapgeom._split_shared` gives a cell two Districts' own rooms cover to the higher one, a tie to the lower id. Task 1
   widened its Owns to `generators/mapview.district_pieces` (it fills the heights); the legend code is untouched.
3. **P-4-2 was already done by step 67** (task 1, checked against the code): regions never overlap and labels keep off
   the legend over seeds 1-40 (`test_sweep_district_regions_never_overlap`, `test_sweep_labels_keep_apart_...`).
4. **The extra band is not a layout fault; its cause is in `generators/outline.py`** (task 2). Seed 403 no longer
   shows it since `e6509cbc` (step 27's outline wander change moved its layout); it last failed at `ca59a8c7`.
   Current reproducers: dungeon 30 moderate seed 142 and dungeon 20 dramatic seed 175, 4 bands on 3 Levels (8 of
   800 builds, dungeon 20/30, moderate/dramatic, seeds 0-199, have the bad Cells; 2 of those 8 get the extra band).
   Cause: `outline._weld` keeps a thin triangle (area >= 0.01) whose apex lies within `SNAP` of its own base, then
   `on_edge` inserts that apex into the base, leaving a zero-area Cell `[a, b, c, b]`. Its mesh fan has opposite
   windings, so one ceiling triangle faces up at ceiling height and reads as a floor stacked over the room's floor:
   an extra depth band. Fix, tried on both seeds (3 bands on 3 Levels each): after the insertion run `_no_spikes`
   and the area check again and drop what's left with no area (`_close_holes` already closes such pinholes). Not
   applied: `outline.py` is step 79's, and `tests/test_corridor_clearance.py` (where seed 403's regression would
   go) is step 81's. Task 2 stays open.
5. **The spike-cell fix landed in step 79** (`ab4f5cc3`, trailer `Task: S-78-district-map/2`): `_weld` drops zero-area cells; seeds 142 and 175 back to 3 bands on 3 Levels, pinned in `tests/test_outline.py`.

## Follow-ups

- From the look (78.1): colour each room by its District, not its role ([P-4-17](../../OPEN.md#p-4-17)), step 378.
