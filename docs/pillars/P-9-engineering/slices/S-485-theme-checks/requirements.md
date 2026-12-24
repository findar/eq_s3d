# Requirements — S-485 Checks that keep themes in their files (roadmap step 485)

> **STATUS: roadmap step 485, opened 2026-12-23.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 7 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) of the re-architecture, "Checks that keep it true". [D-9](../../../../REARCHITECTURE.md#what-the-owner-decides-first) placed phase 4d under [Priority 0](../../../../../GOALS.md#priority-0). Steps 3 to 6 ([477](../S-477-theme-files/archive.md), [478](../S-478-theme-flags/archive.md), [481](../S-481-theme-defaults/archive.md), [484](../S-484-theme-list/archive.md)) took every theme's name out of the code: a theme is one file, code asks what a theme has, and the list is built from the files. Nothing yet stops a name being written back.

The plan lists three checks. Read against the code on 2026-12-23 ([`design.md`](design.md#the-survey)):

1. **The part check fails on a theme's name in quotes.** No line of the product compares a theme by name or keys a table by one today. Ten string constants in five modules still equal a theme's name, and each is a name of something else: a style profile called `cave`, a room type called `warren`, and words a person types (`tomb`, `temple`, `cave`). The check records those, with what each is, and fails on any other.
2. **A test proves every theme has every colour role and every surface.** Every shipped theme has both colour roles the code reads. Not every theme has a recipe row for every surface: 15 of the 36 take the recipe file's fallback ([step 477 design](../S-477-theme-files/design.md), point 4). The test holds what is true: every role any theme lists is in every theme's file, every surface of every theme resolves to a recipe, and which take the fallback is pinned.
3. **A test compares the world mesh with and without a pack of texture sheets.** A build made twice at one seed, with and without such a pack, already exists in the suite; the test reads the world mesh from both and holds positions and triangles the same.

No name moves out of code in this step, because none is left to move: no product module is edited, so no build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-485-req-1"></a>S-485-Req-1 | `python scripts/check_parts.py` fails when a string constant in a module of the part map's folders, or in `main.py`, is a shipped theme's name, unless the part map records it. The names come from the theme files' names, so the check writes none. A docstring, a comment and a name inside longer text are not constants that are a name ([`design.md`](design.md#the-check)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-485-req-2"></a>S-485-Req-2 | The recorded list says, for each module and name, how many constants there are and what the name is there. One more than recorded fails, and so does one fewer, so a new use can't hide behind a recorded one. A line with no reason fails. The check never writes this list ([`design.md`](design.md#the-recorded-list)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-485-req-3"></a>S-485-Req-3 | A test holds every shipped theme to every colour role any shipped theme lists, each with a colour and words, and holds every surface of every shipped theme to a recipe of a known family. The themes and surfaces that take the fallback are pinned by name ([`design.md`](design.md#every-role-and-every-surface)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-485-req-4"></a>S-485-Req-4 | A test holds the world mesh of one seed, built with and without a pack that carries texture sheets, to the same positions and the same triangles. It uses the two builds the suite already makes. A difference is a finding to report, not a test to loosen ([`design.md`](design.md#the-mesh-comparison)) | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-485-req-5"></a>S-485-Req-5 | No build changes: no module a build loads is edited, the fast corpus passes before each commit with no re-record, and the commit check is clean over the step ([`design.md`](design.md#no-build-changes)) | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

Phase 4d holds [`generators/semantics.py`](../../../../../generators/semantics.py), [`generators/districts.py`](../../../../../generators/districts.py), [`generators/liquid_looks.py`](../../../../../generators/liquid_looks.py), [`generators/ladder.py`](../../../../../generators/ladder.py), [`ai/schema.py`](../../../../../ai/schema.py) and [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json). This step edits none of them.

While it runs this step holds the five files it edits: [`scripts/check_parts.py`](../../../../../scripts/check_parts.py), [`scripts/parts.toml`](../../../../../scripts/parts.toml), [`tests/test_check_parts.py`](../../../../../tests/test_check_parts.py), [`tests/test_theme_files.py`](../../../../../tests/test_theme_files.py) and [`tests/test_pack_sheet_build.py`](../../../../../tests/test_pack_sheet_build.py). No open slice's `Owns` names any of them (read 2026-12-23).

`scripts/parts.toml` is the one other work is likely to want: a slice that adds a module adds its line there. While this step runs, such a line goes through this step's branch.

It edits no file phase 5 holds, and the check finds nothing in them: no string constant in [`generators/geometry.py`](../../../../../generators/geometry.py), `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/` or `generators/shapes/` is a theme's name ([`design.md`](design.md#the-files-phase-5-holds)).

## Not in this step

- A name moved out of code into a theme file or a rule file. The survey found none that is a theme's ([`design.md`](design.md#the-survey)).
- The three tables in [`generators/layout.py`](../../../../../generators/layout.py) keyed by the style profile `cave` moved into data. They name a profile, not a theme; they are recorded ([`design.md`](design.md#not-moved)).
- The room type `warren` renamed. Its name is in saved specs and rule files; a rename changes builds.
- A recipe row written into the seven theme files that lack one for a surface. That is content work, and may change a build ([`design.md`](design.md#every-role-and-every-surface)).
- Example text in error messages that names a theme (`when = { theme = "temple" }`). It stays: it is no test and no key ([`design.md`](design.md#what-the-check-does-not-see)).
- `scripts/`, `tests/` and `web/src/`. The first two are tools and hold case lists by name; the page holds no theme ([`design.md`](design.md#where-it-looks)).
- The brief reading the theme files: step 8.
- A look in 3D or in the browser: nothing a player sees changes.
