# Design — S-478 A name test becomes a flag

Requirements: [`requirements.md`](requirements.md). Tasks: [`tasks.md`](tasks.md). Read against master `58846d3` (2026-12-23, step 477 merged, its close not run yet).

## The name tests

Every place under `generators/` and `ai/` where code names a theme in a table or a test, read on 2026-12-23. Line numbers are that day's.

| # | Where | Today | What the theme has | Task |
|---|---|---|---|---|
| 1 | [`generators/liquid_looks.py`](../../../../../generators/liquid_looks.py) line 25 | `WATER_BY_THEME`, 9 themes to a look | `[liquids]` `water` | 3 |
| 2 | the same, line 38 | `SLIME_BY_THEME`, 5 themes to a look | `[liquids]` `slime` | 3 |
| 3 | [`generators/semantics.py`](../../../../../generators/semantics.py) line 1631 | `ISLAND_THEMES = ("lava_forge",)` | `islands = true` | 4 |
| 4 | the same, line 1739 | `LAVA_DISTRICTS = ("lava_forge",)` | `lava = true` | 4 |
| 5 | [`generators/wilderness/matrix.py`](../../../../../generators/wilderness/matrix.py) line 1148 | `LAVA_THEMES = frozenset({"lava_forge"})` | `lava = true`, the same flag | 4 |
| 6 | `semantics.py` line 1757 | `SUMP_SLIME = (0.4, ("sunken_ruin", "mine_delve"))` | `sump_slime = true` | 4 |
| 7 | the same, lines 1750 and 1751 | three rows of `FLOOR_POOLS` that hold in one theme: a `corrupted_sanctum` inner sanctum's basin (0.3), a `sunken_ruin` ossuary's pool (0.2), a `corrupted_sanctum` ossuary's slime (0.15) | `[[pools]]` rows | 4 |
| 8 | the same, line 1263 | `room.room_theme == "cave"` in `_room_light`: a cave's rooms are never torch-lit | `torchlit = false` | 4 |
| 9 | [`generators/districts.py`](../../../../../generators/districts.py) line 614 | `_NEXT_PAIRS`, 28 pairs of Purposes that may sit next to each other | `beside` | 5 |
| 10 | the same, line 629 | `_CONTRAST_PAIRS`, 17 pairs that stand against each other | `against` | 5 |
| 11 | [`ai/expand.py`](../../../../../ai/expand.py) line 330 | `_DUG = ("warren", "cave", "mine_delve")` | `dug = true` | 5 |
| 12 | the same, line 238 | `PURPOSE_PROFILE = {"cave": "cave"}`: the theme's own style profile | `profile = "cave"` | 5 |
| 13 | [`generators/ladder.py`](../../../../../generators/ladder.py) line 94 | `LADDER_WOOD`, 12 themes to a painter and a colour | `[wood]` | 6 |
| 14 | [`generators/geometry.py`](../../../../../generators/geometry.py) line 251 | `PIT_HOME = "warren"`: the races whose home it is dig pit ramps | `races_dig = true` | 7 |

Found with `git grep -nE "\"(fortress|war_city|warren|temple|tomb|wizard_lair|corrupted_sanctum|mine_delve|sunken_ruin|lava_forge|ice_keep|cave)\"" -- generators ai`. The other hits are not name tests: a room type that shares a theme's word (`"warren"` in `ROOM_TYPES` and `FLOOR_POOLS`' keys), help text and comments, `VALID_DUNGEON_THEMES` (step 6), `DEFAULT_ARCHETYPE` (step 5), and the style profile names of point 8 below.

## Where the plan and the code differ

The plan's words for this step are in [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), step 4. The code wins where they differ:

