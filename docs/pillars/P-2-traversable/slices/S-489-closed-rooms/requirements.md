# Requirements — S-489 Closed rooms (roadmap step 489)

> **STATUS: roadmap step 489, opened 2026-12-25.**
> Serves: Priority 3; G-1, G-2
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-2 Traversable](../../PLAN.md).

## Introduction

A player can see out of the level through gaps, and nothing in a build notices. On 2026-12-24 twelve dungeons, one for each theme, were built on seeds nobody picked (16 rooms each). Ten of them had see-through gaps at their doorways, 33 in all, and every one passed the walk gate. Faults planted on purpose pass it too: a room with no roof, a room with a wall gone, a 20 u hole in a floor with nothing under it, and a room whose walls face outwards (18 of 18, in three themes).

Two faults make the doorway gaps, and both are traced ([`design.md`](design.md#the-two-doorway-faults)). The approach: **first a check that looks for gaps the way a player meets them, then the two fixes, then a build is refused when the check finds a gap.** It answers [P-5-378](../../../P-5-look-and-feel/OPEN.md#p-5-378) and [P-5-410](../../../P-5-look-and-feel/OPEN.md#p-5-410), two sightings of the same faults.

**Why this pillar.** The walk gate is P-2's. This is the half of it that was never built: it proves the floor can be walked, not that the room is there.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-489-req-1"></a>S-489-Req-1 | A check says whether a built dungeon is closed: from every place a player can stand, each look meets a face turned to them. For each gap it gives the room or corridor, the point, the size and a place it is seen from | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
| <a id="s-489-req-2"></a>S-489-Req-2 | It finds each kind of planted fault: a missing roof, a missing wall, a hole of 6 u in a floor, walls turned outwards, and a missing triangle over a doorway. It raises nothing on a closed zone | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
| <a id="s-489-req-3"></a>S-489-Req-3 | No doorway of the twelve zones has a gap, nor the doorways of P-5-378 and P-5-410 | [P-2-Req-2](../../PLAN.md#p-2-req-2) |
| <a id="s-489-req-4"></a>S-489-Req-4 | A dungeon with a gap is refused as one that can't be walked is: its seed is logged with the reason and another is drawn. The check adds at most 2 s to a 16-room dungeon | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
| <a id="s-489-req-5"></a>S-489-Req-5 | The four kinds of gap that are left are closed: the open undersides of stair-rail posts, a wall whose foot lifts off its floor, the holes at the top of a goblin's pit, and the side of a pit's ramp that faces the wrong way | [P-2-Req-2](../../PLAN.md#p-2-req-2) |
| <a id="s-489-req-6"></a>S-489-Req-6 | A doorway is open over its passage's whole width: no piece of the room's own wall stands in it | [P-2-Req-2](../../PLAN.md#p-2-req-2) |
| <a id="s-489-req-7"></a>S-489-Req-7 | A one-way drop's floor ends at the wall it comes through: no strip of it hangs in the room below with its underside open | [P-2-Req-2](../../PLAN.md#p-2-req-2) |
| <a id="s-489-req-8"></a>S-489-Req-8 | Whoever asks for a seed that is refused is told on the page, in plain words, what is wrong with it and what to do next | [P-2-Req-1](../../PLAN.md#p-2-req-1) |

## Not in this step

- Cities, wilderness and outdoor dungeons. A city's roofs are drawn as sky on purpose ([P-5-179](../../../P-5-look-and-feel/OPEN.md#p-5-179)) and a landscape is open.
- Placed models (props, trees, doors): the check reads the zone's own mesh.
- Hairline cracks under 0.06 u. They are counted, not refused.
- Whether a doorway looks good. This step closes it; a frame round it is other work.

## Held files

Phase 5 of [the re-architecture](../../../../../AGENTS.md#the-re-architecture) holds `generators/mesh/`. This step runs in the gap before phase 5's step 5, and the lead allows it into these held files, and no others:

| Held file | Task | What changes |
|---|---|---|
| [`generators/mesh/passage/rough.py`](../../../../../generators/mesh/passage/rough.py) | 2 | `_add_rough_leg`: one corner of one roof face |
| [`generators/mesh/rooms.py`](../../../../../generators/mesh/rooms.py) | 2 | `add_outline_room`: the wall over a door where the roof crosses the door's top |
| [`generators/mesh/bridges.py`](../../../../../generators/mesh/bridges.py) | 3 | `_rail_posts`: a post's foot |
| [`generators/geometry.py`](../../../../../generators/geometry.py), [`generators/mesh/passage/door_ends.py`](../../../../../generators/mesh/passage/door_ends.py), [`generators/mesh/floors.py`](../../../../../generators/mesh/floors.py) | 3 | `_edge_cut` and its two callers, `_trim_door_ends` and `_cut_sill`: a wall's outline is never folded |
| [`generators/mesh/pits.py`](../../../../../generators/mesh/pits.py) | 3 | `_add_pit_ramp`: the wall and the lip at the top of a pit |
| [`generators/mesh/features.py`](../../../../../generators/mesh/features.py) | 3 | `_add_cut_ramp`: the ramp's side is turned to the pit |

It starts after [step 488](../../../P-5-look-and-feel/slices/S-488-rough-walls/tasks.md)'s task 4 is merged, because both re-record the corpus.
