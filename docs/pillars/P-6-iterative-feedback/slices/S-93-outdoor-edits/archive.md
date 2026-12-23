# Archive — S-93 Outdoor edits

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Outdoor dungeon edits: Outdoor dungeons take set_topology, add_room and remove_room | `3a3abcc2` |
| 2 | Depths and drop labels: A removal makes every depth and drop label true | `3eabd668` |
| 3 | Acceptance section: Step 93 outdoor edits | `5c182e2f` |
| 4 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Outdoor edits is step 93**. Opened from open items whose files no step in flight owns.
2. **The topology reaches the layout under the hill, and is measured there (task 1).** `ai/expand.py` passes `plan.topology` to `outdoor_dungeon_spec`; `layout_in_envelope` sets it. Each Envelope attempt of `LayoutGenerator.generate` runs `_looped`, whose looped passes count only when they fit (before, "looped" under a hill could end with fewer loops than drawn). The plan that stands can be another shrink or turn than the version's, so `_no_loop_fits` refuses an outdoor "more loops" unless the replan has more loops than the version. Task 1's Owns widened to `ai/expand.py` (one keyword) and `generators/layout.py` (`_looped`, the Envelope loop). `TOPOLOGY_ZONE_TYPES` stays the planner's (pinned by `tests/test_planner.py`); `EDIT_TOPOLOGY_ZONE_TYPES` adds the outdoor dungeon.
3. **A new room under a hill keeps to its Envelope (task 1).** `_Hill`: the hill's footprint, the saved Rock_Cover and floor limit, the ground as the Apron digs it, and the Tunnel and Apron capsules as plan rectangles to keep off. An outdoor redress passes the Tunnel's door (`tunnel_doors`), as `ai/expand.py` dresses it; unedited specs redress to themselves.
4. **Depth is corridor hops after a removal (task 2).** `_true_depths` sets every room's `graph_depth` breadth first from the entrance over the corridors as walked (drops one way); `_stale_returns` keeps a `drop_return` only while the pair's other links all drop.

## Follow-ups

1. The prompt planner's topology words don't set an outdoor dungeon's topology (`ai/rule_planner.py` `_TOPOLOGY_ZONE_TYPES`); they still pick its rule set. Only the edit does ([P-1-38](../../../P-1-web-app/OPEN.md#p-1-38), fixed).
2. The layout's saved `graph_depth` is counted on its graph before the corridor pass, so an unedited zone's depths can differ from its corridors (10 of 30 zones checked: classic, graph, city, outdoor); only a removal makes them true. `add_room` gives its new room its anchor's depth plus one.
3. Rooms under a hill still can't be resized (`generators/resize.py` refuses an outdoor dungeon); `_Hill` is the check a resize would need.
4. "More loops" on a small outdoor dungeon often has no room (5 rooms: 4 of 6 seeds refused).
