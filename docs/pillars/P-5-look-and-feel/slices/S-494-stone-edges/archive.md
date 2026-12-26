# Archive — S-494 Stone that meets its edges

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `13109b38`, `c4059cf6` | Every doorway in a laid wall has its stone frame, the plain dungeon brick's too: bare doorways in brick rooms go from 38 to 0 over the twelve random dungeons. The survey that measures a wall's unbroken run leaves the frames out |
| 2 | `e1a040f5` | The strip on a doorway's floor is a row of the frame's own head stones, joint under joint, where it was a strip of wall. No frame, no strip |
| 1, after a review | `b33a0c69` | A hidden wall's doorway takes no frame. Themes with their own stone had framed it since step 453, which gave the hidden door away |

Tasks 1 and 2 merged in `425d81da`, with [step 493](../S-493-roofs-match-walls/tasks.md)'s task 6.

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

## Follow-ups

## Notes

- Three doorways of very short stepped passages take no threshold: the straight run out of the door is shorter than `SILL_MIN`.
- A round rock pillar shows one closing seam.
