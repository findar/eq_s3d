# Requirements — S-480 Structure for bone walls and two trims (roadmap step 480)

> **STATUS: roadmap step 480, opened 2026-12-23.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

A fifth addition to step 1 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), after [step 479](../S-479-brief-structure-mouldings/archive.md), which left trims and bone walls without a structure.

A whole set of dungeon themes was painted from their briefs. Every picture was accepted but five, all the tomb's: its three bone walls and its two trims (a brick sill, a knuckle cornice). With no structure, an art tool can only repaint the layout picture, and those five came back the weakest.

Step 479 gave a rib's place and left its height to the art tool. That works for a rib, which is a line with a width. A wall of bones is its shapes and no more: a skull's dome and sockets, a bone's knobs. Where a piece lies doesn't say what it is. So for these two families alone the structure also gives the placeholder's own height, what each pixel is, and where a bone is hollow. It is a guide to the forms. How strongly it is lit, its material and its colour stay the art tool's.

The painter already works these shapes out before it colours them. Copying that code would mean keeping two random sequences in step by hand, so this step splits the painter's own shape code into functions the structure calls. That split changes no picture: every bone wall and trim the painter makes is hashed before and after.

Door surrounds get nothing, as in step 479: a doorway sheet is a pack picture with no recipe.

New files and new arrays only. No build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-480-req-1"></a>S-480-Req-1 | The bones and trim painters' shape code is split into functions of its own, and every picture they paint is the same bytes as before | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-480-req-2"></a>S-480-Req-2 | The brief writes a structure file for a wall of bones (stacked, set in mortar, a wall of skulls: a piece to each bone, the ground piece 0) and for a brick sill and a knuckle cornice | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-480-req-3"></a>S-480-Req-3 | Such a file also gives `relief` (the placeholder's own height), `kind` (ground, skull, bone, stone) and `hole` (where a bone is hollow), after the arrays every file has. [`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md) names them and says relief is a guide, not a demand | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-480-req-4"></a>S-480-Req-4 | The shapes given are the placeholder's own: the painter's functions, its seed, its order of draws | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-480-req-5"></a>S-480-Req-5 | No array that exists changes and no other family's file gains an array; two runs write the same bytes; no build changes | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

While this step runs, only its tasks edit these: `generators/textures/painters/crafted.py`, `generators/textures/structure.py`, `docs/BRIEF_FORMAT.md`, `tests/test_texture_structure.py`, `tests/fixtures/brief/`.
