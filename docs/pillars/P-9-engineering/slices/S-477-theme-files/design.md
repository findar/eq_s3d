# Design — S-477 One file per theme

Requirements: [`requirements.md`](requirements.md). Tasks: [`tasks.md`](tasks.md). Read against master `f64cee5a` (2026-12-22, step 476 opened) and the branch `agent/s476` (step 476's two tasks, not merged yet).

## Where the plan and the code differ

The plan's words for this step are in [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), step 3. The code wins where they differ:

1. **The tables can't simply leave.** The plan says the four palette tables leave `semantics.py`. Their names are read by [`generators/materials.py`](../../../../../generators/materials.py) (line 108), [`generators/material_zone.py`](../../../../../generators/material_zone.py) (lines 123 to 309), [`generators/theme_brief.py`](../../../../../generators/theme_brief.py) (lines 57 and 61), [`scripts/texture_gallery.py`](../../../../../scripts/texture_gallery.py) and six test files. Names stay importable during a split, so the values leave and the names stay: `semantics.py` builds the four tables from the loader when it loads.
2. **`_TINT_PALETTES` is not a theme's table.** It gives three elemental tints (`lava`, `ice`, `water`) the palette of one theme each (`lava_forge`, `ice_keep`, `sunken_ruin`), by naming the theme in code ([`generators/semantics.py`](../../../../../generators/semantics.py), line 1190). The plan's list of what a file holds has no place for it. The file gets a `tint` key: the tint that wears this theme's colours.
3. **Two of the tables differ by where the colours hold, not by what they are.** `_THEME_PALETTES` (8 themes) colours every zone; `_DISTRICT_PALETTES` (`war_city`, `warren`, `corrupted_sanctum`, `mine_delve`) colours multi-District zones only (`_apply_materials`, line 1197, reads the first; `_apply_district_materials`, line 3399, reads both through `PURPOSE_PALETTES`). The file gets a `colours_hold` key with the brief's own two values.
4. **Not every theme has recipe rows, and not every row keyed `theme` is a theme's.** [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json) has 81 rows. 21 are keyed by one of 8 themes' names (`fortress`, `temple`, `tomb`, `wizard_lair`, `sunken_ruin` have a wall, a floor and a ceiling; `ice_keep`, `lava_forge`, `cave` a wall and a floor). The four themes of point 3 have none. 7 rows are keyed by a tint and equal their theme's rows; 6 are keyed `dungeon` and `rock`, which are no theme; 47 are keyed by a `set`. Only the 21 move. So "every theme has every surface" (the plan's step 7) is not true of today's values, and this step does not make it true: that would change builds.
5. **The loader can't sit with the other rule loaders.** [`ai/schema.py`](../../../../../ai/schema.py) is in the `model` part, which may import no other part ([`scripts/parts.toml`](../../../../../scripts/parts.toml), `[parts.model]`), and step 6 makes it read the loader. So the loader is a new `model` module, `ai/themes.py` (planned), that imports nothing of ours: not `core.env` for the setting, not the recipe reader to check a family's name. But the rule editor finds a family only under `generators/` ([`generators/rule_registry.py`](../../../../../generators/rule_registry.py), line 187), and [`tests/test_rule_registry.py`](../../../../../tests/test_rule_registry.py) fails for a file under `rules/` that no family lists. So the editor's entry is a second, thin module, `generators/theme_rules.py` (planned), as [`generators/pack_rules.py`](../../../../../generators/pack_rules.py) is for `rules/packs.toml`.
6. **Roles the code doesn't read are not written.** The plan says ceiling, trim, accent, metal and light "may be listed for the brief". `brief.json`'s `colours` has a floor and a wall, and the tomb fixture must come out the same at step 8 ([step 469](../S-469-theme-brief/archive.md#decisions)). A theme's light is in [`rules/lights/districts.toml`](../../../../../rules/lights/districts.toml), with its own reader (the plan's step 5 leaves it there). So the loader takes those role names, and no shipped file lists one.
7. **The setting can't be read as packs' is.** `EQ_S3D_PACKS` is read with `core.env.env_value` (the environment, else `.env`; [`generators/builder.py`](../../../../../generators/builder.py), about line 683). A `model` module can't import `core`, so `EQ_S3D_THEMES` is read from the environment only. Task 1 records it as a Decision.
8. **The tables' order is not the list's.** `_THEME_PALETTES` lists `ice_keep` before `lava_forge`; `VALID_DUNGEON_THEMES` ([`ai/schema.py`](../../../../../ai/schema.py), line 39) has them the other way, and the four District themes come last in `PURPOSE_PALETTES` but second, third, seventh and eighth in the list. The loader gives themes in `place` order. Every reader found so far makes a set, looks a name up, or sorts; task 3 proves it for all of them ([below](#no-build-changes)).
9. **`rules/topology/themes.toml`, `rules/doors/themes.toml` and `rules/decor/themes.toml` are other things.** Each is a table keyed by theme with its own reader. The new folder is `rules/themes/`. Docs and code say "theme file" for a file in it only.

## The state of `rules/`

The phase asks the lead to check the other session's `rules/` format work before this step. Read on 2026-12-22 after `git fetch origin`: `origin/master` has nothing master lacks. The last 15 commits under `rules/` run from 2026-12-18 to 2026-12-21; the last ones that touch the format are `8c42de8b` (2026-12-20, a template and a stage for the stock zone list) and `8fc4e1bb` (2026-12-21, the stock catalogue leaves the rule editor). No reshaping is in flight.

What the format is today, and what it asks of a theme file:

- A rule file is TOML under `rules/<family folder>/`. Each kind is a **family**, declared as `RULE_FAMILY` beside its loader in a module under `generators/`, with the files it lists and a `check` that loads one from a staged copy.
- Each family whose files open in the built form has a **template**, `rules/_templates/<family>.toml`: every field its files use, with a type and one line of help; a number field says what its values mean (`marks`). [`tests/test_rule_templates.py`](../../../../../tests/test_rule_templates.py) holds the files to it.
- So `rules/themes/` needs a family (`themes`), a template (`rules/_templates/themes.toml`) and fields the template can describe. The colour and words shape and the `[[surfaces]]` list fit its types (`numbers`, `text`, `list`, `map`). A row's `params` is an open table whose keys depend on the family: task 2 finds how the template takes it, and if the built form can't, the family says its files are edited as text (`text_only`), as a topology rule set is.

If the other session's work lands before this step merges, the workers write the files again in the new format; they do not resolve the conflict line by line.

## The theme file

`rules/themes/<name>.toml`. The file's name is the theme's. The step 476 fixture (`tests/fixtures/themes/made_up.toml` on `agent/s476`) is the first example; this is the shape it drafted, with two keys added (`colours_hold`, `tint`).

| Field | Holds | Absent means | Read by |
|---|---|---|---|
| `place` | a whole number: the theme's place in the list of themes, low first | refused | step 6 |
| `[colours.<role>]` | `rgb` (three numbers, 0 to 255) and `words`, for `floor` and `wall`; the other role names of point 6 are taken too | no colours of its own | task 3 |
| `colours_hold` | `"every zone"` or `"multi-District zones"`, as `brief.json`'s `colours_hold` | `"every zone"` | task 3 |
| `tint` | an elemental tint (`lava`, `ice`, `water`) that wears these colours | none | task 3 |
| `[[surfaces]]` | a recipe row: `surface` (`floor`, `wall`, `ceiling`), `family`, `params` (optional) | no rows | task 4 |
| `[liquids]` | liquid kind to look name (the fixture's `water = "mana"`) | defaults | step 4 |

The shipped files' `place` is 10, 20, up to 120, in `VALID_DUNGEON_THEMES`' order, so a theme can be put between two. The fixture's is 1000.

The shape of `colours` mirrors `brief.json` ([`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md)): step 8 writes the brief from these files and the fixture must not change. The faded levels and the light are not in the file: the first are worked out from the colours, the second has its own rule file.

A `[[surfaces]]` row has no `theme` key: the file is the theme. Its `params` keep the JSON row's keys in the JSON's order, and each number keeps its kind (a whole number stays whole, `0.25` stays a decimal, `1.0` is never written `1`): a recipe's parameters reach the picture's cache key.

The tint's 7 recipe rows stay in the recipe file in this step. They are keyed by a tint, they equal their theme's rows today, and making the file's `tint` key give them too is a second change that step 4 can take with the liquids.

## The loader

`ai/themes.py`, in the `model` part ([`scripts/parts.toml`](../../../../../scripts/parts.toml) gets its line). It imports the standard library only. A sketch; task 1 may shape the names and records what it settles:

- `THEMES_DIR`: the shipped folder. `THEMES_SETTING = "EQ_S3D_THEMES"`: more folders, separated by `os.pathsep`, read as well as the shipped one, from the environment.
- `load_theme(path)`: one file to a frozen `Theme` (`name`, `place`, `colours`, `colours_hold`, `tint`, `surfaces`, `liquids`). It raises `ThemeError` (a `ValueError`) naming the file and the field: an unknown top-level key, a `place` that is not a whole number, a colour that is not three numbers 0 to 255, a role or surface or hold value it doesn't know, a row with no `family`.
- `load_themes(folders)`: every `*.toml` of the folders, ordered by `place` then name; two files of one name are refused, and so are two themes with one `tint`.
- `themes()`: `load_themes` of the shipped folder and the setting's, kept for the process.

The loader checks a row's shape, not its family's name or its parameters' names: those belong to the recipe reader (`parse_recipes` in [`generators/textures/recipes.py`](../../../../../generators/textures/recipes.py), about line 172), which checks them when it takes the rows (task 4), and the rule editor's `check` runs both.

## What reads the files

**The palettes (task 3).** In [`generators/semantics.py`](../../../../../generators/semantics.py) the four names become tables built from `themes()` when the module loads, in the tuple shape they have (`{theme: {role: ((r, g, b), words)}}`): `_THEME_PALETTES` from the themes that hold in every zone, `_DISTRICT_PALETTES` from the others, `_TINT_PALETTES` from each theme's `tint`, `PURPOSE_PALETTES` from the first two. `_apply_materials` and `_apply_district_materials` are not edited. A theme a setting's folder adds is in the tables too: that is wall 4 down.

**The recipe rows (task 4).** `load_recipes` in [`generators/textures/recipes.py`](../../../../../generators/textures/recipes.py) (about line 214), called with no path, adds each theme's `[[surfaces]]` rows to the document's `materials` as `{"theme": <name>, ...}` before `parse_recipes` checks them, so a bad family or parameter in a theme file is refused in the reader's own words. `RecipeBook.resolve` is not edited. The 21 rows are deleted from the JSON. [`generators/materials.py`](../../../../../generators/materials.py) reads the JSON itself (line 118), but only its `set` rows, which stay.

Both readers take the list when their module loads or on first call. That is why the "add one theme" test builds in a fresh process, and why a test of the loader calls `load_themes` with its own folders.

## The test and the probe (task 5)

`tests/test_add_theme.py` (on `agent/s476`) gets one more check in its driver, after "In the spec": for each `[[surfaces]]` row of the file, the recipe of the theme's material for that surface (`resolve` of `<theme>_<surface>`) has the row's family, and its `source` is `theme`, not `fallback` ([step 476 archive](../S-476-add-theme-test/archive.md#decisions), decision 3). The test keeps its strict expected-failure mark: it still stops at check 1 until step 6.

A probe in a scratch folder, as step 476's task 2 ran, shows what this step took down: with `EQ_S3D_THEMES` set and patches for walls 1, 2, 3 and 5 only, the colours check and the new surfaces check pass with no patch to a palette table or the recipe book.

Task 5 also settles, in this slice's archive, the setting's name and the file's shape as the code now has them, and changes the fixture and the test's constant if either moved.

## No build changes

No `Behaviour:` commit is expected or allowed for: the phase passes the corpus with no re-record. Three places could move bytes, and each has its proof before the commit:

1. **A value copied wrong** (tasks 2 and 3). Before the tables' values are deleted, a scratch script writes the four tables as text (`repr` of each table's items, in order); after, the same script; the two files are equal apart from order (point 8), and sorted they are equal.
2. **Order** (task 3). Each reader of the four names is listed in the commit body with what it does with the order. A reader that draws or names by position is a stop: report it, change nothing.
3. **A number's kind or a row's order** (task 4). A scratch script writes `resolve(name)` for every material name in [`tests/fixtures/material_snapshot.json`](../../../../../tests/fixtures/material_snapshot.json) and for every `<race>_<key>_<surface>` over the races, the 12 themes and 3 tints, before and after; the two files are equal.

Over all of it: `python scripts/heavy.py run -- python scripts/equiv.py check --fast` before each commit, `python scripts/material_snapshot.py --check`, and `tests/test_theme_brief.py` (the tomb brief, value for value). If one fails and the cause is not a slip in the move, the task stops and reports ([`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture").

**The texture sheet rule is not triggered.** No new kind of texture part is added: the rows move, and [`styles/texture_sheet.json`](../../../../../styles/texture_sheet.json) is not edited.

## Running the tasks

One step branch, `agent/s477`, which the lead makes from master **after `agent/s476` is merged** (tasks 1 and 5 use its fixture and test). Tasks 1 and 2 are committed on it, in that order. Tasks 3 and 4 own different files and run side by side, each on its own branch from the step branch (`agent/s477pal`, `agent/s477rows`), merged into the step branch. Task 5 is committed on the step branch. The lead merges the step branch into master once, and the batch runs the gate and full tiers.
