# Requirements — S-487 An ossuary's bone walls, shelves and cornice (roadmap step 487)

> **STATUS: roadmap step 487, opened 2026-12-24.**
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

[Step 480](../../../P-9-engineering/slices/S-480-brief-structure-shapes/archive.md) gave an art tool the shape of the tomb's bone walls and trims. Painted from those shapes, the walls read as skulls and bones for the first time, and the layouts' own faults showed:

- Every skull is one drawing on a grid, a cartoon face with its jaw on. Real ossuary skulls have a tall round braincase, squarish eye holes, a pear-shaped nose hole and no lower jaw.
- Bone ends sit apart in level rows with dark between, where a real stack packs them until they touch.
- The wall set in mortar is single bones floating in mortar, with nothing bigger than a skull to see from across a room.
- The shelved wall has four tiers a tile and several uprights that cut bones in half.
- The knuckle cornice is two rows of bone ends that read as cut logs.

The owner chose new layouts from trial sheets, five options a round, drawn with these painters' own shapes. This step ports the chosen ones into the painter. Colour and light stay the art tool's.

Damage was tried and dropped: a cracked or jawed skull stands out, and when the tile repeats it shows as a pattern. Every skull is whole.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-487-req-1"></a>S-487-Req-1 | A skull is drawn after real ossuary skulls: a tall round braincase, squarish eye holes with bone seen inside, a pear-shaped nose hole, flared cheekbones, a short upper jaw with a row of teeth, no lower jaw, no damage. Every bone wall uses it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-487-req-2"></a>S-487-Req-2 | Bone ends are packed until they touch, their kinds mixed | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-487-req-3"></a>S-487-Req-3 | The wall of skulls is skulls of mixed sizes loosely packed with bone ends in the gaps; the stacked wall is two bands of skulls a tile with bone ends between; the wall set in mortar is a tight field of bone ends with two pillars a tile, each three long bones locked together from floor to ceiling, a skull seated on a bone laid across | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-487-req-4"></a>S-487-Req-4 | The shelved wall has three tiers a tile, thin planks and one upright a tile; no bone or skull is cut by the upright; a row of skulls stands on each plank with bone ends under it. Its brief structure names boards and upright as wood (`kind` 4) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-487-req-5"></a>S-487-Req-5 | An ossuary's cornice is a stone course: a thin twisted rope over a row of carved skulls, each the same, with clean teeth. It has a slot in [`styles/texture_sheet.json`](../../../../../styles/texture_sheet.json). The knuckle cornice goes if nothing else draws it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-487-req-6"></a>S-487-Req-6 | Each picture still tiles on all four edges, and only builds that draw these pictures change | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-487-req-7"></a>S-487-Req-7 | The cornice runs whole round the room: no gap in it where the wall goes on, its skulls and rope keep their size and shape through every corner, and it meets a curved ceiling as a mason would lay it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-487-req-8"></a>S-487-Req-8 | On every wall with skulls, the band and the ceiling cut no skull | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Order

This step records nothing (corpus, snapshot, brief fixture, pins, gallery) until phase 4d step 8 (S-486) has merged, since that step rewrites the tomb brief's fixture. The code may be written before.
