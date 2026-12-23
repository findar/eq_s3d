# Requirements — S-477 One file per theme (roadmap step 477)

> **STATUS: roadmap step 477, opened 2026-12-22.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 3 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) of the re-architecture, "One file per theme". [D-9](../../../../REARCHITECTURE.md#what-the-owner-decides-first) placed phase 4d under [Priority 0](../../../../../GOALS.md#priority-0). Step 2 is [step 476](../S-476-add-theme-test/tasks.md): its test says what "a new theme is one file" means, and its [archive](../S-476-add-theme-test/archive.md#decisions) lists the walls between today's code and that test. This step takes down the wall that list gives to step 3 (wall 4: a theme with no row in a Python table keeps the base materials), and does what the list's decision 3 asks (the test must check the file's surface rows).

Today a theme's (a Purpose's, the field `dungeon_theme`) floor and wall colours and words are four Python tables in [`generators/semantics.py`](../../../../../generators/semantics.py), and its surfaces' recipe rows are in [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json) among rows that belong to no theme. After this step each of the 12 themes has one file, `rules/themes/<name>.toml`, with its colours, words and recipe rows. One loader reads the folder, and any more folders a setting names. The tables in `semantics.py` are built from the files; the theme rows leave the recipe file. No value changes, so no build changes.

The list of themes is still the Python list after this step, and name tests are still name tests: those are steps 4 to 6.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-477-req-1"></a>S-477-Req-1 | One loader reads a theme file and a folder of them: the shipped folder `rules/themes/`, and each folder the setting `EQ_S3D_THEMES` names. It sits in the `model` part, so `ai/schema.py` can read it at step 6. It refuses a bad file by naming the field ([`design.md`](design.md#the-loader)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-477-req-2"></a>S-477-Req-2 | Each of the 12 themes has one file, `rules/themes/<name>.toml`: its place in the list, its colours and words by role, where the colours hold, the tint that wears them, and its surfaces' recipe rows, with the values the code has today ([`design.md`](design.md#the-theme-file)). The rule editor lists and checks the files as it does every rule file | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-477-req-3"></a>S-477-Req-3 | The four palette tables' values leave [`generators/semantics.py`](../../../../../generators/semantics.py): `_THEME_PALETTES`, `_TINT_PALETTES`, `_DISTRICT_PALETTES` and `PURPOSE_PALETTES` are built from the theme files and keep their names, so every reader still imports them | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-477-req-4"></a>S-477-Req-4 | The 21 recipe rows keyed by a theme's name leave [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json); the recipe reader takes them from the theme files. Every Material_Name resolves to the recipe it had | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-477-req-5"></a>S-477-Req-5 | The "add one theme" test also checks that a surface of the made-up theme takes the file's recipe row, not the fallback. A probe shows wall 4 of the [step 476 archive](../S-476-add-theme-test/archive.md#decisions) is down. The setting's name and the file's shape are settled by a Decision | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-477-req-6"></a>S-477-Req-6 | No build changes: every commit is a `Move:`, the fast corpus passes before each with no re-record, the material snapshot and the tomb brief fixture come out the same, and no file phase 5 holds is edited | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

Phase 4d holds [`generators/semantics.py`](../../../../../generators/semantics.py), `generators/districts.py`, `generators/liquid_looks.py`, `generators/ladder.py`, [`ai/schema.py`](../../../../../ai/schema.py) and [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json). This step edits two of them: `generators/semantics.py` (task 3) and `styles/texture_recipes.json` (task 4). It reads `ai/schema.py` and edits none of the other three.

It edits none of phase 5's held files (`generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/`, `generators/shapes/`). The plan's "one line each in `geometry.py` and `layout.py`" is not this step's: neither file names a palette table or a recipe row.

## Not in this step

- Flags in place of name tests, and the liquid looks as a table in the file: phase 4d step 4. The loader accepts a `[liquids]` table and keeps it; nothing reads it yet.
- A default row in each table keyed by theme (doors, topology, decor rooms, lights, room purposes, scales): step 5. Those tables stay where they are, each with its own reader.
- The list of themes from the folder, and the web page's list: step 6. Each file carries its `place` now; nothing reads it yet. The test keeps its expected-failure mark until then.
- The check for a theme's name under `generators/`, the test that every theme has every colour role and surface, the mesh comparison: step 7.
- The brief reading the theme files: step 8. [`generators/theme_brief.py`](../../../../../generators/theme_brief.py) keeps reading `semantics`' names, which still hold the same values.
- Colour roles the code doesn't read (ceiling, trim, accent, metal, light): the loader takes them, no shipped file lists one ([`design.md`](design.md#where-the-plan-and-the-code-differ), point 6).
- A look in 3D: nothing here can be seen. A fresh-session check: phase 4d's next stop point is after step 4.
