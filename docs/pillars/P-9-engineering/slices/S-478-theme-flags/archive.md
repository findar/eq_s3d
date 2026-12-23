# Archive — S-478 A name test becomes a flag

## What landed

## Decisions

1. **The liquid looks go in the theme files, as the plan says** (the lead, at opening). `WATER_BY_THEME` and `SLIME_BY_THEME` move to `rules/themes/<name>.toml`, not to a liquids rule file. [S-424](../../../P-5-look-and-feel/slices/S-424-liquid-test-zone/tasks.md) task 1 planned the same two tables for `rules/liquids/`; it has not started, and this step's close amends its card and `Owns`. Task 3's ruling is this line.
2. **Task 7 may edit `generators/geometry.py`** (the lead, at opening): the `PIT_HOME`, `digging_races` and `_digging_races` lines only. Phase 5 holds the file and is paused; the plan gives phase 4d this line.
3. **The plan's stop point after this step is a report, not a wait.** The close runs the whole corpus and the commit check over the phase so far in a fresh session and reports; step 5 opens without waiting.

Task 1, the loader ([`ai/themes.py`](../../../../../ai/themes.py)):

4. **The new names.** `Theme` gains `islands`, `lava`, `sump_slime`, `torchlit`, `dug`, `races_dig` (each a `bool`; `FLAGS` gives each one's absent value, and `torchlit` is the one that is true), `profile` (a name or `None`), `wood` (`Wood(painter, rgb)` or `None`; equal to `(painter, (r, g, b))`, the colour a tuple of whole numbers, `None` when the file gives none), `beside` and `against` (tuples of names, as the file lists them) and `pools` (a tuple of `Pool(room, form, chance)`, the chance the number as written). The closed lists are `LIQUIDS` (`water`, `slime`) and `POOL_FORMS`.
5. **`[liquids]` is a closed list now:** a kind that is not `water` or `slime` is refused as `liquids.<kind>`. The template gives the two as a table's fields, no longer a map.
6. **What the loader refuses**, by file and field: a flag that is not true or false (`1` is not true); a `profile`, a `wood.painter`, a `pools[i].room` or a name in `beside` or `against` (`beside[i]`) that is not a plain lower-case name; the theme's own name in a list; a name in both lists (`against[i]`); a `[wood]` with no `painter`, or an `rgb` that is not three whole numbers 0 to 255; a pool whose `form` is not one of the four or whose `chance` is not a number from 0 to 1 (a truth value is not one); any other key of the file, of `[wood]` or of a pool.
7. **What it leaves to the rule editor's check** ([`generators/theme_rules.py`](../../../../../generators/theme_rules.py)): a look is one of `LIQUID_LOOKS` (so `lava` is refused as a zone's water or slime); a `painter` is `planks` or one of the Site `MATERIALS`; a `profile` is one of `style_profiles()` (each `styles/<name>.json` that holds a measured profile: `cave`, `city`, `dungeon`, `outdoor`); a pool's `room` is a room type. A name in `beside` or `against` is checked by neither.
8. **A wood's colour goes with its painter, and only the rule editor's check holds that.** `planks` with no `rgb`, and a Site material with one, load (`Wood("planks", None)`) and are refused by the check as `wood.rgb`. A file in a setting's folder is not checked, so task 6 decides what `LADDER_WOOD` gives planks with no colour.

## Follow-ups

## Notes
