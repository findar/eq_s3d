# Design — S-481 A default for a theme with no row

Requirements: [`requirements.md`](requirements.md). Tasks: [`tasks.md`](tasks.md). Read against master `d370094f` (2026-12-23, phase 4d at its stop point after step 4). Line numbers are that day's.

## The tables keyed by theme

Every table under `rules/` that has a row for each theme, with each reader and what it does today for a theme with no row. Found with `grep -rE` for the 12 names over `rules/`, then each hit's reader read.

| # | Table | Rows today | Readers | A theme with no row today | This step |
|---|---|---|---|---|---|
| 1 | [`rules/rooms/purposes.toml`](../../../../../rules/rooms/purposes.toml) `[purposes.<theme>]` | 12 of 12 | `parse_purposes` and `Purposes.kind_types` in [`generators/purposes.py`](../../../../../generators/purposes.py) (lines 79, 57); `_purpose_tables`, `ARCHETYPES`, `_THEME_KIND_TYPES` and `kind_types` in [`generators/semantics.py`](../../../../../generators/semantics.py) (lines 211, 236, 259, 263), read plainly when the module loads | **stops the build**: `parse_purposes` refuses the file for every theme of `VALID_DUNGEON_THEMES` with no table (wall 2), and `kind_types` would raise `KeyError`. `ARCHETYPES.get(name, ARCHETYPES[DEFAULT_ARCHETYPE])` at three places (lines 267, 925, 3227) gives the fortress's Archetype, whose `name` is `fortress`, so the spec's theme becomes `fortress` with no error (wall 3) | tasks 1 and 2 |
| 2 | [`rules/topology/themes.toml`](../../../../../rules/topology/themes.toml), a theme's entry | 12 of 12, and `default` | `load_theme_map` and `ThemeMap.entry_for` in [`generators/topology/ruleset.py`](../../../../../generators/topology/ruleset.py) (lines 1185, 322); through it `generators/layout_engine.py`, `gallery_tunnel` in [`generators/transitions.py`](../../../../../generators/transitions.py) (line 532) and [`generators/rule_refs.py`](../../../../../generators/rule_refs.py) | takes `default` (`base = "classic_eq"`, no layers, hall 1.0, adjoin 0). The file is refused without a `default` | none: it has its default |
| 3 | the same file, `[races]` (a race's home theme) | 10 races | `ThemeMap.home_theme`; `ai.expand.built_theme`; `geometry._digging_races` | keyed by race, not by theme: a theme no race calls home is nobody's home | none |
| 4 | [`rules/doors/themes.toml`](../../../../../rules/doors/themes.toml) `[doorways]` | 12 of 12, and `default` | `load_doorways` and `doorway_material` in `generators/transitions.py` (lines 934, 965) | takes `default`'s list. The file is refused without one | none: it has its default |
| 5 | the same file, `[themes]` (stock zones, kin, open) | 12 of 12 | `load_door_themes` in [`generators/doors.py`](../../../../../generators/doors.py) (line 37), the rule editor's check only | read by no build since asset packs: nothing to take | none |
| 6 | [`rules/rooms/scales.toml`](../../../../../rules/rooms/scales.toml) `[themes.<theme>]` | 12 of 12; the file has a `[default]` Layer | `RoomScales.layers_for` in [`generators/room_scales.py`](../../../../../generators/room_scales.py) (line 91) | skipped: the room keeps the `[default]` Layer and its race's, kind's and type's | none: `[default]` is its default |
| 7 | [`rules/decor/rooms.toml`](../../../../../rules/decor/rooms.toml) `[weights.themes.<theme>]` | 10 of 12 (`tomb` and `cave` take a decor layer instead); the file has `[weights.default]` | `DecorRules.layers_for` in [`generators/decor/rules.py`](../../../../../generators/decor/rules.py) (line 251) | skipped: the room keeps `[weights.default]` and the other Layers | none |
| 8 | [`rules/decor/themes.toml`](../../../../../rules/decor/themes.toml), a theme's decor layers | 2 of 12 (`tomb`, `cave`) | `load_decor_themes` and `layers_for` in `generators/decor/rules.py` (lines 1067, 1106) | takes no layer of its own, as 10 shipped themes do | none |
| 9 | [`rules/decor/sets.toml`](../../../../../rules/decor/sets.toml) `[themes]` | 0 of 12 | `SetRules.sets_for` in `generators/decor/rules.py` (line 178) | takes its race's and zone type's Sets and the neutral Set, as every shipped theme does | none |
| 10 | [`rules/lights/districts.toml`](../../../../../rules/lights/districts.toml) `[purpose]` | 12 of 12 | `PURPOSE_LIGHTS`, `_lean_to_purpose` and `purpose_light` in `generators/semantics.py` (lines 3100, 3129, 3124); `light` in [`generators/theme_brief.py`](../../../../../generators/theme_brief.py) (line 72) | a build: the room keeps its Room_Type's own light. The brief: `light` gives no lights. `purpose_light` itself raises `KeyError`; a test alone calls it without asking first | none |

Five more files name a theme in a condition, not in a row: `themes = [...]` on a line of [`rules/rooms/layouts.toml`](../../../../../rules/rooms/layouts.toml), `implied_by.themes` in [`rules/tags/tags.toml`](../../../../../rules/tags/tags.toml), `when = { theme = ... }` in [`rules/materials/materials.toml`](../../../../../rules/materials/materials.toml), in `[[purpose]]` and `[[when]]` entries and in topology rules. A theme no condition names meets none of them, which is what a condition means. They need no default. [`rules/zones/stock_zones.toml`](../../../../../rules/zones/stock_zones.toml) describes stock zones and is read by no build.

## Where the plan and the code differ

The plan's words for this step are in [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), step 5. The code wins where they differ:

1. **One table needs work, not six.** The plan says each of doors, topology, decor rooms, lights, room purposes and scales "gets a default row". Topology and the doorways have one. Scales and decor have a default Layer and skip a theme with none. The lights skip. Only the purposes file stops a build ([step 476 archive](../S-476-add-theme-test/archive.md#decisions), decisions 9 to 14, read again against today's code).
2. **A default row where a table skips would be a new value.** A `default` light would give every theme with no row the same hue, where today each room keeps its own. No build asks for it. This step writes none; the check says what "no row" means for each table instead.
3. **A `[purposes.default]` table would change shipped builds.** `ARCHETYPES` takes every table under `[purposes]` as a Purpose. `PURPOSES` in [`generators/districts.py`](../../../../../generators/districts.py) (line 652) is `sorted(ARCHETYPES)`, the pool a District's Purpose is drawn from; `dais_odds` in `generators/room_layouts.py` (line 1538) takes a mean over `list(ARCHETYPES)`. A table named `default` among the themes would be drawn as a Purpose. So the default is not a row of that map.
4. **The default is already read by shipped builds, by name.** A zone with no theme and an element, and a District whose Purpose is unknown, are built as a fortress today, and the spec says `fortress`. That must not change. So the default has to be a theme that exists, and the file names it: `default = "fortress"`. The plan's "a default that no shipped theme reads changes no build" holds for the new path only: a theme with a file and no table.
5. **The default must keep the theme's own name** ([step 476 archive](../S-476-add-theme-test/archive.md#decisions), decision 6). The fallback at lines 267, 925 and 3227 hands out the fortress's Archetype with the fortress's name. For a theme that has a file, the Archetype is a copy under the theme's name.
6. **Two readers, and the second is built at import.** `parse_purposes` checks the file in full; `ARCHETYPES` reads it plainly when `semantics` loads. Both must give the default, and the second must do so before `generators.districts` builds `COMPATIBLE` ([step 478 archive](../S-478-theme-flags/archive.md#decisions), decision 22).
7. **The lights' `KeyError` no longer reaches the brief.** The step 476 archive's decision 12 says the brief of a theme with no light stops in `purpose_light`. `light` in `generators/theme_brief.py` now asks `theme not in semantics.PURPOSE_LIGHTS` first and gives no lights. Nothing to do.
8. **`_THEME_KIND_TYPES` may have no reader.** `git grep _THEME_KIND_TYPES` finds its one line. Task 2 checks; if nothing reads it, it is left as it is and the archive says so.
9. **The plan's "a check lists the themes that lean on a default" has no home yet.** It goes beside the rule editor's check of theme files, [`generators/theme_rules.py`](../../../../../generators/theme_rules.py), with a short script to print it.
10. **Four files this step edits are not in the phase's held list** ([`requirements.md`](requirements.md#held-files)).

## The default in the purposes file

One new top-level key in `rules/rooms/purposes.toml`:

```toml
# The theme a zone with no theme is built as, and whose room types a theme with no table
# below takes (under its own name).
default = "fortress"
```

It follows the files that have a default already: `default = { base = "classic_eq" }` in the topology theme map and `default = [...]` in `[doorways]` are a `default` key beside the themes' rows. Here the value is a theme's name, not a table of its own, for points 3 and 4 above: the default must be one of the Purposes, and a second copy of the fortress's table could drift from the first.

TOML takes a top-level key only before the first table header, so the line stands above `[purposes.fortress]`.

`parse_purposes` takes it:

- `default` is optional. It must be a string that names a table of `[purposes]`; anything else is refused as `default`.
- With a default, a theme of `VALID_DUNGEON_THEMES` with no table is not refused. With none, it is refused as today, with today's words. The tests' own data (`_base` in [`tests/test_room_purposes.py`](../../../../../tests/test_room_purposes.py)) names no default, so every test there stands as written.
- `Purposes` gains `default` (the name, or `""`) and a way to ask for a theme's table: its own, else the default's with the theme's name. `kind_types` asks that way, where it indexes `self.themes[theme]` today. It does not go by a list of themes, so a theme a setting's folder adds needs nothing more here, before or after step 6.
- `Purposes.themes` stays the file's own tables, 12 for the shipped file. [`tests/test_room_purposes.py`](../../../../../tests/test_room_purposes.py) (line 27) holds it to that.
- A `[[purpose]]` entry that names the default theme in its `when` does not hold for a theme leaning on it: the room's facts carry the theme's own name.

The template, [`rules/_templates/purposes.toml`](../../../../../rules/_templates/purposes.toml), gains `default` in the top level's `keys` and a field of its own (`type = "text"`, `kind = "theme"`), and the help of `purposes` no longer says every theme needs an entry.

## What reads it

`generators/semantics.py`, when it loads:

- `_purpose_tables` keeps its plain read. `DEFAULT_ARCHETYPE` is the file's `default` when that names a table, else the first table's name. It never raises at import; the full check is `parse_purposes`'s. The name `DEFAULT_ARCHETYPE` stays: `generators/room_layouts.py` imports it.
- `ARCHETYPES` is built from the file's tables as today, in the file's order. Then each theme of `ai.themes.themes()` (already imported as `_theme_files`) that has no table is added after them, in `place` order: the default's Archetype with `name` set to the theme's.
- `_THEME_KIND_TYPES` gains the same names with the default's map, if anything reads it (point 8).
- The three fallbacks (`ARCHETYPES.get(name, ARCHETYPES[DEFAULT_ARCHETYPE])`) are not edited: a name that is no theme at all still becomes the default, by name, as today.

For the 12 shipped themes nothing is added, so `ARCHETYPES` is the same dict in the same order.

### Import order

`generators.districts` builds `COMPATIBLE`, `CONTRASTS` and `PURPOSES` from `semantics.ARCHETYPES` when it loads, and leaves out a pair with an end that has no Archetype ([step 478 archive](../S-478-theme-flags/archive.md#decisions), decisions 15 and 22). So the added Archetypes are made in `semantics`'s own module body, not by a later call. `districts` imports `semantics`, so whichever loads first, `ARCHETYPES` is whole before `_table` runs. `semantics` already imports `ai.themes` at its top, and `ai/__init__.py` imports `ai.schema` only ([step 477 archive](../S-477-theme-files/archive.md#decisions), decision 12), so no new import is needed. Task 2 shows it: with `EQ_S3D_THEMES` naming the fixture's folder, `import generators.districts` first and `import generators.semantics` first both give `COMPATIBLE["fortress"]` holding `made_up`.

## The check

`generators/theme_rules.py` gains one table and one function:

- the tables of [the list above](#the-tables-keyed-by-theme) that a build reads (rows 1, 2, 4, 6, 7, 8, 9 and 10), each with its file, where its rows are, and what a theme with no row takes, in a few words;
- `leaning(names=None)`: for each of those tables, the themes (of `ai.themes.themes()`, or the names given) with no row. It reads the rule files plainly with `tomllib`, so it imports no reader and works on a file a reader would refuse.

`scripts/theme_defaults.py` (planned) prints it, one table a line: what no row means, then the themes that lean on it, or "none". It exits 0: it lists, it does not refuse. A setting's folder is read like any other, so `EQ_S3D_THEMES` set to the fixture's folder lists `made_up` under every table.

A test in [`tests/test_theme_files.py`](../../../../../tests/test_theme_files.py) pins the shipped answer:

| Table | Shipped themes that lean on it |
|---|---|
| purposes; the topology theme map; `[doorways]`; scales `[themes]`; lights `[purpose]` | none |
| decor `[weights.themes]` | `tomb`, `cave` |
| decor layers | the 10 that are not `tomb` or `cave` |
| decor `[themes]` Sets | all 12 |

So a shipped theme that loses its purposes table, and would be built with the fortress's rooms, fails a test by name.

## The probe

`tests/test_add_theme.py` is a strict expected failure until step 6 and stays one: its check 1 is the list of themes. It is not edited.

A probe in the scratch folder, as steps 477 and 478 ran, shows what this step took down. It runs the driver's six checks in a process of its own with `EQ_S3D_THEMES` naming a folder that holds the fixture, and one patch: the name appended to `VALID_DUNGEON_THEMES` right after `import ai.schema` (wall 1). With no patch to `parse_purposes`, `ARCHETYPES` or the pair tables, all six pass: the spec's theme is `made_up`, its rooms take the default's room types, `COMPATIBLE["fortress"]` holds it. A wall it meets that is not in the step 476 archive's list is a finding for the lead.

It also runs `plan_to_spec` and one build for a graph plan of 24 rooms with Districts, with the made-up theme allowed as a District's Purpose: once the theme has an Archetype it is in `districts.PURPOSES` and can be drawn. Step 476's probe built no districted zone ([step 476 archive](../S-476-add-theme-test/archive.md#notes)).

## No build changes

No `Behaviour:` commit is expected or allowed for. One scratch script, `tables.py`, written by task 1 before any file is edited (`before.txt`), writes as text:

| Name | Proof |
|---|---|
| `semantics.ARCHETYPES` | `==`, and `list(ARCHETYPES)` equal (the keys' order) |
| `semantics.DEFAULT_ARCHETYPE` | the same string |
| `semantics._THEME_KIND_TYPES` | `==` |
| `semantics.kind_types` | equal over the 12 themes, no theme and a name that is no theme, by no race and the 10 races, by no element and the 3 |
| `load_purposes()` | `themes` equal as a dict and in order; the number of entries; `kind_types` over the same grid |
| `districts.PURPOSES`, `COMPATIBLE`, `CONTRASTS` | `==`, and the keys' order |
| `room_layouts.dais_odds` | the same `repr` for each room kind, by the 12 themes and no theme, and with `any_theme` |
| `theme_rules.leaning()` | task 3 onward: the shipped answer above |

Each task that edits a reader runs it after its edit and puts the last line of the comparison in its commit body.

Over all of it: `python scripts/heavy.py run -- python scripts/equiv.py check --fast` before each `Move:` commit, with no re-record. If it fails and the cause is not a slip in the move, the task stops and reports ([`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture").

**The texture sheet rule is not triggered.** No new kind of texture part is added.

## Risks

1. **A default that becomes a Purpose** (point 3). If the default were read as a row of `[purposes]`, `sorted(ARCHETYPES)` gains a name and every District draw's pool changes. The design avoids it; `tables.py`'s `list(ARCHETYPES)` and `PURPOSES` lines are the guard.
2. **The order of `ARCHETYPES`.** Added themes go after the file's tables. A reader that goes by position: `dais_odds` sums over `list(ARCHETYPES)` (a float sum, so order can move its last digit); `PURPOSES` and the pair tables sort. For shipped themes the order is the file's, as today.
3. **A setting's theme joins the District draw.** With `EQ_S3D_THEMES` set, the added theme is in `PURPOSES` and `COMPATIBLE`, so a District may be drawn as it, in that process only. Until step 6 it is not in `VALID_DUNGEON_THEMES`, so a plan that names it is still blanked. The probe builds one such zone.
4. **A top-level key after a table header** is read as that table's key. `default` must stand above `[purposes.fortress]`; `parse_purposes` would then refuse `[purposes.cave]` (or the last table) for an unknown key, which is how a slip shows.
5. **The rule editor's form.** The purposes form is built from the template; a top-level text field beside two maps is new for this family. `tests/test_rule_forms.py`, `tests/test_rule_templates.py`, `tests/test_rule_schema.py` and `tests/test_rule_registry.py` hold it.
6. **Names tests patch.** No test patches `ARCHETYPES`, `DEFAULT_ARCHETYPE`, `_PURPOSES`, `purposes` or `kind_types` (`git grep "monkeypatch.setattr"` over `tests/`, 2026-12-23). `semantics.purposes()` keeps its answer for the process, and `ai.themes.themes()` does too: a test of the new path calls `parse_purposes` with its own data, or a helper with names given, not the kept ones ([`docs/LESSONS.md`](../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code").
7. **Tests that hold the tables to the list.** `set(VALID_DUNGEON_THEMES) == set(semantics.ARCHETYPES)` ([`tests/test_district_plan.py`](../../../../../tests/test_district_plan.py), line 21), `set(PURPOSES) == set(ARCHETYPES)` and `set(PURPOSE_PALETTES) == set(ARCHETYPES)` ([`tests/test_district_purposes.py`](../../../../../tests/test_district_purposes.py), lines 40 and 73), `set(PURPOSE_LIGHTS) == set(PURPOSES)` ([`tests/test_district_light.py`](../../../../../tests/test_district_light.py), line 20), `set(LADDER_WOOD) == set(ARCHETYPES)` ([`tests/test_ladder_model.py`](../../../../../tests/test_ladder_model.py), line 132) and `set(p.themes) == set(VALID_DUNGEON_THEMES)` (`tests/test_room_purposes.py`, line 27) all hold for the shipped themes and are not edited. One that fails means a name leaked.

## Left to steps 6, 7 and 8

- **Step 6:** `VALID_DUNGEON_THEMES` from the folder; the copies of it (`_WHEN_TEXT` in `generators/topology/ruleset.py`, line 89; the rule editor's names in [`generators/rule_registry.py`](../../../../../generators/rule_registry.py), line 246; the `[purposes.<name>]`, `[themes.<name>]` and theme-map name checks that refuse a name not in the list); the web page's list; the test's mark.
- **Step 7:** the part check for a theme's name in quotes under `generators/`. After this step `git grep -nE` for the 12 names in quotes over `generators/` still finds, and step 7 must rule on: the style profile `"cave"` in `generators/layout.py` (lines 203, 209, 242); the room type `"warren"` in `generators/semantics.py` (lines 97, 1779); example text in error messages (`generators/decor/rules.py` line 1086, [`generators/materials.py`](../../../../../generators/materials.py) line 217, `generators/topology/ruleset.py` lines 1198 and 1213); a word test in `generators/textures/factory.py` (line 372); docstrings and comments. Under `ai/`: the list itself, and the word maps to room types in [`ai/edits.py`](../../../../../ai/edits.py) (lines 146, 151).
- **Step 8:** the brief reads the theme files. A theme with no light already gets a brief with no lights (point 7).

## Running the tasks

One step branch, `agent/s481`, which the lead makes from master. Tasks 1 to 4 are committed on it in order, one `Move:` commit each (task 4 commits the archive only). The lead merges the step branch into master once, and the batch runs the gate and full tiers. The scratch folder is `F:\Dev Projects\eq_s3d-scratch\s481\`; task 4 deletes it.
