# Archive — S-174 District hulls

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Stale: over step 45's District scan no two regions share a cell (step 67, `44b63554`) and no District label meets the legend (step 31, `a8efa1e8`); both pinned by existing sweeps | `c1e0044d` |

## Decisions

1. **District hulls is step 174** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **P-4-2 was already done on master; no code change** (task 1, checked against the code): over step 45's
   District scan (480 builds) no two District regions share a cell (3637 cells in 124 builds at `44b63554^`; step
   67's `44b63554` fixed it) and no District label meets the legend, on the traced map or a failed trace's (0 in 0
   builds both at `44b63554^` and now; `a8efa1e8`, step 31, fixed it). `test_sweep_district_regions_never_overlap`
   and `test_sweep_labels_keep_apart_and_name_districts_as_the_page` already pin both halves; no new test.

## Follow-ups
