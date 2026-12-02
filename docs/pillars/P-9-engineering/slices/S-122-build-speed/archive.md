# Archive — S-122 Build speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Trees: `_band_pairs` 244 to 125 ms, `_inside_solids` 287 to 170 ms, `place_trees` 259 to 223 ms; 41/41 identical | `b4c96a6a` |
| 2 | The rough gate's seam test 3.96 to 2.03 s (seeds 1-5), profiled gate 29.5 to 23.2 s; 40/40 reports identical | `2a27eadb` |

## Decisions

1. **Build speed is step 122** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Trees: same outputs, one height table** (task 1). `coverage` reads every ground height from one table per call
   (`_Heights`: each owner's grown box, by `_ground_z`, `GroundRaster.z_at` with a face's plane worked out once per run
   of pixels), and both rules build pairs by repeats (`_span_pairs`). Task 1 widened its Owns to `coverage()` itself
   (it builds the grown spans before Rule 2 to hand both rules the table) and the two new helpers beside `_band_pairs`;
   `cuts_nothing_new` (step 121) is untouched. Placement: `_Spacing.fits` reads only the buckets the reach square meets,
   the eligible point is one flat index, the tree's z reads `ndarray.item` floats. Old vs new over step 96's 41 cases:
   EQG, GLB, placements, all 719 coverage rasters, Footprint verdicts and bowl gates identical.
3. **Rough 30 rooms: the seam test, not the gate's 32 s** (task 2). P-9-9's 32 s a build is long gone: a rough
   30-room build is ~1.2 s plus ~4.7 s of gate CPU (seeds 1-40, before), with `plan_to_spec` drawing the rooms on top.
   The seam test (`_seam_joins`) was a fifth of the profiled gate; on arrays it halves (3.96 to 2.03 s over seeds
   1-5's 347 calls), identical on every call and on all 40 reports. The slowest gate step is now corridor continuity's
   `check_connector`, outside task 2's Owns.

## Follow-ups

- What dense trees still add at huge (task 1): coverage's clips and `_inside_solids`' edge test (pure arithmetic on
  ~0.7 M pairs), the TER heights `ter_heights` reads through `TerFile.column` from vertex objects (~0.09 s,
  `core/ter.py`), and ~0.17 s of per-tree Python in `_place` (the frozen `TreeInstance`, one rng call a draw).
- The rough gate's slowest step is now corridor continuity (task 2): `check_connector` and its `floors_at` and
  `heights` (~1.4 s of the profiled 4.6 s a build), then `_local_adjacency`'s non-seam part.
