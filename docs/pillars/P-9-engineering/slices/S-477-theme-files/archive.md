# Archive — S-477 One file per theme

## What landed

## Decisions

Task 1, the loader ([`ai/themes.py`](../../../../../ai/themes.py), in the `model` part):

1. **Its names.** `THEMES_DIR`, `THEMES_SETTING` (`EQ_S3D_THEMES`), `load_theme(path)`, `load_themes(folders)`, `theme_folders()` (the shipped folder when it is there, then the setting's), `themes()` (kept for the process), `ThemeError` (a `ValueError`), and the closed lists `ROLES`, `SURFACES`, `HOLDS`. A `Theme` has `name`, `place`, `colours` (role to `Colour(rgb, words)`, equal to the tables' `((r, g, b), words)`), `colours_hold`, `tint`, `surfaces` (`Surface(surface, family, params)`), `liquids`, `path`; `Theme.rows()` gives its surfaces as recipe rows in the recipe file's shape (`{"theme", "surface", "family"}`, and `"params"` where the row has them).
2. **The setting is read from the environment only**, not `.env`: a `model` module can't import `core.env`. Folders are separated by `os.pathsep`; an empty part is skipped.
3. **What it refuses**, naming the file and the field: a file name that is not a plain lower-case name; a file that is not TOML; an unknown top-level key; no `place`, or one that is not a whole number; a role, a surface or a `colours_hold` it doesn't know; a colour that is not three whole numbers 0 to 255, or has no words, or has another key; a `tint` that is not a plain name; a row with no `family`, with `params` that is not a table, or with another key (a `theme` key too: the file is the theme); a liquid whose look is not a name. Over a set of folders: a folder that is not there, two files of one name, two themes with one `tint`. The shipped folder being absent is no error.
4. **What it leaves to others.** A row's family name and its parameters' names are the recipe reader's to check (`parse_recipes`). Whether a `tint` is one of the elemental tints is not checked here: that list is in `ai/schema.py`, which step 6 makes import this module, so the loader can't import it. Whether two rows of one file name one surface is not checked either.
5. **A colour is whole numbers.** The design says "three numbers"; the tables hold whole numbers and a decimal would change a material's key, so the loader takes whole numbers only.

Task 2, the files and the rule editor's entry:

6. **The shipped files' shape.** Each of the 12 writes `place` (10 to 120, in `VALID_DUNGEON_THEMES`' order) and `colours_hold` (never left to the default), then `[colours.floor]` and `[colours.wall]`, then its `[[surfaces]]` rows in the recipe file's order with `params` as an inline table. `lava_forge`, `ice_keep` and `sunken_ruin` have a `tint`. No file has `[liquids]` or another role. The step 476 fixture loads unchanged.
7. **The family is `themes`** ([`generators/theme_rules.py`](../../../../../generators/theme_rules.py), first in the editor's list). Its check runs the loader on the staged folder (so a tint two themes take is refused), then gives the file's rows to `parse_recipes` with the recipe file's families, which refuses a family or a parameter the recipe file doesn't have.
8. **The files open in the built form, not as text.** A row's `params` is a `map` in the template, and each of the 16 parameters the shipped rows use has its own field (`surfaces[].params.<name>`). A parameter no shipped file uses has no field yet; a file that uses one adds it to the template. The template also lets "New file" start a theme.
9. **The test of the values outlives tasks 3 and 4.** `tests/test_theme_files.py` holds the files' colours to `semantics`' tables and each row to what `resolve` gives the theme's material (family, found by theme, the row's parameters over the family's own), not to the recipe file's rows, so task 4 can delete those rows without editing it. The direct comparison with the recipe file's rows (`==` and `json.dumps`) is the scratch script whose output task 2's commit gives.

## Follow-ups

## Notes

- Task 2 is not done: `tests/test_rule_refs.py::test_every_family_has_a_stage_and_every_file_a_line` fails until `STAGES` in `generators/rule_refs.py` has a row for the family `themes`. That file is in no task's `Owns`, so the worker stopped there. Each theme file's first line already gives its "about" line.
- `origin/master` had no change under `rules/` or to `generators/rule_registry.py` after `bb11d627` when task 2 started (2026-12-23).
- Tasks 1 and 2 used the scratch folder `F:\Dev Projects\eq_s3d-scratch\s477\`, not the card's `s477-2`.
