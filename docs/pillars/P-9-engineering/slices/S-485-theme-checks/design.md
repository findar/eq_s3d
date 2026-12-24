# Design — S-485 Checks that keep themes in their files

Requirements: [`requirements.md`](requirements.md). Tasks: [`tasks.md`](tasks.md). Read against master `6c11eb2c` (2026-12-23, phase 4d after its step 6 merged). Line numbers are that day's.

## The survey

Every string constant under `ai/`, `analyzer/`, `core/`, `exporters/`, `generators/`, `packs/`, `scene/`, `server/`, `scripts/` and in `main.py` was read from the parsed source (Python's `ast`), docstrings left out, and compared with the 12 names of `rules/themes/*.toml`. `web/src/` and `web/index.html` were searched as text.

### A theme's name, compared or keying a table

**None.** No line under `ai/`, `generators/`, `exporters/`, `scene/`, `server/` or in `main.py` compares a theme with a name in quotes, and no table in code is keyed by a theme's name. Steps 3 to 6 took them all. So this step moves nothing into a theme file or a rule file.

### A constant that equals a theme's name and is something else

These ten constants, in five modules, are what the check records. None is edited.

| Module | Line | Constant | What the name is there |
|---|---|---|---|
| [`generators/layout.py`](../../../../../generators/layout.py) | 203 | `PROFILE_RUN_FACTOR = {"cave": 4.0}` | a style profile's name ([`styles/cave.json`](../../../../../styles/cave.json)); a theme reaches it through its file's `profile` |
| `generators/layout.py` | 209 | `JITTER_PROFILES = frozenset({"cave"})` | the same profile |
| `generators/layout.py` | 242 | `HALL_RUN_SLOPE = {"cave": 1.25}` | the same profile |
| [`generators/semantics.py`](../../../../../generators/semantics.py) | 97 | `"warren": RoomType("warren", ...)` (two constants) | a room type's name |
| `generators/semantics.py` | 1802 | `"warren": (("slime", 0.1, ()),)` in `FLOOR_POOLS` | the same room type: the table is keyed by room type |
| [`generators/textures/factory.py`](../../../../../generators/textures/factory.py) | 372 | `("cave", "rock", "boulder", "cliff")` | a word looked for in a material's description, to pick a texture kind |
| [`ai/edits.py`](../../../../../ai/edits.py) | 146 | `"tomb": "ossuary"` in `_TYPE_WORDS` | a word a person types for a room type |
| `ai/edits.py` | 151 | `"temple": "shrine"` in `_TYPE_WORDS` | the same |
| [`analyzer/style_builder.py`](../../../../../analyzer/style_builder.py) | 49 | `"cave": [...]` | a style profile's name: the stock zones it is measured from |

### A name inside longer text

Not a constant that is a name, so the check does not see them ([below](#what-the-check-does-not-see)). They stay.

| Module | Lines | What |
|---|---|---|
| `generators/decor/rules.py` | 1086 | example text in an error message (`{ layers = ["tomb"] }`) |
| [`generators/materials.py`](../../../../../generators/materials.py) | 217 | example text (`when = { theme = "temple" }`) |
| `generators/topology/ruleset.py` | 1198, 1213 | example text (`kobold = "warren"`, `layers = ["temple"]`) |
| `generators/semantics.py` | 3467 | example text (`[purpose] temple = { hue = 292, ... }`) |
| `generators/semantics.py` | 147, 177, 180, 1522 | words of a material or an encounter ("cave-in debris", "cave beasts", "still dark cave water surface") |
| `generators/layout.py` | 9745, 9886 | words of a material |
| `generators/material_zone.py`, `generators/wall_styles.py` | 315; 366 | words of a material ("rough cave rock") |
| `generators/rule_refs.py`, `analyzer/inspect.py` | 42; 415 | help text |

### In comments and docstrings only

[`ai/themes.py`](../../../../../ai/themes.py) (lines 15 to 17, the example file in its docstring), `generators/decor/rules.py` 1069, `generators/layout.py` 1979, `generators/mapview.py` 201, `generators/zone_spec.py` 64, 511, 641, and the comments in the files phase 5 holds ([below](#the-files-phase-5-holds)). [`web/src/api.ts`](../../../../../web/src/api.ts) line 285 names `corrupted_sanctum` in a comment; no other line of `web/src/` or `web/index.html` holds a theme in quotes.

### Under `scripts/` and `tests/`

142 constants in 13 scripts, most in case lists: `scripts/floor_feature_survey.py` (40), the corpus's cases ([`scripts/equiv.py`](../../../../../scripts/equiv.py), 35), `scripts/grid_score.py` (25), `scripts/record_rooms.py` (14), `scripts/stock_drops.py` (10). The tests pin the shipped themes by name on purpose (`_SHIPPED` in [`tests/test_theme_files.py`](../../../../../tests/test_theme_files.py)). Both folders are `outside` in the part map: tools, in no part. A case list names the builds it makes; that is data, and it stays ([step 484 archive](../S-484-theme-list/archive.md#decisions), decision 5).

### The files phase 5 holds

`generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/` and `generators/shapes/` hold **no** string constant that is a theme's name. They name themes in comments and docstrings only (`geometry.py` 255, 1875; `mesh/floors.py` 364, 434; `mesh/liquids.py` 193; `mesh/rooms.py` 857, 1127; `room_layouts.py` 250, 346; `shapes/flights.py` 93; `shapes/pits.py` 28, 30), which the check does not read. So the check needs no allowance for them, and this step edits none. If phase 5 writes a theme's name into one later, the check fails then, as it should; the recorded list is how one would be let through for a time, with its reason.

## The check

It lives in [`scripts/check_parts.py`](../../../../../scripts/check_parts.py), as the plan says and as the phase's "Done when" runs it. The script still reads the source only and imports nothing of ours.

- **The names** are the stems of the `*.toml` files in the folder the part map names (`theme_files = "rules/themes"`, a top-level key of [`scripts/parts.toml`](../../../../../scripts/parts.toml)). The check writes no theme's name. A map with no `theme_files` key gets no theme check, so the script's own tests, which use small made-up trees, hold as they are.
- **What it reads:** each string constant of a module (`ast.Constant` with a `str` value), wherever it stands: a comparison, a dict's key, a set, a default, a call.
- **What counts:** a constant whose whole value is a theme's name, or whose value split on spaces and commas is theme names and nothing else (`"tomb cave".split()` is a list of themes too).
- **What does not:** a string that is a statement of its own (a docstring, and a note under an assignment); a comment, which is no constant; a name inside longer text.
- **The answer** for each module and name is a count and the lines. It is compared with the recorded list ([below](#the-recorded-list)).

### Where it looks

Every module of the part map's `folders` (`ai`, `analyzer`, `core`, `exporters`, `generators`, `packs`, `scene`, `server`), and the files `theme_also` names (`["main.py"]`: it is at the root, in no folder).

The plan says "under `generators/` outside the loader". Two differences, both on purpose:

- **Wider than `generators/`.** The list, the plan and the server were where names lived too. The wider scope costs three recorded lines (`ai.edits` twice, `analyzer.style_builder` once).
- **No exemption for the loader.** `ai/themes.py` names themes in its docstring only, and `generators/theme_rules.py` not at all.

Not looked at: `scripts/` and `tests/` ([above](#under-scripts-and-tests)); `web/src/`, which is TypeScript and holds no theme ([step 484](../S-484-theme-list/design.md#the-web-page-and-the-pages-build) proved the page's list is the server's listing).

### What the check does not see

- **A name inside longer text.** Example text in an error message names a real theme so that a person can copy it. It can't key a table or be compared with a theme, so it is not what the check is for. This settles what the [step 481 archive](../S-481-theme-defaults/archive.md#decisions), decision 1, left to step 7.
- **A name built at run time** (`"ca" + "ve"`), or a test on part of a name (`name.startswith("lava")`). No check of the source finds these. The "add one theme" test is the guard on that side: a theme that is one file must build with no code.
- **A table in a rule file keyed by theme.** That is data, and step 5 gave each a default.

## The recorded list

In `scripts/parts.toml`, at the end of the file, one table for each module and name:

```toml
[[theme_names]]
module = "generators.layout"
name = "cave"
count = 3
what = "a style profile's name (styles/cave.json): PROFILE_RUN_FACTOR, JITTER_PROFILES, HALL_RUN_SLOPE"
```

Six tables at opening: `generators.layout` `cave` 3; `generators.semantics` `warren` 3; `generators.textures.factory` `cave` 1; `ai.edits` `tomb` 1; `ai.edits` `temple` 1; `analyzer.style_builder` `cave` 1.

- **The count is the guard.** A line number would move with every edit. A count does not, and a fourth `"cave"` in `layout.py` fails though three are recorded. The check prints every line of that module and name, so the new one is easy to find.
- **Both ways.** More than recorded fails (`NAME`). Fewer fails too (`GONE`), until the count is lowered or the table deleted, as a recorded import that went does today.
- **`what` is required.** A table with no `what`, or a blank one, is a fault in the map. A recorded name must say what it is, since "it is not a theme" is the only reason one may be recorded.
- **Written by hand.** `--write` and `--record-new` do not touch this list: a line added by a flag would have no reason. `--write` rewrites the import list from its marker to that list's closing bracket and keeps the rest of the file, so tables at the end are safe; a test holds that.
- **Two kinds of line, one list.** Five of the six are there for good (a room type and a profile keep their names). The list does not have to shrink to nothing; it has to stay explained.

### The phase's "Done when"

The phase asks that "`python scripts/check_parts.py` finds no theme name under `generators/`". Read here as: the check exits 0, and every recorded line under `generators/` is a name of something else, with its reason. The close says so in P-9's `DESIGN.md`. The other reading, no constant at all, needs the profile tables moved and a room type renamed ([below](#not-moved)).

### Not moved

- **The three profile tables in `layout.py`.** They are keyed by a style profile, and a theme's file names its profile, so code already asks what a theme has. They could become keys of the profile ([`styles/cave.json`](../../../../../styles/cave.json)), but that file is a measured profile that [`analyzer/style_builder.py`](../../../../../analyzer/style_builder.py) writes, and a rule file of their own is new work in a module the layout phase will split. Not this step's.
- **The room type `warren`.** Its name is in saved specs, in `rules/rooms/` and in the sidecar. A rename is a `Behaviour:` change with nothing gained.
- **The words in `ai/edits.py` and `factory.py`.** English words that happen to be themes' names.

## Every role and every surface

The plan: "A test proves every theme has every colour role and every surface." Two things in the code differ.

**Colour roles.** The loader takes seven role names ([`ai/themes.py`](../../../../../ai/themes.py), `ROLES`); the code reads two, `floor` and `wall`, and no shipped file lists another ([step 477 design](../S-477-theme-files/design.md), point 6). The loader does not require any. So the test holds: the roles any shipped theme lists are the roles every shipped theme lists, each with three numbers and words. Today that is `floor` and `wall` in all 12. When content work gives one theme a `ceiling` colour, the test fails until all have one. The test names no role.

**Surfaces.** 21 recipe rows are in 8 theme files; `war_city`, `warren`, `corrupted_sanctum` and `mine_delve` have none, and `lava_forge`, `ice_keep` and `cave` have no ceiling row. Read today, with `load_recipes().resolve("<theme>_<surface>")`:

| Themes | floor | wall | ceiling |
|---|---|---|---|
| `fortress`, `temple`, `tomb`, `wizard_lair`, `sunken_ruin` | own row | own row | own row |
| `lava_forge`, `ice_keep`, `cave` | own row | own row | fallback (`cave_rock`) |
| `war_city`, `warren`, `corrupted_sanctum`, `mine_delve` | fallback (`flagstone`) | fallback (`dressed_stone`) | fallback (`cave_rock`) |

So every surface of every theme has a recipe, and 15 of the 36 are the recipe file's fallback. The test holds: for every shipped theme and every surface of `ai.themes.SURFACES`, the name resolves to a recipe whose family the book has; where the file has the row the recipe's source is `theme` and its family the row's; where it has none the recipe is the fallback's; and the 15 that take the fallback are pinned by name. A theme that loses a row shows by name, and so does one that gains one.

It goes in [`tests/test_theme_files.py`](../../../../../tests/test_theme_files.py), beside the pin of the shipped themes and the test of who leans on a default. It builds no zone.

**Not done: a row written for each of the 15.** That would make the plan's sentence true as written. A row equal to the fallback's family with no parameters should paint the same picture, but a `theme` row also matches every set that ends in the theme's name, and the sidecar may say where a recipe came from. Whether the bytes hold is not known, and choosing a ceiling for the cave is content work. If the lead wants it, it is a step of its own: one task that proves the bytes or stops.

## The mesh comparison

The plan: "A test builds one seed twice, with and without a pack that carries texture sheets, and compares the world mesh: positions and triangles must be the same."

[`tests/test_pack_sheet_build.py`](../../../../../tests/test_pack_sheet_build.py) already makes those two builds ([step 466](../S-466-texture-packs/tasks.md)): a small dungeon at seed 7, once with no pack and once with the fixture pack and a pack of one texture sheet (a replaced `dungeon_wall`). Its module fixture `builds` holds both archives. Its second test already holds every file of the archive but the wall's picture to the same bytes, and the world mesh is one of those files.

So the new test is a third test in that file, on the same fixture, with no new build: it reads the terrain file from both archives with [`core/ter.py`](../../../../../core/ter.py), and holds the positions equal and the triangles equal (each triangle's three corners and its material's name), and both not empty. It says by name what the phase asks, and it would still hold the mesh if the byte comparison beside it were ever loosened for another file.

Expected to pass as written. If it does not, that is a finding: stop and tell the lead. No tolerance is added.

**What it does not cover:** a themed zone, and a pack that replaces every surface. The build at hand is a plain dungeon with one sheet replaced. A second pair of builds would cost about two builds' time in every quick run. Left to the lead ([`tasks.md`](tasks.md) says what the choice was).

## No build changes

No module a build loads is edited: the step edits one script, the part map and three test files. So the corpus can't differ.

- Tasks 2 and 3 edit tests only; each is one `Move:` commit, as the test tasks of steps 476 to 484 were. The fast corpus runs before each, with no re-record. The bytes hold because nothing a build reads is touched.
- **Task 1 is not a `Move:`.** [`scripts/check_commits.py`](../../../../../scripts/check_commits.py) refuses a `Move:` that changes a check a move is judged by, and `scripts/check_parts.py` is one (`CHECKERS`). It is not a `Behaviour:` either: it changes no output and re-records nothing. Its subject is plain, `S-485: ...`, as the commit that first added the part check was (`8c42a36`, "S-461: the part map and the import checker"). The fast corpus still runs before it.
- Nothing found that needs a `Behaviour:` commit, and none is allowed for.

**The texture sheet rule is not triggered.** No new kind of texture part is added.

## Where the plan and the code differ

1. **There is nothing left to forbid today.** The plan's step reads as if names remain under `generators/`. None that is a theme's does; ten constants equal a theme's name and are something else.
2. **The check can't tell a theme's name from a profile's or a room type's.** Hence the recorded list with reasons, which the plan does not mention ([step 478 design](../S-478-theme-flags/design.md), point 8, said the check would meet them).
3. **"Finds no theme name under `generators/`"** is read as "finds none that is not recorded as another thing's name" ([above](#the-phases-done-when)).
4. **"Every theme has every surface" is not true of the files** and this step does not make it true ([above](#every-role-and-every-surface)).
5. **"Every colour role" is two roles**, and the loader requires none.
6. **The mesh comparison's builds already exist**, and a stronger check (every other file's bytes) already passes on them.
7. **The check commit is neither a `Move:` nor a `Behaviour:`** ([above](#no-build-changes)).
8. **The check is wider than `generators/`** and exempts no loader ([above](#where-it-looks)).
9. **Phase 5's files need no allowance**: they hold no such constant.

## Risks

1. **A new module with a room type or a word that is a theme's name** fails the check until it is recorded. That is the check working; the message says how to record it and that `what` is required.
2. **A new theme file changes what the check looks for.** A shipped theme called `forge` would flag every `"forge"` room type. The check then lists them by module, and each is recorded or the theme renamed. The setting's folders are not read: the check is about shipped names.
3. **A string that is a statement of its own is skipped.** A name test can't be one, so nothing hides there.
4. **The pin of the 15 fallbacks** fails when content work adds a row to a theme file. It is meant to: the pin is edited in the same commit. Another session owns [`rules/themes/tomb.toml`](../../../../../rules/themes/tomb.toml) ([step 482](../../../P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md)); the tomb has all three rows, and the test pins which rows exist, not what they say.
5. **`scripts/parts.toml` is edited by other work** (a new module's line). The tables go at the end, away from the lists other work edits.
6. **The push run** already runs `python scripts/check_parts.py` ([`.github/workflows/tests.yml`](../../../../../.github/workflows/tests.yml), line 48), so it runs the new check with no edit to the workflow.

## Left to step 8

The brief reads the theme files. [`generators/theme_brief.py`](../../../../../generators/theme_brief.py) takes a theme's colours and words from `semantics.PURPOSE_PALETTES` (line 57) and where they hold from `semantics._THEME_PALETTES` (line 61); those tables are built from the theme files since step 3, so the brief already gets the files' values by way of `semantics`. Step 8 makes it read `ai.themes` itself (`colours`, `colours_hold`, and what else of the file the brief gives), and the proof is that the committed brief ([`tests/fixtures/brief/tomb/`](../../../../../tests/fixtures/brief/tomb), held by [`tests/test_theme_brief.py`](../../../../../tests/test_theme_brief.py)) comes out the same. The fixture has changed since step 1 on purpose (steps 472 to 479, and step 482 owns it now), so "unchanged between step 1 and step 8" has to be read as "unchanged by step 8".

## Running the tasks

One step branch, `agent/s485`, which the lead makes from master. Tasks 1 to 3 are committed on it, one commit each. Their `Owns` share no file and none depends on another, so they can be worked side by side in three worktrees and brought onto the step branch in order; on one branch each is still its own commit. The lead merges the step branch into master once, and the batch runs the gate and full tiers. The scratch folder is `F:\Dev Projects\eq_s3d-scratch\s485\`; the task that uses it deletes it.
