# Archive — S-237 Convex spans

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Convex Cell spans measured and dropped: the same answers (14.9 M fuzzed points), but `contains_grid` 26.0 to 27.3 ms, its cost being per-call overhead, not pairs; no code landed | `d9619720` |

## Decisions

1. **Convex spans is step 237** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Convex spans measured and dropped** (task 1). A per-Cell span (a Cell whose fan triangles all have twice-area
   w >= 1e-2 and no corner turns right, read by its outer edges; fail margin band plus (1 + 2d) |min F| + 2d max F,
   d = (tol + 1e-6) / least w, F the edge's f at the corners and centre) gave the same answers: 20000 random grids
   (14.9 M points: thin, bent, collinear, big and far-off Cells, nudged 1e-7 to 1e-4) and the step-230 test. It cut the
   rows read about fivefold (rough seeds 1-5's feature rooms: 69 k corner-rows to 13 k Cell-rows) but asked `contains`
   of 13 points, not 3, and was slower: `contains_grid` 26.0 to 27.3 ms, `check_features` 90.5-92.2 to 92.6-93.1 ms
   (alone under `heavy.py`, best of 25 and 7, alternated three and two times). The read costs about 0.76 ms a room in
   about 100 numpy calls, not element work, so fewer pairs can't pay for the extra calls. `contains_grid` is unchanged.

## Follow-ups

- `contains_grid` (about 26 of 90 ms of `check_features` over rough seeds 1-5) is bound by per-call overhead, a room
  at a time: reading every feature room's grid in one call (as `contains_many` batches `contains`) is the remaining
  lever, not fewer pairs.
