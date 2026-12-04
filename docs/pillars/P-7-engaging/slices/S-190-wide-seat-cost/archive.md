# Archive — S-190 Wide seat cost

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_shape` plans a stair's routes in order and stops at the first usable one, the pools' own pick: zones short of a breach 3.81 to 1.47 s a build, dramatic 24 set 1.48 to 0.99 s, 1440 of 1440 layouts identical | `9b41af7f` |

## Decisions

1. **Wide seat cost is step 190** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A stair's routes are planned only as far as its pick** (task 1): the wide seat's cost was
   `_shape` planning all of a stair's ~40 candidate routes (each a `stair_layout`) at every
   place the seat verifies. They are now planned in order up to the first one inside the
   Envelope, clear and of stock's lanes (or the reroute's pick), the one the pools would take;
   a stair with none plans them all as before. Zones short of a breach 3.81 -> 1.47 s a build
   (1.25 before step 187), dramatic 24 set 1.48 -> 0.99 s; 1440 of 1440 specs identical.

## Follow-ups

- `_reroute_stair` still plans every candidate route of a stair before sorting them (about
  10 s of the 41 s layout time over the 31 zones short of a breach, under cProfile), outside
  this slice's seat.
