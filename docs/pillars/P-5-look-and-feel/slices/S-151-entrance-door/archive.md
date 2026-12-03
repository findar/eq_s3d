# Archive — S-151 Entrance door

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Each RoomContext door carries the depth of the room it leads to; a POI's way in is the shallowest door, nearest breaking ties | `a938b821` |

## Decisions

1. **Entrance door is step 151** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A door knows the graph depth of where it leads** (task 1): `Door.depth` in the RoomContext, the
   shallowest `graph_depth` of the rooms its corridors join (-1 for an outdoor dungeon's Tunnel, None for a
   corridor's doors), set in `generators/room_context.py` (`_door_leads`), written to JSON only when known.
   `_door_xy((px, py))` takes the shallowest door, the nearest the POI among those; unknown depth sorts last.
3. **Owns widened** (task 1) to `generators/room_context.py` (where the RoomContext is built, as the task allows)
   and `tests/test_decor_builds.py` to recapture the TOMB golden (room_2's altar), as steps 145 and 148 did.

## Follow-ups

- **A tie in depth still falls back to the nearest door.** Two doors whose rooms are equally deep
  (cave_graph room_4, corrupted_sanctum_sarnak room_7, warren_kobold_rough room_4) both lead toward the
  entrance by equal hops; the side there is the nearest door's, which may be fine but isn't checked in 3D.
- **`far_end` still takes the mean of every door** (no POI): it could take the shallowest doors too.
