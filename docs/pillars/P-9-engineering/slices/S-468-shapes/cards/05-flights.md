# 5 — A stair's flights and wells move to `shapes/flights.py`

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
The base of the stair planner, what a planned stair's flights, lanes and well are, becomes `generators/shapes/flights.py`: 45 names, 548 lines of `geometry.py`'s first thousand ([`design.md`](../design.md#what-moves-where); [S-468-Req-1](../requirements.md#s-468-req-1) to [S-468-Req-4](../requirements.md#s-468-req-4), [S-468-Req-6](../requirements.md#s-468-req-6)). It brings the step's two knots, recorded by name ([the part map](../design.md#the-part-map)). Runs in a worktree forked from the step branch after wave 1: `./scripts/new-worktree.ps1 -Branch agent/s468-flights -BaseBranch agent/s468`.

## Done when
- [x] These are defined in `generators/shapes/flights.py`, unchanged but as [the module style](../design.md#the-module-style) says, with the comment blocks over them, and deleted from `geometry.py`: `MAX_SEG_RISE`, `RISER_CAP`, `TREAD_DEPTH`, `MIN_LANE`, `_vertical_block`, `_stock`, `_VERTICAL`, `FLIGHT_RISE_H`, `LANDING_H`, `corridor_body_h`, `DIVIDER_H`, `LANE_H`, `LANE_MIN_H`, `least_lane`, `wide_lane`, `_well_share`, `WELL_SHARE`, `RAIL_H`, `well_pick`, `closed_well_pick`, `_route_draw`, `stair_walls`, `TOWER_SLAB_H`, `tower_clears`, `tower_starts`, `StairPlan`, `share_risers`, `_shared`, `stair_plan`, `StairLayout`, `lane_edges`, `_uv_to_xy`, `_uv_rect`, `LEG_TOUCH`, `_overlap_depth`, `_well_spans`, `SAFE_FALL`, `well_gaps`, `well_opening`, `well_drop`, `_part_open`, `_overlap_area`, `flight_levels`, `_lane_runs`, `_fold_walk`. Geometry's placeholder line becomes their re-export block.
- [x] `flights.py` imports `CORRIDOR_HEIGHT_H` and `DEFAULT_RACE_HEIGHT` from `..semantics` at its top; `well_gaps` imports `MeshBuilder` from `..geometry` inside its body; `well_opening` and `well_drop` import `BODY_RADIUS` from `.measures`. No other import of ours outside `shapes`, `routing`, `outline` and `zone_spec`.
- [x] `_vertical_block` and `_well_share` still read the repo's `styles/dungeon.json`: `python -c "import generators.shapes.flights as f; print(f._VERTICAL != {}, f.WELL_SHARE)"` prints `True` and stock's shares, not the fallback 0.66, 0.09, 0.26.
- [x] `python scripts/check_shapes.py flights` exits 0.
- [x] `python scripts/check_parts.py` is clean, its known list changed by exactly the three lines the design names for this task: `generators.geometry -> analyzer.traverse` gone (`--write`), `generators.shapes.flights -> generators.semantics` and `generators.shapes.flights -> generators.geometry` added (`--record-new`), each with a comment saying why and what settles it.
- [x] The `SAFE_FALL` patches reach `_part_open` ([the patches](../design.md#the-patches)): `tests/test_stair_geometry.py` sets it on `generators.shapes.flights` as well as on `geo`, and `scripts/well_drop_survey.py`'s `_patched` sets each value on every module in a list it holds (`geo` and `generators.shapes.flights`). `python -m pytest tests/test_stair_geometry.py tests/test_well_drop_survey.py tests/test_shafts.py tests/test_pit_ramps.py -q -n 0` passes.
- [x] `python -c "import generators.shapes.flights"`, `python -c "import generators.semantics"`, `python -c "import generators.geometry"` and `python -c "import analyzer.traverse"` each succeed in a fresh process.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit; `git diff agent/s468 -- generators/geometry.py` shows only the flights lines.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `_vertical_block` and `_well_share` find `styles/dungeon.json` from `Path(__file__).resolve().parent.parent`; in `generators/shapes/` that is `generators/`, the read fails, and they fall back to defaults without a word. Add one `.parent`. The corpus catches a miss (every stair changes), but the check above catches it first.
- Geometry keeps its `from .semantics import CORRIDOR_HEIGHT_H, DEFAULT_RACE_HEIGHT` line: the rail, deck and surround constants that stay are computed from it at load.
- `_layout_stair` stays in `geometry.py` until task 10 and reads geometry's `SAFE_FALL` and `FLIGHT_RISE_H` (the re-exports): the patch on `geo` must stay too.
- The names are scattered among constants that stay (the room-wall and surround constants at 64 to 90, the `RAIL_*` mesh constants at 237 to 251, `tower_pieces`, `spiral_outer`, `spiral_lid`, `_rail_line_at`): move only the listed names, so each hunk stays this task's.
- Split the move in two or three `Move:` commits (constants and the plan types; the wells; the rest), each with its own fast check.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 3cf70826 · 5846 passed; gate and full: lead batch
