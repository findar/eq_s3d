# Archive — S-232 Seat under levels

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Where no seat stands on the floors, a seat by near floors may stand an intruder's rooms by, over or under another Level's rooms that clear the Slab (heights read by `_seat_clear`, the seat grid and `_separate_districts`), weighed on every pair's reach: seed 2034's 610 u stair to 94 u, max link climb 610 to 427 u, over 250 u 44 to 39, breaches 4147 to 4148, none lost; 11 zones changed, each through the gate; median 3.64 to 3.66 u (short links nudged where tall stairs fell; lead accepted) | `45f8f091` |
| 2 | `_links_sound` judges a floor move on the graph the passes leave, so a new change past a pending one undoes it: no zone changes | `9d19405d` |

## Decisions

1. **Seat under levels is step 232** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A stacked seat is a second try** (task 1, P-7-99, `45f8f091`). Where no seat stands on the floors,
   `_seat_on_floors` tries the seats once more with `stack_ok`: a seat by near floors may then stand a room
   by, over or under another Level's room whose floor and ceiling bands keep the Slab
   (`embed.may_overlap_in_plan`, read by the grid's room test and `_seat_clear`), and each such pick is
   weighed on what it costs every pair (its own pair's reach on one Level, each other pair's on one Level
   and by near floors, none below where the intruder stood). A seat that stands without it is kept as it was.
   - Tried first: the height-aware clash for every look (92 zones changed, 5 pairs lost a breach); for the
     near look only (17 changed; raced graph moderate 16 seed 2005 lost one: the warren's stacked seat let the
     mine's own seat after it crowd three breaches onto one warren room at the degree cap); a corridor held on
     such rooms, as a cap (2005 fixed, raceless graph moderate 16 seeds 2021 and 2026 lost one each) and as a
     preference (2005 not fixed); a look-ahead of the later pairs' seats (their counts can't see the cap).
   - Step 120's sweep, master -> after: links 6501 -> 6502, breaches 4147 -> 4148, no-breach pairs 23 -> 23,
     pairs 2354; link climb median 3.64 -> 3.66, p90 44.88 -> 44.88, max 610.1 -> 426.7, over 250 u 44 -> 39;
     11 zones change, none loses a link or breach, all 11 through the gate. The median's 0.02 u is short links
     reshuffled in changed zones (raced graph moderate 24 seed 2036: a 0 u link became 9.7 u while its 345 u
     stair became 100 u). Raced graph moderate 24 seed 2034: 610.1 u -> 94.2 u. Step 231's 540 zones: 0 failures.
3. **Owns widened by the seat's helpers** (task 1). `_seat_intruders` passes the flag and `_separate_districts`
   takes `storeys`, so a stacked pair is left one over the other; `_seat_on_floors` runs the second try. The
   test spy in `test_a_seat_moves_the_intruder_whole` passes the new keyword through.
4. **A floor move is judged on the graph the passes leave** (task 2, P-7-102, `9d19405d`). `_links_sound` keeps
   each pass's resulting graph (None for no change, `"split"` for an unsettled clash) and undoes a move where
   either would now change the graph otherwise than before. Step 120's sweep and step 231's 540 zones: unchanged.

## Follow-ups

- The seat's counts don't see the breach degree cap across pairs: a host room that is another pair's intruder
  room can be counted for breaches the breach pass then lays elsewhere first (raced graph moderate 16 seed 2005
  under a stacked seat). Fixing it in the count changed other zones for the worse (decision 2); it needs its own step.
- Raced graph moderate 24 seed 2036 and dramatic 24 seed 2036 drop their 345/356 u stairs to about 100 u, but 38
  links over 250 u remain in raced zones (max 426.7 u); most are pairs the stacked look doesn't reach.
- The 11 changed zones are unchecked in 3D; raced graph moderate 24 seed 2034 (the cave beside the giants'
  lower rooms, its stair 94 u) is the one to look at.
