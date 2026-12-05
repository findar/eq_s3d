# Archive — S-222 Dense trees

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `check_footprints` labels the free ground by its rows' walkable runs (`reached` filled when read, the old label on a failure), a scale-1 probe reused, a faster `_hull`: 0.546 to 0.383 s a call at huge dense seeds 1-5, 46 of 46 cases identical | `0bfb85ff` |

## Decisions

1. **Dense trees is step 222** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Runs, not a second label** (task 1). `check_footprints` labels the free ground by its runs (`_Runs`: one pass
   over the raster for where each row changes, a sparse graph of the ~30k runs that touch across rows), reads the cut
   test and the interior and POI windows from them, and fills `reached` only when read (`FootprintReport.reached`
   lazy; the gate reads only failures). A cut, or Spawn covered or off the walk, takes the old `label` path, so
   failures read the same pixels. An Enterable at scale 1 reuses its probe; `_hull` runs on Python floats. Huge dense
   seeds 1-5, timed alone: 0.546 to 0.383 s a call; 46 of 46 cases identical. Owns widened a little, within
   `check_footprints`' own path: its report class, and `measure_opening`'s `_hull` (same output, pinned by the cases).

## Follow-ups

- `check_footprints` at huge dense is now ~0.38 s a call: coverage ~0.22 s (band expansion ~0.08 s, the clip and
  slice tests ~0.075 s, `_inside_solids` ~0.05 s), `measure_opening`'s probes ~0.06 s (~2-3 ms of numpy overhead
  per model on a small raster), `_placed_triangles` ~0.04 s (the batched matmul, not the loop). No single part is
  above ~0.08 s; a further cut needs a per-row span per triangle, or a cache of `measure_opening` by model content.
