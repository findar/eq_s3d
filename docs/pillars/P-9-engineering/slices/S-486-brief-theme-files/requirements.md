# Requirements — S-486 The brief reads the theme files (roadmap step 486)

> **STATUS: roadmap step 486, opened 2026-12-23.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 8 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) of the re-architecture, "The brief reads the theme files", and the phase's last step. [D-9](../../../../REARCHITECTURE.md#what-the-owner-decides-first) placed phase 4d under [Priority 0](../../../../../GOALS.md#priority-0). Steps 3 to 7 ([477](../S-477-theme-files/archive.md), [478](../S-478-theme-flags/archive.md), [481](../S-481-theme-defaults/archive.md), [484](../S-484-theme-list/archive.md), [485](../S-485-theme-checks/tasks.md)) made a theme one file and added the checks that keep it so. The brief an art tool reads still takes a theme's colours by way of the tables in `generators/semantics.py`.

Read against the code on 2026-12-23 ([`design.md`](design.md#what-the-brief-reads-today)):

1. **The read.** [`generators/theme_brief.py`](../../../../../generators/theme_brief.py) takes a theme's colours and words from `semantics.PURPOSE_PALETTES` and where they hold from `semantics._THEME_PALETTES`. Both tables are built from the theme files since step 3, so the values are already the files'. This step makes the brief read the loader, [`ai/themes.py`](../../../../../ai/themes.py), itself. The proof is the plan's: the committed tomb brief ([`tests/fixtures/brief/tomb/`](../../../../../tests/fixtures/brief/tomb/brief.json)) comes out the same, value for value.
2. **A gap the art tool met.** The brief names a material only when one of its sampled plans drew it. The tomb's ossuary walls are one of four bone walls, picked once for each District, and the tomb brief's 8 plans drew three of the four: the shelved bone wall is not in it. The art tool needs every look a role can pick, not only those a sample happened to draw. A theme's doorway frame has the same gap in two themes ([`design.md`](design.md#what-a-sample-misses)). This step makes the brief name them, each marked as not drawn. That adds entries to the brief, so it is a task of its own, after the read.

The brief is not part of a build: no module a build loads reads it, and no corpus case writes one ([`design.md`](design.md#no-build-changes)). So no build changes in this step.

This step's close is also the phase's close ([`design.md`](design.md#the-phases-done-when)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-486-req-1"></a>S-486-Req-1 | `brief.json`'s `colours` and `colours_hold` come from the theme's file through `ai.themes`, not from the palette tables of `generators/semantics.py`. For each of the 12 shipped themes and for no theme, `brief.json` is the same bytes before and after ([`design.md`](design.md#the-read)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-486-req-2"></a>S-486-Req-2 | The read changes no value of the tomb fixture: [`tests/test_theme_brief.py`](../../../../../tests/test_theme_brief.py) passes with no file under `tests/fixtures/brief/` edited by that commit ([`design.md`](design.md#the-proof)) | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-486-req-3"></a>S-486-Req-3 | The materials rules can say, for a room, every look each role it asks for could pick there, and can register a look's materials in a zone as a build that picked it does: the same names, colours and words ([`design.md`](design.md#every-look-a-role-can-pick)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-486-req-4"></a>S-486-Req-4 | The brief names every look a role asked for in its sampled plans can pick, and the theme's doorway frame, whether a plan drew it or not. Each entry of `slots.json` says whether a sampled plan drew it (`drawn`). An entry that was not drawn carries the same fields as one that was, made by the build's own functions ([`design.md`](design.md#how-the-brief-names-them)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-486-req-5"></a>S-486-Req-5 | No build changes: the fast corpus passes before each commit with no re-record, and the commit check is clean over the step ([`design.md`](design.md#no-build-changes)) | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-486-req-6"></a>S-486-Req-6 | The phase closes on its own "Done when", each line run by a fresh session and none taken from a report ([`design.md`](design.md#the-phases-done-when)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |

## Held files

Phase 4d holds [`generators/semantics.py`](../../../../../generators/semantics.py), [`generators/districts.py`](../../../../../generators/districts.py), [`generators/liquid_looks.py`](../../../../../generators/liquid_looks.py), [`generators/ladder.py`](../../../../../generators/ladder.py), [`ai/schema.py`](../../../../../ai/schema.py) and [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json). This step edits none of them. The phase lets go of them at this step's close.

While it runs this step holds the files it edits: [`generators/theme_brief.py`](../../../../../generators/theme_brief.py), [`generators/textures/brief.py`](../../../../../generators/textures/brief.py), [`scripts/texture_brief.py`](../../../../../scripts/texture_brief.py), [`generators/materials.py`](../../../../../generators/materials.py), [`tests/test_tag_materials.py`](../../../../../tests/test_tag_materials.py) and [`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md). No open slice's `Owns` names any of them (read 2026-12-23).

**It shares one folder, and does not hold it:** [`tests/fixtures/brief/tomb/`](../../../../../tests/fixtures/brief/tomb/brief.json). [Step 482](../../../P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md) owns it, and the art session has a `Behaviour:` commit to come there (the tomb ceiling's colour, in [`rules/themes/tomb.toml`](../../../../../rules/themes/tomb.toml) and `slots.json`). Task 3, the one task here that writes the fixture, starts only when that commit is on master ([`tasks.md`](tasks.md)). The art session will also change the bone walls' painted layouts later; whichever of the two lands second writes the fixture again from its own tree.

It edits no file [step 485](../S-485-theme-checks/requirements.md#held-files) holds (`scripts/check_parts.py`, `scripts/parts.toml`, `tests/test_check_parts.py`, `tests/test_theme_files.py`, `tests/test_pack_sheet_build.py`) and none phase 5 holds (`generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/`, `generators/shapes/`). If a task finds it needs a line in `scripts/parts.toml`, it stops and tells the lead ([`design.md`](design.md#the-part-map)).

## Not in this step

- A new field of `brief.json` for what else a theme's file holds (its flags, liquids, profile, wood, pools). Each is a new field and changes the fixture; the work that follows step 8 (intents, words and lore in the theme file, [the plan](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), "After step 8") designs what the brief gives of the file ([`design.md`](design.md#not-added)).
- The light: `brief.json`'s `light` still comes from [`rules/lights/districts.toml`](../../../../../rules/lights/districts.toml) through its own reader. That table stays where it is ([step 481](../S-481-theme-defaults/archive.md)).
- A look no sampled plan's room asked a role for. A room type the plans never drew is still missing; more seeds find more ([`design.md`](design.md#what-is-still-missed)).
- The Props of `props.json`: the same sampling, not changed here.
- The frame and the carved tiles a build gives a wall that was not drawn. No look of a role with more than one choice has any today ([`design.md`](design.md#what-is-still-missed)).
- Better words for a material whose words are only its name spelled out ("ossuary shelves wall").
- [`scripts/texture_gallery.py`](../../../../../scripts/texture_gallery.py), which also reads the palette tables of `semantics.py`: a tool, in no part, and not the brief.
- The palette tables in `generators/semantics.py`. They stay: builds read them.
- A look in 3D or in the browser: nothing a player sees changes.
