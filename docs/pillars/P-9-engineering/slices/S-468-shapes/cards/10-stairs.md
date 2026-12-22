# 10 — The stair planner moves to `shapes/stairs.py`

Index entry: [`tasks.md`](../tasks.md) task 10.

## Goal
The one planner the layout, the builder and the gate share for a planned stair becomes `generators/shapes/stairs.py`: `AUTO_STAIRS`, `is_auto_stair`, `stair_layout`, `tower_stairwells`, `_room_rects`, `_layout_stair` (92, 461 to 463, 588 to 637, 821 to 1005). `stair_layout` has 25 caller files, the gate's among them ([`design.md`](../design.md#what-moves-where); [S-468-Req-1](../requirements.md#s-468-req-1) to [S-468-Req-4](../requirements.md#s-468-req-4)). Runs in a worktree forked from the step branch after wave 4: `./scripts/new-worktree.ps1 -Branch agent/s468-stairs -BaseBranch agent/s468`.

## Done when
- [x] The six are defined in `generators/shapes/stairs.py` as [the module style](../design.md#the-module-style) says and deleted from `geometry.py`. `_layout_stair`'s two calls through `MeshBuilder` (`_waypoint_zs`, `_leg_ends`) call the `routes` functions, and its in-body `from .shafts import SHAFT_LANES` becomes `from .measures import SHAFT_LANES`; it imports what it reads from `.flights`, `.spirals`, `.pits` and `.routes`. Geometry's placeholder line becomes their re-export block.
- [x] The patches follow their readers ([the patches](../design.md#the-patches)): `well_pick` is set on `generators.shapes.stairs` as well as on `geo` in `tests/test_stair_geometry.py` and `tests/test_well_drop_survey.py`; `SAFE_FALL` on `geo`, `generators.shapes.flights` and `generators.shapes.stairs`; the survey's `_patched` list gains `generators.shapes.stairs`, so `SAFE_FALL` and `FLIGHT_RISE_H` reach `_layout_stair`.
- [x] `python -m pytest tests/test_stair_geometry.py tests/test_well_drop_survey.py tests/test_shafts.py tests/test_ladders_build.py tests/test_corridor_clearance.py tests/test_layout_levels.py -q -n 0` passes.
- [x] `python scripts/well_drop_survey.py --help` runs, and the survey's own test (`tests/test_well_drop_survey.py`) passes above.
- [x] `python scripts/check_shapes.py stairs` exits 0.
- [x] `python -c "import generators.shapes.stairs"`, `python -c "import generators.geometry"` and `python -c "import generators.shafts"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit; `git diff agent/s468 -- generators/geometry.py` shows only the stairs lines.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- A patch that stops reaching its reader fails no corpus case, and can leave a test passing for the wrong reason: check that each patched test fails if you remove its new patch line, then put it back.
- `_emit_route` stays in `geometry.py` and reads `well_pick` there: the patch on `geo` stays.
- The stair planner's well measure (`well_gaps`, in `flights`) builds a stair's lanes with `MeshBuilder`: the knot task 5 recorded. Nothing new is recorded here.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 3b3f8ed7 · 5846 passed; gate and full: lead batch
