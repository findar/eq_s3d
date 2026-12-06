# Archive — S-283 Wild vertices

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `build_wilderness_ter` folds a grid vertex only fading quads touch into its first blend copy (keeping its (i, j) index) and numbers the other copies after the grid: unused vertices 8-24 to 0 on seeds 224 and 31337, with and without a zone line; reached faces unchanged | `48788c06`, `cf84c691`, `f51a202a` |

## Decisions

1. **Wild vertices is step 283** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The fold is in the vertex table, before the polygons** (task 1): `build_wilderness_ter` turns a grid vertex no plain quad uses into its first blend copy (its (i, j) index kept, the copy's weight taken) and numbers the other copies after the grid, so the TER never has an unused vertex; step 275's `_drop_unused` is not imported (it would make `wilderness.build` import `outdoor_dungeon`) and stays for the merged TER's notch. A grid vertex may now carry a weight (only when every quad on it fades). Seeds 224 and 31337, with and without a zone line: 8-24 unused before, 0 after; walk gate unchanged.

## Follow-ups
