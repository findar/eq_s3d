# Requirements — S-488 Rough walls that lean in (roadmap step 488)

> **STATUS: roadmap step 488, closed 2026-12-31.** Opened 2026-12-24. Leaning walls (requirements 1, 2, 3, 5 and 6) were dropped for now the same day: in the viewer the shapes don't show under the rock textures, and the painted pack makes flat walls read as rock ([task 3](cards/03-relief-pass.md#result)). What is left is the mine's galleries: requirements 4, 7, 8 and 9.
> Serves: Priority 1; G-1, G-2
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

Natural walls read too smooth and too flat. A cave room's wall wanders in plan, but every piece of it stands upright from floor to ceiling, so from inside it reads as a folded screen. A mine's gallery reads as a bored tunnel: look 459.3 failed on its walls a third time ([P-7-202](../../../P-7-engaging/OPEN.md#p-7-202)), with flat stretches of 24 u and one clean upright corner at each bend.

The approach: **break a natural wall into a few leaning facets, and only ever lean them in.** A wall's face may come into its room or corridor. It never goes out past the line the wall stands on, so nothing the layout placed is cut and no neighbour is breached. The rule holds for mines too: it was settled on 2026-12-24, and it drops the part of P-7-202's approach that had gallery sections step out as well as in. This step closes P-7-202 without that part.

It builds on what is there. [Step 459](../../../P-7-engaging/slices/S-459-hall-variety/archive.md#decisions) (tasks 10 and 11) made a mine's galleries wind, break and wear bare rock. This step changes how a broken wall is built, not which corridors break.

**Why this pillar.** The [working order](../../../README.md#working-order) puts a room's walls in P-5's layer, and the fault is in every natural room, not only in mines. The mine's galleries are [P-7](../../../P-7-engaging/PLAN.md)'s item, answered here.

**It departs from the stock measure, on purpose.** Stock walls stand within 3 degrees of upright over 0.95 to 1.00 of their area, caves included ([step 8's design](../S-8-room-walls/design.md), finding 1). This step takes a natural wall away from that, on the owner's decision; [`design.md`](design.md#the-stock-measure) says by how much.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-488-req-1"></a>S-488-Req-1 | A natural wall, in a room or a corridor, is broken into a few leaning facets. Which walls are natural comes from rule data: the wall style of the room, and the family of the wall's material. No theme's name is in the code. Built walls (dressed stone, brick, planks and their kind) stay flat | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-488-req-2"></a>S-488-Req-2 | Lean in only: no point of a wall stands past the wall's own plane on its outer side, in any theme, mines included | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-488-req-3"></a>S-488-Req-3 | Sealed: the wall keeps its line at the floor, the ceiling, every opening and every change of material, and no new edge is left with a face on one side only | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-488-req-4"></a>S-488-Req-4 | Walkable: every zone that passed the walk gate still passes it, and a corridor keeps 2 body heights of clear width, plan break and lean together | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-488-req-5"></a>S-488-Req-5 | Floors, ceilings and wall textures keep their shape: floors and ceilings do not move, and a texture on a leaning facet keeps its scale within 5% | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-488-req-6"></a>S-488-Req-6 | Decor still finds its walls: a prop hung on a wall or stood against one is placed on a leaning wall as on an upright one | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-488-req-7"></a>S-488-Req-7 | A mine's gallery has no long flat stretch and no single clean corner at a bend: its wall sections are about 8 u long, and the outer corner of a bend is cut across | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-488-req-8"></a>S-488-Req-8 | Low polygon counts hold: at most 25% more polygons in a natural zone of 30 rooms, and none in a zone with no natural wall | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-488-req-9"></a>S-488-Req-9 | How a mine's galleries read gets one look, with the painted pack. It also answers 459.3 | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- Ceilings, floors, stalactites and rocks.
- Walls that step out.
- The shaft walls of a ladder link and the walls along a bridge: they stay upright ([`design.md`](design.md#which-walls-are-natural)).
- Wilderness ground, cliffs and the walls of a city.

## Held files

Phase 5 of [the re-architecture](../../../../../AGENTS.md#the-re-architecture) holds `generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/` and `generators/shapes/`. This step runs in the gap before phase 5's step 5, and the lead allows it into these held files, and no others:

| Held file | Task | What changes |
|---|---|---|
| [`generators/geometry.py`](../../../../../generators/geometry.py) | 3 | `build_mesh`: its two loops note which polygons each room and corridor made, and one call at the end hands them to the new module |
| [`generators/geometry.py`](../../../../../generators/geometry.py) | 4 | the value of `ROUGH_SPACING` |
| [`generators/mesh/passage/winding.py`](../../../../../generators/mesh/passage/winding.py) | 4 | `_add_winding_leg`: the outer corner of a bend |

Everything else is in a new module, planned as `generators/wall_relief.py`, which phase 5 does not hold. [`design.md`](design.md#the-seam-and-phase-5) says why phase 5's later steps are no harder for it.
