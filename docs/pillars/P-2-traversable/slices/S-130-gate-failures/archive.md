# Archive — S-130 Gate failures

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Gate failures is step 130** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A stacked stair's stairwell keeps off its own legs and its own rooms' walls** (tasks 1 and 2,
   `generators/layout.py` `LayoutGenerator._make_shape`): a route whose stairwell overlaps its own other legs
   deeper than `LEG_TOUCH` is blocked by its own first room (as a cramped stair), and the stairwell keeps
   `_ROOM_TOUCH` off its own two rooms as every piece does off a third room's. Owns: the cause was in
   `_make_shape` for all four builds, so both tasks own that function; tests in `tests/test_stair_geometry.py`.

## Follow-ups

- **Only stacked builds judge a stairwell against its own legs.** `stair_layout` keeps the least-overlapping
  placement even where every one meets a leg; the stacked `_make_shape` (and the water column's
  `_stairwell_clear`) now reject it. Whether any other planner lays a planned stair that can meet this was not
  checked; no failure is seen outside stacked builds (1440 intrusion zones and 160 dungeon/cave builds pass).
