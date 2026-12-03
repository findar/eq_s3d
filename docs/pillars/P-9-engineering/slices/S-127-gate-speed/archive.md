# Archive — S-127 Gate speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Corridor continuity reads its floors in batches: `check_connector` 4.90 to 0.68 s over seeds 1-5, the profiled rough gate 23.0 to 14.0 s; 40 of 40 gate reports identical | `2ac6a4ea` |
| 2 | Trees: footprint clips 157 to 73 ms, coverage 826 to 738 ms; step 96's 41 cases identical | `2477680d` |

## Decisions

1. **Gate speed is step 127** (the user, 2026-12-02: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Corridor continuity: the same verdicts, floors found by cell and edges bisected together** (task 1). `_TriBuckets`
   is one flat run of triangles per 4 u cell, found for every point at once; a near-degenerate floor (|det| < 1) goes
   in its cells with the slack `_reach` proves `_bary_z`'s rounding can't pass (g <= 1e-4; worse ones stay in every
   lookup, |det| <= 1e-12 ones in none). `check_connector`'s walk asks for its edges and bisects them all after, side
   by side, by the same tests. Old vs new: all 24 ConnectorChecks of seeds 1-5 and the full TraversalReport of seeds
   1-40 identical; `check_connector` 4.90 to 0.68 s (seeds 1-5).

3. **Trees: the same outputs, small cuts** (task 2). The clips run on coordinate columns (`_clip_cols`, `_dist_cols`,
   bitwise `_clip` / `_dist_to_polygon`): 157 to 73 ms. `_inside_solids` cuts its runs by search (`_runs_of`), not
   `_batches`' step per triangle; the edge test itself stays (hoisting per pixel run, or a row read per triangle, was
   slower at ~4 pixels a run). `TerFile.column` maps one `attrgetter`; `_place` draws `standard_normal` (numpy's
   `normal(0, s)` is `0.0 + s * standard_normal()`). Old vs new over step 96's 41 cases: EQG, GLB, placements, 719
   coverage rasters, Footprint results and bowl reports identical. The parts alone (seed 31 huge dense): coverage 826
   to 738 ms, `_inside_solids` 127 to 114, `ter_heights` 12 to 8, `_place` 142 to 135.

## Follow-ups

- The rough gate's slowest steps after task 1: `_local_adjacency` (4.2 s of seeds 1-5's profiled 14.0 s), then
  `build_walk_surface` (3.9 s) and the seam test (2.7 s); `check_connector` is now 0.8 s.
- What dense trees still cost at huge (task 2): each `coverage` call allocates and fills full-raster `covered`,
  `owner` and `skip` arrays (6620 x 6860 px at seed 31, ~0.14 s over 27 calls); `_near_by_object`'s concatenations
  and sorts (~0.37 s); `_inside_solids`' edge test is ~0.02 s of its 0.11 s, the rest its pairs, setup and sort.
  `_place` is ~0.135 s of per-tree Python, spread over the spacing hash, the eligibility count and the frozen
  `TreeInstance` (~1.4 us each), with no one large part left.
