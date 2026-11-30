# Archive — S-48 Names and labels

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Names and labels is step 48** (the user, 2026-11-30: "Continue work on other items that are unblocked.  We can merge these as is and leave acceptance as pending  for now"). Opened from open items whose files no step in flight owns.
2. **The page looks plain words up; it has no rule of its own** (task 1). `/api/controls` sends `words`, every listed
   name and each District relationship through `mapview.plain_words`; the page keeps them (`setWords`) and shows a
   name by `wordsFor`. A name the server didn't send shows as typed.
3. **Labels clear placed labels by the nearest side spot** (task 1): `_place_label` takes the boxes already placed
   and moves to the nearest clear spot under, over, left or right of one, else slides down; with none placed, step
   45's legend placement is unchanged.
4. **Race homes are the theme map's `[races]` table** (task 2), read by `load_theme_map` (`ThemeMap.races`,
   `home_theme`); it must stay the file's last table.

## Follow-ups
