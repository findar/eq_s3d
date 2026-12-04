# Archive — S-162 Seat speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_seat_intruder` runs its clash checks only on places that would seat more rooms: 5.0 to 1.9 s own time over 12 profiled builds, step 120's sweep 232 to 189 s, 1440 of 1440 layouts identical | `6d59bc27` |

## Decisions

1. **Seat speed is step 162** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The seat tests clashes only where a place seats more** (task 1, `6d59bc27`): `_seat_intruder` ran its room-gap
   and corridor clash tests (grid x moved rooms x rest rects, up to 8670 x 6 x 96 a turn) on every grid place, then
   kept only places that seat more than now; those tests now run on just those places, with the same sums, so the
   candidates and their order are unchanged. `_seat_intruder` 5.0 -> 1.9 s own time (5.9 -> 2.7 s with callees) over
   12 profiled 24-room dramatic builds, about 1.7 -> 1.4 s a build; step 120's sweep 232 -> 189 s wall, 1.55 -> 1.24 s
   a zone, 1440 of 1440 specs identical. No test added: no output changes, and the sweep's identical specs are the check.

## Follow-ups

- A stacked build's layout time is now led by `room_layouts._by_wall`/`_path` (about 1.2 and 1.1 s own time over 12
  profiled 24-room dramatic builds), `_seat_intruder`'s full-grid span pass (1.9 s), then `layout._separate_rooms`
  (0.9 s own, 2.8 s with `_room_gap`).
