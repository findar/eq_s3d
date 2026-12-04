# Archive — S-186 Outline speed 3

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_local_reach` numbers components itself (`_components`), `_open_seam` keys edges by corner rank (`_seam_edges`), `Outline.contains` searches each Cell's x range: 0.832 to 0.697 s alone on rough seeds 1-5, 40 of 40 reports identical | `a3a49550` |

## Decisions

1. **Outline speed 3 is step 186** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The same verdicts, the outline checks' set-up and sorts cut** (task 1). `_local_reach` joins welds and seams with
   `_components` (hook each edge's roots to the lesser, flatten; numbered by least node, as scipy's
   `connected_components`), not two scipy set-ups per call; `_open_seam` keys an edge by the ranks of its two rounded
   ends (`_seam_edges`: one packed int64 per point, a lexsort fallback), one integer in the six-column key's order;
   `Outline.contains` finds each Cell's points by one x sort and search, then y, every corner count at once, fan centres
   summed in corner order (`_fan_centre` removed, its only user gone). Rough 30 rooms (step 127's builds), master
   `50f59482` vs new, under the lock: `outline_checks` seeds 1-5 alone 0.832 to 0.697 s (best of 7); alone,
   `_local_reach` 134 to 102 ms, `_open_seam` 94 to 69, `contains` 289 to 200; profiled 1.225 to 0.991 s. Seeds 1-40:
   OutlineResults 40 of 40 identical, and every `_local_reach` (1490), `_open_seam` (1200) and `contains` (1490) call
   identical to the old function's. An all-pairs `_seam_pairs` for small subsets was slower than `_grid_pairs` (71 vs
   43 ms) and dropped; `_seam_pairs` untouched, so Owns not widened.

## Follow-ups

- What is left of the rough gate's `outline_checks` after task 1 (seeds 1-5, 0.70 s alone): `contains` 0.20 s, most
  of it `_in_fans`' pair test itself (its `np.roll` per batch ~0.02 s, outside this step's Owns); `_local_reach` 0.10
  (`_seam_pairs` / `_grid_pairs` about half); `_open_seam` 0.07; the rest is `_faces_in_room`, `_free_cells` and
  `_bridge_slots` (whose first call in a process imports `generators.topology`, ~0.18 s profiled).
