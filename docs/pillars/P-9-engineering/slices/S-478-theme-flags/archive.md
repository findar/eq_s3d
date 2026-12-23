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

Task 2, the files and the proof script:

9. **The shipped files' new lines.** The top-level keys follow `colours_hold` (or `tint`), in the order flags, `profile`, `beside`, `against`; `[liquids]`, `[wood]` and the `[[pools]]` rows follow `[colours.wall]`, before the first `[[surfaces]]`. Only what a theme has is written: `cave` is the one file with `torchlit`, and no file writes a false flag. A theme's `beside` and `against` are in the list of themes' order, and each pair is in both files (a test holds that).
10. **The proof script is `F:\Dev Projects\eq_s3d-scratch\s478\tables.py`,** with `before.txt` beside it (written at `0f3d69fc`, before any table was edited). `python tables.py <checkout> <out.txt>` writes the tables and the readers' answers; `python tables.py --compare before.txt <out.txt>` exits 1 unless all 26 `[equal]` sections are the same, and lists apart the 12 `[order]` sections (a table as it stands) that came out in another order. A task that edits a reader runs both and gives the last line in its commit body. `check_files.py` there compares the files with the tables in code, so it works only until task 3 takes the first table out.
11. **Task 4: the built `FLOOR_POOLS` is not the same table, and the reader answers the same.** By the design's rule the ossuary's two rows come out `slime` (`corrupted_sanctum`) then `pool` (`sunken_ruin`), the files' `place` order; code has them the other way. Each holds in one theme, so `floor_pool_form` answers the same over every room type of the table, 13 themes, the lava tint on and off, 4 densities and seeds 0 to 199 (`check_files.py`'s last line). The inner sanctum's row stands where it does today.

Tasks 3 to 5, the readers:

12. **A built table is in the files' `place` order, and a theme with nothing to say is not in it.** `WATER_BY_THEME`, `SLIME_BY_THEME`, `ISLAND_THEMES`, `LAVA_DISTRICTS`, `SUMP_SLIME`'s themes, `_DUG` and `PURPOSE_PROFILE` hold only the themes whose file names the field, each built in its own module when it loads. Seven of `tables.py`'s `[order]` sections differ from `before.txt` for that reason after task 5 (the two liquid tables, `FLOOR_POOLS`, `SUMP_SLIME`, `_NEXT_PAIRS`, `_CONTRAST_PAIRS`, `_DUG`); all 26 `[equal]` sections are the same. Tasks 6 and 7 add `LADDER_WOOD` at most.
13. **`FLOOR_POOLS` keeps its any-theme and lava rows in code and takes the rest from `[[pools]]`** (`semantics._floor_pools`). A room type with no row in code is added after the others, so the ossuary's key is the dict's last, not its sixth; the reader looks a room type up by name. The two fissure rows hold `LAVA_DISTRICTS` itself, which the reader compares with `==`. A `[[pools]]` row holds in its one theme only, with one exception that comparison makes: while one theme alone has `lava = true`, a row of that theme's file has themes equal to `LAVA_DISTRICTS` and so holds under the lava tint in any theme too. No shipped file has such a row.
14. **The set of themes that are not torch-lit is `semantics._UNLIT_THEMES`,** and `_room_light` still asks the room's own theme only.
15. **A pair is written once, the theme earlier in the list first** (`districts._pairs`), and `_table` leaves out a pair with an end that has no Archetype. So a made-up theme's `beside` is in `_NEXT_PAIRS` and not in `COMPATIBLE` until step 5 gives it an Archetype: task 8's check of `COMPATIBLE["fortress"]` joins the walls step 5 takes down, as the design says.
16. **Nothing refuses a pair one file lists `beside` and the other `against`.** The loader checks one file; the shipped files are held apart by a test, and `tables.py` shows no pair in both tables. Two files of a setting's folder that disagree would put the pair in both. The rule editor's check is where a refusal would go; not added here.

## Follow-ups

## Notes
