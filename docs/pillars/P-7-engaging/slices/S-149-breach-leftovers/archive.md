# Archive — S-149 Breach leftovers

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The breach pass lays only breaches the crossing and conflict passes keep (judged on a copy), every pair's first before any second: pairs with no breach 93 to 66 of 2354, 789 changed builds pass the gate; a drop rounded to its lintel's limit stays under it | `36f08b7d`, `f500776d`, `b8ff906e` |

## Decisions

1. **Breach leftovers is step 149** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The breach pass asks the passes after it** (task 1, `36f08b7d`): of step 146's 93 pairs with no breach, 58 had
   theirs taken back by the conflict pass. `_judged_links` runs the crossing and conflict passes on a copy, and a breach
   is laid only where its pair ends a link up and no pair down; two that each only trade places with their Threshold
   are laid together. Every pair gets its first breach before any its second. 93 -> 66 of 2354 (raced 51 -> 43,
   race-less 42 -> 23); 789 builds change, all pass the gate; a 24-room layout 2.78 s -> 3.76 s.
3. **A pair may give up a breach past its first so another gets its first** (task 1, `36f08b7d`, `_links_hold`): the
   step 146 round rule otherwise unchanged.
4. **Widened past Owns: the drop pass** (task 1, `f500776d`): a drop fitted to its lintel's limit could round up past
   it (graph 16 seed 2003, 0.002 u); it now rounds down a hundredth there.

## Follow-ups

- 66 of 2354 intrusion pairs still have no breach, none fixable on the rooms and doors as the seat leaves them: 25
  every candidate clashes with its own pair's link (mostly the Threshold's door, on the room the two share: the
  breach's door would need another wall), 18 out of reach, 9 host rooms at the degree cap, 7 lost to another pair's
  breach laid first, 4 every candidate clashes with a bridge, 2 rise past grade, 1 a room in the way.
- 3 pairs made worse (race-less classic 24 seeds 2036 and 2037): one pair's second breach, laid first, blocks
  another's only breach; the judge keeps the second, where the old drop-and-retry had found the first pair another.
- The judge costs a stacked build most (each judgement re-plans stairs in `_reroute_stair`, uncached).
