# Archive — S-234 Grid clear

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `check_features`' grid clear reads a body's-radius window with no Python loop, and `contains_grid` skips the sort for an ordered grid: 103-105 to 89 ms over rough seeds 1-5; 32.5 M grid points, 9.5 M clear points and 290 verdicts identical over seeds 1-40 | `ba59b2b8` |

## Decisions

1. **Grid clear is step 234** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The grid's clear test reads a tighter window and no Python loop** (task 1). The dense `_clear_at` reads a wall's
   box grown by `BODY_RADIUS + 1e-3` (was `+ 1.0`): a cell outside it is farther than a radius from the whole wall, and
   the closest point rounds by about 1e-12 u, so it was never cleared (81668 to 52800 pairs over rough seeds 1-5). Each
   wall's squared length is `x * x + y * y`, bitwise `float(ab @ ab)` over 0.7 M real and random walls; pairs on cells
   not free already are skipped; cap heights are read on flat faces only. `_clear_points` (the point mode) is unchanged.
   `contains_grid` reads a grid already in order without sorting it and gathers each fan triangle's edges once. Rough
   seeds 1-5, 34 feature rooms, alone, best of 7: `check_features` 103-105 to 89 ms, the dense clear 23.8 to 13.6 ms,
   `contains_grid` 29 to 26 ms. Seeds 1-40: 32.5 M grid points, 4800 clear grids (9.5 M points), 3000 random rooms
   (1.4 M points) and 290 verdicts identical. A test pins the dense pass to the all-pairs arithmetic.

## Follow-ups

- `check_features`' largest cost is now `contains_grid` (about 26 of 89 ms over rough seeds 1-5): numpy work over about
  1400 (fan triangle, row) pairs a room. A per-Cell span for convex Cells could cut the pairs about fivefold, but needs
  its own proof that the fan answers match (the tolerance is in cross-product units, so it scales with edge length).
- `_free_cells`, `_in_room` and `_clear_points` still read the old way (outside this task's Owns); `_clear_points`
  could share the vectorised squared length.
