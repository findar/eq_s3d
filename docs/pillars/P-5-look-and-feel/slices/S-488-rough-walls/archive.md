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
7. **The upright and edge bands for `rough` and `hewn` become our own**, commented as a departure from stock. Every other band stays.
8. **The walk gate's time counts too:** task 3 reports a build's whole time before and after. Over a quarter more on any of the four zones stops the task for the lead.

## Follow-ups

## Notes
