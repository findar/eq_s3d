# Requirements — S-478 A name test becomes a flag (roadmap step 478)

> **STATUS: roadmap step 478, opened 2026-12-23.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 4 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) of the re-architecture, "A name test becomes a flag". [D-9](../../../../REARCHITECTURE.md#what-the-owner-decides-first) placed phase 4d under [Priority 0](../../../../../GOALS.md#priority-0). Step 3 is [step 477](../S-477-theme-files/tasks.md): each of the 12 themes (a Purpose, the field `dungeon_theme`) has one file, `rules/themes/<name>.toml`, with its colours, words and recipe rows, read by one loader, [`ai/themes.py`](../../../../../ai/themes.py). The [step 476 archive](../S-476-add-theme-test/archive.md#decisions) lists the walls between today's code and "a new theme is one file"; this step takes down the one that list gives to step 4 (wall 5: a theme with no row in `WATER_BY_THEME` gets dark water), and the name tests its "Notes" list.

Today code still asks which theme it is. A theme's name is written in a Python table or an `if` in 14 places of 7 modules ([`design.md`](design.md#the-name-tests)): its water and slime, whether its forge pools hold an island, whether its ground cracks with lava, whether its sumps are slime, the pools of three of its room types, whether its caves are torch-lit, its ladder's wood, which Purposes it sits beside and which it stands against, whether it was dug, its style profile, and whether its races dig pit ramps. After this step each of those is a field of the theme's file, and code asks what a theme has. The Python names stay and are built from the files. No value changes, so no build changes.

The list of themes is still the Python list after this step (step 6), and the tables keyed by theme under `rules/` stay where they are (step 5).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-478-req-1"></a>S-478-Req-1 | The loader takes what a theme has: flags (`islands`, `lava`, `torchlit`, `sump_slime`, `dug`, `races_dig`), its style `profile`, its liquids by kind (`water`, `slime`, a closed list now), its `[wood]`, the Purposes it sits `beside` and stands `against`, and its `[[pools]]` rows. It refuses a bad one by naming the file and the field, and the rule editor's template describes each ([`design.md`](design.md#the-theme-file)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-478-req-2"></a>S-478-Req-2 | Each of the 12 theme files says what its theme has, with the values the code has today: 9 water looks, 5 slime looks, 12 woods, 28 pairs beside and 17 against, 3 pool rows, and the flags ([`design.md`](design.md#what-each-shipped-file-gains)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-478-req-3"></a>S-478-Req-3 | No module under `generators/` or `ai/` that this step edits writes a theme's name in a table or a test: `WATER_BY_THEME`, `SLIME_BY_THEME`, `ISLAND_THEMES`, `LAVA_DISTRICTS`, `LAVA_THEMES`, `SUMP_SLIME`, the theme rows of `FLOOR_POOLS`, the cave's light, `COMPATIBLE`, `CONTRASTS`, `_DUG`, `PURPOSE_PROFILE`, `LADDER_WOOD` and `PIT_HOME`'s reader are built from the theme files. Every name another module or a test imports keeps its name ([`design.md`](design.md#what-reads-the-files)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-478-req-4"></a>S-478-Req-4 | The "add one theme" test also checks what the made-up theme has beyond its water: its slime, its wood and the Purpose it sits beside. A probe shows wall 5 of the [step 476 archive](../S-476-add-theme-test/archive.md#decisions) is down. The file's new fields are settled by a Decision ([`design.md`](design.md#the-test-and-the-probe)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-478-req-5"></a>S-478-Req-5 | No build changes: every commit is a `Move:`, the fast corpus passes before each with no re-record, each table's values are shown equal before and after by a script whose result is in the commit body, the material snapshot and the tomb brief fixture come out the same ([`design.md`](design.md#no-build-changes)) | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

Phase 4d holds [`generators/semantics.py`](../../../../../generators/semantics.py), [`generators/districts.py`](../../../../../generators/districts.py), [`generators/liquid_looks.py`](../../../../../generators/liquid_looks.py), [`generators/ladder.py`](../../../../../generators/ladder.py), [`ai/schema.py`](../../../../../ai/schema.py) and [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json). This step edits the first four. It also edits three files the phase's list does not name, each for the tables the plan's step 4 names or implies: [`generators/wilderness/matrix.py`](../../../../../generators/wilderness/matrix.py) (`LAVA_THEMES`, named by the plan), [`ai/expand.py`](../../../../../ai/expand.py) (`PURPOSE_PROFILE`, `_DUG`) and [`ai/themes.py`](../../../../../ai/themes.py) with `rules/themes/` (step 477's). While this step runs it holds all of them.

One edit is in a file phase 5 holds: `PIT_HOME` and `digging_races` in [`generators/geometry.py`](../../../../../generators/geometry.py) (task 7). The plan says such an edit goes through that phase. Phase 5 is paused between its steps 4 and 5; task 7 starts only when the lead has said, on the held-files line of [`AGENTS.md`](../../../../../AGENTS.md), that phase 5 lets those lines go. It edits no other file phase 5 holds.

Another slice names one of these files: [step 424](../../../P-5-look-and-feel/slices/S-424-liquid-test-zone/tasks.md) task 1 (queued behind step 421, not started) owns `generators/liquid_looks.py` and plans to move "the zone picker's tables" into `rules/liquids/liquids.toml`. This step moves the same two tables into the theme files first ([`design.md`](design.md#where-the-plan-and-the-code-differ), point 10). The lead settles it before task 3 starts.

## Not in this step

- A default row in each table keyed by theme under `rules/`, and `DEFAULT_ARCHETYPE` (`"fortress"`, the Archetype a name with no row takes): step 5.
- The list of themes from the folder: step 6. The test keeps its strict expected-failure mark until then.
- The check for a theme's name in quotes under `generators/`: step 7. After this step that check would still find `DEFAULT_ARCHETYPE`, and three style profile names in [`generators/layout.py`](../../../../../generators/layout.py) that read like a theme's ([`design.md`](design.md#where-the-plan-and-the-code-differ), point 8).
- A tint's own 7 recipe rows, still in the recipe file ([step 477 archive](../S-477-theme-files/archive.md#decisions), decision 19): they are no name test. The lead may add them as a task.
- The brief reading the theme files: step 8.
- New values: no theme gains a liquid, a wood, a pair or a flag it does not have today.
- A look in 3D: nothing here can be seen.
