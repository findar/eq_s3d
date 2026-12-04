# Archive — S-188 Tree cost 2

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Canopy pairs pruned by the tree box's ground before listing pixels, per-cell skip flags for the full raster, shared reads: coverage 1.69 to 1.49 s at huge dense seeds 1-5, 46 of 46 cases identical | `2c85a844` |

## Decisions

1. **Tree cost 2 is step 188** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Trees 2: prune by the owner box's ground, skip by cell** (task 1). `_Heights` keeps each owner box's lowest
   and highest ground (`g_lo`, `g_hi`, NaNs left out) and each cell's pixel; `_near_by_object` drops a triangle wholly
   under `g_lo + low` or over `g_hi + high` before expanding its pixels (huge dense seed 1: 1.34M pairs to 0.69M, the
   band keeps the same 0.69M), and Rule 2's pixels are flags on the cells, not a full-size raster. Hits read each
   pair once for the three tests; `_inside_solids` writes the cross product out. Old vs new over step 176's 46 cases:
   46 of 46 identical (96812 trees, 842 coverage rasters, Footprint results, EQG, bowl verdicts). Huge dense seeds
   1-5, the captured coverage calls alone: 1.69 to 1.49 s; profiled builds: `_near_by_object` 1.18 to 1.02 s,
   `_band_pairs` 0.34 to 0.20 s, `_inside_solids` 0.38 to 0.34 s. The same prune is not applied to `_inside_solids`:
   its plane height at a pixel can pass the corners' z by rounding on near-upright triangles, so it is not exact.

## Follow-ups

- What dense trees still cost at huge after step 188 (seeds 1-5, profiled): `_near_by_object` 1.02 s, now spread
  over the band expansion, `_plan_near` (~0.45M pairs a seed, 39% dropped, mostly inside the triangle's box) and the
  clip (~32k pairs a seed, after the slice and strip tests); `_inside_solids` 0.34 s (its edge test on every box
  pixel, and the lexsort). No single part is left above ~0.1 s a seed; a further cut needs a per-row span per
  triangle instead of its box.
