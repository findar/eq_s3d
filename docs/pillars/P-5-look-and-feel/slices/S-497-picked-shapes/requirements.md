# Requirements — S-497 Boulders and corner trims, from a pick (roadmap step 497)

> **STATUS: roadmap step 497, opened 2026-12-25.**
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

Two shapes give our dungeons away, and neither has one right answer, so each is drawn five ways for the owner before one is built.

**Boulders** ([P-5-32](../../OPEN.md#p-5-32)). A boulder is its outline on the floor, pulled straight up and cut off flat. All 51 in twelve random dungeons are such blocks, and people who don't know the project call them crates.

**Corners** ([P-5-411](../../OPEN.md#p-5-411)). Where a picture band such as the tomb's skulls turns a room's corner, two pictures meet at a bare edge. A mason hides such a joint behind a stone that stands over the corner. One trim, built for any band and any wall, also does away with the rule that eases each wall's picture to a whole number of skulls.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-497-req-1"></a>S-497-Req-1 | A boulder looks like a rock: its sides lean in unevenly, its top is broken, and it has few faces | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-497-req-2"></a>S-497-Req-2 | A boulder keeps the ground it stands on, so no layout, walk or decor changes for it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-497-req-3"></a>S-497-Req-3 | Where a picture band turns a corner, inner or outer, a trim covers the joint, for any band and any laid wall | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-497-req-4"></a>S-497-Req-4 | The owner picks each shape from five, drawn in a real room | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- Sunken courts, and rock columns wider at the foot: recorded with P-5-32, not asked for.
- Trim on corners with no band: a plain wall's corner is right as it is.

## Held files

Tasks 3 and 6 edit files phase 5 holds ([`generators/room_features.py`](../../../../../generators/room_features.py), [`generators/mesh/`](../../../../../generators/mesh), [`generators/shapes/`](../../../../../generators/shapes)), by name, in the gap before its step 5.
