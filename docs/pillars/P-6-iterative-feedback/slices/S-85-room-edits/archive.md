# Archive — S-85 Room edits

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `add_room` and `remove_room` apply through the rebuild; `_relink` mends a District's links after a removal | `6891c7dd` |
| 2 | More loops with no room for one makes no version (`_no_loop_fits`) | `be76f393` |
| 3 | Acceptance: [step 85](../../../../acceptance/S-85-room-edits.md) | `7e26ac96` |

## Decisions

1. **Room edits is step 85** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Room ops edit the saved spec, not the plan (task 1).** As the umbrella design's `add_room` / `remove_room`: a new room hangs off its anchor by a straight level corridor through free space (a ring search, clearance judged in plan, since the walk gate reads corridor floors in plan); a removal is refused when the zone would lose strong connectivity, a solvable lock, its entrance or a bridged room. Both build in full and are lasting ops; `add_room` records its draw `seed` (a new optional op parameter in `ai/edits.py`) so a replan replays the same rooms. Owns widened to `tests/test_edit_route.py` (one case used `add_room` as the not-supported example; it now removes the entrance).
3. **District links after a removal (task 1, P-6-12).** `_relink`: a District with no rooms goes; one whose entrance or Threshold went is entered by the corridor joining it to the rest at its shallowest room; a gone climax moves (role and boss) to the deepest room left in its District, or the zone's when it has none. A new room takes its anchor's District.
4. **"More loops" asks the layout first (task 2, P-6-10).** `_no_loop_fits` lays the request out again as the replan will and refuses on the layout's `topology_unchanged` note, so no version is made; about 1-2 s.

## Follow-ups

1. `add_room` only makes a straight, level hall: an anchor with no clear straight run beside it (crowded or stacked graph zones; 8 of 36 targeted adds in the task 1 sweep) refuses. A stair or angled hall to a new room on another Level would need the layout's router.
2. Outdoor dungeons and wildernesses refuse `add_room` and `remove_room` (as [P-6-11](../../OPEN.md#p-6-11) for loops).
3. A removal keeps the other rooms' `graph_depth`, and a corridor's `drop_return` label may outlive the drop it served; both are advisory.
