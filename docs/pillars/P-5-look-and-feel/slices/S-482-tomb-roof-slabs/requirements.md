# Requirements — S-482 A tomb's ceiling of roof slabs (roadmap step 482)

> **STATUS: roadmap step 482, opened 2026-12-23.**
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

A tomb's ceiling is a barrel vault of bricks laid in a herringbone. Seen from below it reads as a floor: a herringbone is a paving pattern. Real tombs are roofed with long stone slabs laid from wall to wall, their joints running one way, darker than the walls.

A theme gets a ceiling of its own only from the `vault` recipe family, so the slabs have to be a vault. The family's running bond lays bricks of one fixed size, 64 by 32 pixels, written in the painter. This step makes that size a setting of the recipe, `block`, with today's size as its default, and then sets the tomb's ceiling to a running bond of slabs 256 by 128 pixels: one slab a tile long, two rows to a tile.

The size is a recipe setting in [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json) and a number in the theme's file. It is a new size of the room surface slot's vault, not a new kind of texture part, so [`styles/texture_sheet.json`](../../../../../styles/texture_sheet.json) gains no slot.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-482-req-1"></a>S-482-Req-1 | A vault's running bond takes its brick's size from the recipe's `block`; left out, it is 64 by 32 and every picture is the bytes it was | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-482-req-2"></a>S-482-Req-2 | The brief's structure for such a vault uses the same size, so its joints lie where the picture's do | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-482-req-3"></a>S-482-Req-3 | A tomb's ceiling is a running bond of roof slabs 256 by 128 pixels, a step darker than its walls; only builds that draw `tomb_ceiling` change | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-482-req-4"></a>S-482-Req-4 | How the ceiling reads from below gets a look in [`docs/acceptance/LOOKS.md`](../../../../acceptance/LOOKS.md) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Held files

While this step runs, only its tasks edit these: `generators/textures/painters/crafted.py` (the `vault` painter's running bond), `generators/textures/structure.py` (`_vault`), `styles/texture_recipes.json` (the `vault` defaults), `rules/themes/tomb.toml` (the ceiling row), `tests/fixtures/brief/tomb/`.
