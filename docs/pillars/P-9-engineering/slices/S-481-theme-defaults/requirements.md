# Requirements — S-481 A default for a theme with no row (roadmap step 481)

> **STATUS: roadmap step 481, opened 2026-12-23.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 5 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) of the re-architecture, "The tables keyed by theme stay where they are". [D-9](../../../../REARCHITECTURE.md#what-the-owner-decides-first) placed phase 4d under [Priority 0](../../../../../GOALS.md#priority-0). [Step 478](../S-478-theme-flags/tasks.md) (step 4) left a theme (a Purpose, the field `dungeon_theme`) as one file that says what it has. The [step 478 archive](../S-478-theme-flags/archive.md#decisions), decision 24, lists what a new theme still cannot get from its file. Two of those are this step's: walls 2 and 3 of the [step 476 archive](../S-476-add-theme-test/archive.md#decisions).

Nine tables in seven files under `rules/` have a row for each theme ([`design.md`](design.md#the-tables-keyed-by-theme)). Seven of them already do something sound for a theme with no row: two have a `default` row, five skip the theme and the room keeps what the other layers gave it. One is read by no build. One stops the build: [`rules/rooms/purposes.toml`](../../../../../rules/rooms/purposes.toml) must hold a `[purposes.<theme>]` table for every theme (wall 2), and its second reader, `ARCHETYPES` in [`generators/semantics.py`](../../../../../generators/semantics.py), quietly turns a theme with no table into a fortress (wall 3). The name of that fallback, `DEFAULT_ARCHETYPE = "fortress"`, is the last theme name in quotes that this step can take out of `generators/`.

After this step the purposes file names its default, a theme with a file and no purposes table is built with the default's room types under its own name, and one check lists which themes lean on which default. Every shipped theme has a row in the purposes file, so no shipped build reads the new path and no build changes.

The list of themes is still the Python list after this step (step 6), so the "add one theme" test keeps its mark.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-481-req-1"></a>S-481-Req-1 | The purposes file names its default theme (`default`, a theme that has a table in the file), and the loader gives a theme with no table the default's entrance, climax, hub, arc, tint and kinds under the theme's own name. A file that names no default refuses a missing table as today. The rule editor's template describes the field ([`design.md`](design.md#the-default-in-the-purposes-file)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-481-req-2"></a>S-481-Req-2 | `semantics.ARCHETYPES` holds an Archetype, under its own name, for every theme that has a file and no purposes table, built when `semantics` loads, so `generators.districts` finds it when it builds its tables. `DEFAULT_ARCHETYPE` keeps its name and is read from the file; no theme's name is written in quotes for it ([`design.md`](design.md#what-reads-it)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-481-req-3"></a>S-481-Req-3 | One check lists, for each table keyed by theme, what a theme with no row takes and which themes lean on it. A test pins the shipped answer, so a shipped theme that loses a row is seen ([`design.md`](design.md#the-check)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-481-req-4"></a>S-481-Req-4 | A probe shows walls 2 and 3 of the [step 476 archive](../S-476-add-theme-test/archive.md#decisions) are down: with wall 1's patch alone, the "add one theme" test's six checks pass. What a theme with no row takes in each table is settled by a Decision ([`design.md`](design.md#the-probe)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-481-req-5"></a>S-481-Req-5 | No build changes: every commit is a `Move:`, the fast corpus passes before each with no re-record, and a script shows the Archetype tables and their readers' answers equal before and after, its result in the commit body ([`design.md`](design.md#no-build-changes)) | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

Phase 4d holds [`generators/semantics.py`](../../../../../generators/semantics.py), [`generators/districts.py`](../../../../../generators/districts.py), [`generators/liquid_looks.py`](../../../../../generators/liquid_looks.py), [`generators/ladder.py`](../../../../../generators/ladder.py), [`ai/schema.py`](../../../../../ai/schema.py) and [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json). This step edits the first only. It also edits four files the phase's list does not name: [`generators/purposes.py`](../../../../../generators/purposes.py), [`rules/rooms/purposes.toml`](../../../../../rules/rooms/purposes.toml), [`rules/_templates/purposes.toml`](../../../../../rules/_templates/purposes.toml) and [`generators/theme_rules.py`](../../../../../generators/theme_rules.py). No open slice's `Owns` names any of them (read 2026-12-23). While this step runs it holds all five.

It edits no file phase 5 holds. [`generators/room_layouts.py`](../../../../../generators/room_layouts.py), which phase 5 holds, imports `DEFAULT_ARCHETYPE` by name (line 1534); the name stays, so that file is not touched.

## Not in this step

- The list of themes from the folder, and the pick lists and `when` checks that copy it (`_WHEN_TEXT`, the rule editor's names): step 6. The test keeps its strict expected-failure mark until then.
- The check for a theme's name in quotes under `generators/`, and what it does with example text in error messages and with the style profile names in [`generators/layout.py`](../../../../../generators/layout.py): step 7 ([`design.md`](design.md#left-to-steps-6-7-and-8)).
- The brief reading the theme files: step 8.
- A new row in any table that has none today (a default light, a default decor layer, a default Set): no build needs one, and each would be a new value ([`design.md`](design.md#where-the-plan-and-the-code-differ), points 2 and 6).
- A row for the made-up theme in any table: the point is that it has none.
- A look in 3D: nothing here can be seen.
