# 8 — Bridges move to `shapes/bridges.py`

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
Where a Bridge's deck runs and the slot it cuts in the room below become `generators/shapes/bridges.py`: `RAIL_SHARE`, `RAIL_MIN`, `LEDGE`, `MIN_MARGIN`, `BridgeLayout`, `bridge_layout`, `_bridge_slots` (2270 to 2470). `_bridge_slots` is one of the two private names the plan names for this step ([`design.md`](../design.md#what-moves-where); [S-468-Req-1](../requirements.md#s-468-req-1) to [S-468-Req-4](../requirements.md#s-468-req-4)). Runs in a worktree forked from the step branch after wave 2: `./scripts/new-worktree.ps1 -Branch agent/s468-bridges -BaseBranch agent/s468`.

## Done when
- [x] The seven are defined in `generators/shapes/bridges.py` as [the module style](../design.md#the-module-style) says and deleted from `geometry.py`. `bridge_layout`'s three calls through `MeshBuilder` (`_waypoint_zs`, `_bend_square`, `_leg_ends`) call the `routes` functions; its in-body `from .topology.embed import SLAB` becomes `from .measures import SLAB`; `_uv_rect` and `_overlap_area` come from `.flights`, `DOOR_TRIM_REACH` from `.doors`. Geometry's placeholder line becomes their re-export block.
- [x] `python scripts/check_shapes.py bridges` exits 0.
- [x] `python -c "import generators.shapes.bridges"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `python -m pytest tests/test_bridges.py tests/test_resize.py tests/test_lava_set.py -q -n 0` passes.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit; `git diff agent/s468 -- generators/geometry.py` shows only the bridges lines.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `DECK_THICKNESS` (2268) stands just above the moved block and stays: only the mesh's `bridges` module reads it.
- `RAIL_SHARE` and `RAIL_MIN` are the deck's, not the well's `RAIL_*` constants near line 240, which stay with the mesh.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 53d0f368 · 5846 passed; gate and full: lead batch
