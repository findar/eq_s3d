# Archive — S-440 Climax size and small-zone wings

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Climax size and small-zone wings is step 440**. Opened from open items whose files no step in flight owns.
2. **A climax trades draws with its District's biggest room before placement** (task 1). The graph engine reads the climaxes Job B will name (`layout_engine.climax_groups`: the zone cut as Job B cuts it, on a copy of the rng once every room is drawn) and, where a room of the group outgrows the climax past `CLIMAX_FOOTPRINT` squared, the two trade drawn footprint and ceiling, and in the record size class, shape and dais (`climaxes_drawn_big`). Only past the bias, so a zone already within it is laid out as before; never an Envelope's way in nor a raced zone's great hall. Graph climaxes off the bias over step 438's six layouts, seeds 1-160: 453 of 1262 to 32 of 1262.
3. **Task 1 read wider than its Owns to re-pin the cases it moved** (task 1): fifteen test files outside the engine's (`test_intrusion`, `test_ladders_build`, `test_eqmap`, `test_topology_levels`, `test_resize`, `test_edits_*`, `test_transition_rules`, `test_covered_floors`, `test_floor_joins`, `test_lava_pools`, `test_rough_corridors`, `test_entryway`), each re-pin proved in `a9e7a2fc`.

## Follow-ups

- Graph climaxes still off the bias after the draw trade (32 of 1262): rooms resized after the draw (fortress sequential 16: District 0's climax 3158 u2 against a 9475 u2 barracks, within the bias when drawn) and climaxes moved once built (goblin warren 16 seed 24: the throne room_10 at 56.2 x 56.2 against the great hall room_15 at 140.5 x 140.5, the hall the rules' deep end). Approach: read the bias again after the semantic layer's resizing, and let a climax moved once built keep its District's draw (with P-7-190).
- Zones whose climax moved after the relays rose from 36 to 47 of 960 (graph intrusion 14 to 21) as the trade re-laid them. Approach: with P-7-190.
- Three property tests fail since the trade (not re-pinned, not loosened): `test_layout_levels` (lv_18_3's corr_17 stair is cramped and fails the gate; 1 cramped of 1492 stairs over the stacked sweep seeds 0-44 against 0 of 1489) and `test_covered_floors::test_an_abandoned_floors_dirt_is_heaviest_at_its_source` (seed 2077's dirt 0.464 at 12-16 u on 0.855 at the source; 6 of 7 abandoned temples of seeds 2001-2099 fade by half, 7 of 7 before). And the slow `test_topology_levels::test_v7_flat_is_one_level_and_dramatic_is_more[warren]`: mean Levels over its seeds 0-7, dramatic 2.425 against moderate 2.450 (a tie, 2.425 each, before); over seeds 0-23 dramatic leads on both trees (2.667 against 2.500 before, 2.525 after). Approach: Job B's stair routes when every candidate is cramped, the fade's reading of 2077's new rooms, and V7's seeds widened to 0-23 once classic_eq and temple are checked there.
