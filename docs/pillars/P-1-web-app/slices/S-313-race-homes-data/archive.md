# Archive — S-313 Race homes data

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Already done in step 48 (`7a2599eb`): race homes are `rules/topology/themes.toml` `[races]`; checked against step 46's table | `56dfdcf8` |

## Decisions

1. **Race homes data is step 313** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The move already landed in step 48** (`7a2599eb`, Task: S-48-names/2): `RACE_HOME_THEME` is gone, `rules/topology/themes.toml` `[races]` is read once through `load_theme_map` (cached `_theme_map`), and `tests/test_planner.py` `TestRaceWithNoTheme.test_every_race_has_a_home` pins step 46's table. Task 1 checked it against the code and changed none; P-1-24 can close as already fixed.

## Follow-ups
