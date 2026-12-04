# Archive — S-175 Outdoor room edits

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Under a hill the entrance room widens and narrows from the Tunnel's wall, its door kept in it; the other room ops already worked (steps 93, 99, 165): refused 94 to 71 of 468 ops, all 397 applied pass the gate, each refusal named | `3356716b` |

## Decisions

1. **Outdoor room edits is step 175** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The entrance room resizes in plan from the Tunnel's wall (task 1, P-6-17).** On master `add_room`, `remove_room` and the height resizes already worked under a hill (steps 93, 99, 165); only `widen_room` and `narrow_room` refused the entrance room outright. `resize._scaled` takes an `anchor` side and keeps that wall on its plane (the room's middle moves by the growth); `edits._hill_check` passes the Tunnel's side, and checks the wall stays on the Entrance's `wall` plane and the Tunnel's door (`tunnel_doors`) stays in it with the resize's door margin. Owns widened to `tests/test_edits_outdoor.py`: step 99's test asserted the entrance refusal, and on its zone every resize now applies.
3. **The sweep (task 1).** Outdoor dungeons of 5 and 8 rooms, seeds 1-6, every room x the six room ops (resizes at the interpreter's default `by`), 468 ops on the spec: refused 94 before, 71 after; the 23 freed are entrance widens and narrows (5 rooms seed 6 widen stays refused: the room would leave the hill). All 397 applied ops pass the gate through the edit route (one candidate). The 71 left are true answers: `remove_room` 44 (the entrance 12, a room whose loss cuts off others 31, a bridge crosses it 1); `add_room` 18 (every candidate wall, door, gap, shift, size and ramp meets another room or hall in plan, leaves the hill, or meets the Tunnel or Apron: step 165's P-6-20); a resize 9 (8 rooms already at the hill's roof or side: "would come out of the hill"; one narrow whose moved hall would overlap another, 5 rooms seed 3 room_2). A wilderness still refuses each room op ("a wilderness has no rooms to add to or take out").

## Follow-ups

1. A resize's note can read "by 20% of the 20% asked; any more and ..." when the bisection stops a hair under the asked size (`resize._note` compares to 1e-9, `_pct` rounds to whole percents); seen on outdoor entrance narrows.
2. A narrow that moves one of a room's halls onto another is refused (5-room outdoor dungeon seed 3, room_2: corr_1 would overlap corr_3); a resize keeps every other hall where it is (P-6-Req-2), so freeing it would need the other hall re-routed.
