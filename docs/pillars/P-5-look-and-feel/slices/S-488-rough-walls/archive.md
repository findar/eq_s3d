# Archive — S-488 Rough walls that lean in (roadmap step 488)

## What landed

## Decisions

Settled by the lead when the slice opened (2026-12-24):

1. **One pass over the finished mesh**, not a lean built into each wall builder: one seam in a held file instead of four.
2. **Lean in only, mines too.** P-7-202's sections that step out are dropped.
3. **Natural is the style and the material together.** Rock walls in a room of the `built` style stay flat for now. That is narrower than "every natural wall": task 3 counts the faces it leaves out, and look 488 says so, so the owner can widen it. Widening is a `[relief]` table in `built.toml`, not code.
4. **Ice leans; ladder shafts and bridge walls do not.**
5. **Climbing corridors lean if the cave's failure (`corr_33`, seed 1) is found and cured.** If not, task 3 stops and tells the lead before it leaves them upright.
6. **At most 11 degrees, 5.5 at the floor**, and at most 25% more polygons.
7. **The run band for `hewn` becomes our own** (23 to 27 u, stock 28 to 38), commented as a departure from stock: task 4's 8 u pieces end a run sooner. Every other band stays, all of `rough`'s included, which still measure inside stock's. If walls ever lean, the upright and edge bands for `rough` and `hewn` become our own too.
8. **The walk gate's time counts too:** task 3 reports a build's whole time before and after. Over a quarter more on any of the four zones stops the task for the lead.

Found in task 2, for task 3:

9. **A leaned wall's head and foot stay on one line, exactly.** Decor reads a leaned piece only when its top corners are within 0.002 u of the line its foot stands on (`leaned_pieces` in [`generators/room_context.py`](../../../../../generators/room_context.py)); any other is left out, as a breach's broken rim is. So the pass must hold the ceiling line, and give corners it welds the same position.
10. **`wall_seams` needs no change, with one thing to watch.** It takes any face up to 60 degrees off upright, so no leaned face drops out. In a made-up test a seam between two walls that turn 60 degrees or less, or turn away from the room as a doorway's jamb does, kept its height. In an inside corner of 75 degrees or more, a knee turns the two faces so they can count as facing apart, and the seam reads shorter: at worst 3 rows of 41 were left. Hold every change of material, natural to natural too: the design's rule 2 as worded holds only edges without two natural faces.
11. **`BEND_DEPTH` in `decor/placement.py` stays.** It follows `WALL_MOVE`, which is still 1 u, and both now count from the wall's line at the foot.

## Follow-ups

- **Leaning or jutting rock walls in rooms**, dropped for now (task 3): [P-5-409](../../OPEN.md#p-5-409).

## Notes
