# 8 — The planned stair to `passage/stair.py`, the ladder's site to `passage/ladder.py`

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
The carry leg's two planned bodies leave the funnel. The planned stair: `_add_planned_stair` (stairs 144 to 296), `_shaft_water` (geo 1133 to 1151) and `_emit_route`'s stair branch (1285 to 1299: `_layout_stair`, then `_add_planned_stair`) go to `generators/mesh/passage/stair.py`. The ladder: its site, `_ladder_leg` (geo 1153 to 1164), goes to `generators/mesh/passage/ladder.py`; its mesh stays in `ladders.py` ([the layout](../design.md#the-layout), [the new functions](../design.md#the-new-functions); [S-471-Req-1](../requirements.md#s-471-req-1) to [S-471-Req-4](../requirements.md#s-471-req-4), [S-471-Req-6](../requirements.md#s-471-req-6)). Wave 2, beside tasks 6 and 7: `./scripts/new-worktree.ps1 -Branch agent/s471-stair -BaseBranch agent/s471` once wave 1 is merged.

## Done when
- [x] Commit (a), `Move:`: `_add_planned_stair` in `stair.py` as it was (in-body `from ...geometry import ...`, `from ... import shafts`, `from ...ladders import build_well`); `_shaft_water` as `stair._shaft_water(mb, cor, spec)` (in-body `from ...ladders import ladder_race`, `from ...liquid_looks import fall_material`, `from ...semantics import FLOOD_MATERIAL`); `_ladder_leg` as `ladder._ladder_leg(cor, spec, rooms)` (in-body `from ... import ladders`); deleted from `mesh/stairs.py` and `geometry.py` (`_shaft_water` and `_ladder_leg` with the blank lines below them); aliases `_add_planned_stair = _part_stair._add_planned_stair`, `_shaft_water = _part_stair._shaft_water`, `_ladder_leg = staticmethod(_part_ladder._ladder_leg)`.
- [x] Commit (b), `Move:`: `build_stair` in `stair.py` with [the new functions](../design.md#the-new-functions)' signature, holding the branch's `_layout_stair(...)` call as it was and `mb._add_planned_stair(..., passage=passage)`, returning True when built and False when `_layout_stair` gives None; it reads `_layout_stair` and `well_pick` from `generators.geometry` inside its body. `_emit_route`'s branch becomes `if (steps < 0 and k == carry and abs(zs[k + 1] - zs[k]) > 0.01 and _part_stair.build_stair(self, waypoints, axes, carry, from_z, to_z, hw, height, avoid, shaft, pit, floor_mat, wall_mat, ceiling_mat, passage=passage)): continue`.
- [x] `python scripts/check_passage.py stair ladder`, `python scripts/check_context.py` and `python scripts/check_mesh.py` exit 0.
- [x] `python -m pytest tests/test_stair_geometry.py tests/test_well_drop_survey.py tests/test_shafts.py tests/test_ladders_build.py tests/test_pit_ramps.py -q -n 0` passes (the `well_pick` patches on `geometry`, the well gauge on a builder of its own, the water column, the ladder's leg and well, the pit ramp).
- [x] The well gauge sees the same: `shapes.flights.well_gaps` on the fast list's Switchback (`districts_switchback`) gives the same map before and after (a scratch script, its output in the commit message).
- [x] `python scripts/equiv.py check --fast` passes before each commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting it once doesn't find it, stop and report to the lead; never re-record.
- [x] `python -c "import generators.geometry"` and `python -c "import generators.shapes.flights"` succeed in a fresh process; `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only the two new modules, `mesh/stairs.py` and `geometry.py`.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Fall-through** (case 2 of [what can change the bytes](../design.md#what-can-change-the-bytes)): a stair that doesn't fit builds the carry leg as a plain leg today. `build_stair` must return False then, and nothing else; a built stair must return True. `carry` is the value `_waypoint_zs` gave, as the inline call used.
- **Material order** (case 1): `_shaft_water` registers the water and its falling form as the `shaft=` argument of the `_emit_route(...)` call; that call doesn't change.
- **The patches** ([`LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code"): five tests and the survey's `_PATCHED` set `geometry.well_pick`. `build_stair` must read it from `generators.geometry` when it runs, never import it at the module's top or from `shapes.stairs`. Prove it with a spy (in a scratch script): a patched `geometry.well_pick` is called when `build_stair` lays a stair with no shaft.
- `well_gaps` (`shapes/flights.py`) and `scripts/well_drop_survey.py` call `mb._add_planned_stair` on a builder they made, with no passage: the alias keeps them working unedited. Both are outside this task's `Owns`.
- `liquid_looks.py` and `semantics.py` are phase 4d's files: `_shaft_water` reads them, as it does today; never edit them.
- A known lint finding in `_add_planned_stair` moves with it ([step 467 decision](../../S-467-mesh-families/archive.md#decisions), task 7): `scripts/lint.py` reports it new until the lead records the baseline after the waves.
- Task 7 changes the alias line just above `_shaft_water` (geo 1131): delete from `_shaft_water`'s `def` down, leaving the blank line above it.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 207eb1b2 · 5846 passed; gate and full: lead batch
