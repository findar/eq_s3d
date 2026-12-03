# Archive — S-138 Outline speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Outline checks read face boxes once, test `contains` in batches and walls at once: `outline_checks` 4.92 to 1.79 s, profiled gate 14.9 to 10.3 s; 40 of 40 reports identical | `eff2e42c` |

## Decisions

1. **Outline speed is step 138** (the user, 2026-12-02: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The same verdicts, worked out once or all at once** (task 1). `outline_checks` takes every solid face's box once
   (`_FaceBoxes`) for `_room_mesh_faces`; `Outline.contains` tests Cells in batches of one corner count, each
   (Cell, point) pair in a Cell's box at once with `_in_fan`'s terms (each Cell's own mean as the fan centre);
   `check_features` reads the outline on its grid once; wall ends, `_clear_at`'s wall pass and the throat test run
   over all walls at once (`_wall_ends`, `_segments_hit_rect`); `_open_seam` takes `np.unique(axis=0)`'s answer by
   a stable lexsort. Profiled rough gate, seeds 1-5 (step 127's builds, master `8f651e07` vs new, under the lock):
   14.9 to 10.3 s, `outline_checks` 4.92 to 1.79; seeds 1-40 unprofiled 93.9 to 64.6 s, every TraversalReport
   identical. Owns widened to the helpers these call (`_room_mesh_faces`, `_free_cells`, `_clear_at`, `_open_seam`,
   new `_FaceBoxes`, `_wall_ends`, `_segments_hit_rect`, `_room_grid`, `_in_room`; `_in_fans`, `_fan_centre` in
   outline.py); `classify_corridor` and `check_connector` untouched.

## Follow-ups

- The rough gate's slowest steps after task 1 (seeds 1-5, profiled 10.3 s): `corridor_continuity` 3.11 s,
  `build_walk_surface` 2.60, `corridor_conflicts` 2.05, `outline_checks` 1.79 (most of it `_local_adjacency`, and
  scipy's `csgraph` import on first use in `_label_free`).
