# Archive — S-230 Grid contains

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `Outline.contains_grid` reads a room grid by row spans (sure and maybe spans per fan triangle, the rest by `contains`), used by `check_features`: 125 to 103 ms over rough seeds 1-5; 32.5 M grid points and 290 verdicts identical over seeds 1-40 | `791a1f4c` |

## Decisions

1. **Grid contains is step 230** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The room grid's outline read by row spans** (task 1). `Outline.contains_grid(xs, ys)` (`generators/outline.py`)
   reads each fan triangle's three edge tests along a row as x spans: sure floor where all three clear `-tol` by 1e-4
   (rounding is about 1e-9), maybe floor where none fails by it, inside the Cell's box as `contains` gates it. Only the
   points between are asked of `contains` (3 points over rough seeds 1-5's feature rooms). A triangle of twice-area
   w >= 1e-2 reads only rows within 4 band H / w of its y range (a barycentric bound); one turned the other way reads
   none. `check_features` reads its room grid through it; `_in_room`, `_free_cells` and the neck corners still use
   `contains`. Rough seeds 1-5, 34 feature rooms, alone, best of 7: `check_features` 125 to 103 ms, the grid read 52 to
   29 ms. Seeds 1-40: 1200 rooms, 9600 grids (room, corner, through every corner's x and y, nudged 1e-7 to 1e-4,
   unsorted, empty, one point), 32.5 M points equal to `contains`; 290 `check_features` verdicts identical.

## Follow-ups

- The grid read's remaining ~0.85 ms a room is numpy call overhead over about 1400 (triangle, row) pairs; a per-Cell
  span for convex Cells (outer edges only) could cut the pairs about fivefold, but needs its own proof that the fan
  answers match. `check_features`' largest cost is now the dense `_clear_at` on the grid (about 24 ms of 103).
- `_in_room` and `_free_cells` could read their grids through `contains_grid` too (outside this task's Owns).
