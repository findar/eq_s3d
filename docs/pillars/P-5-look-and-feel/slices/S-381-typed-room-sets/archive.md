# Archive — S-381 Typed room sets

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Typed room sets is step 381** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A typed room's defining set is its own recipe's first line, a Group it always takes** (task 1): a forge's
   `forge_set`, a barracks' `bunks`, a laboratory's `reading_desk`, a storeroom's `crate_pile`
   (`placement.defining_set`). It is placed right after the Dressing, before the filler and before the bare draw can
   leave the room empty (a bare typed room holds its Dressing and its set), never spilled; at least one while its
   factor is above 0, its count read without the room kind's Weights (S-355's chamber trim stays on everything else);
   its anchor only where its whole plan lies on free floor, `far_end` read over the whole free floor; smaller anchors
   after the drawn one; a member with a count range may stand with as few as its low count.
3. **Why the sets missed** (task 1, seeds 1-40, on the build's contexts): a forge's `far_end` took the 24 free cells
   farthest from the way in, all by the far wall, where every forge's plan reaches off the floor (all 8 anchor spots
   tried "off grid" in 18 of 18 drawn lava and mine forge sets), and some drawn forges (RUJFORGE700 59 x 58 u) are as
   big as the room; a barracks' anchor bed found a spot, then the 2nd or 3rd row bed didn't and the bunks dropped
   whole (8 of 8 fortress misses); and the chamber trim drew the set none in 3-10 of 30 rooms, the bare draw in 10.
   Free floor was never short: the missed forge rooms had 1364-5540 u^2 free.

## Follow-ups