1. **The plan names three tests; the code has 14.** It says `ISLAND_THEMES`, `LAVA_THEMES`, the liquid looks, "and so on for each place code asks which theme it is". The table above is that list. Five of them are not a yes or a no (a look, a wood, a profile, pairs, pool rows), so "flag" here means a field of the file.
2. **The names can't leave.** Each table is imported by name somewhere: `WATER_BY_THEME` and `SLIME_BY_THEME` by [`scripts/texture_gallery.py`](../../../../../scripts/texture_gallery.py) (line 210) and [`tests/test_liquid_looks.py`](../../../../../tests/test_liquid_looks.py); `LADDER_WOOD` by the gallery (line 291) and [`tests/test_ladder_model.py`](../../../../../tests/test_ladder_model.py); `COMPATIBLE` and `CONTRASTS` by `ai/expand.py` and three test files; `FLOOR_POOLS` and `PURPOSE_PROFILE` are patched by tests. Names stay importable during a split, so the values leave and the names stay, built from the loader when the module loads, as step 477 did for the palette tables.
3. **`[liquids]` is open today.** The loader takes any kind ([step 477 archive](../S-477-theme-files/archive.md#decisions), decision 19: taken and kept, read by nothing). `liquid_looks` knows two kinds, water and slime. The loader's list becomes closed (`water`, `slime`): a third kind would be read by nothing. Whether a look's name is a painted liquid (`LIQUID_LOOKS` in [`generators/textures/recipes.py`](../../../../../generators/textures/recipes.py)) is the rule editor's check, not the loader's, which imports nothing of ours.
4. **`lava` is one flag for two tables.** `LAVA_THEMES` (the wilderness's lava patch) and `LAVA_DISTRICTS` (fissures in collapsed galleries and caverns) hold the same one theme and mean the same thing. `islands` stays its own flag, as the plan says.
5. **Three name tests sit inside rows keyed by room type.** `FLOOR_POOLS` and `SUMP_SLIME` are not in the plan. A row that holds in one theme is what that theme has, so it goes to the theme's file as a `[[pools]]` row; the rows that hold in any theme, and the two fissure rows that hold in a lava theme (they also hold under the lava tint in any theme), stay in code.
6. **The cave's light reads the room, not the zone.** `_room_light` tests `room.room_theme` only, so a cave zone's rooms take the cave light through the label each room carries. The reader keeps that: it asks whether the room's theme is torch-lit.
7. **The pairs are relations, and one end may have no Archetype yet.** `_table` in `districts.py` builds a row for each name in `semantics.ARCHETYPES` and would raise `KeyError` for a pair that names any other. A made-up theme has no Archetype until step 5 gives the purposes table a default row. So a pair with an end that is not in `ARCHETYPES` is left out, and joins by itself at step 5.
8. **`layout.py`'s "one line" is three, and none names a theme.** `PROFILE_RUN_FACTOR`, `JITTER_PROFILES` and `HALL_RUN_SLOPE` in [`generators/layout.py`](../../../../../generators/layout.py) (lines 203, 209, 242) are keyed by a style profile whose name is `cave`. The theme reaches that profile through `PURPOSE_PROFILE` (row 12). They are not edited here. Step 7's check will meet them and must tell a profile's name from a theme's.
9. **`geometry.py`'s one line is `PIT_HOME`,** in a file phase 5 holds. It is task 7, behind the lead's word ([`requirements.md`](requirements.md#held-files)).
10. **Another slice plans to move the liquid tables elsewhere.** [Step 424](../../../P-5-look-and-feel/slices/S-424-liquid-test-zone/tasks.md) task 1 (queued, not started) owns `generators/liquid_looks.py` and would put "the zone picker's tables" in `rules/liquids/liquids.toml`. The plan for this phase puts them in the theme files. This design follows the plan: which liquid a theme's water is belongs to the theme, and what a liquid looks like belongs to the liquid. If the lead agrees, step 424's card loses the picker's tables and that file from its `Owns`.
11. **Three files this step edits are not in the phase's held list:** `generators/wilderness/matrix.py`, `ai/expand.py`, and `ai/themes.py` with `rules/themes/`. No open slice's `Owns` names the first two.
12. **The order of the built tables is the files' `place` order,** not the order the tables are written in today. No reader found goes by position ([below](#key-order-readers)); each task proves it for its own tables.

## The theme file

Step 477 settled `place`, `[colours.<role>]`, `colours_hold`, `tint`, `[[surfaces]]` and `[liquids]` ([step 477 archive](../S-477-theme-files/archive.md#decisions), decisions 6 and 18). This step adds:

| Field | Holds | Absent means | Read by |
|---|---|---|---|
| `[liquids]` | `water` and `slime`, each a look's name; no other kind | dark water; green slime | `liquid_looks` |
| `islands` | true or false: a forge's or a vault's lava pool may hold an island | false | `semantics` |
| `lava` | true or false: its collapsed galleries and caverns crack with lava, and an outdoor area of this theme carries the lava patch | false | `semantics`, `wilderness.matrix` |
| `sump_slime` | true or false: a sump's water may be slime | false | `semantics` |
| `torchlit` | true or false: a room type that lights warm keeps its warm light | true | `semantics` |
| `[[pools]]` | a floor pool only this theme's rooms take: `room` (a room type), `form` (`pool`, `basin`, `slime`, `fissure`), `chance` (a number from 0 to 1) | no rows | `semantics` |
| `beside` | a list of themes this one may sit next to | none | `districts` |
| `against` | a list of themes this one stands against | none | `districts` |
| `dug` | true or false: dug, not built; what an intruder prefers to be | false | `ai.expand` |
| `profile` | the name of the style profile the theme brings | its zone type's | `ai.expand` |
| `[wood]` | `painter` (`planks` or a Site material) and `rgb` (three whole numbers, for `planks` only) | the Site timber | `ladder` |
| `races_dig` | true or false: a race whose home this is digs pit ramps | false | `geometry` |

A pair holds when either theme's file names it, so a new theme can sit beside a shipped one from its own file. The shipped files name every pair on both sides, so each file reads whole; a test holds them to that. A name in both lists of one file is refused: no pair is in both tables today.

The colour of a wood is three whole numbers, as a role's colour is. A `chance` keeps its kind: `0.3` is written `0.3`.

### What each shipped file gains

From the tables as they are on master `58846d3`. Task 2 writes them with a script and checks them against the tables.

| Theme | `[liquids]` | Flags and profile | `[wood]` | `[[pools]]` |
|---|---|---|---|---|
| `fortress` | — | — | planks | — |
| `war_city` | water `fountain_water` | — | planks | — |
| `warren` | water `swamp_water`, slime `bog_mud` | `dug`, `races_dig` | `crude_timber` | — |
| `temple` | water `holy_water` | — | planks | — |
| `tomb` | water `ectoplasm` | — | planks | — |
| `wizard_lair` | water `mana` | — | planks | — |
| `corrupted_sanctum` | water `void`, slime `blood` | — | planks | inner sanctum basin 0.3; ossuary slime 0.15 |
| `mine_delve` | slime `acid` | `dug`, `sump_slime` | `crude_timber` | — |
| `sunken_ruin` | water `sea_water` | `sump_slime` | planks | ossuary pool 0.2 |
| `lava_forge` | water `mithril`, slime `tar` | `islands`, `lava` | planks | — |
| `ice_keep` | water `icy_water` | — | planks | — |
| `cave` | slime `venom` | `dug`, `torchlit = false`, `profile = "cave"` | `crude_timber` | — |

Each file also lists its `beside` and `against` themes: 56 names beside and 34 against over the 12 files (28 and 17 pairs, each on both sides).

## The loader

[`ai/themes.py`](../../../../../ai/themes.py) stays in the `model` part and imports the standard library only. `Theme` gains `islands`, `lava`, `sump_slime`, `torchlit`, `dug`, `races_dig` (true or false), `profile` (a name or `None`), `wood` (`Wood(painter, rgb)` or `None`), `beside` and `against` (tuples of names), and `pools` (a tuple of `Pool(room, form, chance)`). `liquids` keeps its shape.

It refuses, naming the file and the field: a flag that is not true or false; a `profile`, a `painter`, a `room` or a name in `beside` or `against` that is not a plain name; the theme's own name in its lists, or one name in both; a liquid kind that is not `water` or `slime`; a wood colour that is not three whole numbers 0 to 255, or a `[wood]` with no `painter`; a pool whose `form` is not one of the four, or whose `chance` is not a number from 0 to 1; any other key.

It leaves to the rule editor's check ([`generators/theme_rules.py`](../../../../../generators/theme_rules.py)): that a look is a painted liquid, a `painter` is `planks` or a Site material, a `profile` is a style profile, a pool's `room` is a room type. It does not check that a name in `beside` is a theme: a file in one folder may name a theme in another.

## What reads the files

Each module builds its own names from `ai.themes.themes()` when it loads. A theme a setting's folder adds is in them too: that is the wall down.

- **`liquid_looks` (task 3).** `WATER_BY_THEME` and `SLIME_BY_THEME` become `{theme: look}` over the themes whose file names that kind. `water_look` and `slime_look` are not edited.
- **`semantics` (task 4).** `ISLAND_THEMES` and `LAVA_DISTRICTS` are tuples of the themes with the flag. `SUMP_SLIME` keeps its chance and takes the themes with `sump_slime`. `FLOOR_POOLS` keeps its any-theme rows and its two lava rows in code; each `[[pools]]` row is put in its room type's list just before the first any-theme row of the same form, or at the end when there is none, with the theme's name as its one theme. That is where the three rows stand today, and "an entry with themes comes before the same form's entry for any theme" is the table's own rule. `_room_light` asks whether the room's theme is in the set of themes with `torchlit = false`.
- **`wilderness.matrix` (task 4).** `LAVA_THEMES` is the frozen set of the themes with `lava`. `wants_lava` is not edited.
- **`districts` (task 5).** `_NEXT_PAIRS` and `_CONTRAST_PAIRS` are built from every file's `beside` and `against`, each pair once; `_table` leaves out a pair with an end that has no Archetype (point 7). `COMPATIBLE`, `CONTRASTS` and `PURPOSES` keep their shape.
- **`ai.expand` (task 5).** `_DUG` is the tuple of the themes with `dug`; `PURPOSE_PROFILE` is `{theme: profile}`.
- **`ladder` (task 6).** `LADDER_WOOD` is `{theme: (painter, colour or None)}`, the colour a tuple.
- **`geometry` (task 7).** `digging_races` takes the races whose home has `races_dig`; `PIT_HOME` goes.

**Import order.** `ai/__init__.py` imports `ai.schema` only since step 477 ([step 477 archive](../S-477-theme-files/archive.md#decisions), decision 12), and `ai.schema` imports `generators.zone_types` only, so a module under `generators/` may import `ai.themes` at its top. `semantics` already does. Each task still shows it: `python -c "import <module>"` for its own modules first, and for `generators.layout`, `generators.builder`, `server.app` and `main` first.

## Key-order readers

The built tables come out in the files' `place` order (the order of `VALID_DUNGEON_THEMES`). What reads each, found with `git grep` on 2026-12-23:

| Name | Readers | What they do with the order |
|---|---|---|
| `WATER_BY_THEME`, `SLIME_BY_THEME` | `water_look`, `slime_look` (look a name up); `scripts/texture_gallery.py` (lists the themes that take one look: a gallery page's words, no build); `tests/test_liquid_looks.py` (a set of the values) | none in a build |
| `ISLAND_THEMES`, `LAVA_DISTRICTS`, `LAVA_THEMES`, `SUMP_SLIME` | `in` tests; `themes == LAVA_DISTRICTS` in `floor_pool_form` compares a row's tuple with the name's own tuple | none; one theme each, or two for `SUMP_SLIME` |
| `FLOOR_POOLS` | `floor_pool_form` walks a room type's rows in order and sums their chances | **position matters:** a row's place among the rows that hold for one theme sets which form a draw gives. The proof is on the reader's answers, not the table ([below](#no-build-changes)) |
| `COMPATIBLE`, `CONTRASTS` | `_table` sorts each row; the dict's keys follow `ARCHETYPES`; readers index by name, and `rng.choice` draws from a sorted row | none: the built dicts are equal, keys and rows in the same order |
| `_DUG` | `p in _DUG` | none |
| `PURPOSE_PROFILE` | `.get` | none |
| `LADDER_WOOD` | `in`, `.get`; the gallery sorts; the test makes a set | none |

A reader that draws, names or writes by position, other than the one above, is a stop: change nothing and report.

## The test and the probe

`tests/test_add_theme.py` is a strict expected failure until step 6 and stays one. Its check 5, "its water", already reads `water_look`. The made-up theme file gains a `[wood]` (planks, a colour no shipped theme uses) and `beside = ["fortress"]`, and the driver's check 5 becomes "what it has":

- its water is the file's, as now;
- its slime is the file's, or green slime when the file names none (the fixture names none);
- `generators.ladder.wood_texture("<theme>")` is `ladder_<theme>.dds`, not the Site timber's;
- the theme is in `generators.districts.COMPATIBLE["fortress"]`, and `fortress` is in the theme's row.

The last holds only once the theme has an Archetype (point 7), so it joins the walls step 5 takes down. That is right for a test that stays marked until step 6: it says what one file must be enough for.

A probe in a scratch folder, as step 477's task 5 ran, shows what this step took down: with `EQ_S3D_THEMES` set and patches for walls 1, 2 and 3 only (wall 4 fell at step 477), every check passes with no patch to `WATER_BY_THEME`, `LADDER_WOOD` or the pair tables.

## No build changes

No `Behaviour:` commit is expected or allowed for. Each table has its proof before its commit. One scratch script, `tables.py`, written by task 2 and kept in the scratch folder for the whole step, writes every name of the list above as text, in order and again sorted. Task 2 runs it on the step branch before any table is edited (`before.txt`) and checks the files against it; each later task runs it after its edit and compares.

| Table | Proof |
|---|---|
| `WATER_BY_THEME`, `SLIME_BY_THEME` | sorted items equal; `water_look` and `slime_look` equal over 4 zone types by the 12 themes and no theme |
| `ISLAND_THEMES`, `LAVA_DISTRICTS`, `LAVA_THEMES`, `SUMP_SLIME`, `_DUG`, `PURPOSE_PROFILE` | equal as sets, and `SUMP_SLIME`'s chance equal |
| `FLOOR_POOLS` | `floor_pool_form` gives the same answer for every room type of the table, by the 12 themes and no theme, by the lava tint on and off, by the three Features densities, over seeds 0 to 199; `sump_slime` the same for a sump over the same themes and seeds |
| the cave's light | `_room_light` gives the same colour for every room type by the 12 themes and no theme |
| `COMPATIBLE`, `CONTRASTS`, `PURPOSES` | `==`, and `list(table)` equal (the keys' order) |
| `LADDER_WOOD` | sorted items equal with `==` (a tuple, not a list); `wood_texture` equal over the 12 themes and no theme |
| `digging_races()` | the same frozen set |

Where it might not keep the bytes:

1. **A `[[pools]]` row put in the wrong place** changes which pool a room takes in `corrupted_sanctum` zones. The proof above is on the reader's answers for that reason. If the rule "before the same form's any-theme row" cannot give today's answers, task 4 stops and reports; the three rows then stay in code for the lead to rule on.
2. **A colour as a list.** TOML gives a list; a wood's colour reaches a painter and a texture's cache key. The built table holds tuples.
3. **A float written another way** (`0.15`, `0.3`, `0.2`). TOML reads the same number; the script compares with `==`.
4. **A theme added by a setting's folder** changes the tables for that process only. No shipped build sets `EQ_S3D_THEMES`.

Over all of it: `python scripts/heavy.py run -- python scripts/equiv.py check --fast` before each `Move:` commit, with no re-record; `python scripts/material_snapshot.py --check` where a liquid's or a wood's look is involved (tasks 3 and 6); `tests/test_theme_brief.py` (the tomb brief, value for value). If one fails and the cause is not a slip in the move, the task stops and reports ([`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture").

**The texture sheet rule is not triggered.** No new kind of texture part is added, and [`styles/texture_sheet.json`](../../../../../styles/texture_sheet.json) is not edited.

## Running the tasks

One step branch, `agent/s478`, which the lead makes from master after step 477's batch is green. Tasks 1 to 8 are committed on it in order, one `Move:` commit each. Task 7 runs only with the lead's word on `geometry.py`; without it the lead drops it and task 8 does not wait. The lead merges the step branch into master once, and the batch runs the gate and full tiers. The scratch folder is `F:\Dev Projects\eq_s3d-scratch\s478\`; task 8 deletes it.

This step ends at one of the phase's stop points ("after step 4"): the close says what that asks.
