# Archive — S-244 Grid batch

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Every feature room's grid read in one call measured and dropped: the same answers (32.5 M points, 290 verdicts), grid read 26.0 to 25.7 ms, within noise; the cost is the arithmetic, not the calls; no code landed | `e7144f90` |

## Decisions

1. **Grid batch is step 244** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **One grid call for every room measured and dropped** (task 1). A `contains_grids(outlines, grids)` (every feature
   room's fan triangles and grid rows stacked, rows end to end in one running sum, each group's rows and x positions
   searched in its own slice, the hair-off-an-edge points through one `contains_many`, `outline_checks` reading a build's
   feature rooms in one call) gave the same answers: 32.5 M grid points per room and batched per build over seeds 1-40,
   15.6 M batched fuzz points (empty, NaN, unsorted grids mixed in) and 290 verdicts identical. It was no faster: rough
   seeds 1-5, alone under `heavy.py`, alternated three times, the grid read 25.9-26.2 to 25.6-25.8 ms (best of 25),
   `check_features` 91.2-93.4 to 90.9-92.1 ms (best of 7). Batched, the read is all element work (gathering the pair
   arrays 2.6 ms, the x searches 4.5 ms, the span min/max 5.4 ms, the marks 1.9 ms): step 237's "per-call overhead" was
   wrong, the cost is the ~50 k (triangle, row) pairs' arithmetic. Complex (group, value) keys for one search made it
   slower (12 ms of searches). No code landed.

## Follow-ups

- `contains_grid` (about 26 of 91 ms of `check_features` over rough seeds 1-5) is element-bound, not call-bound: its
  largest parts are the x span searches (about 4.5 ms) and the per-pair edge arrays. A room grid's x positions are an
  even `arange`, so a span's ends could be read by division (with an exact fix-up) instead of `searchsorted`; fewer
  pairs (step 237's convex spans) cost more `contains` points. Likely small; no lever left above a few ms.
