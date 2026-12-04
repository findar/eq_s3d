# Archive — S-163 Outline speed 2

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `outline_checks` flood with `_local_reach`, `check_transition` takes every (sample, face) pair at once, `_open_seam` and `_clear_at` in array steps: 0.827 to 0.609 s on seeds 1-5, gate reports 40 of 40 identical | `13a878db` |

## Decisions

1. **Outline speed 2 is step 163** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The same verdicts, the outline checks in array steps** (task 1). `check_outline` and `check_features` flood with
   `_local_reach` (step 153's components); `check_transition` reads every (sample, face) pair at once with
   `_in_tri_xy_batch` and `_plane_z_at_batch`, takes every face's box once per run (`outline_checks` passes
   `bounds`), and finds wall ends and its open seam in array steps (a key shows its first edge's lesser end, -0.0
   kept, as the tuple key did); `_open_seam` tests every seam against the doors and slots at once; `_clear_at` judges
   every (cap, cell in its window) pair at once; the POI stand test reads every reached face at once; one
   `Outline.contains` call serves the room grid and its corners (`_in_room_grids`). Rough 30 rooms (step 127's
   builds), master `d611abbd` vs new, under the lock: `outline_checks` seeds 1-5 0.827 to 0.609 s (best of 7),
   profiled gate 3.98 to 3.77 s (`outline_checks` 1.114 to 0.847); seeds 1-40 TraversalReports 40 of 40 identical,
   grids 1200/1200, `_open_seam` 3 x 1200/1200, `check_transition` on 846 corridor variants, 1478 floods and 23,488
   POI stand points identical. Owns widened to `_free_cells` (a `corner_inside` argument), `_in_room` (now through
   `_in_room_grids`) and the batch helpers it calls; `outline.py` untouched.

## Follow-ups

- The rough gate's outline checks after task 1 (seeds 1-5, `outline_checks` alone 0.61 s, profiled 0.78): `_local_reach`
  0.21 s (scipy's sparse set-up per call ~0.04, `_seam_pairs` 0.07), `Outline.contains` 0.14 (in `generators/outline.py`,
  outside this step's Owns), `_open_seam` 0.11 (its 6-column lexsort). scipy's `csgraph` import, ~0.07 s, lands on the
  first outline check of a process. The 846 transition variants on the rough seeds fail only as "no floor"; the
  clear, headroom and seam failures are covered by `test_gate_transitions` alone.
