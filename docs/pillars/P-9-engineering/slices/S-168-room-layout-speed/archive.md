# Archive — S-168 Room layout speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `RoomGrid._by_wall` checks only the cells near each wall edge, `_path` searches a walled grid marking cells when found: own time 2.11 to 0.34 s and 1.66 to 0.76 s over 12 profiled builds, step 120's sweep 190 to 177 s, 1440 of 1440 layouts identical | `f6862692` |

## Decisions

1. **Room layout speed is step 168** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A room's grid reads only what each wall edge reaches, and its paths look each neighbour up once** (task 1,
   `f6862692`): `RoomGrid._by_wall` tests each wall edge against only the cells in its own box grown by a body's radius
   and a cell, with the same sums on them; `RoomGrid._path` pads the floor with a ring of wall and drops a cell from the
   open list once seen, in the same neighbour order. Own time over 12 profiled 24-room dramatic builds: `_by_wall`
   2.11 -> 0.34 s, `_path` 1.66 -> 0.76 s; the set 1.38 -> 1.27 s a build; step 120's sweep 189.9 -> 177.1 s wall,
   1.25 -> 1.16 s a zone, 1440 of 1440 specs identical. No test added: no output changes.

## Follow-ups

- `RoomGrid.__init__` still costs about 3.6 s with callees over the 12 profiled builds, now led by `_path`'s BFS
  (0.76 s own) and the `_free`/`_cut_off` dilations and labels; `layout._seat_intruder` (3.3 s own) and
  `layout._separate_rooms` (1.2 s own) lead the layout overall.
