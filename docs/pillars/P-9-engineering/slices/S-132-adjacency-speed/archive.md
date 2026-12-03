# Archive — S-132 Adjacency speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Local seam passes reuse the walk surface's answers, the way back walked only where blocked, headroom and grid pairs cut: profiled rough gate 15.2 to 9.5 s, seeds 1-40 110.5 to 67.3 s, every report identical | `a8f6801b`, `f0b3ab7d` |

## Decisions

1. **Adjacency speed is step 132** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The same verdicts, the seam answers reused** (task 1). `build_walk_surface` keeps its seam test's answers and wall
   grid on the surface, and `_local_adjacency` takes a pair's answer from there (`_known_seam_joins`: the same faces in
   the same order and limits; each pair stands alone in the test); the way back over a seam is walked only where the
   way over is blocked; sorted unique for numpy 2's hashed one; `_grid_pairs` draws each cell's pairs at once;
   `_low_headroom` reads each face's box once (`_min3`, `_max3`); the walk surface's union-find runs on lists. Profiled
   rough gate, seeds 1-5: 15.2 to 9.5 s (`_local_adjacency` 4.25 to 1.20, `build_walk_surface` 4.34 to 1.92); seeds 1-40
   unprofiled 110.5 to 67.3 s, every TraversalReport identical. Owns widened to the helpers these three call
   (`_low_headroom`, `_through_wall`, `_grid_pairs`); `classify_corridor` untouched.

## Follow-ups

- The rough gate's slowest steps after task 1 (seeds 1-5, profiled 9.5 s): `outline_checks` 2.96 s (`check_features`
  1.49, `check_outline` 1.35, `generators.outline.contains`), `corridor_continuity` 2.06, `build_walk_surface` 1.92
  (`_low_headroom` 0.51, its seam test 0.88), `corridor_conflicts` 1.37 (`_route_floor_z_at`).
