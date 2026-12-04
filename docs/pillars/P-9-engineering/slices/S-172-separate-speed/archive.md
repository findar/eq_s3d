# Archive — S-172 Separate speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Separate speed is step 172** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Separation runs over pairs worked out once per call, in plain Python, not numpy** (task 1). Each pair's gap and required separation are fixed for the call, so they are computed once. A numpy overlap test was tried and dropped: about 2000 pushes per 24-room build made its per-push array calls cost more than they saved, and 12-room builds got slower. `_room_gap` memoises by race pair (`_GAP_BY_RACES`).

## Follow-ups

- What is left of [P-9-56](../../OPEN.md#p-9-56) after task 1: `layout._seat_intruder` (1.9 s own time over the 12 profiled 24-room dramatic builds, the biggest single cost) and `RoomGrid.__init__`. `_separate_rooms` is down to 14 ms per build, so nothing more is to be had there.
