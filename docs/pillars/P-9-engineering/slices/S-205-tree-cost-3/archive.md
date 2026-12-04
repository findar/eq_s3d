# Archive — S-205 Tree cost 3

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A finding: row spans per triangle in `_near_by_object` and `_inside_solids` are exact but slower (coverage 0.285 to 0.300 s a seed at huge dense; triangles span 1-3 grid rows), so not landed | `69c19b78` |

## Decisions

1. **Tree cost 3 is step 205** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Row spans don't pay; footprints.py stays on boxes** (task 1). Tried: each triangle's y range per box row
   (its slab `|x - px| <= reach + 0.05` cut from its two x-chains, slivers on their whole box), in
   `_near_by_object` and `_inside_solids`, keeping `_plan_near` and the edge test. Exact: the 123 coverage calls of
   huge dense seeds 1-5 hash the same (`0c778bdf`), and 1600 random cases (walls, slivers, grid-line corners) match.
   But the triangles are ~2.25 u across on a 2 u grid, so a box is ~1-3 rows: at seed 1 the near pairs fell only
   695k to 575k (17%), the inside ones 493k to 192k (61%), for 366k rows of span work. Coverage alone (123 calls,
   best of 5, three rounds, under the heavy lock): 0.285 s a seed on boxes, 0.300 with spans in both, 0.287-0.307
   with spans in `_inside_solids` only. Profiled builds (two each, seeds 1-5): `_near_by_object` 0.199 to 0.213 s,
   `_inside_solids` 0.069 to 0.076 s (`_span_pairs` 0.041 to 0.006, but `_row_pairs` 0.053 and the chains 0.022).
   Step 188's "1.02 s and 0.34 s a seed" were the totals over seeds 1-5 (0.20 and 0.07 s a seed).

## Follow-ups

- Dense trees at huge still spend `_near_by_object` ~0.20 s and `_inside_solids` ~0.07 s a seed (coverage ~0.29 s,
  `check_footprints` ~0.81 s), spread with no part above ~0.05 s. Row spans don't pay at these triangle sizes
  (decision 2); a further cut would need fewer triangles to test (merging a tree's triangles into one
  footprint test) rather than fewer pixels per triangle.
