# Archive — S-507 What the fourth blind look proved (roadmap step 507)

## What landed

| Tasks | What landed | Merges |
|---|---|---|
| 1 | Rock rooms keep no block but a throne's, and large ones stand on their own rock: 199 of the large ones had a wide bare floor, 6 of 452 have now | `00e1c3e5` |
| 2 | No tunnel mouth stands more than 8 u over its passage (631 of 1,159 did) | `f1d077a7` |
| 3 | [The fifth blind look](../../../../acceptance/RESULTS-2026-12-30-blind-5.md): it had no planted faults and does not count; the mine is inside the limits, the cave is not | — |

## Decisions

1. Opening (2026-12-30): bare rock takes no boulders and its platforms are swells of the floor ([step 505, decision 4](../S-505-rock-rooms/archive.md#decisions)). A plinth there is the same thing under another name, so the same choice holds for it: it goes, and what stood on it stands on the floor. Only a throne keeps its own.
2. Task 2: a mouth's head is at most `mouth.MOST_OVER` (8 u) over its passage where the passage stopped. A breach rim's jamb
   comes in less where the passage leaves its door aslant (`opening._stands_aside`). A slanted passage's straight walls
   still differ side to side 8 u in; that is no fault.
3. Task 1: a room of raw rock over 6,000 u2 is held up whatever its Scales, as a fallen gallery takes its heaps: rock left standing is the room, not furniture. Its limit is 60 u across, the way through counted as bare.
4. Task 1: a mound or a heap is walked over, so the walk to the doors does not read it (or a Bridge's slot) as taken when a column is stood; each column is read against the mounds' and heaps' feet together.
5. Task 1: the 60 u limit is ten body heights of a human. A room built for a taller race keeps ten of its own; held to 60 u, a giant's halls took minutes each to fill.
6. Task 1: a column stands on a swell's or heap's toe (2.5 u up at most), under its foot block; higher up, the floor covers the foot and the map draws a line over it. Ten seeds leave 6 of 452 large rooms over 60 u, all with swells.
7. Task 1: the owner chose that our decor survey counts a planned room once, however its floor splits; stock zones are still counted by the split, and the limit is unchanged.

## Follow-ups

- [P-5-427](../../OPEN.md#p-5-427): lava falls and islands are built from the room's type, so a random test can fail on a lava forge.

## Notes

- Counting a planned room once raises the dungeons' mean Props per room over seeds 0–80 from 3.35 to 4.39 (58 seeds move), so the survey's lower limit catches less than it did.
- 64 rooms of the census stand taller for their columns, and a plan is drawn about 15% slower.
