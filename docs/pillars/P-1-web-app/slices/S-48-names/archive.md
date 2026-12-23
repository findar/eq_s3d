# Archive — S-48 Names and labels

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | One plain-word rule, on the server: `/api/controls` sends `words` and the page looks names up; District labels on the map keep clear of each other (0 of 720 overlapping, 30 of 288 before) | `a7656613`, `37faebb7` |
| 2 | A race's home theme is rule data, the `[races]` table of `rules/topology/themes.toml`; 90 race specs keep their hash | `7a2599eb` |
| 3, 4 | The acceptance section, and the look: retired on 2026-12-23, 48.1 to 48.3 being held by `test_mapview_layers`, `test_server` and `test_planner` | `78c2406a`, `9ddbcb89` |
| 5 | Trackers. [P-1-23](../../OPEN.md#p-1-23), [P-1-24](../../OPEN.md#p-1-24) and [P-4-6](../../../P-4-true-layout/OPEN.md#p-4-6) were already under Fixed with these commits (steps 67, 313 and 152 checked them) | this close |

Committed on master (2026-11-30). Its own run: full 4782 passed, alone. The lead's batches since hold it; the two newest: batch 479 over `31277bf5` (gate 889 passed; full 8325 passed, 3 failed, all 3 pass alone) and the batch over `58846d34` (gate 889 passed, 10 xfailed; full 8397 passed, 1 failed, the known timing test, which passes alone).

## Decisions

1. **Names and labels is step 48**. Opened from open items whose files no step in flight owns.
2. **The page looks plain words up; it has no rule of its own** (task 1). `/api/controls` sends `words`, every listed
   name and each District relationship through `mapview.plain_words`; the page keeps them (`setWords`) and shows a
   name by `wordsFor`. A name the server didn't send shows as typed.
3. **Labels clear placed labels by the nearest side spot** (task 1): `_place_label` takes the boxes already placed
   and moves to the nearest clear spot under, over, left or right of one, else slides down; with none placed, step
   45's legend placement is unchanged.
4. **Race homes are the theme map's `[races]` table** (task 2), read by `load_theme_map` (`ThemeMap.races`,
   `home_theme`); it must stay the file's last table.

## Follow-ups

None.
