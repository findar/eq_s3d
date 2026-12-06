# Archive — S-299 Seat count low

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The 38 low pairs by cause (long stair 24, two links on one room 16, long Threshold 11, later round 5, detour 4, made room 1, tier order 1, flatten 0); the count now sees a stair past the bound that `_stair_in_cap` passes: breaches 148 to 155, low pairs 38 to 18 (17 of them at three links), no pair loses a link | `1d00194c`, `f623307e` |
| 1 | A seat's count across Levels sees a stair past the bound the breach pass lays: breaches 148 to 155 over raced graph moderate 12 and 16, seeds 2001-2030, no pair losing a link; the other gaps shown harmless | `1d00194c` |

## Decisions

1. **Seat count low is step 299** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A seat's count sees a stair past the bound; the other gaps stay** (task 1, P-7-118). Over raced
   graph moderate 12 and 16, seeds 2001-2030, the 38 pairs counted under their links had: a stair past
   the bound (24), two links on one intruder room (16), the Threshold past the bound (11), a later round
   (5), a detour (4), a room made (1), the pass's tier order (1); the stair flatten none (it swaps a
   link, a pair's count of links never changes). The count across Levels now takes a stair past the
   bound that stands and fits `_stair_in_cap` where the pairs within the bound leave it short, as the
   pass's longer-stair tier lays one: breaches 148 -> 155, no pair loses a link, counts under 38 -> 18.
   Of the 18 left under, 17 are at `INTRUSION_LINKS`, where no seat gives more. Counting the
   Threshold past the bound as well built 152, not 155: left out, the seat keeps looking.

## Follow-ups

- Raced graph moderate 16 seed 2004 pair 0-1 is built with 2 links and counts 1 across Levels: its
  Threshold ran past the pair's bound (239 u on 72 u before step 299), and the count leaves it out
  (counting it built fewer breaches over the sweep). Not looked into further.
- The seven builds the new seats change (raced graph moderate 12 seed 2009; 16 seeds 2004, 2006,
  2007, 2017, 2019, 2025) are walked by the gate but not looked at in 3D.
