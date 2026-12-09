# Archive — S-379 Route reuse

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Repeats measured: a stair's candidates memoised and a well's gaps drawn once; the rest of the seat is new states | `230fad46` |

## Decisions

1. **Route reuse is step 379** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Repeats measured, not assumed (task 1).** Step 154's shape memo already plans each route once per room state: on raced drawn 2001, 128 of 787 `stair_layout` calls repeat and cost 0.014 s, and `_judged_reach` and `_judged_links` repeats on identical inputs cost 0.02-0.13 s a seed. The seat's cost is new states (each trial seat moves the intruder's rooms, so the breach routes are new plans). What did repeat: `_stair_candidates` (now memoised on what it reads) and an open well's `well_gaps` (now drawn once for `well_drop` and `_part_open`). Task 1 touched `generators/geometry.py` for the gaps: a widening of its Owns' "only if a stair plan needs a cache key" (an optional `gaps` argument on `well_drop` and `_part_open`, nothing else).

## Follow-ups

1. The seat count is now new-state planning: on drawn 2001, `_plan_shape` (669 new plans, mostly the breach stairs' `stair_layout`: pit squares, open wells' lane meshes, spirals) is ~75% of `_seat_on_floors`. A further cut needs fewer trial states or a cheaper stair plan, not reuse. ([P-9-86](../../OPEN.md#p-9-86))
2. `test_features_sweep.py::test_f9_plain_zones_measure_like_their_stock_zones[hewn]` (raised 0.065 under 0.09) and `test_walls_build.py::test_w11_built_zones_measure_like_their_stock_zones[hewn]` (axis 0.73 over 0.69) fail on master `921dcd7e` without this step's change too (rerun with the change stashed, 2026-12-09). Fixed by step 355's fix-forward `2250c7b2` (a facet room keeps its corners by a door), green in the `1842d90c` batch ([P-9-87](../../OPEN.md#p-9-87)).
