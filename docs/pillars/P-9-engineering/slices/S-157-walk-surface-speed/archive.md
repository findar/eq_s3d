# Archive — S-157 Walk surface speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `build_walk_surface` drops seam and wall pairs it can bound before the exact test, and its ceiling grid has height cells: 1.56 to 0.74 s on seeds 1-5, surfaces 80 of 80 and gate reports 40 of 40 identical | `32910cce` |

## Decisions

1. **Walk surface speed is step 157** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The same surface, with the sure misses dropped first** (task 1). `_seam_joins` rejects the rows `_seam_apart`
   bounds apart (planes over the six corners' box more than a step apart, for faces with |det| >= 1e-2; then an
   edge line with the faces more than eps apart; 1e-3 kept on each) and tests the rest row by row as before;
   `_probe_blocked` drops (walk, wall) pairs whose heights miss by over 1e-3; `_low_headroom`'s grid has 8 u
   height cells (a floor to a player's height over its top); the weld touch test runs 256 components at once.
   Rough 30 rooms (step 127's builds), master `ae1b200f` vs new, under the lock: `build_walk_surface` seeds 1-5
   1.56 to 0.74 s (best of 7), profiled gate 6.95 to 5.92 s; seeds 1-40 surfaces identical 80 of 80 (with and
   without the spec), TraversalReports 40 of 40, every gate `_seam_joins` call 58 of 58 (1,395,710 pairs). Owns
   widened to the seam test it shares with the gate (`_seam_joins`, new `_seam_apart`, `_probe_blocked`, new
   `_wall_heights`), same answers there.

## Follow-ups

- The rough gate's slowest steps after task 1 (seeds 1-5, profiled 5.92 s): `corridor_continuity` 1.52 s
  (`check_connector` 0.67), `corridor_conflicts` 1.49, `outline_checks` 1.27, `build_walk_surface` 1.02 (the
  seam walk's `_seam_probe` and `_probe_blocked` ~0.28, `_low_headroom`'s clip loop over (floor, cover) pairs
  ~0.19, the union-find replay ~0.13).
