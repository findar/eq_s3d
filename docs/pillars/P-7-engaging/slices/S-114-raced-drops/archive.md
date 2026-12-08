# Archive — S-114 Raced drops

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A seated intruder's flush link marked as its drop return (2 to 13 of 630 raced zones); stair breaches in race-less zones (43 to 185 of 210) | `0fc79870`, `f89cf04a` |
| 2 | Acceptance: [step 114](../../../../acceptance/S-114-raced-drops.md) | `36d3184c` |

## Decisions

1. **Raced drops is step 114** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A seated pair's own flush link is its return** (task 1, `0fc79870`): seating gives most intruders all 3 links, so a
   new return (every link dropping, about 1 in 1000 pairs, and no 4th link allowed) almost never came. Now a pair whose
   links all drop into the intruder but one flush link leaving it from a room past the landings marks that link
   `drop_return` (`_mark_returns`, labels only). Raced zones with a return 2 -> 13 of 630; 7 of the 13 are Thresholds.
3. **Stair breaches in race-less zones** (task 1, `0fc79870`): the named change P-7-44 asked for. Race-less dramatic
   Graph intrusions with a stair breach 43 -> 185 of 210, breaches 275 -> 581; all 176 changed builds pass the gate.
   Returns still keep to one Level.
4. **The race-less stair-breach test holds over ten seeds** (lead, batch 110-117): step 116's floors moved seed 2000 to one stair breach; dramatic graph 12 seeds 2000-2009 now need 8 or more zones with a stair breach (9 have one; about 2 in 10 before step 114).

## Follow-ups

- A Threshold that is a return shows as a Threshold on the map (7 of 13 raced returns); the map could mark both.
- Returns stay rare (13 of 630 raced zones): a one-way intruder still rests on independent 1-in-10 drop draws per link.
  A pair-level choice (an intruder drawn one-way as a whole) would make them common; a design call for the user.
