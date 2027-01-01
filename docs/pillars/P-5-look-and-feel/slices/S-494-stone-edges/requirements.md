# Requirements — S-494 Stone that meets its edges (roadmap step 494)

> **STATUS: roadmap step 494, opened 2026-12-25, closed 2027-01-01.**
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

[The blind look of 2026-12-25](../../../../acceptance/RESULTS-2026-12-25-blind.md) found four places where a picture is right and its place is wrong. A strip of wall lies across 116 of 420 doorway floors. The sides of pits and pools wear floor paving that starts again at every corner. Every carving in the wizard's lair loses its right side. And the brick rooms of two themes have no stone round any door.

A fifth came out of [the look beside real dungeons](../../../../acceptance/RESULTS-2026-12-25-control.md): a thin orange strip in the middle of a dark hall. It is the crack of lava down a pool's vent, which stands 2.5 over the floor while its lava lies 9 to 18 under it. From 58 of 100 places where the glow shows (76 of 130), none of its lava does.

Each has one cause in one function, named in [`design.md`](design.md), and so has a joint that runs on past a panel's corner, which failed an earlier look. None needs a new picture.

Added on 2026-12-26, from [a look for faults](../../../../acceptance/RESULTS-2026-12-26-faults.md): the picture of rock starts again at every corner of a pillar. That is right for bricks, but on a many-sided column each narrow face shows the same piece of rock, so one dark hollow stands side by side in rows all the way up. Judges marked it in 13 of 144 pictures.

Added later that day, from [a trial of the four new themes](../../../../acceptance/RESULTS-2026-12-26-trial.md): four small slips at doors and corners, each with its cause in one place ([task 12](cards/12-door-slips.md)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-494-req-1"></a>S-494-Req-1 | Every doorway in a laid wall has its frame, whatever the wall's set is called ([P-5-417](../../OPEN.md#p-5-417)) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-494-req-2"></a>S-494-Req-2 | No doorway's floor wears a wall's picture ([P-5-399](../../OPEN.md#p-5-399)) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-494-req-3"></a>S-494-Req-3 | The side of a pit, a pool or a sunken floor wears a wall's picture, unbroken round its rim but at one corner ([P-5-414](../../OPEN.md#p-5-414)) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-494-req-4"></a>S-494-Req-4 | A carved panel shows its whole carving, whoever drew it, and no side of it runs on from an upright joint ([P-5-416](../../OPEN.md#p-5-416), [P-5-405](../../OPEN.md#p-5-405)) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-494-req-5"></a>S-494-Req-5 | No glowing strip shows over a pit's rim with none of its lava in sight: a pool's vent is a low cup in its lava | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-494-req-6"></a>S-494-Req-6 | The picture of raw rock, earth or ice runs on round a pillar, a block or a platform with no break | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-494-req-7"></a>S-494-Req-7 | A stone doorway is one clean frame round its opening, and a rock wall's picture goes round a room without a break ([P-5-419](../../OPEN.md#p-5-419), [P-5-423](../../OPEN.md#p-5-423), both in part) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-494-req-8"></a>S-494-Req-8 | A doorway's floor is its passage's own, with no strip of another stone (it had a threshold until the look of 2026-12-31), a rail's posts stand on the floor, and two doorways side by side each have a whole head | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- New pictures.
- Paving courses that jump at an unframed door: stock lets them ([P-5-165](../../OPEN.md#p-5-165), [P-5-202](../../OPEN.md#p-5-202), parked).
- A rim round a sunken floor: once a matter of taste, now [step 497's task 14](../S-497-picked-shapes/tasks.md), since judges missed the edge.

## Held files

Tasks 2, 3, 4, 8, 11 and 12 edit files phase 5 holds, by name, in the gap before its step 5: `sill_material`, `register_sill` and `DOOR_SILL_DEPTH` in [`generators/geometry.py`](../../../../../generators/geometry.py), `_lay_door_sills` in [`generators/mesh/floors.py`](../../../../../generators/mesh/floors.py), `_add_lava` in [`generators/mesh/liquids.py`](../../../../../generators/mesh/liquids.py), `_set_walls` in [`generators/mesh/rooms.py`](../../../../../generators/mesh/rooms.py), `_add_solid` and `_add_features` in [`generators/mesh/features.py`](../../../../../generators/mesh/features.py), and for task 12 `_mouth_draws` and `room_mouths` in `generators/geometry.py` and `_surround_doors`, `add_outline_room` and `_wall_over_door` in `generators/mesh/rooms.py`.
