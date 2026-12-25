# Requirements — S-503 The picked lava, dark water and slime (roadmap step 503)

> **STATUS: roadmap step 503, opened 2026-12-25.**
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

The owner picked three liquids on 2026-12-25, moving, from the art pipeline's second sheet: lava 3, dark water 2 and slime 3. They are painted and accepted. A build can't use them yet, for two reasons.

**A pack can't name one liquid.** The mesh knows three liquid materials: lava, water and slime. Which water or slime a zone has is said by its theme, and only the picture differs ([step 421](../S-421-painted-liquids/archive.md)). A pack is asked by the material's name. So a green slime in the pack would be the sanctum's blood and the cave's venom too, and dark water could only go in as every water there is.

**A pack can't say how large a liquid is.** Every liquid repeats every 100 units, which suits the coarse pictures we draw ourselves. The three were picked at 40. At 100 the lava is two and a half times too large, and it is already the coarsest thing in a forge ([P-5-395](../../OPEN.md#p-5-395)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-503-req-1"></a>S-503-Req-1 | In a dungeon built with no setting, lava, dark water and green slime are the three the owner picked, moving, and as large as they were picked | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-503-req-2"></a>S-503-Req-2 | A picture of one liquid fills that liquid alone: blood, venom, acid and sea water stay as they are until somebody paints them | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-503-req-3"></a>S-503-Req-3 | Dark water that falls down a shaft is the same water as the pool it falls into | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- The other liquids. Each stays as [step 421](../S-421-painted-liquids/requirements.md) paints it.
- Lava that runs down a wall: it is drawn with the pool's own picture, so it matches by itself.
- How wide a liquid may lie before its repeat shows. The art pipeline saw the lava's from straight above at 160 units; the widest lava in 24 random dungeons is 71.
