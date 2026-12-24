# Design — S-484 The list of themes comes from the theme files

Requirements: [`requirements.md`](requirements.md). Tasks: [`tasks.md`](tasks.md). Read against master `0fe883c3` (2026-12-23, phase 4d between its steps 5 and 6). Line numbers are that day's.

## The source of the list

One list, one place. In [`ai/schema.py`](../../../../../ai/schema.py) the 12 written names (lines 39 to 43) become:

```python
from ai.themes import themes as _theme_files

VALID_DUNGEON_THEMES = [t.name for t in _theme_files()]
```

- **The source** is `ai.themes.themes()`: every `*.toml` of the shipped folder `rules/themes/`, then of each folder the setting `EQ_S3D_THEMES` names, sorted by `place` then by name ([`ai/themes.py`](../../../../../ai/themes.py), `load_themes`, line 357). The loader refuses two files of one name, so the list has no name twice.
- **The order is each file's `place`.** The 12 shipped files hold 10, 20, ... 120 in the written list's order ([step 477 archive](../S-477-theme-files/archive.md#decisions), decision 6), so the built list is the written one: read today, `[t.name for t in themes()] == VALID_DUNGEON_THEMES` is true. A theme a folder adds sits where its `place` puts it: the fixture's `place = 1000` makes it last. Two themes with one `place` go by name.
- **The name and the kind stay.** `VALID_DUNGEON_THEMES` stays importable from `ai.schema`, and stays a `list`: [`tests/test_server.py`](../../../../../tests/test_server.py) (line 951) adds it to another list, and the server's listing sends it as it is.
- **It is taken once.** `themes()` keeps its answer for the process, and the list is built when `ai/schema.py` loads. Every reader in a process sees the same list.
- **The comment above it** (lines 36 to 38) says the archetypes mirror `semantics.ARCHETYPES`; it is rewritten to say where the list comes from.

### Import order

`ai/themes.py` imports the standard library only, and is in the `model` part beside `ai.schema` ([`scripts/parts.toml`](../../../../../scripts/parts.toml), line 119), so the new import adds no edge the part check refuses. `ai/__init__.py` imports `ai.schema` only ([step 477 archive](../S-477-theme-files/archive.md#decisions), decision 12). Read today, `import ai.schema` loads `ai`, `ai.schema`, `generators` and `generators.zone_types`, and nothing else of ours; this step adds `ai.themes` to that and nothing more. No cycle: `ai.themes` imports nothing of ours.

Every module that copies the list imports `ai.schema` first, so the list is whole before any copy is made, whichever module a process loads first. That is what the step 476, 477, 478 and 481 probes patched by hand: the name appended right after `import ai.schema` ([step 476 archive](../S-476-add-theme-test/archive.md#decisions), decision 4).

## Who reads the list

Found with `git grep -n VALID_DUNGEON_THEMES`. None is edited: each gets the built list through its own import.

| Reader | Lines | What it does with the list | With a setting's theme |
|---|---|---|---|
| `ZonePlan.validate`, `district_plan` in `ai/schema.py` | 479, 254 | blanks a `dungeon_theme`, or a District's Purpose, that is not in it | the plan keeps the name |
| `parse_purposes` in [`generators/purposes.py`](../../../../../generators/purposes.py) | 120, 153 | refuses a `[purposes.<name>]` table whose name is not in it; with no `default`, refuses a missing table | the theme may have a table of its own; with the shipped `default` it needs none |
| the scales' check in [`generators/room_scales.py`](../../../../../generators/room_scales.py) | 320 | the names a `[themes.<name>]` Layer may have | the theme may have a Layer |
| [`generators/decor/rules.py`](../../../../../generators/decor/rules.py) | 610, 642, 1099 | the names of `[weights.themes]`, of the Sets' `[themes]` and of a theme's decor layers | the theme may have a row in each |
| `load_door_themes` in [`generators/doors.py`](../../../../../generators/doors.py) | 53, 61 | refuses an unknown theme and an unknown `kin` | the theme may be named (no build reads this table) |
| [`generators/topology/ruleset.py`](../../../../../generators/topology/ruleset.py) | 89, 1192, 1203 | `_WHEN_TEXT["theme"]`, a tuple made at import: the names a rule's `when` may test; the theme map's entry names; a race's home theme | a rule may test the theme, and the map may hold its entry |
| `parse_tags` in [`generators/tags.py`](../../../../../generators/tags.py) | 153 | the names `implied_by.themes` may hold | a tag may be implied by the theme |
| `core_names` in [`generators/rule_registry.py`](../../../../../generators/rule_registry.py) | 246 | the rule editor's `theme` names; [`generators/rule_refs.py`](../../../../../generators/rule_refs.py) (line 67) takes its keys at import | the editor offers the theme |
| [`generators/rule_schema.py`](../../../../../generators/rule_schema.py) | 391, 429 | the editor's pick lists | the forms offer the theme |
| [`main.py`](../../../../../main.py) | 164, 575 | a District Purpose's check; `--dungeon-theme`'s `choices` and help | the command line takes the theme |
| [`server/app.py`](../../../../../server/app.py) | 604, 856, 864 | the controls' check (`_CONTENT_CONTROLS`); `/api/controls`: the Theme list and each name's plain words | the page offers the theme |
| `scripts/material_snapshot.py`, `scripts/quality_sweep.py`, `scripts/texture_gallery.py` | 39; 70, 72, 225; 167 | sweep every theme; a membership test | the sweeps take the theme in |
| 17 files under `tests/` | | below | below |

Three readers of the theme files go by `ai.themes.themes()` already and not by the list: `generators/theme_rules.py` (`leaning`, line 153), `generators/textures/recipes.py` (line 247) and `generators/geometry.py` (`_digging_races`, line 264).

**No production draw picks from this list by position.** The plan says the list's order is part of a build's bytes wherever a draw picks by position. Read today, every read under `ai/`, `generators/`, `server/` and `main.py` is a membership test, a pick list or a message. The draws that pick a Purpose go by `sorted(ARCHETYPES)` ([`generators/districts.py`](../../../../../generators/districts.py), `PURPOSES`), which sorts by name. Task 1 lists each read in its commit body and says so, or reports the one that draws. The order is still held, by `place`, and a test pins the shipped order.

### What `EQ_S3D_THEMES` does to each reader

The setting is read once a process, from the environment, when `themes()` is first called: now when `ai/schema.py` loads. Unset, every reader sees the 12 shipped themes. Set, every reader in that process sees the folder's themes too, at their places. Nothing reads it again: a process that changes the environment after `import ai.schema` changes nothing. A folder that is not there, or a file the loader refuses, now stops `import ai.schema` with a `ThemeError` that names the file and the field; before this step the same error came when `generators.semantics` loaded, which every build loads.

With the setting set, a folder's theme also has an Archetype and may be drawn as a District's Purpose ([step 481 archive](../S-481-theme-defaults/archive.md#notes)). No shipped build and no test but the "add one theme" test sets it.

## The web page and the Pages build

The plan says "the web page's list comes from the same source". It already does:

- The page hard-codes no theme. [`web/index.html`](../../../../../web/index.html) (line 201) holds only the blank option; `refreshControls` in [`web/src/main.ts`](../../../../../web/src/main.ts) (line 1214) fills the list from `/api/controls`, in the order sent, with each name in the plain words the listing sends.
- `/api/controls` ([`server/app.py`](../../../../../server/app.py), line 864) sends `list(schema.VALID_DUNGEON_THEMES)`.
- **The Pages build has no server and no list of its own.** [`scripts/build_pages.py`](../../../../../scripts/build_pages.py) zips this repository's Python and data (`PY_DIRS`, line 36, names `ai`, `generators`, `server` and `rules`; only `__pycache__`, `generated` and compiled files are skipped) and the page runs `server.app` under Pyodide, which answers `/api/controls` there. So the Pages list is the theme files in the bundle. The setting is never set in the browser, so it is the shipped themes.

So no web file is edited, and the frontend is not rebuilt. What this step adds is the proof, as tests and not a look: the listing's themes are the shipped files' names by `place`, every listed name has plain words, and every `rules/themes/*.toml` passes the bundle's own skip rule under a folder `PY_DIRS` names.

If `/api/controls` can't be read, the page shows the blank option only, as today.

## Written copies

| Copy | Today | This step |
|---|---|---|
| `VALID_DUNGEON_THEMES`, [`ai/schema.py`](../../../../../ai/schema.py) 39 to 43 | the 12 names | goes: built from the files (task 1) |
| `THEMES`, [`scripts/rule_feature_survey.py`](../../../../../scripts/rule_feature_survey.py) 59 | the 12 names, the list's order | goes: `tuple(VALID_DUNGEON_THEMES)`. The name `THEMES` stays: [`tests/test_graph_tags.py`](../../../../../tests/test_graph_tags.py) (line 666) imports it (task 2) |
| `ARCHETYPES`, [`scripts/sweep_themed_navigability.py`](../../../../../scripts/sweep_themed_navigability.py) 81 | the 12 names, the list's order | goes: `list(VALID_DUNGEON_THEMES)`. `BUILT` (line 88) is drawn from by position (`rng.choice`, line 326), so the order must be today's, and for the shipped themes it is (task 2) |
| `THEMES`, [`scripts/grid_score.py`](../../../../../scripts/grid_score.py) 80 | the 12 names in **another** order (`warren` 11th) | **stays.** It is the default of `--themes` and the order of the sweep's jobs and of its table; its recorded tables are in that order. `--themes` takes any name, so a new theme can be swept by asking |
| `_SHIPPED`, [`tests/test_theme_files.py`](../../../../../tests/test_theme_files.py) 407 | the 12 names | **stays, on purpose.** It is the one written pin of the shipped themes and their order: with the list built from the files, a test that compares the list with the files proves nothing, and a shipped file whose `place` moves must fail a test by name |
| `"values": VALID_DUNGEON_THEMES` in tests (`tests/test_server.py` 908, `tests/test_rule_schema.py` 57, 73) | compare a reader with the list | stay: they hold each reader to the list |
| Comments: [`rules/decor/themes.toml`](../../../../../rules/decor/themes.toml) 8, [`rules/doors/themes.toml`](../../../../../rules/doors/themes.toml) 13, [`rules/topology/themes.toml`](../../../../../rules/topology/themes.toml) 15, `web/index.html` 196, [`web/src/api.ts`](../../../../../web/src/api.ts) 30 | "the dungeon themes (`ai/schema.py` `VALID_DUNGEON_THEMES`)" | **stay.** Each is still true: the name is still the list and still in that file. Another session has been changing `rules/`, and a web edit means a frontend rebuild; neither is worth a comment |

### Tests that name the list

17 files under `tests/` name it. Each is one of four kinds, and none needs an edit for the shipped themes:

- **Sweeps and samples** over the list (`tests/strategies.py`, `test_cave_profile.py`, `test_decor_layers.py`, `test_sqlexport.py`, `test_properties_layout.py`, `test_graph_layout_controls.py`): same list, same cases, same order.
- **A reader held to the list** (`test_server.py`, `test_rule_schema.py`, `test_planner.py`, `test_transition_rules.py`, `test_hall_length.py`, `test_cave_purpose.py`): hold with or without the setting.
- **A table held equal to the list** (`set(p.themes) == set(VALID_DUNGEON_THEMES)` in `test_room_purposes.py` line 27; `set(VALID_DUNGEON_THEMES) == set(ARCHETYPES)` in `test_district_plan.py` line 21; `test_theme_texture_survey.py` line 25; and, by way of `ARCHETYPES`, `set(PURPOSE_LIGHTS) == set(PURPOSES)` in `test_district_light.py`): true for the shipped themes, false in a process where the setting adds a theme with no row. They are right about the shipped files and stay as written.
- **The list held to the files** (`test_theme_files.py` lines 291 to 298, whose docstring says step 6 turns it round): rewritten by task 1 to hold the shipped files to `_SHIPPED`, and the list to the files.

So the suite is the shipped themes' suite, and a setting left in the caller's environment would fail the third kind for no fault of the code. [`tests/conftest.py`](../../../../../tests/conftest.py) drops `EQ_S3D_THEMES` from the environment at its top, before anything of ours loads (task 3). The tests that need it set it themselves: `test_theme_files.py` with `monkeypatch`, the "add one theme" test and the new fresh-process test in their child's environment.

## The mark

`tests/test_add_theme.py` is `xfail(strict=True)` and `slow`. The moment the list is built from the files it passes, and a strict mark turns a pass into a failure. The quick tier would not see it (`slow`), but the full run would be red between two commits. So the mark comes off **in the same commit** that builds the list (task 1), not in a task of its own.

Task 1 takes off the mark and rewrites the two docstring sentences that say it is an expected failure. The driver and its six checks are not edited: the test is the contract, and it passes as it was written. The proof that the theme builds from its file alone is the test itself, run with no patch: `1 passed`, and `git grep -n made_up -- "*.py" "*.toml" "*.json" "*.ts" ":!tests"` finds no line outside `tests/`.

## The new tests

`tests/test_theme_list.py` (new, task 3), none marked slow, none builds a zone:

1. **The list is the files.** `VALID_DUNGEON_THEMES` is a `list` equal to `[t.name for t in ai.themes.themes()]`, and no shipped theme's name stands in quotes in the text of `ai/schema.py` (the names taken from the folder, so the test names none).
2. **The page's list.** `/api/controls`'s `dungeon_theme.values` is `[t.name for t in load_themes([THEMES_DIR])]`, in that order, and `words` holds each. `--dungeon-theme`'s `choices` in `main.py` is `""` and then the same.
3. **The Pages bundle.** Every `rules/themes/*.toml` is under a folder `scripts.build_pages.PY_DIRS` names and passes its `SKIP_DIRS` and `SKIP_SUFFIXES` rule. The bundle is not built.
4. **Every reader, in a fresh process.** With `EQ_S3D_THEMES` naming a folder that holds a copy of the fixture, one child process imports and prints: the list (the fixture last); `_WHEN_TEXT["theme"]`; `core_names()["theme"]`; the rule editor's pick lists; the server's listing and the plain words; `main`'s choices; and that each of the six rule-file checks takes the shipped file's data with one row added under the fixture's name (a purposes table, a scales Layer, a decor weight, a theme-map entry, a doors row, a tag's `implied_by.themes`). The process is a new one for the reason the "add one theme" test's is: modules take the list when they load ([`docs/LESSONS.md`](../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code"). It imports and parses; it builds nothing.

## No build changes

No `Behaviour:` commit is expected or allowed for. One scratch script, `lists.py`, written by task 1 before any file is edited (`before.txt`), writes as text, in order:

| Name | Proof |
|---|---|
| `ai.schema.VALID_DUNGEON_THEMES` | the same list, the same order, `type` `list` |
| `ruleset._WHEN_TEXT["theme"]`, `rule_registry.core_names()["theme"]`, `rule_refs.BUILT_IN` (sorted) | the same |
| the pick lists of `rule_schema` (the two at lines 391 and 429) | the same |
| `/api/controls`'s `dungeon_theme` and the `words` of each theme | the same |
| `main`'s `--dungeon-theme` choices | the same |
| `load_purposes().themes`, `semantics.ARCHETYPES`, `districts.PURPOSES` (keys and order) | the same |
| `rule_feature_survey.THEMES`, `sweep_themed_navigability.ARCHETYPES` and `BUILT` | task 2: the same, in order |

Each task that edits a reader or a copy runs it after its edit and puts the comparison's last line in its commit body.

Over all of it: `python scripts/heavy.py run -- python scripts/equiv.py check --fast` before each `Move:` commit, with no re-record. If it fails and the cause is not a slip in the move, the task stops and reports ([`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture").

**Nothing found that cannot be a byte-same move.** For the shipped themes the built list equals the written one, name for name and in order, and every reader takes it through the same import as before. The split the brief allows for (a `Behaviour:` first) is not needed.

**The texture sheet rule is not triggered.** No new kind of texture part is added.

## Where the plan and the code differ

1. **The web page's list is already from the same source** (above). The plan lists it as work; it is a proof here.
2. **One edit takes down the wall.** The plan's step reads as a re-wiring of many readers. Every reader imports the one list, so building the list in `ai/schema.py` reaches them all; the step 481 probe showed it (one name appended there, all six checks passed).
3. **The order is not part of any production draw found** ([above](#who-reads-the-list)). One script draws by position from its own copy (`sweep_themed_navigability.py`, line 326).
4. **The mark can't come off in a later commit than the list** ([above](#the-mark)): the plan's "the test from step 2 loses its mark" is part of the same commit.
5. **Not every written copy is the list.** `scripts/grid_score.py` holds the names in its own order.
6. **The phase's held list names one of this step's files** (`ai/schema.py`); the rest are tests and scripts ([`requirements.md`](requirements.md#held-files)).

## Risks

1. **A shipped file's `place` moved, or a name's sort.** Then the list's order changes, and with it the order of every sweep and pick list. `_SHIPPED` and task 1's `lists.py` are the guard.
2. **A patch that no longer reaches.** A test that sets `ai.schema.VALID_DUNGEON_THEMES` would have changed the module's name only, before and after. `git grep "setattr.*VALID_DUNGEON_THEMES" tests/` finds none (2026-12-23); task 1 checks again.
3. **`import ai.schema` now reads 12 files.** Read once and kept. On a checkout with no `rules/themes/` the list is empty, where it was 12 names with no files behind them; `generators.semantics` could not load there before either.
4. **A setting in the caller's environment** changes what a whole test run sees. `tests/conftest.py` drops it (task 3); the workers of a parallel run each load `conftest.py`, so each drops it.
5. **A theme file added while the server runs** (the rule editor saves one) is not in the list until a restart, because the list and `themes()` are kept. The theme's colours and tables behave the same way today. On Pages a reload of the page starts Python again. Not this step's to change; the close says it in P-9's `DESIGN.md`.
6. **Hypothesis draws by position** from `[""] + list(VALID_DUNGEON_THEMES)` ([`tests/strategies.py`](../../../../../tests/strategies.py), line 124): the same list gives the same examples.

## Left to steps 7 and 8

- **Step 7:** the part check for a theme's name in quotes under `generators/`. The [step 481 archive](../S-481-theme-defaults/archive.md#decisions), decision 10, lists what is still in quotes; after this step the list itself leaves it. Still for step 7 to rule on: `scripts/grid_score.py`'s copy if the check reaches `scripts/`, and `_SHIPPED` in the tests.
- **Step 8:** the brief reads the theme files.

## Running the tasks

One step branch, `agent/s484`, which the lead makes from master. Tasks 1 to 3 are committed on it in order, one `Move:` commit each. Task 2's `Owns` shares no file with task 1's or task 3's and depends on neither, so it could be worked beside them; on one branch it is still its own commit. The lead merges the step branch into master once, and the batch runs the gate and full tiers. The scratch folder is `F:\Dev Projects\eq_s3d-scratch\s484\`; task 3 deletes it.
