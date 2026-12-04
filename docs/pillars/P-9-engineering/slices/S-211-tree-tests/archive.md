# Archive — S-211 Tree tests

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `check_footprints` labels the free ground once (the cut found by a sparse graph over covered walk pixels, `_cut_labels`): 0.725 to 0.487 s a call at huge dense seeds 1-5, 46 of 46 cases identical; fewer triangles doesn't pay (no pair off the walk) | `0a57a333` |

## Decisions

1. **Tree tests is step 211** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **One labelling, not fewer triangles** (task 1). The profile of huge dense seeds 1-5 put `check_footprints`' biggest
   part in two `label`s of the 33M-pixel ground raster (~0.15 s each), not the triangles. The free ground is now
   labelled once; the free components the cut took from Spawn's ground come from a sparse graph over the covered walk
   pixels (`_cut_labels`), and `before` is labelled only when a cut is found or Spawn is off the walk. 46 of 46 of
   step 188's cases identical (covered, reached, failures, coverage, EQG, bowl). `check_footprints` 0.725 to 0.487 s
   a call (seed 1 alone 0.774 to 0.534). Fewer triangles don't pay: at seed 1 none of the 397k band pairs and none of
   the 94.6k covered pixels is off the walk, so a walkable-pixels-only cut saves nothing; coverage stays ~0.24 s.

## Follow-ups

- `check_footprints` at huge dense is now ~0.49 s a call: coverage ~0.24 s (397k band pairs, 72k cells, 28k clips at
  seed 1), the one `label` ~0.15 s, `measure_opening`'s per-model probes ~0.11 s, `_placed_triangles` ~0.04 s.
