# Archive — S-39 Walk surface fixes

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Seed 1020's wall across the throat: Fill a slit Cell left between floors, seed 1020's throat wall | `81b1730a` |
| 2 | No thin dead-end floor fingers: No dead-end finger or sharp corner of floor no body fits in | `34597c4e` |
| 3 | Gate, bands and time: The wall wander's draws follow the wall before the slit and finger passes; Judge a corridor's walls on the grid as stored; A framed corridor all inside its frame's band may have no walls | `01f4bf3b`, `5d09f6c6`, `502965c8` |
| 4 | Acceptance section: Step 39's acceptance file, in the shared format | `77d3b055` |
| 5 | The look: retired 2026-12-23: its tests prove it | — |
| 7 | Decor drops a prop that cuts floor: Leave out a Prop that cuts floor off from the entrance | `f19892bd` |

## Decisions

1. **Run in a parallel session** (the lead, 2026-11-29, to get the most done at once): this slice's Owns are disjoint from steps
   38 and the other parallel slices'; heavy runs queue on `scripts/heavy.py`; the lead merges and integrates.
2. **Task 1 also owns `generators/outline.py`** (the lead, 2026-11-29): seed 1020's throat wall is a voronoi void
   finger in `draw_outline`, the same family as P-2-15. The void-finger fill (`_fill_slits`) lands under task 1 with seed
   1020's measurement; task 2 covers the floor-finger side with its own before/after table.
3. **A finger is floor no body covers** (task 2): measured as floor outside the outline's opening by a 2 u disc
   (`LINK_MIN` across), at least 4 u long. `draw_outline` leaves out a thin dead-end Cell (or run of them) whose
   edge chosen floor holds for under 1/3 and under `LINK_MIN`, before and after the wander, and cuts a wall corner
   under 75 degrees square to its bisector where a body's edge reaches. The cut is lossless; leaving a finger out
   costs at most the reach of a body standing at its mouth (worst room -3.25 u^2 walkable, +185 u^2 overall).
4. **The wander's draws follow the wall before the slit and finger passes** (task 3, kept by the lead 2026-11-29):
   `_wander` draws one value per wall vertex in order, so a pass that changed a few Cells shifted every later draw
   and moved walls across the room. A vertex the passes take off the wall still draws; one they expose draws from a
   side stream. A room the passes don't touch wanders exactly as before.
5. **Task 3 also owns `generators/room_context.py`, edge-row sampling only** (the lead, 2026-11-29): a corridor's
   walls are judged against the grid as stored (origin rounded), as every reader reads it.
6. **A framed corridor all inside its frame's band has no walls** (the lead, 2026-11-29, option 2; task 3 also
   owns tests/test_room_context.py for this): a context's walls are where a wall Prop may stand, and the frame filter
   leaves none within `depth + OPENING_CLEAR` of a frame line. The consistency test excepts exactly that corridor
   (from its own box and jamb Features) and checks that a framed corridor longer than the band keeps walls.
7. **Decor leaves out a Prop that cuts floor** (task 7, 2026-11-29: drop the Prop for now): after
   placement the build runs the gate's own `check_room_props` on the built terrain and drops the last-placed Prop each
   footprint cut names, until none cuts; each drop is in its room's `decor_drops`, the warnings and `decor.cut`.

## Follow-ups

- Four fingers 4.0-4.25 u long (at most 5 u^2 each) remain over 463 rough rooms (dungeon, cave, outdoor dungeon,
  seeds 1-20): a 21 degree tip whose wall bends 1.5 u in, a cut corner beside a Throat, two near-square corners
  3.8 u apart. The corner cut stops at a wall's bend and short of a Throat (task 2).
- Partial-rebuild outdoor_dungeon seed 2 (`tests/test_partial_rebuild.py`, one attempt) is fixed by task 7: room_4's
  slit fill reshuffled its decor (1020 -> 1029 floor cells) and one Prop cut 136 u^2 off at (161, -19); the build now
  leaves it out. P-5-38's own case, cave classic dramatic 21 s1866540615 (decor_0074 cut 68 u^2 in room_11), now
  passes with one Prop left out. What's left of P-5-38: a Prop that cuts floor is dropped, never moved or replaced, so
  a room can come out with fewer Props than it drew; nudging or redrawing it, and placing Props so they never cut,
  wait for the decor refinement step. P-2-4's three cases already pass on this branch and drop nothing.
- The cut check works out the room's walkable floor once more per decor build (about 1.3 s; 37 decor builds 209 ->
  258 s): the gate's own `shell_report` is built twice. Sharing it means changing `generators/pipeline.py` (task 7).
