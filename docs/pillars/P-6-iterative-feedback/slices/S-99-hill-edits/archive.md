# Archive — S-99 Hill edits

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Each room's depth saved as its corridors give it (`layout.corridor_depths`): 30 of 30 zones agree; three spec goldens and `tomb_froglok` re-recorded | `4f274b2a`, `1a259122`, `442a68ee` |
| 2 | Rooms under an outdoor dungeon's hill resize (`_hill_check`, `_redress`); more loops refuses where no ring clears | `0cd8c959` |
| 3 | Acceptance: [step 99](../../../../acceptance/S-99-hill-edits.md) | `e39f38bc` |

## Decisions

1. **Hill edits is step 99** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The layout saves depth from the corridors as built (task 1).** The writer is `generators/layout.py`: `LayoutGenerator.generate` calls `corridor_depths` right after `_build_corridors` (breadth first from the entrance, a drop one way, as `edits.gate_graph` reads it). Pacing's roles, sizes and lights still come from the graph before Job B; only `graph_depth` (and what reads it later: the keys, `room_layouts`, the map, `sqlexport`) moves. The climax keeps its role where a split made another room as deep or deeper. Three spec goldens (`dungeon`, `temple_locks`, `city`; every .eqg unchanged) and the `tomb_froglok` room recording (its finishes and features follow depth) were recaptured.
3. **A resize under a hill takes the hill as a hook (task 2).** `resize.resize_room` and `fit` take a `check` (one more check per size tried) and a `dress`; `edits._resize` passes `_hill_check` (room and corridor boxes inside the Envelope, nothing newly meeting the Tunnel or Apron capsules, the entrance room no lower than the Tunnel) and `_redress`. The entrance room is refused a widen or narrow: its wall holds the Tunnel. Task 2's Owns widened to `generators/resize.py` and `tests/test_resize.py`.
4. **More loops on a 5-room hill must refuse on 4 of 6 seeds (task 2).** The four refused seeds (2, 4, 5, 6) share one graph: a hub (room 1) with the entrance and room 3 on the top Level, rooms 2 and 4 a Level down. `shape_topology` keeps a new loop on one Level, so the only ring is entrance-hub-room 3, and its corridor either runs through the hub (seeds 2, 4: the crossing pass splits it back into the hub's own two corridors) or clashes with the hub's corridor to the entrance (seeds 5, 6: the conflict pass drops one of the three). Only where the layout puts the three rooms so the corridor clears (seeds 1, 3) does a loop stand. Through the edit route, more loops applies on 5 rooms seeds 1, 3 and 8 rooms seeds 1, 2, 4, 5, 6 (0 -> 1 loop), all 7 passing the gate; 8 rooms seed 3 (1 loop as drawn) and the four 5-room seeds refuse, as at step 93. The refusal is the true answer; a ring across Levels would need a second stair (follow-up 1).

## Follow-ups

1. "More loops" can't add a ring across Levels: `shape_topology` keeps a new loop on one Level, so a stacked hill whose top Level is a hub and two rooms (5-room hills, seeds 2, 4, 5, 6) has no ring that clears the hub; a second stair between Levels would give one (step 99 decision 4).
