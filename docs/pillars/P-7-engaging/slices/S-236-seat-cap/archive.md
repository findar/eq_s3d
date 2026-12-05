# Archive — S-236 Seat cap

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A seat's count spends, pair by pair in Threshold order, the rooms the breach pass would use under the degree cap (`_spend`), and a stacked build tries the stacked seat where the plain one stands, kept only where every pair keeps its reach with lower climbs: links 6502 to 6504, breaches 4148 to 4150, pairs with none 23 to 22, over 250 u 39 to 38; seed 2005's 253 u stair a 4 u ramp; 3 zones changed, each through the gate | `c5c87ec0`, `2ba5e9ff` |

## Decisions

1. **Seat cap is step 236** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A seat counts the rooms the pairs before it spend** (task 1, P-7-103). Each count, in Threshold order,
   adds the breaches the breach pass would lay for its pair (`_spend`: the pass's order of fewest storeys
   climbed, then rooms on no link nor next to one, then nearest; under the degree cap; first round only, as
   every pair's first breach is laid before any pair's second) to a shared `spent`, and the next pair's count
   sees a host room that is that pair's intruder room (or an intruder room that is its host room) with that
   much less room. A room on the same side of both pairs (one giant host of two intruders) is not charged:
   the pass may move a link of it to another wall (a detour), so charging it moved raced graph moderate 16
   seed 2016's cave for nothing (equal links, short links 0 -> 8.8 u). Tried first: every room charged with
   every breach (raceless graph moderate 16 seed 2021 lost a breach: its cave's seat no longer counted the
   warren room the old count had wrongly kept, and stood still); then first round only (2021 kept).
3. **The stacked seat is tried where the plain one stands too** (task 1, P-7-104). On a stacked build
   `_seat_on_floors` keeps the plain seat aside, tries the stacked one, and takes it only where every pair
   keeps its reach on one Level, by near floors and by any stair, and the breaches the counts would lay
   (every pair, all its breaches, `picks`) climb less, tallest first. Stacked first outright gave raceless
   graph moderate 24 seed 2023 a 280 u stair for a 178 u one; without the count (step 232's try) seed 2005
   lost a breach. Owns widened by the seat's callers: `_seat_intruders` passes the pairs before each seat
   their spend, `_seat_on_floors` tries both seats, the new `_spend` lays the count's breaches, and the test
   spy in `test_a_seat_moves_the_intruder_whole` passes `spent` and `picks` through.
   - Step 120's 1440 zones, master -> after: links 6502 -> 6504, breaches 4148 -> 4150, pairs with no breach
     23 -> 22, pairs 2354; link climb median 3.66 -> 3.67 (two more links), p90 44.88 -> 44.88, max 426.7 ->
     426.7, over 250 u 39 -> 38. 3 zones change, none loses a link or breach, each through the gate: raced
     graph moderate 16 seed 2005 (a 253 u stair to 4 u, its other climbs as they were), raced graph dramatic
     16 seed 2019 (the giants and the warren, joined by the Threshold alone, gain two breaches, stairs of 106
     and 196 u), raceless graph dramatic 16 seed 2012 (an 80 u stair to 3 u). Step 231's 540 zones: 0 fail.

## Follow-ups

- 38 links over 250 u remain (max 426.7 u). Most are one-pair zones whose third link is a stair of one giant
  storey (262 u): no seat by near floors shortens it, only a third link on one Level would.
- The count can't see the breach pass's detours (a link moved to another wall frees a room under the cap), so
  a host room shared by two intruders isn't charged (decision 2).
- The 3 changed zones are unchecked in 3D; raced graph moderate 16 seed 2005 (the warren's breach to the
  giants now on one floor) is the one to look at.
