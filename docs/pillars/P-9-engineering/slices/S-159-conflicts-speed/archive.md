# Archive — S-159 Conflicts speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `corridor_conflicts` reads every footprint face's floor height in array steps (`_route_floor_z_many`, `_line_z_many`): 0.663 to 0.085 s on seeds 1-5, gate reports 40 of 40 identical | `7f711278` |

## Decisions

1. **Conflicts speed is step 159** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The same heights, in array steps** (task 1). `_corridor_floor_z` reads every footprint face's floor height at
   once (`_route_floor_z_many`, `_line_z_many`, sharing `_seg_params`): the same nearest segment, the first of
   equals, and the same arithmetic, so each height is bitwise the scalar walk's; `_route_floor_z_at` is the batch
   on one point. The buckets group by a stable sort, each cell's heights in face order. Rough 30 rooms (step 127's
   builds), master `9c5f182c` vs new, under the lock: `corridor_conflicts` seeds 1-5 0.663 to 0.085 s (best of 7),
   profiled gate 5.36 to 4.27 s (`corridor_conflicts` 1.32 to 0.13); seeds 1-40 buckets 1289 of 1289, footprint
   heights 659,199 of 659,199 bitwise, conflicts and TraversalReports 40 of 40 identical; planned stairs
   (`test_stair_geometry`'s five) 30,000 of 30,000 points.

## Follow-ups

- The rough seeds 1-40 have no conflicting pair, so the 40-seed check proves equal heights and empty verdicts only;
  the conflict tests (`test_traverse_ceilings`, `test_traversability`) cover real pairs.
- The rough gate's slowest steps after task 1 (seeds 1-5, profiled 4.27 s): `corridor_continuity` 1.44 s,
  `outline_checks` 1.18, `build_walk_surface` 0.95.
