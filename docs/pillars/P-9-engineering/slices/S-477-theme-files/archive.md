# Archive — S-477 One file per theme

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `cc1266eb` | The theme loader, [`ai/themes.py`](../../../../../ai/themes.py), in the `model` part: one file per theme, the shipped folder and the folders `EQ_S3D_THEMES` names; `tests/test_theme_files.py` |
| 2 | `baaca412`, `b657ab88`, `0b9b5bdd` | The 12 theme files in `rules/themes/`, the rule editor's family `themes` ([`generators/theme_rules.py`](../../../../../generators/theme_rules.py), the template `rules/_templates/themes.toml`, its row in `STAGES`) |
| 3 | `306c46c2` | The palette tables in [`generators/semantics.py`](../../../../../generators/semantics.py) are built from the theme files; `ai/__init__.py` imports `plan_to_spec` on first use |
| 4 | `979996a1` | The 21 theme recipe rows leave `styles/texture_recipes.json`; `load_recipes()` adds each theme file's rows to the recipe file's |
| 5 | `0d4b75cf` | The "add one theme" test checks the file's surface rows (its check 4); the probe that shows wall 4 is down; the format settled (Decisions 15 to 19) |
| 6 | this close | Trackers; P-9's `DESIGN.md` describes the theme files; [`docs/ARCHITECTURE.md`](../../../../ARCHITECTURE.md) names the loader |

One merge into master: `6b7114d8`. Every code commit is a `Move:`; `check_commits` over the merge: 15 checked, 0 bad, and no change under `tests/fixtures/equiv/`. No value and no build changed. The lead's batch over master `58846d34` (2026-12-23), which holds the merge: gate 889 passed, 10 xfailed; full 8397 passed, 1 failed, 11 skipped, 19 xfailed. The one failure is the known timing test `test_y7_recipe_textures_add_at_most_2s` ([P-9-46](../../OPEN.md#p-9-46)), which passed alone (1 passed, 24.6 s). The run lists no test by name; the "add one theme" test is a strict expected failure and is not the failure, so it is among the 19 xfailed.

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

Task 4, the recipe rows:

10. **The reader's names.** `load_recipes()` with no path gives the recipe file's rows, then each theme file's rows in the files' `place` order, as entries keyed `theme`; `load_recipes(path)` reads that file alone. `parse_with_themes(doc, themes)` in [`generators/textures/recipes.py`](../../../../../generators/textures/recipes.py) is the part a test or a probe can call with its own themes; a bad row raises `RecipeError` that starts `theme <name> (<path>): surfaces[i]`.
11. **A module the generators load can't import `ai` at its top.** `ai/__init__.py` imports `ai.expand`, which imports `generators.semantics`, `generators.layout` and what they load. The recipe reader imports `ai.themes` inside `load_recipes`, at the first call. Task 3 can't do that (its tables are built when `semantics` loads): with `from ai.themes import ...` anywhere in `generators/semantics.py`, importing `generators.layout`, `generators.builder`, `generators.geometry` or `server.app` first fails with an import cycle. It is stopped until `ai/__init__.py` (not in its `Owns`) stops importing `ai.expand` when it loads, or the lead settles another way.

Task 3, the palette tables:

12. **`ai` loads `plan_to_spec` on first use.** [`ai/__init__.py`](../../../../../ai/__init__.py) imports `ai.schema` only; `ai.plan_to_spec` and `from ai import plan_to_spec` import `ai.expand` then. So a module the generators load may import `ai.themes` (or `ai.schema`) at its top: [`generators/semantics.py`](../../../../../generators/semantics.py) does. This lifts decision 11's stop. A bare `import ai` no longer loads `ai.expand`; nothing relied on it.
13. **How the tables are built.** `_file_palettes(hold)` gives the themes whose colours hold there, in the files' `place` order, each colour a plain tuple; a theme with no colours is in no table. A `tint` wears its theme's palette (the same dict) only when the theme's colours hold in every zone. The order changed (`lava_forge` now before `ice_keep`; tints `water`, `lava`, `ice`); no reader goes by position (the commit `306c46c2` lists them).
14. **This step moves no material.** While task 3 ran, `python scripts/material_snapshot.py --check` gave 7 panel-wall lines on the branch, the same 7 with and without task 3's commit: they came from the panel bond (merged into the branch as `16487462`), which had not re-recorded the snapshot. Master's `58846d34` (the material snapshot takes the panel bond's panel walls) recorded them; nothing here re-records.

Task 5, the test, the probe and the format:

15. **Wall 4 is down.** A probe ran the driver's six checks in a process of its own (a classic dungeon, seed 7), with `EQ_S3D_THEMES` naming a folder that held a copy of the fixture and patches for walls 1, 2, 3 and 5 of the [step 476 archive](../S-476-add-theme-test/archive.md#decisions) only (the name appended to `VALID_DUNGEON_THEMES`; `parse_purposes` given a copy of `fortress`'s table; an Archetype and a kind map under the theme's name; the `WATER_BY_THEME` row). Before any patch to `semantics`, `made_up` was in `_THEME_PALETTES` and `PURPOSE_PALETTES` from the file alone, and `made_up_wall`, `made_up_floor` and `made_up_ceiling` resolved to the file's families with source `theme`. All six checks passed with no patch to a palette table or the recipe book. It met no wall outside that list.
16. **The test's new check is check 4, "its surfaces".** For each `[[surfaces]]` row of the file, `resolve("<theme>_<surface>")` has source `theme` and the row's family; a file with no rows fails it. The test is still a strict expected failure at check 1 (the list of themes, step 6).
17. **The setting is `EQ_S3D_THEMES`, as step 476 drafted it:** one or more folders separated by `os.pathsep`, read as well as the shipped folder, from the environment only (decision 2). The test's constant did not change.
18. **The file's fields, as the loader takes them:** `place` (required), `[colours.<role>]` with `rgb` and `words`, `colours_hold` and `tint` (the two keys this step added; decisions 3 and 13 say what they do), `[[surfaces]]` rows (`surface`, `family`, `params`), `[liquids]`. The fixture did not change: it leaves out `colours_hold` (so its colours hold in every zone) and `tint`.
19. **Still drafted.** `[liquids]` is taken and kept, and nothing reads it (step 4). `place` is read for the order of the tables and the recipe rows, but the list of themes is still the written-out one (step 6). A tint's own 7 recipe rows are still in the recipe file ([`design.md`](design.md#the-theme-file)).

## Follow-ups

None. What a theme file does not hold yet (Decision 19) is the work of phase 4d's steps 4 to 6, not an open item.

## Notes

- A new rule family needs a row in `STAGES` in `generators/rule_refs.py` (`tests/test_rule_refs.py` holds it). Task 2's `Owns` was widened to that one row for the family `themes`; each theme file's first line gives its "about" line.
- `origin/master` had no change under `rules/` or to `generators/rule_registry.py` after `bb11d627` when task 2 started (2026-12-23).
- Tasks 1 and 2 used the scratch folder `F:\Dev Projects\eq_s3d-scratch\s477\`, not the card's `s477-2`.
