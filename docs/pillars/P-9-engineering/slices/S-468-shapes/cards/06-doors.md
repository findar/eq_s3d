# 6 — Door openings move to `shapes/doors.py`

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
Where a corridor cuts a room's wall becomes `generators/shapes/doors.py`: `_corridor_openings`, `_door_openings`, `_strip_crossing`, `_unit_xy`, the seventh static `_door_planes`, `drop_end`, the hidden wall's doorway (`hidden_ends`, `hidden_door`, `hidden_line`, `HIDDEN_BACK_DOORS`), `DOOR_TRIM_REACH` and `DOOR_FIT_TOL`. 28 caller files read them, the gate, the SQL export and the client map among them ([`design.md`](../design.md#what-moves-where); [S-468-Req-1](../requirements.md#s-468-req-1) to [S-468-Req-4](../requirements.md#s-468-req-4)). Runs in a worktree forked from the step branch after wave 1: `./scripts/new-worktree.ps1 -Branch agent/s468-doors -BaseBranch agent/s468`.

## Done when
- [x] The twelve are defined in `generators/shapes/doors.py` as [the module style](../design.md#the-module-style) says and deleted from `geometry.py`; `_corridor_openings`' two calls through `MeshBuilder` (`_waypoint_zs`, `_leg_ends`) call the `routes` functions; `_door_planes` is a plain function, and its `def` in `MeshBuilder` is replaced where it stood by `_door_planes = staticmethod(_doors._door_planes)`. Geometry's placeholder line becomes `from .shapes import doors as _doors` and the re-export block.
- [x] `python scripts/check_shapes.py doors` exits 0.
- [x] `python -c "import generators.shapes.doors"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `python -m pytest tests/test_hidden_walls.py tests/test_sqlexport.py tests/test_door_width_ceiling.py tests/test_transition_rules.py -q -n 0` passes.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit; `git diff agent/s468 -- generators/geometry.py` shows only the doors lines.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- The mouths and raced doors stay (`_plain_door`, `mouth_rough`, `door_flare`, `_mouth_draws`, `door_flares`, `room_mouths`, `mouth_strips`, `room_doors`, `_merge_openings`): they read race rules and the layout's corner margin ([`requirements.md`](../requirements.md#not-in-this-step)). They call `_corridor_openings` through geometry's re-export.
- `hidden_records`, `register_hidden`, `hidden_material` and the `HIDDEN_*` constants other than `HIDDEN_BACK_DOORS` stay: they register materials for the mesh.
- `DOOR_TRIM_TOL`, `DOOR_TRIM_EPS` and the sill constants stand next to `DOOR_TRIM_REACH` and `DOOR_FIT_TOL` (2799 to 2810) and stay; take only the two lines.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ a40b1d32 · quick ✔ 5846 passed; gate and full: lead batch
