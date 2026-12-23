# Requirements — S-472 The brief's plain layout pictures and slot words (roadmap step 472)

> **STATUS: roadmap step 472, opened 2026-12-22.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

An addition to step 1 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) of the re-architecture ([step 469](../S-469-theme-brief/archive.md), the theme brief, format 1). The owner opened it on 2026-12-22 to run now, as step 1 did; phase 4d's steps 2 to 8 still wait for phase 5's stop.

An art tool is meant to read the brief folder and nothing else ([`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md)). Two trials of such a tool showed it can't yet ([the research log](../../../../RESEARCH.md#painting-textures-with-an-image-model-steering-against-assembling-dec-2026)):

- **It needs each material's picture with no guide lines on it, at tile size.** An image model keeps the stones, boards or plates it is given and can't be trusted to invent them. The brief's `templates/` are marked-up sheets, so the trial tool had to import this project to draw the plain picture.
- **It needs the theme's words for each slot.** `brief.json` has words for the floor and the wall, and nothing says which slot takes which.

Both are new files and fields, so the format number stays 1. No build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-472-req-1"></a>S-472-Req-1 | The brief folder holds `layouts/<material>.png` for every slot that has a picture: the generator's own picture, `tile_px` square, with no guide lines, labels or border; each entry of `slots.json` names it in `layout_file`, or `null` where there is none | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-472-req-2"></a>S-472-Req-2 | Each entry of `slots.json` holds `words`: what the texture shows, in the words the build's material already carries. A floor and a wall carry the theme's, and a door frame, band or panel names its wall's. The brief writes no words of its own (first asked as a `slot_words` table in `brief.json`; [the archive](archive.md#decisions) says why not) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-472-req-3"></a>S-472-Req-3 | [`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md) describes the new files and fields, and says the layout is the picture an art tool repaints while `templates/` is for a person | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-472-req-4"></a>S-472-Req-4 | No field that exists changes its name, meaning or order; the command writes the same files again on the same machine; no build changes and no held file is edited | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

While this step runs, only its task edits these: `generators/textures/brief.py`, `generators/theme_brief.py`, `docs/BRIEF_FORMAT.md`, `tests/test_theme_brief.py`, `tests/fixtures/brief/`.

It edits none of phase 5's held files, and reads without editing `generators/semantics.py`.

## Not in this step

- Words by builder, group or condition, and signs: the [builders and history proposal](../../../../research/builders_and_history.md), step 4.
- A layout with boards drawn in it for the timber wall: content work on one recipe.
- Anything about Props; `props.json` is unchanged.
- The art tool itself, which lives outside this repository.
