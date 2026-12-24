# Requirements — S-484 The list of themes comes from the theme files (roadmap step 484)

> **STATUS: roadmap step 484, opened 2026-12-23.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 6 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) of the re-architecture, "The list comes from the folder". [D-9](../../../../REARCHITECTURE.md#what-the-owner-decides-first) placed phase 4d under [Priority 0](../../../../../GOALS.md#priority-0). [Step 481](../S-481-theme-defaults/tasks.md) (step 5) left one thing a new theme cannot get from its file: a place in the list of themes ([step 481 archive](../S-481-theme-defaults/archive.md#decisions), decision 9). That is wall 1 of the [step 476 archive](../S-476-add-theme-test/archive.md#decisions), and the last.

The list is `VALID_DUNGEON_THEMES` in [`ai/schema.py`](../../../../../ai/schema.py), 12 names written out. Every reader takes that one list: the plan's check, the six rule-file checks, the rule editor's pick lists, the command line, and the server's listing that fills the web page's Theme list, on a local server and in the GitHub Pages build alike ([`design.md`](design.md#who-reads-the-list)). The loader of theme files, [`ai/themes.py`](../../../../../ai/themes.py), already gives the themes in the order of their `place`, and for the shipped files that order is the written list's.

After this step the list is built from the files when `ai/schema.py` loads. The name stays, and it stays a list. A theme file in a folder the setting `EQ_S3D_THEMES` names is in the list at its `place`, in every reader, with no code. The "add one theme" test passes and loses its mark. For the 12 shipped themes the list is the same 12 names in the same order, so no build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-484-req-1"></a>S-484-Req-1 | `VALID_DUNGEON_THEMES` is built from the theme files (`ai.themes.themes()`: the shipped folder, then each folder the setting names), in the order of each file's `place`. No theme's name is written out for it. The name stays in `ai/schema.py` and stays a list ([`design.md`](design.md#the-source-of-the-list)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-484-req-2"></a>S-484-Req-2 | Every reader of the list holds a setting's theme, at its place: the plan's check, the rule-file checks, the rule editor's names, the command line and the server's listing. A test in a fresh process holds each of them ([`design.md`](design.md#who-reads-the-list)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-484-req-3"></a>S-484-Req-3 | The web page's Theme list comes from the same source, in the files' order, on a local server and in the Pages build. A test holds the listing to the files and holds the theme files to the Pages bundle; no look ([`design.md`](design.md#the-web-page-and-the-pages-build)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-484-req-4"></a>S-484-Req-4 | [`tests/test_add_theme.py`](../../../../../tests/test_add_theme.py) passes with no mark and no other edit to its checks: a made-up theme that is one file builds, and passes the walk gate and the format gate, from its file alone. The mark comes off in the commit that builds the list, so no commit leaves the full run red ([`design.md`](design.md#the-mark)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-484-req-5"></a>S-484-Req-5 | No build changes: every commit is a `Move:`, the fast corpus passes before each with no re-record, and a script shows the list and each copy of it equal before and after, its result in the commit body ([`design.md`](design.md#no-build-changes)) | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

Phase 4d holds [`generators/semantics.py`](../../../../../generators/semantics.py), [`generators/districts.py`](../../../../../generators/districts.py), [`generators/liquid_looks.py`](../../../../../generators/liquid_looks.py), [`generators/ladder.py`](../../../../../generators/ladder.py), [`ai/schema.py`](../../../../../ai/schema.py) and [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json). This step edits `ai/schema.py` only. It also edits files the phase's list does not name: [`tests/test_add_theme.py`](../../../../../tests/test_add_theme.py), [`tests/test_theme_files.py`](../../../../../tests/test_theme_files.py), [`tests/conftest.py`](../../../../../tests/conftest.py), [`scripts/rule_feature_survey.py`](../../../../../scripts/rule_feature_survey.py) and [`scripts/sweep_themed_navigability.py`](../../../../../scripts/sweep_themed_navigability.py), and adds `tests/test_theme_list.py`. No open slice's `Owns` names any of them (read 2026-12-23). While this step runs it holds all six, and `ai/schema.py`.

`tests/conftest.py` is read by every test run. Task 3 adds a few lines at its top and nothing else; no other work edits its top while this step runs.

It edits no file phase 5 holds. [`generators/geometry.py`](../../../../../generators/geometry.py), which phase 5 holds, reads the theme files itself (`_digging_races`, line 264) and does not read the list.

## Not in this step

- A reader edited to read the files itself. Each reader keeps its `from ai.schema import VALID_DUNGEON_THEMES`; the list it gets is the built one ([`design.md`](design.md#who-reads-the-list)).
- A theme file added while a process runs. The list is taken once, when `ai/schema.py` loads; a file saved by the rule editor shows after a restart, as its colours do today ([`design.md`](design.md#risks), risk 5).
- The check for a theme's name in quotes under `generators/`, the test that every theme has every colour role and surface, and the mesh comparison with a pack: step 7.
- The brief reading the theme files: step 8.
- The comments in three rule files and two web files that name `ai/schema.py` as the list's home: they stay true ([`design.md`](design.md#written-copies)).
- A look in 3D or in the browser: the list on the page is the same 12 names in the same order, and a test holds that.
