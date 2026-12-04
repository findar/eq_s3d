# Archive — S-172 Separate speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_separate_rooms` works out each pair's gap and spacing once per call and loops over them in plain Python; `_room_gap` remembers by race pair: 73.0 to 13.9 ms a 24-room dramatic build, 1440 of 1440 layouts identical, 4000 of 4000 random room sets matched | `ea258c3d` |

## Decisions

1. **Separate speed is step 172** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Separation runs over pairs worked out once per call, in plain Python, not numpy** (task 1). Each pair's gap and required separation are fixed for the call, so they are computed once. A numpy overlap test was tried and dropped: about 2000 pushes per 24-room build made its per-push array calls cost more than they saved, and 12-room builds got slower. `_room_gap` memoises by race pair (`_GAP_BY_RACES`).

## Follow-ups

- What is left of [P-9-56](../../OPEN.md#p-9-56) after task 1: `layout._seat_intruder` (1.9 s own time over the 12 profiled 24-room dramatic builds, the biggest single cost) and `RoomGrid.__init__`. `_separate_rooms` is down to 14 ms per build, so nothing more is to be had there.
