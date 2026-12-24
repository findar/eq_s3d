# Archive — S-381 Typed room sets

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Place the defining set first: A typed room's defining set first, clear of the chamber trim | `310227f6` |
| 2 | Acceptance section: Acceptance section, lava forge 8 and fortress 3 | `aa2ab1a6` |
| 3 | The look: dropped 2026-12-21: replaced by open item P-5-265 | — |

## Decisions

1. **Typed room sets is step 381**. Opened from open items whose files no step in flight owns.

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

- **A typed room's Props per room rose past a plain chamber's**: with the set in every room (bare ones too) and the
  chamber trim off it, a barracks reads 6.33-9.07 Props per room (plain chamber 5.74), a forge 6.47-7.30, a
  laboratory 7.43 (seeds 1-40). A war city barracks can hold eight beds (its theme's furniture 2). The theme
  Weights may want a look once the user has seen it.
- **`DecorRules.expected` and `topology_rules.py draw-decor` don't know the defining set**: they still blend the
  kind's Weights into it and leave it out of bare rooms, so a typed room's expected count reads low.
- **A forge's second set drops as "no model"**: a lava forge's set count can draw 2 (Structure over 5), and the forge
  is held once a room, so the second drops (3 of 30 lava forges). Harmless; a count cap on once-kinds would quiet it.
- **One mine forge in 27 still has none** (mine delve seed 39 room_3): every far-end spot cuts the way between its
  doors. The set could try the rest of the room after its far end.

## Notes

- Not seen in 3D by the worker when it landed: every count was from placement on the build's contexts. What the look found
  is open item P-5-265, so nothing more is filed (2026-12-23).
