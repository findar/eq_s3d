# Archive — S-176 Tree cost

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Coverage returns pixel lists (rasters filled on first read), `_near_by_object` groups by cell not sort, `_place` builds heights and instances at once: coverage 2.24 to 1.69 s at huge dense seeds 1-5, 46 of 46 cases identical | `23d01e50` |

## Decisions

1. **Tree cost is step 176** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Task 1 also edits `generators/vegetation/placement.py` `_place`** (named in its card's Goal, outside
   `analyzer/footprints.py`): only `_place` and the new `_surface_zs` it calls.
3. **Trees: the same outputs, grouped not sorted** (task 1). `coverage`'s by-object path returns
   `Coverage.of_pixels` (covered pixels and objects; each raster filled when first read, so the gate never fills
   `owner` unless a cut needs it); `_near_by_object` groups pairs by their `_Heights` cell (a monotone relabelling
   of the old (object, pixel) key), nearest pair per cell by `np.minimum.at`, ties to the earliest; `_place` makes
   z and the TreeInstances after the draws. Old vs new over step 96's 41 cases plus huge dense seeds 1-5: 46 of
   46 identical (96812 trees, 842 coverage rasters, Footprint results, EQG, bowl verdicts). Huge dense seeds 1-5,
   the parts alone: coverage 2.24 to 1.69 s, `_place` 0.364 to 0.328 s.

## Follow-ups

- What dense trees still cost at huge after task 1 (seeds 1-5, profiled): `_near_by_object` 1.19 s, mostly the
  per-pair work (`_band_pairs`' expansion, `_plan_near`, the slice and clip tests); `_inside_solids` 0.38 s; the
  `skip` raster is still a full `np.zeros` (~12 ms a call at seed 31). `_place` is ~0.63 s of sequential draws
  (the spacing hash, the eligibility count), each depending on the last, so not an array step without changing
  the stream.
