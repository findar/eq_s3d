# Archive — S-139 Water sources

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Seep source: A seep comes out of a lip and rounds over its edge | `3b2ae9ea` |
| 2 | Acceptance section: Step 139 water sources; 139.2's spring moves to seed 17 corr_15 | `111dbaa2`, `ae020223` |
| 3 | The look: dropped 2026-12-21: replaced by step 368 (the seep passed there) | — |

## Decisions

1. **Water sources is step 139** (step 125's look, 2026-12-03: the seep is hard to make out). A failed look becomes a fix step.

2. **The source shape** (task 1, `generators/shafts.py` `seep_source`, `spring_source`, `_source`). A seep leaves a
   slot 1.5 u under the shaft's ceiling on a stone lip jutting from the shaft's far wall (away from the leg) to the
   round past the pillar's far face, and rounds over the lip's edge in a quarter circle of 3 pieces (radius half the
   pillar's depth, 6 u at most) onto that face; the pillar falls from the round's foot. Under 2 u of lip past a 1 u
   round, the seep keeps the ceiling (2 of 30 in the sweep). A spring is the same lip, small, out of the corridor's
   wall over the channel's head, its underside over a player's height above the channel's floor. The lip has no top
   face (no floor for the gate). Stock rounds in 1-2 pieces (164 falls, 32 zones); 3 here so it reads round.

## Follow-ups

- **The lip is a square block**; only the water rounds. A rough or rounded lip, and a crack you see into rather than
  a straight slot, would need the shaft's walls shaped too.
- **2 of 30 seeps keep the ceiling** (corr_9 of dungeon and cave dramatic, 30 rooms, seed 27): the pillar fills the
  shaft's depth, so there is no room for a lip; a lip on a side wall would serve them.
