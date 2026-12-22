# Requirements — S-469 The theme brief, format 1 (roadmap step 469)

> **STATUS: roadmap step 469, drafted 2026-12-22 for the lead to open.**
> Serves: Priority 0; G-5, G-4
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 1 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) of the re-architecture, "The theme brief, format 1". [D-9](../../../../REARCHITECTURE.md#what-the-owner-decides-first) placed it under [Priority 0](../../../../../GOALS.md#priority-0): this step runs now, beside phase 5; steps 2 to 8 wait for phase 5's stop after its step 4.

An art tool in its own repository should be able to read what art a theme (a Purpose, the field `dungeon_theme`) needs and make an asset pack for it. Today `python scripts/texture_brief.py --theme <theme>` writes half of that: `brief.md`, `slots.json`, a `pack.toml` to fill in, a template picture per material and a check script, all about textures. Nothing says which Props a theme asks for, the theme's colours are Python tables, and the Prop art style is prose ([`docs/PROP_STYLE.md`](../../../../PROP_STYLE.md)).

This step makes the same command also write `brief.json` and `props.json`, puts the Prop art style in a data file, `styles/art_style.json`, writes the format down in `docs/BRIEF_FORMAT.md` and commits one brief as a fixture. It gathers from the code as it is and moves nothing: no build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-469-req-1"></a>S-469-Req-1 | `python scripts/texture_brief.py --theme <theme>` writes, beside what it writes today, `brief.json`: the format number, the theme's colours and words as the code has them, its light, and the art style ([`design.md`](design.md#briefjson)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-469-req-2"></a>S-469-Req-2 | The same command writes `props.json`: each kind of Prop the theme's decor rules ask for in the plans it samples, with its category, the mounts it is asked at, whether it is solid, and the pack limits of [`rules/packs.toml`](../../../../../rules/packs.toml) ([`design.md`](design.md#propsjson)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-469-req-3"></a>S-469-Req-3 | `styles/art_style.json` holds the numbers and rules of the Prop style guide and the Prop budgets as data; the brief copies it whole; no number in it differs from the two guides | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-469-req-4"></a>S-469-Req-4 | `docs/BRIEF_FORMAT.md` describes the folder and every field of `brief.json`, `props.json` and `styles/art_style.json`: its meaning, its unit and where its value comes from, and when the format number changes | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-469-req-5"></a>S-469-Req-5 | The tomb brief's data files are committed as a fixture, and the command writes the same files again on the same machine ([`design.md`](design.md#the-fixture)) | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-469-req-6"></a>S-469-Req-6 | No build changes: the fast corpus passes before every commit and the full corpus at the step's check, with no re-record; no file phase 5 holds is edited | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

While this step runs, only its tasks edit these (the lead names them in [`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture", at integration): `scripts/texture_brief.py`, `generators/theme_brief.py` (new), `styles/art_style.json` (new), `docs/BRIEF_FORMAT.md` (new), `tests/fixtures/brief/` (new).

It also edits [`docs/PROP_STYLE.md`](../../../../PROP_STYLE.md) (its opening lines) and [`scripts/parts.toml`](../../../../../scripts/parts.toml) (one line in the `app` part). It reads, and does not edit, [`generators/semantics.py`](../../../../../generators/semantics.py), [`generators/decor/rules.py`](../../../../../generators/decor/rules.py), [`generators/tags.py`](../../../../../generators/tags.py), [`generators/conditions.py`](../../../../../generators/conditions.py), [`packs/rules.py`](../../../../../packs/rules.py) and [`generators/textures/brief.py`](../../../../../generators/textures/brief.py).

It edits none of phase 5's held files (`generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/`, `generators/shapes/`), nor any file phase 4d's later steps hold (`generators/semantics.py`, `generators/districts.py`, `generators/liquid_looks.py`, `generators/ladder.py`, `ai/schema.py`, `styles/texture_recipes.json`).

## Not in this step

- One file per theme, flags in place of name tests, the list of themes from a folder: phase 4d steps 3 to 6. The brief reads the code's tables until step 8 points it at the theme files.
- The "add one theme" test: step 2.
- Flags and behaviour behind a theme's name (`ISLAND_THEMES`, `LAVA_THEMES`, the liquid looks): step 4 makes them flags; format 1 leaves them out.
- Colour roles the code doesn't read (ceiling, trim, accent, metal): step 3 may list them. A theme's own vaulted ceiling is in `slots.json` already, as a material.
- Props for wilderness Sites: their recipes are chosen by the build's placement, which the brief doesn't run.
- A brief for every theme at once, and an art tool that reads it: the tool lives in its own repository.
