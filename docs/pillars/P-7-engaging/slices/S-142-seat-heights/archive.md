# Archive — S-142 Seat heights

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An intruder with no breach in reach is seated again on the floors, with the breach pass's own reach test (`_seat_on_floors`, `_breach_blocked`): pairs with no breach 153 to 111 of 2354, 146 changed builds pass the gate | `095429a9` |

## Decisions

1. **Seat heights is step 142** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **An intruder is seated again once the floors stand** (task 1, `095429a9`): `_seat_on_floors` counts each
   pair's reach on the breach pass's own test (rise within the run's grade, nothing in its way) and re-seats only a
   pair with no breach left in reach; the move stands only where, after the separation and relax, no pair's reach
   falls and one grows. Re-seating every pair short of three links (tried first) fixed 1 more pair but made 21 worse
   and changed 433 builds: the crossing and conflict passes drop what a chased third link moves. Pairs with no breach
   153 -> 111 of 2354 at master `50ba9457` (raced 72 -> 53, race-less 81 -> 58; 45 fixed, 3 worse); 146 builds change.

## Follow-ups

- 111 of 2354 intrusion pairs still have no breach. Of master's 153, the rest after task 1 are mostly breaches the
  crossing and conflict passes drop (a seat can't foresee a clash), a stacked intruder with no host room in reach on
  its own Level, or host rooms at the degree cap.
- The breach bound can shrink between the seat and the breach pass: `_breach_bound` reads a District's longest hall,
  and the crossing passes split or drop it (race-less classic moderate 12 seed 2004: 386 u at the seat, 170 u at the
  breach pass; raced classic flat 16 seed 2026: 366 u to 159 u), so a seat counts reach the breach pass no longer
  has. One of task 1's 3 worse pairs is this.
