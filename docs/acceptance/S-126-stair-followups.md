# Step 126: Stair follow-ups

[Step 126](../pillars/P-2-traversable/slices/S-126-stair-followups/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It picks up what
[step 118's stair towers](S-118-stair-towers.md) left: spirals had all but gone
([P-2-39](../pillars/P-2-traversable/OPEN.md#p-2-39)), climbs a little too short to stack still ran their flights in
a line ([P-2-42](../pillars/P-2-traversable/OPEN.md#p-2-42)), and a stair walked down had a riser less room over
each step ([P-2-43](../pillars/P-2-traversable/OPEN.md#p-2-43)), for
[S-126-Req-1](../pillars/P-2-traversable/slices/S-126-stair-followups/requirements.md#s-126-req-1) and
[S-126-Req-2](../pillars/P-2-traversable/slices/S-126-stair-followups/requirements.md#s-126-req-2).

## What changed

A spiral stair can now go round more than once, its steps passing over the steps below like a tower's, so it fits in
a small square stairwell. About one stair in ten is now a spiral, close to the stock dungeons. A stair whose flights
are a little too short to stack in a plain tower now stacks anyway: each flight starts one step sooner than the one
under it, so there is still room over your head. And a stair walked down now has the same room over your head as one
walked up. The stair towers you liked are built as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 126.1 A spiral that goes round four times

A human dungeon of 12 rooms. The stair from room_1 up to room_2 climbs about 17 human heights round a center post.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=4&generate=1)

- [ ] **[MUST]** Use **Map** to find room_1 and room_2. Is the stair between them labelled "spiral"?
- [ ] **[MUST]** Walk up the stair from room_1 to room_2 and back down. Can you do it without jumping or falling?
- [ ] **[MUST]** Does it go round the center post more than once, with the steps of the next turn over your head?
- [ ] **[MUST]** On every step, is there room over your head, with the turn above closed off by a ceiling (no gap
      where you can see or fall into it)?
- [ ] **[MUST]** Where the stair leaves the corridor at the bottom and the top, is the wall closed round it (no
      gap to the outside, and no opening into the corridor on the turns in between)?
- [ ] **[SHOULD]** Does it look like a spiral stair someone built in a tower?

## 126.2 A tower whose flights start a step apart

A human dungeon of 12 rooms at Dramatic. The stair from room_9 up to room_8 is a tower whose flights are a little too
short to stack straight over each other, so each one starts a step sooner than the one below.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&verticality=dramatic&seed=6&generate=1)

- [ ] **[MUST]** Use **Map** to find room_9 and room_8. Is the stair between them labelled "stair tower"?
- [ ] **[MUST]** Walk up it from room_9 to room_8 and back down. Can you do it without jumping or falling, turning at
      every landing?
- [ ] **[MUST]** Is there room over your head all the way, on the steps and the landings?
- [ ] **[SHOULD]** Does it still look like the stair towers of [step 118](S-118-stair-towers.md), just a few steps
      longer?

## 126.3 Room over your head walking down

The same dungeon as 126.2. The stair from room_5 down to room_4 is a tower walked down.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&verticality=dramatic&seed=6&generate=1)

- [ ] **[MUST]** Walk down the stair from room_5 to room_4. Is there as much room over your head at the end of each
      step as at its start, as when you walk up?
- [ ] **[MUST]** Where a flight walked down meets its landing, is the step in the ceiling closed by a wall (no gap)?

## Known, not this step

- A human climb of about 24-32 units still keeps its flights in a line in each lane: its flights are too short to
  stack even a step apart ([archive follow-up](../pillars/P-2-traversable/slices/S-126-stair-followups/archive.md#follow-ups)).
- Stock dungeons also build about a third of their big climbs straight and a third turning a quarter at each landing;
  ours fold almost every big climb ([archive follow-up](../pillars/P-2-traversable/slices/S-126-stair-followups/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

Code: `generators/geometry.py` (`spiral_pick`, `SPIRAL_SHARE`, `_spiral_radius`, `spiral_clears`, `_spiral_axis`,
`_layout_spiral`, `spiral_steps`, `spiral_lid`; `tower_clears` with `stagger`, `tower_starts`, `tower_pieces`,
`_fold_walk`; `_stair_flight`'s lid and lintel).

Builds (validated in one attempt at the link's seed):

| Test | Build | Climbs (corridor, rooms, shape) |
|---|---|---|
| 126.1 | dungeon, 12 rooms, seed 4 | corr_1 room_1→room_2 spiral, 102 u, 10 flights, 4 turns in a 42 u square; corr_4 room_7→room_9 tower, 10 flights; corr_7 room_8→room_10 tower, 8 flights |
| 126.2, 126.3 | dungeon, 12 rooms, Dramatic, seed 6 | corr_10 room_9→room_8 short tower, 97.8 u, 10 flights (4-5 risers of 2.0 u), staggered 12 u, a 59.6 u stairwell; corr_1 room_5→room_4 tower walked down, 102 u; corr_2 room_5→room_9 tower walked down, 204 u, 18 flights |

The stair sweep: dungeon, temple and fortress, seeds 1-40, moderate and dramatic (240 builds), before (master
2b2ec505) and after this step. Every build passes the walk gate both times.

| | Before | After | Stock (big climbs) |
|---|---|---|---|
| Shapes (dry stairs) | 515 towers, 2 in lanes | 462 towers (4 short), 57 spirals | |
| Spiral share | 0 % | 11 % | 7 % |
| Spiral turns / square | none | 4 (53), 5 (4) / 42 u | 284 / 434 / 933 deg (p10/50/90) / 46 u p50 |
| Stairwell depth (towers, lanes; min / median / max) | 41 / 54 / 145 u | 41 / 54 / 63 u | |
| Riser height (min / median / max) | 1.95 / 2.00 / 2.00 u | 1.96 / 2.00 / 2.00 u | 1 / 1 / 2 u (p10/50/90) |
| Least headroom over the walk, less the corridor's height, up | 0 u | 0 u | |
| The same, down | −2.0 / −1.92 / −1.87 u | 0 u | |

Tests: `tests/test_stair_geometry.py` (`test_long_climb_rests_at_landings`, `test_tower_has_headroom_over_every_floor`,
`test_spiral_built_as_planned_and_passes_the_gate`, `test_a_tall_spiral_turns_four_times`,
`test_spiral_has_headroom_over_every_floor`, `test_spiral_where_the_switchback_overlaps_or_at_stock_share`,
`check_stair`'s headroom).

</details>
