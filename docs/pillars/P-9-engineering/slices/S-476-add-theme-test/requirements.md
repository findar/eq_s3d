# Requirements — S-476 The "add one theme" test (roadmap step 476)

> **STATUS: roadmap step 476, opened 2026-12-22.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 2 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) of the re-architecture, "The 'add one theme' test, written before the work". [D-9](../../../../REARCHITECTURE.md#what-the-owner-decides-first) placed phase 4d under [Priority 0](../../../../../GOALS.md#priority-0). Step 1 is done ([step 469](../S-469-theme-brief/tasks.md), with its additions, steps 472 to 475). Steps 2 to 8 were waiting for phase 5's stop after its step 4; [step 471](../S-471-passage-parts/tasks.md) closed, so they run now.

The phase's goal is that a new theme (a Purpose, the field `dungeon_theme`) is one new file and no code. Today it is not: the 12 names are a Python list, the colours are Python tables, and several rule files must have a row for every name. This step writes the test that says what "one new file" means, before any of that work. The test puts one made-up theme file in a temporary folder, points the theme loader there, and builds a zone with it. It is marked as expected to fail until phase 4d step 6. The step also writes down every wall the test meets today, in order: that is the list of work for steps 3 to 6.

The step adds one test file and one fixture file. It moves no code, so no build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-476-req-1"></a>S-476-Req-1 | One test adds a made-up theme with one file and no code: it copies the theme file to a temporary folder, names that folder in the setting the theme loader will read, and in a fresh process checks that the name is offered, a plan keeps it, the spec carries its colours, words and water, and the zone builds and passes the walk gate and the format gate ([`design.md`](design.md#what-the-test-checks)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-476-req-2"></a>S-476-Req-2 | The test is a strict expected failure whose reason names phase 4d step 6, so it fails the run the day it starts to pass with its mark still on. It fails today for the right reason: the name is not offered. A test that only built a zone would pass today, because an unknown theme is dropped without an error | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-476-req-3"></a>S-476-Req-3 | The slice's [`archive.md`](archive.md) lists every wall between today's code and a passing test, in the order a build meets them, each with its file and the phase 4d step that takes it down ([`design.md`](design.md#the-list-of-work)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-476-req-4"></a>S-476-Req-4 | No build changes: the fast corpus passes before the commit with no re-record; no file phase 5 or phase 4d holds is edited | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

This step edits only two new files, `tests/test_add_theme.py` and `tests/fixtures/themes/made_up.toml`, and this slice's docs.

It edits none of phase 5's held files (`generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/`, `generators/shapes/`) and none of the files phase 4d's later steps hold (`generators/semantics.py`, `generators/districts.py`, `generators/liquid_looks.py`, `generators/ladder.py`, `ai/schema.py`, `styles/texture_recipes.json`). It reads them.

## Not in this step

- The theme loader, `rules/themes/` and one file per shipped theme: phase 4d step 3. This step names the setting the loader reads and drafts the file's fields; step 3 may change either, with a Decision in its archive and the same change to the test.
- Flags in place of name tests, default rows in the tables keyed by theme, the list from the folder: steps 4 to 6. Step 6 takes the test's mark off.
- The check for a theme's name under `generators/`, the mesh comparison test: step 7.
- A fresh-session check and the full corpus: phase 4d's next stop point is after step 4, and its close after step 8.
- A look in 3D: nothing here can be seen.
