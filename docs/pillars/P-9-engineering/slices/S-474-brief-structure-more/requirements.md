# Requirements — S-474 Structure for vaults, cobbles and irregular paving (roadmap step 474)

> **STATUS: roadmap step 474, opened 2026-12-22.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

A third addition to step 1 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), after [step 473](../S-473-brief-structure/archive.md), which gave the brief a structure file for textures laid in a plain bond. The owner opened this on 2026-12-22 to run now.

An art tool can draw exact joints only where the brief says where the pieces are. Step 473 left out every texture whose pieces aren't a plain bond. This step reads out three more: a vault's bricks or courses, cobbles, and paving of irregular stones.

Cave rock has no pieces and gets none here: an art tool paints it whole. A ribbed or coffered vault, trims and bones are mouldings and shapes, not pieces; they stay without a structure.

New files only, in the format step 473 set. No build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-474-req-1"></a>S-474-Req-1 | The brief writes a structure file for a barrel vault (bricks in a running bond, in a herringbone, or coursed blocks), a corbelled vault's courses, cobbles or setts, and paving of irregular stones | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-474-req-2"></a>S-474-Req-2 | A piece laid on a slant (a herringbone brick) gives `dx` and `dy` along its own length and width; an irregular stone gives them from its own top left corner. [`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md) says so | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-474-req-3"></a>S-474-Req-3 | The joints given are the placeholder's own, also where its stones are drawn at random: the same seed gives the same stones | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-474-req-4"></a>S-474-Req-4 | Geometry only, as in step 473; no field that exists changes; two runs write the same bytes; no build changes and no held file is edited | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

While this step runs, only its task edits these: `generators/textures/structure.py`, `docs/BRIEF_FORMAT.md`, `tests/test_texture_structure.py`, `tests/fixtures/brief/`.
