# Archive — S-494 Stone that meets its edges

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `13109b38`, `c4059cf6` | Every doorway in a laid wall has its stone frame, the plain dungeon brick's too: bare doorways in brick rooms go from 38 to 0 over the twelve random dungeons. The survey that measures a wall's unbroken run leaves the frames out |
| 2 | `e1a040f5` | (Taken out by task 14.) The strip on a doorway's floor is a row of the frame's own head stones, joint under joint, where it was a strip of wall. No frame, no strip |
| 1, after a review | `b33a0c69` | A hidden wall's doorway takes no frame. Themes with their own stone had framed it since step 453, which gave the hidden door away |
| 3 | `a957770d` | The sides of pits, pools and sunken floors, their steps, ramps and islands wear the room's stone, in one run round the rim. In twelve random dungeons 401 breaks in floor pictures on such sides become none |
| 10 | `613e2a50` | A lava pool's vent is a low cup of rock in the lava |
| 4 | `03728b19` | A carved frieze or panel shows its whole carving, read from where the painter was told to put it |
| 4 | `03728b19` | A panel reads where its own stretch of wall starts its picture. One reading for a whole side had set 44 of 801 panel corners of a tomb's room in brick |
| 8 | `a13729e1` | A panel sits in the bond of its wall. Sides within 4 px of an upright joint: wizard's lair 60 of 81, fortress 17 of 64, temple 25 of 63 before, none after |
| 11 | `10f1de86` | Round a pillar, a block or a platform in raw rock the picture of the rock runs on, with no upright line at each corner |
| 12 | `68c9da08`, `4a77d5ac` | A stone doorway is one frame round its opening: no plank under a drop's door, no slanting mouth where a passage turns at once, at least 6 u of wall beside the post. A rock wall's picture goes round its room without a break |
| 13 | `c5763dda`, `4bf2863c`, `de28c508`, `54f01af4`; recorded in `90130e22` | A far floor no longer takes a doorway's threshold, a stairwell's rail stands whole on its floor, and two doorways side by side share one head |
| 14 | `d809f976` | No strip of another stone in a doorway: the passage's own floor runs to the door's line |

Tasks 1 and 2 merged in `425d81da`, with [step 493](../S-493-roofs-match-walls/tasks.md)'s task 6; tasks 3, 10, 4 and 8 in `528259ca`; tasks 11 and 12 in `b07763cd`.

## Decisions

1. Opening (2026-12-25): a doorway with no frame gets no sill. [Step 301](../S-301-door-sill/archive.md#decisions)'s survey found that stock mostly lets the paving jump there, and any stone laid in its place would be one no wall there wears.
2. A panel's size and height on the wall, and the part of the picture it shows, are two things. Asking for new pictures would have cost the painter a round for the same result.
3. A joint that runs on past a panel ([P-5-405](../../OPEN.md#p-5-405)) is a task of its own, 8. The rule meant to prevent it (`3fb12851`) moves the panel inside its picture, and the mesh undoes that on the wall, so it never changed a build.
4. A lava pool's vent is a small cup in the lava, a third of the way up to the floor (picked 2026-12-25 from three). It replaces [step 246](../S-246-lava-pools/archive.md)'s tall one, which had passed its look. The price is an early sign of lava: some lava shows from 122 of 173 standing places, 152 before.
5. The cup's inside is a funnel. A level rock face under its lava would be a floor under lava if solid, and is refused by the file check if passable.
6. A threshold is paved from the door frame's head stones and wears `*_doorframe_wall`: a count of wall pictures on floors leaves that name out.
7. The wall survey reads a wall's run without the doorway frames. Their edges join the walls on the two sides of a doorway, so the frames are left out and the built style's band stays.
8. A hidden wall's doorway takes no frame and so no threshold: from the room the wall reads unbroken.
9. The stretches of one wall between its openings may each start their picture elsewhere. Anything that
   places a picture by the wall's (a panel) reads the start from the face it lies on, not from the side.

10. 2026-12-26 (task 11): only what stands in a room of raw rock, earth or ice has its picture run round; `_add_solid` is told by its caller, so steps, islands and door frames stay laid by the world.
11. A stairwell's rail stands half a post in from the drop, on the higher floor. On the narrowest railed
   stair the planner makes, the free width beside it goes from 7.85 u to 7.52 u, over the 6 u lane minimum.
12. Each lane's ceiling ends at the plane between the lanes, not at the moved rail, so a second clear
   ridge on the plane keeps anyone off the strip of the rail's top between them.
13. 2026-12-31 (task 14): a doorway's floor is the passage's own. The strip of frame stone that hid a jump in the
   joints is out, code and all: nothing at a door explained it. Decisions 1, 6 and the strip in 8 no longer hold.

## Follow-ups

## Notes

None.
