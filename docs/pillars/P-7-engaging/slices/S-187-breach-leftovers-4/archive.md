# Archive — S-187 Breach leftovers 4

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An intruder with no seat tries again counting stairs and the 67-72 u giant-goblin gap window, and a hall in a first breach's way hangs from another room: pairs with no breach 35 to 7 of 2354, 38 changed builds pass the gate | `ab9acfa8` |

## Decisions

1. **Breach leftovers 4 is step 187** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A seat that finds no place tries again wide** (task 1): where the grid finds no seat and the
   pair has no breach in reach even by stair, `_seat_intruder` looks again counting pairs across
   Levels (a stair, as the breach pass lays one) and adding the places that set an intruder room
   just past its room gap off a host room (`SEAT_CONTACT` 0.5 u) where that window is narrower
   than the grid step: a giant-goblin gap is 67 u and the goblin bound 72 u, which the step
   (at least two corridor widths) stepped over. `_seat_on_floors` keeps a move that gains reach
   on one Level or, on a stacked build, across Levels. `_seat_links` takes a stair Threshold
   only where no pair shares a Level. 18 out of reach -> 3.
3. **A hall in a first breach's way hangs elsewhere** (task 1): `_last_breach` judges a straight
   candidate with the conflict pass free to hang a District's bridge hall from another room
   (`_hall_over_link`, `substitute`) where it clashes with the breach or the Threshold the breach
   makes a loop; the swap is committed only when the pass then keeps the breach (on the crossing
   pass's edges where the hall is a split's half). Only inside that judge: done in every conflict
   pass it cost 14 pairs a second breach. Both pairs lost to another link fixed (race-less graph
   dramatic 12 seed 2011, dramatic 24 seed 2018).
4. **35 -> 7 of 2354** (task 1): 38 builds change, all pass the gate; one pair trade (raced graph
   moderate 16 seed 2006: 0-1 3 -> 2 links, 0-2 2 -> 3), raced graph moderate 16 seed 2019 draws
   another District tree (its first Draw now holds); links 6476 -> 6528, stair breaches 594 -> 634.
   Build time: zones short of a breach 1.21 -> 2.72 s, step 149's dramatic 24 set 1.04 -> 1.42 s.
5. **Step 169's rehang test re-pinned 2037 -> 2016** (task 1; raced graph moderate 16): seed 2037's
   warren is now seated by a stair and takes its breach without the hub giving up a hall; seed 2016
   still hangs a hall off its hub at the degree cap. Same assertions.

## Follow-ups

- 7 of 2354 intrusion pairs still have no breach: 3 out of reach with no clear seat in the 67-72 u
  giant-goblin window (raced graph flat 16 seed 2016, moderate 12 seed 2012, dramatic 12 seed
  2008), 1 own link that can't move (raced graph dramatic 24 seed 2032, a stair), 2 every
  candidate clashes with its own link and a bridge (race-less graph moderate and dramatic 16 seed
  2016), 1 no wall clears (race-less classic dramatic 16 seed 2022).
- The wide seat costs time: zones short of a breach 1.21 -> 2.72 s a build, dramatic 24 zones
  1.04 -> 1.42 s (mostly stair shapes judged at the floors' seat).
- The stair seats, moved halls and stair Thresholds are unchecked in 3D.
