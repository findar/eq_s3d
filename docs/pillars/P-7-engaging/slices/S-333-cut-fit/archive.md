# Archive — S-333 Cut fit

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A room's sunken floor or pit carved before its solids, on clear floor (`_clear_spots`): sunken 48/246 to 175/275, pits 27/103 to 61/101, the guard post's pit 2 of 5 (seeds 1-40) | `96a22f81` |
| 2 | Acceptance: [step 333](../../../../acceptance/S-333-cut-fit.md) | `382cbd0c` |

## Decisions

1. **Cut fit is step 333** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A cut is carved before the solids, after the recipe's leading POI lines** (task 1,
   `room_layouts.place`): an altar dais or altar plinth stands first (carving first lost 37 altars
   over seeds 1-40), then the cuts, then every other line, which keeps off them. A cut keeps a
   body's radius off a POI already placed (an altar's, else the gate can't reach it). Cuts draw
   from their own stream (`random.Random(str(rng.getstate()))`, the room's stream untouched) and
   are listed last, so a room that takes none draws exactly as before and no POI's Feature index
   moves.
3. **A cut tries its arrangement's spots, then the 8 cell centres nearest the first of them where
   its box lies on clear floor** (`_clear_spots`, a summed-area table over the walls' margin, the
   Spine, what's taken and steep floor): the Spine runs through a room's middle between its doors,
   so a centre or far-end spot mostly met it.
4. **Why a guard post's pit never fit** (P-7-130): a guard post is a hub (56 x 84 u with 3 or 4
   doors, seeds 1-40), its `far_end` spots lie on the line from its doors, where the Spine runs;
   and a pit fits only at full size, since its 2 H least depth at grade 0.5 needs a 4 H run
   (`PIT_LONG_H` starts at 4 H), so the 0.85 and 0.7 scales fail its shape. The rest met walls or
   relief. The clear-floor search places 2 of 5 (seeds 4 and 5).

## Follow-ups

- A room with a sunken floor keeps fewer of its solids: over seeds 1-40, 103 fewer pillars (in
  summoning halls, inner sanctums and ritual chambers) and 46 fewer boulders in collapsed
  galleries. A ring could be laid round a centre sunken floor; a first try (a colonnade a cell off
  the rim) placed fewer pillars, since the cut already sits where the floor is clear.
- From the look (333.2, 333.3): prisons could take cells or torture rooms ([P-7-158](../../OPEN.md#p-7-158)); the ice keep's pit fits but is plain ([P-7-159](../../OPEN.md#p-7-159)).
