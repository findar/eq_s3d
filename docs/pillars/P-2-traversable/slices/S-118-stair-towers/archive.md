# Archive — S-118 Stair towers

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Stair towers is step 118** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A Switchback of more than two flights is a tower where its flights clear each other** (task 1,
   `geometry.tower_clears`): every two flights in a row climb at least the corridor's height, a riser (the sloped
   lid over a tread) and a 1/6 H slab (`TOWER_SLAB_H`). Both turning landings are `max(lane, LANDING_H × H)` deep, so
   the stairwell is one flight's run and two landings deep. Where the flights climb too little to stack (a few
   flights rounded up to an even count: a human's 24-36 u and 48-54 u climbs), the stair keeps step 117's lanes of
   flights in a line. Straight stairs that fit their leg stay straight (no stairwell to clear).
3. **Risers are shared out** (task 1, `share_risers`, P-2-41): the fewest risers under 2 u, more only where a flight
   would climb over the flight cap; the longer flights spread among the shorter, so two in a row climb as much as
   any two (a tower's headroom reads pairs). Flights differ by one riser at most; `StairPlan.flight_counts`.
4. **Owns widened for the readers of a tread over another floor** (task 1): `analyzer/traverse.py`
   (`_route_floor_z_at` takes a face's height and matches it to the nearest tower storey of the walk within half a
   lane and half a landing; unchanged for every other stair), `generators/mapgeom.py` (`depth_bands` leaves a
   tower's storeys, `geometry.tower_stairwells`, out of the stacked pairs that cut bands, when the outline is read
   with its spec as the pipeline reads it), and one line each in `tests/test_corridor_clearance.py` (its band
   helper passes the towers) and `tests/test_properties_pipeline.py` (it reads the outline with its spec).
5. **Spiral fixtures move to a kobold's 44 u climb** (task 1): a spiral's square holds a tower's stairwell at the
   same end of the leg, so a spiral now wins only where the flights can't stack.
6. **Framed seeds drop seed 8** (task 1, widening `tests/test_winding_control.py` by one line): cave seed 8's one
   Transition is now on corr_3, room_2 to room_5, the stair that fits again as a tower (no path to hold a line),
   and seed 6's corr_1 is a Z frame again, the case seed 8 was added for; the cover test still sees every form.
7. **The move toward the way in aligns across both ways and a step back** (task 1; the lead widened Owns to
   `generators/outdoor_dungeon.py`). Outdoor seed 481985981 moved its layout in 6 layouts against a limit of 4: at
   the farthest move room_0's wall held no whole terrain cell, and `align_to_grid`'s nearest shift across (19.7 u)
   left the footprint, so no Tunnel planned and the move halved back four times. `align_to_grid` now tries the
   nearest shift the other way, then both drawn back from the approach a quarter cell at a time up to a cell
   (`ALIGN_BACK_STEPS`), before it gives up; a layout that aligned before aligns the same. Layouts to plan (moderate,
   19 rooms, graph): seeds 1-12 a mean of 4.25 on master, 2.33 now (481985981: 2); every plan's Tunnel under the
   bar and its build through the gate. On a scarp host whose farthest move aligned only those new ways and plans a
   Mouth, the move still halves back for a cliff opening, as it did when the farthest didn't plan (cliff seed 32
   keeps its 115 u cliff opening). `outdoor_dungeon_spec` seed 1001 plans its farthest move a step back now (one
   layout, not four; a Mouth of 103 u for 86 u): `test_site_builds.py`'s od 1001 golden is recaptured.
8. **A stacked build splits a stair through a room that doesn't lead back** (task 1, the lead widening Owns to
   `generators/layout.py`, `_split_room`). `test_edits_topology.py::test_more_then_fewer_loops_and_undo` failed on
   this branch alone: in dungeon 12 seed 6's looped replan, room_3 to room_4's stair, as a tower, met room_1 first,
   so its split led back to room_1 to room_4, split already, kept blocked and dropped, and no spare pass kept a third
   loop. A split whose half was split already now takes the third room another of the stair's routes meets first
   (room_0 here, as master's in-line lanes did); else as before. `outdoor_tomb_goblin`'s room contexts re-recorded.

## Follow-ups

- **Spirals are rarer still.** A tower's stairwell (two lanes × one flight and two landings) fits inside a spiral's
  square at the same end of the leg, so a spiral is built only where a stair's flights can't stack and its lanes
  overlap. Stock builds 7 % of its stairs as spirals ([P-2-39](../../OPEN.md#p-2-39)): a spiral turning more than
  once (treads over treads, as a tower's) would compete again.
- **Mid-size climbs still run flights in a line.** A climb whose flights, rounded up to an even count, climb under
  about 1.5 H each (a human's 24-36 u and 48-54 u) can't stack with a corridor's headroom, so it keeps step 117's
  lanes; a tower with fewer, taller flights would break the 2 H cap.
- **A stair walked down has a riser less headroom at each tread's end** than walked up (the lid follows the pitch
  line through each tread's walk-start), as every stair since step 7; never under the player's height.
- **More corridors don't wind at Winding 2, on master either** (left for the lead; the check is unchanged).
  `test_winding_control.py::test_winding_two_strays_clearly_more_than_one`'s third check (`wind2 > wind1`, cave seeds
  0-9) fails here: 0.237 at 1, 0.194 at 2. Over seeds 0-39 the share falls from 1 to 2 on both: master 0.225 → 0.213
  (151 → 141 rough square corridors), this branch 0.235 → 0.224 (149 → 143), the branch above master at each. The
  mean (2.63 → 5.20) and p90 (7.44 → 22.86) still rise wide. Not the towers: a leg winds where its clearance lets
  it (`transitions.measure_winds`), and Winding 2's longer cave run lays out other rooms, so the share is the
  layout's, not the Winding's; master passed seeds 0-9 by chance (it fails 10-29). The check wants a statistic
  Winding drives (the share of the same corridors winding further), or to go.
