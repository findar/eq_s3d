# Archive — S-231 Pit gap

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Step 226's lowered intruder Level (`d0fb637b`) re-planned a giant breach's pit onto the warren pit's door; `_links_sound` now returns the stair routes the conflict pass leaves and a move that stands keeps them (a pass that can't settle undoes it): seed 2016 passes, step 218's 540 zones 2 to 0 failures | `6e885bc6` |

## Decisions

1. **Pit gap is step 231** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Step 226's `_own_storeys` opened the gap, not the pit** (task 1, `6e885bc6`). Bisected at each merge since
   `f4372746`: seed 2016 passes through step 225 and fails from `d0fb637b`. Bringing the kobold warren's upper Level
   down (room_5 148.9 -> 88.9 u) re-planned the giant breach's pit (corr_18) onto the door corr_0's pit used, its wall
   across corr_0's floor. `_links_sound` saw the clash settled by a stair reroute (no graph change) and then dropped
   that route with the copy's state. A move that stands now keeps the stair routes its passes left; a pass that
   can't settle a clash (`DistrictSplitError`) undoes the move. Step 226's floors stay.
3. **Owns named by the bisect**: `generators/layout.py` (`_own_storeys`, `_links_sound`), `tests/test_intrusion.py`.

## Follow-ups

- `_links_sound` still compares the passes' graph changes only against the state before the move (`clashes and not
  was[2]`): when the state before already had a graph change pending, a new one isn't caught. Not seen in the sweep.
- Seed 2016 is not checked in 3D: corr_0 now leaves room_5 by its other west door (y 84.7).
