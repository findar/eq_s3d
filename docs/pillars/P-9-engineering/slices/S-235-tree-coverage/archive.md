# Archive — S-235 Tree coverage

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `measure_opening` cached by model content (a 512-entry cache on the triangle bytes and arguments): a repeat `check_footprints` at huge dense 0.363 to 0.296 s, a first call unchanged; per-row spans tried and dropped (no gain); 46 of 46 cases identical | `a3fbec6e` |

## Decisions

1. **Tree coverage is step 235** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Openings cached by content; no row spans** (task 1). `measure_opening` keeps its answers in a 512-entry LRU keyed
   by the model's triangle bytes and its arguments (cached hull read-only). Models don't repeat across seeds (huge dense
   1-5: none shared), so a first `check_footprints` is unchanged (0.363 to 0.365 s) and a repeat call (an edit's gate,
   the same seed again) is 0.296 s. Per-row spans per triangle were tried and dropped: a triangle's box is ~3 x 3
   pixels at huge dense, so a span per row costs what it saves (Rule 1 623k to 485k pairs, a loss; Rule 2 352k to
   82k, coverage 0.2078 to 0.2073 s). 46 of 46 cases identical (cf 318621f2..., cov 53fbdf8a... with the cache off).

## Follow-ups

- A first `check_footprints` at huge dense is still ~0.36 s: coverage ~0.21 s, the opening probes ~0.06 s (each
  ~2 ms of numpy overhead on a small raster, models unique to the seed), `_placed_triangles` ~0.04 s. Neither row
  spans nor the per-pair path cut coverage further in numpy; more needs fused per-pair work (a compiled kernel) or a
  cheaper probe for small non-Enterable models.
