# Archive — S-153 Continuity speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `corridor_continuity` floods in array steps, the seam search skips pairs that already share a vertex, the stair walk drops floors out of band first: 1.39 to 0.93 s on seeds 1-5, the same verdicts on 40 of 40 seeds | `f0935d19` |

## Decisions

1. **Continuity speed is step 153** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The same verdicts, a corridor's flood as components** (task 1). A corridor's flood (not a shaft's: its swims are
   one way) is `_local_reach`: the start faces' components over welds (each vertex's faces joined to its first) and
   `_seam_pairs`' joins, by `connected_components`, with no adjacency dict, union-find replay or Python BFS.
   `_grid_pairs` takes weld labels and never draws a same-label pair (each cell's run sorted by label); without
   labels it is unchanged. `_TriBuckets.pairs` takes a height window and drops triangles whose grown height range
   misses it (`check_connector`'s walk, `edges` and steep pass). Rough 30 rooms (step 127's builds), master
   `0b4d616a` vs new, under the lock: `corridor_continuity` alone, seeds 1-5, 1.39 to 0.93 s (best of 7,
   unprofiled); profiled gate 6.89 to 6.16 s, `corridor_continuity` 1.99 to 1.41; seeds 1-40 unprofiled 48.7 to
   42.7 s, every TraversalReport identical (40 of 40); 2578 corridor regions' adjacency and 81,660 start sets'
   floods identical; `check_connector` identical on 1334 calls (seeds 1-40's 271 plus every other corridor walked
   as a bridge). Owns widened to what `corridor_continuity` shares with the outline checks: `_local_adjacency`'s
   seam step (now `_seam_pairs`) and `_grid_pairs`, same answers there.

## Follow-ups

- The rough gate's slowest steps after task 1 (seeds 1-5, profiled 6.16 s): `build_walk_surface` 1.78 s,
  `corridor_continuity` 1.41 (`check_connector` 0.64, most of it `_TriBuckets.pairs` over ~3 M (point, triangle)
  pairs, about 4 floors inside per point, and its per-sample walk loop; `_local_reach` 0.37), `corridor_conflicts`
  1.31, `outline_checks` 1.13. A finer `_TriBuckets` cell (1 to 3 u) gave no clear gain under load.
