# Archive — S-154 Judge cost

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_make_shape` keeps a per-draw cache keyed on what it reads, so the breach judge stops re-planning the same stairs: 24-room dramatic 3.65 to 1.83 s per build, step 120's sweep 602 to 259 s, 1440 of 1440 layouts identical | `1f55e5a8` |

## Decisions

1. **Judge cost is step 154** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The judge's cost was the stair plans, memoised on what they read** (task 1, `1f55e5a8`): each judgement's
   `_reroute_stair` re-planned every route of the same stairs on the same rooms (24671 plans in the 24-room
   dramatic set, 4617 distinct), almost all of it `stair_layout`'s spiral tests. `_make_shape` is memoised per
   draw on the rooms' boxes in order, the two room indices and the corridor's route fields. 24-room dramatic
   3.6 -> 1.84 s a build; step 120's 1440-zone sweep 3.78 -> 1.71 s a zone (wall 602 -> 259 s), 1440 of 1440
   specs identical.
3. **Widened past Owns: `_make_shape`** (task 1): the callee of `_reroute_stair` and `_shape`, not a caller;
   the memo sits in the one place every stair plan goes through. No test added: the memo changes no output, and
   the sweep's identical specs are the check.

## Follow-ups

- The rest of a stacked build's layout time: the 4617 distinct stair plans (`geometry.spiral_clears`' per-point
  loops, about half the layout pass), `_seat_intruder` and `_dress_rooms`.
