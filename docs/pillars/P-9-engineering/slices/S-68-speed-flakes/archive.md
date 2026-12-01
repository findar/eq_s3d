# Archive — S-68 Speed and flakes

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The move toward the way in is held by rooms and corridor legs, not the centred layout's stairwells: 600 outdoor Draws 1521 s to 1336 s, p99 19.6 s to 12.4 s, seed 1019623287 92.6 s to 7.3 s | `e37002e1` |
| 2 | The zone list reads each name block in place; the version test's gate waits on events, not a 60 s clock | `08ddb903`, `d95e6055` |

## Decisions

1. **Speed and flakes is step 68** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The move toward the way in keeps rooms and corridor legs on the footprint, not stairwells** (task 1,
   `outdoor_dungeon._envelope_boxes`). The layout is laid out again at the moved Envelope, so its stairs and
   stairwells are the re-lay's (`LayoutGenerator.fits` still tests them); held to the centred layout's deeper
   landings stairwells, the first tries' Tunnels missed the bar and the retry planned every try.
3. **The version test's gate waits on events** (task 2): a build waits until the other rebuild is at its build or
   has returned; no clock.

## Follow-ups

- Task 1 changes the plan of 195 of the 600 swept outdoor graph Draws (where a stairwell bound the move); not looked
  at in 3D or the client. A few take more layouts than before (seed 1309790730, moderate 17 rooms: 2 to 27): the
  across share `_toward_reach` picks by gap alone now lands where no wall gives a Tunnel, so every try is planned.
- `_plan_entrance_at`'s blockers are rooms and corridor legs, not Switchback stairwells: a Tunnel may pass through a
  stairwell in plan (seen in reading, not checked).
- P-9-30's one failure was never seen in full, so which way the old barrier broke is unconfirmed; the gate no
  longer has a clock to run out and reports a rebuild that returned early.
