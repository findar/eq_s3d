# Archive — S-438 Climax room and branch band

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Climax room and branch band is step 438** Opened from P-7-184 and P-7-188, the two layout gaps step 432 left: the graph layer, worked first.
2. **Classic `branching` judges its dead-end share on the zone as built** (task 2). The fork counted on the room graph before Job B, whose passes can leave a dead end or two more (a loop the conflict pass drops leaves a room in line with one corridor), so a zone forked to 0.39 built up to 0.5. Now when the built zone is over `BRANCHING_DEAD`, the same draw is laid out again with one fork fewer, the rng reset, until it is at or under or no fork is left (`LayoutGenerator._branched`). A zone at or under on its first pass is laid out once, as before, and no other topology changes. The graph layout's fork is left alone: its zones build well inside their wider bands (0.55 and 0.45). A zone already past 0.39 as drawn, with no fork made, stays as drawn (classic fortress 16 seed 37, temple 16 seeds 30 and 37, plain 22 seed 35: in band).
3. **The six golden failures task 2 saw on 98203c65 were texture commit 6e11a356's** (each passes at its parent): re-pinned on master in a8872b64, so nothing is left to file.
4. **Why the climax fell short, and what keeps it** (task 1). After pacing picks the climax, Job B's through-room splits (a link through a third room makes that room a waypoint, so a room comes nearer the entrance or the way past the climax grows a link) and the conflict pass's dropped loops leave pacing's climax short of the far end; in an intrusion zone the seats also move a District's entrance. `_climax_short` counts the shortfall on a graph, and the crossing pass (`_split_shortens`: round the room, or drop a loop) and the conflict pass (of two droppable loops, the one that leaves the climax less short goes) now steer by it. Steering the seats was tried and taken out: it lengthened the seats' links and cost pairs their breaches.
5. **Where the climax still moves once built, the pass is laid out again with that room the climax** (task 1). `_generate_once` re-runs `_layout_pass` from the same rng state with the moved room forced as pacing's climax (`_climax_force`), up to `CLIMAX_RELAYS` = 2 times, so the room is sized (`CLIMAX_FOOTPRINT` 1.6, ceiling 1.5), typed and floored as the climax from the start and the room it left as its own type. Where none settles, the pass with the fewest moved climaxes off the size bias stands. Over the six layouts of step 432 task 8, seeds 1-160, zones whose climax moved after pacing fell from 197/960 (0.205) to 32/960 (0.033). Tests that spy on a pass read the pass that is built (`_per_pass` in `tests/test_intrusion.py`). Owns read to cover the seed-pinned cases the relays moved: `tests/test_intrusion.py`, `tests/test_mapview_layers.py` and `tests/test_decor_builds.py` (six re-pins, each proved in `19b8140f`).
6. **A graph zone's climax keeps the size the rules drew** (task 1). The graph engine sizes its own rooms, and a District's climax is its deepest room whatever was drawn there. Moving the biggest draw onto it re-laid every graph zone and moved about 44 seed-pinned tests, so it was left out (the patch is kept in the task's scratch); filed as a follow-up.

## Follow-ups

- Graph zones' climaxes are often smaller than their District's biggest room (408 of 1231 past the 1.6 footprint bias over the six layouts, seeds 1-160): the rules size the rooms before pacing knows which is deepest. Approach: let the graph engine draw the deepest room of each District from the climax's sizes, or trade draws before Job A places them.
- 32 of 960 zones still move their climax after the relays, most of them intrusion zones (13 classic, 9 graph), where the seats and breaches redraw the way after each relay. Approach: judge the seats' Threshold choice on the climax's depth, without lengthening their links.
- A relayed pass costs a whole layout pass again (a 30-room intrusion zone can take two or three times as long). Approach: re-run only Job B from a saved state where the forced climax leaves Job A unchanged.
