# Archive — S-227 Near seats

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An intruder whose breaches only long stairs reach is seated by near floors (a stair weighed by the intruder storeys it climbs, a third look, a move kept only where near reach grows and no pair loses Level reach): seed 2023's 444/440 u stairs to 181/181/186 u; breaches 4146 to 4147, over 250 u 45 to 44, no pair loses a breach; 6 zones changed, each through the gate; the door test's seed moved to 2030 (2005 no longer needs the door, lead accepted: the fallback stays covered) | `bdb12388` |

## Decisions

1. **Near seats is step 227** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A seat looks by near floors** (task 1, P-7-97). `_seat_intruder` weighs a stair by how many of the
   intruder's storeys it climbs (`_breach_climb`, the breach pass's own order): near floors are within one
   storey of the nearest any stair of the pair joins. A pair whose breaches (the Threshold's own pair aside) are
   in reach by stairs of any length more than by near floors takes a third look, after the one-Level and the
   built-stair looks, for a place where stairs between near floors give it at least as many; a pair with two
   breaches on one Level looks only so. On the floors (`_seat_on_floors`) such a move stands only where every
   pair then has more reach by near stairs, by near stairs at least what it had by any stair, and on one Level
   at least what it had.
   - Tried first: near floors as the nearest climb alone (seed 2023's second Level a storey further fell
     out); the Threshold's own pair counted (raceless graph dramatic 24 seed 2003 lost a breach: the count
     saw it); every pair short of two breaches looking by near floors (breaches 4146 -> 4185, no-breach pairs
     23 -> 7, but link climb p90 44.7 -> 50.2 and over 250 u 45 -> 47, two pairs lost a breach); no one-Level
     guard (raced graph dramatic 24 seed 2028 and dramatic 16 seed 2006 each lost a breach to a move the
     moved pair's count could not see).
   - Step 120's sweep, master -> after: links 6500 -> 6501, breaches 4146 -> 4147, no-breach pairs 23 -> 23,
     pairs 2354 -> 2354; link climb median 3.6 -> 3.6, p90 44.7 -> 44.9 (the one link gained, a 253 u stair),
     max 610.1 -> 610.1, over 250 u 45 -> 44; 6 zones change, none loses a link or breach, all 6 through the
     gate. Raced graph moderate 24 seed 2023: 444 and 440 u -> 181, 181 and 186 u; seed 2034: 610 u, unchanged.
3. **`test_a_builder_makes_room_for_a_breach`'s door case is seed 2030 at 24 rooms** (task 1). Seed 2005
   (16 rooms) is seated by near floors now and has its breach without moving a door; no other raced graph
   moderate 16 seed moves one, and 24-room seed 2030 does (the same before and after). A 24-room build has
   no degree cap, so that check reads `cap is None or ...`.

## Follow-ups

- Raced graph moderate 24 seed 2034 keeps its 610 u stair: the cave's near seat (all three links between near
  floors) loses reach on one Level, and without that guard another pair's breach was lost (seed 2028). The
  seat's count can't see what a move costs another pair; and a seat can't sit in plan under a room on another
  Level (`_seat_clear` reads plan only), which is where most near floors are.
- Every pair short of two breaches looking by near floors gave 39 more breaches and 16 fewer no-breach pairs
  (tried, decision 2) but taller links (p90 44.7 -> 50.2) and two lost breaches; worth a step of its own.
- The 6 changed zones are unchecked in 3D; raced graph moderate 24 seed 2023 is the one to look at.
