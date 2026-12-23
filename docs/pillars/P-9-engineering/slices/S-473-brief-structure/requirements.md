# Requirements — S-473 The brief gives each texture's structure (roadmap step 473)

> **STATUS: roadmap step 473, opened 2026-12-22.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

A second addition to step 1 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) of the re-architecture, after [step 472](../S-472-brief-layouts/archive.md). The owner opened it on 2026-12-22 to run now.

The pictures this project paints are placeholders: the art that ships is made outside it, from the brief, and comes back as a pack. Trials of an art tool ([the research log](../../../../RESEARCH.md#painting-textures-with-an-image-model-steering-against-assembling-dec-2026)) showed two things. A tool that repaints the placeholder can only re-shade it. And joints must be clear and straight, which no image model promises; a tool that draws the joints itself can, if it knows exactly where each stone or board is.

So the brief gives each texture's structure as numbers: which piece each pixel belongs to, where the pixel sits in its piece, and how far it is from the piece's edge. That is what the mesh depends on, and the painters work it out already. The brief gives no height, bevel, light or mark: how a texture is shaded is the art tool's business, and this project stores no art settings for it.

New files and one new field, so the format number stays 1. No build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-473-req-1"></a>S-473-Req-1 | For a texture laid in pieces (dressed stone, brick, a doorway frame's strips, paving in a bond, a deck of boards, and a carved band or panel on such a wall), the brief folder holds `structure/<material>.npz`: per pixel the piece, the offset in the piece, the piece's size and the distance to the piece's edge, with the joint's width; a carved tile also marks where the carving sits. Each slot names it in `structure_file`, or `null` where the texture has no pieces or the brief can't yet give them | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-473-req-2"></a>S-473-Req-2 | The structure is the placeholder's own: the joints it gives are where the layout picture's joints are | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-473-req-3"></a>S-473-Req-3 | The structure holds geometry only: no height, bevel, light, colour or mark | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-473-req-4"></a>S-473-Req-4 | [`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md) describes the file and each array, and lists which kinds of texture have one | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-473-req-5"></a>S-473-Req-5 | No field that exists changes; the command writes the same bytes again on the same machine; no build changes and no held file is edited | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

While this step runs, only its task edits these: `generators/textures/brief.py`, `generators/textures/structure.py` (new), `docs/BRIEF_FORMAT.md`, `tests/test_theme_brief.py`, `tests/test_texture_structure.py` (new), `tests/fixtures/brief/`.

It reads without editing the painters under `generators/textures/painters/` and `generators/textures/matched.py`.

## Not in this step

- Structure for cave rock, a vault, trims, bones, metal, polished slabs, cobbles and natural paving: `null` for now. Each needs its painter's layout read out, a family at a time.
- Any height map, and whether a mark is flush, raised or sunk: the art tool's.
- The art tool itself, which lives outside this repository.
