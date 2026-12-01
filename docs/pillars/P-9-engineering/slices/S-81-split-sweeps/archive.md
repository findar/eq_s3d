# Archive — S-81 Split sweeps

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The clearance sweep is 240 tests and the door sweep 21; the two files 207.8 s to 73.1 s, the longest test 184.6 s to 24.2 s | `75ae464a` |
| 2 | `site_survey` reads a region's type from its user data too: 0 to 6707 water and 288 zone-line regions over 42 stock dungeons | `3e25de2c` |

## Decisions

1. **Split sweeps is step 81** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Split sweeps stay `slow`** (task 1): each case is now a few seconds, but the sweeps keep their tier, so the quick tier
   neither grows nor loses them. The door-clash sweep's "at least one Bridge beside a door in seeds 1-20" check became
   its own test (`test_the_door_sweep_finds_a_bridge_beside_a_door`), scanning those seeds up to the first found.
3. **`WTNTP` reads as water** (task 2): `region_kind` takes zone line (`DRNTP`) first, then water (`WT`), from the name or
   the user data, as `stair_survey.water_regions` does. The task added `tests/test_site_survey.py` ("its tests").

## Follow-ups

- `scripts/stair_survey.py`'s docstring and `water_regions` docstring still say `site_survey.regions` reads only the
  name; `water_regions` could now be `site_survey.regions_of` (not in task 2's Owns).
- Still between 20 s and 30 s a call after the split: `test_stacked_corridors_clear_each_other_on_their_final_floors`
  (both rule sets, 16 plans each) and `test_bridges::test_a_third_of_the_sweep_grows_a_bridge` (36 plans).
