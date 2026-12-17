# Archive — S-440 Climax size and small-zone wings

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Climax size and small-zone wings is step 440**. Opened from open items whose files no step in flight owns.
2. **A climax trades draws with its District's biggest room before placement** (task 1). The graph engine reads the climaxes Job B will name (`layout_engine.climax_groups`: the zone cut as Job B cuts it, on a copy of the rng once every room is drawn) and, where a room of the group outgrows the climax past `CLIMAX_FOOTPRINT` squared, the two trade drawn footprint and ceiling, and in the record size class, shape and dais (`climaxes_drawn_big`). Only past the bias, so a zone already within it is laid out as before; never an Envelope's way in nor a raced zone's great hall. Graph climaxes off the bias over step 438's six layouts, seeds 1-160: 453 of 1262 to 32 of 1262.
3. **Task 1 read wider than its Owns to re-pin the cases it moved** (task 1): fifteen test files outside the engine's (`test_intrusion`, `test_ladders_build`, `test_eqmap`, `test_topology_levels`, `test_resize`, `test_edits_*`, `test_transition_rules`, `test_covered_floors`, `test_floor_joins`, `test_lava_pools`, `test_rough_corridors`, `test_entryway`), each re-pin proved in `a9e7a2fc`.
4. **The rule preview and `topology_rules.py` finish a grown graph as the layout engine does** (task 3): `preview.finish` runs `layout_engine.deep_to_far_end` then `wings.claim_wings` with the set's wings, on the rng where the grow left it; no claim logic is copied. The engine's `branching` forks are left out (the preview has no topology setting). `dry-run`'s shape measures stay the grow's.
5. **Task 1's Owns widened by the lead to Job B's stair routing, the relays and the fade** (task 1). A stair its own rooms block on every route (no U-route folds two lanes, or its stairwell sits on its legs) goes as a blocked edge does in `clear_blocked`: a loop dropped, a tree edge swapped, the `stair_unplaced` warning only when nothing rejoins. Stacked sweep, seeds 0-44: 0 cramped of 1489 stairs.
6. **A relaid climax takes the old climax's draw, and the old room keeps its own** (task 1, P-7-190): `_climax_room` copies footprint, ceiling, size and shape and trades only the kind and dais; trading the draws left the old room small and the climax cycled back to it. A loop dropped for a clash whose loss leaves the climax short takes a clear stand-in loop instead where one exists (`drop`). Step 438's measurement: moved after the relays 47 to 44 of 960, graph off-bias 32 to 17 of 1262; goblin warren 16 seed 24's throne is the great hall room_15 (19740 u2).
7. **An abandoned floor's dirt falls to its drifts, not over them** (task 1): `fade_amount` is the max of the source's share and `SOURCE_LOW` times the drifts. Added on top, the drifts held the dirt 1.5 to 2 falls from a source at 0.41-0.54 of its door's, so noise decided the half-fall (seed 2077 0.54); now 0.27-0.36.
8. **V7's sweep reads seeds 0-23** (task 1): over 0-7 warren's Levels order was a tie the trade tipped; every V7 test of all three sets holds over 0-23 (numbers in `29cfcc86`).

## Follow-ups

- Graph climaxes still off the bias (17 of 1262): rooms resized after the draw (fortress sequential 8, District 0's climax drawn within the bias and a barracks grown past it) and intrusion's climaxes moved once built (9). Approach: read the bias again after the semantic layer's resizing.
- Zones whose climax moves after the relays: 44 of 960 (36 before step 440), most in graph intrusion (20 of 160) and classic intrusion (16). Approach: let the breach and Threshold passes weigh `_climax_short` as the conflict pass does.
- Goblin warren 16 seed 24's throne (room_15, 140.5 u square, capped as the great hall) is the second floor of its zone: room_10, a storeroom, holds the climax's uncapped draw (156 x 154.6). Approach: the relay copies the climax's draw after the hall cap, or caps the copy.
- The rules page's sample captions don't name a wing: the preview rings the claimed rooms and its route lists them (`wings`), but `web/src/rulepreview.ts` shows neither the tag nor the layer (outside task 3's Owns) (step 440 task 3). Filed as [P-1-57](../../../P-1-web-app/OPEN.md#p-1-57).
