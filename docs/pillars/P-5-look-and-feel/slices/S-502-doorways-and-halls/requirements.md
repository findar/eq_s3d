# Requirements — S-502 Doorways in rock, and halls with nothing in them (roadmap step 502)

> **STATUS: roadmap step 502, opened 2026-12-25.**
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

[The blind look](../../../../acceptance/RESULTS-2026-12-25-blind.md) and [the look beside real dungeons](../../../../acceptance/RESULTS-2026-12-25-control.md) name two faults that no step covered. Each was traced to its cause on 2026-12-25 and checked by a second agent, which built the dungeons again.

**A doorway cut in rock can't be seen, or looks like a square hole.** A passage dug in rock wears the wall picture of the room it leaves, so nothing changes past the door. Only the underside of its roof is darker, and it shows alone, as a dark board on the wall. The hole itself is ruler-straight: two upright sides and a level top, and 42 of the 141 rock passages in twelve random dungeons are square from end to end. 269 of those dungeons' 409 doorways are rock on both sides. Real dungeons mostly escape this another way: most of their openings in raw rock reach up to the room's roof. The Hole has our very case, a small opening with rock over it, and there its top corners are cut off and its inside is less than half as light as the wall round it.

**A hall stands as one bare box.** A room's recipe places pillars, altars and platforms without knowing how large the room is. A line rolls out, or doesn't fit, or was never there, and nothing looks at what is left. In 30 of the 192 rooms of the twelve dungeons a circle of bare floor over 39 units in radius remains, room for a giant to lie down in. Judges called 19 of 30 pictures taken in such rooms empty or dull, and 7 of 71 taken in the others.

Real dungeons have stretches as wide. By floor area there are as many as in ours. So the reason for the second is what the judges saw in our rooms, not a measure of theirs.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-502-req-1"></a>S-502-Req-1 | No large room of a dungeon stands as one bare box: where no Feature breaks its floor up, pillars do | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-502-req-2"></a>S-502-Req-2 | A doorway cut in rock reads as an opening from anywhere in the room: the passage behind it is darker than the wall round it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-502-req-3"></a>S-502-Req-3 | A doorway cut in rock, and a long level passage behind it, looks dug: not square, in a shape the owner picks from five | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-502-req-4"></a>S-502-Req-4 | Neither costs a walk, a gap or a place that sees out | [P-2-Req-1](../../../P-2-traversable/PLAN.md#p-2-req-1) |

## Not in this step

- An opening that runs up to the room's roof, as most real ones do. It was tried by lifting the opening's top: the dark underside only grows. Doing it well changes the layout.
- A room under the limit that a judge called bare (three pictures). A second, lower limit was tried: it reaches one of them, changes 18 more rooms in 1,152, and rests on one judge's mark.
- Dungeons of the classic layout, which take no Features at all.
- The rooms with a laid floor under raw rock walls in the mine, the ruin, the ice keep, the tomb and the sanctum: noted while [the forge's floor](../S-500-misfits/tasks.md) was traced, and not judged yet.

## Held files

Tasks 1, 4 and 5 edit files phase 5 holds ([`generators/room_layouts.py`](../../../../../generators/room_layouts.py), [`generators/mesh/`](../../../../../generators/mesh)), by name, in the gap before its step 5.
