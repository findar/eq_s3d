# Archive — S-290 District seams

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A Bridge's shaft wears the bridged room's walls (`_add_bridge_span`); `wall_seams` counts a Bridge tube's opening as a doorway and skips faces behind a two-sided wall; `room_context` keeps a room's walls facing into it: district seams 216 of 224 on the line (worst 178 u) to 222 of 222 (worst 0.73 u) | `b06d514d`, `70d24d34`, `87c60c1f` |

## Decisions

1. **District seams is step 290** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A Bridge's shaft wears the bridged room's walls** (task 1). Step 286's 8 off-line district seams were all Bridges (s2006's 132 u run was corr_2's shaft end over room_2's wall, nearest corr_6's door, not a stair). The texture pick is `generators/geometry.py` `_add_bridge_span`: side walls and end walls round the deck take the bridged room's wall material (`_bridged_wall`); deck, edges and rails keep the corridor's. A shaft end in the bridged room's wall plane no longer changes texture at the room's ceiling line. Geometry unchanged (district s2001 and s2006 vertex hashes identical).
3. **A Bridge tube's mouth is a doorway, and a face behind a two-sided wall is no seam** (task 1; `generators/transitions.py`, a widening of the task's Owns into the measure). `_doorways` lists a Bridge's "wall" end mouths, as it lists a frame's line. At a doorway end the shaft's side wall met the door room's wall behind the shaft's end piece, a margin off the door, never seen together; `_seam_cells` skips a pair where one face is `_backed` by the other's material and the other face doesn't reach past it. District 2001-2010: 222 seams, all on their door lines, worst 0.73 u (was 216 of 224, worst 178.2 u); `_mixed` 1-10 (56, worst 0.40) and giant 2001-2010 (107, worst 0.61) unchanged.
4. **A room's wall faces into it** (task 1; `generators/room_context.py`, a widening). A shaft end piece in the door room's own wall material, facing out of it, read as 3 extra wall rows of corrupted_sanctum_sarnak room 3; `record_rooms --check` is back to all 257 contexts the same, no recording re-recorded.

## Follow-ups
