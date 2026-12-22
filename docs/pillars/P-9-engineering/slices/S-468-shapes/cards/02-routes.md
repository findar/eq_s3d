# 2 — The route planners move to `shapes/routes.py`

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
Six of the seven static planners step 467 left on `MeshBuilder` become functions of `generators/shapes/routes.py`: `_seg_len`, `_waypoint_zs`, `_leg_ends`, `_seam_leg`, `_bend_square`, `_wall_point`, with `SEAM_END`. They have 17 caller files, the layout, the transitions, routing and the gate among them ([`design.md`](../design.md#what-moves-where); [S-468-Req-1](../requirements.md#s-468-req-1) to [S-468-Req-4](../requirements.md#s-468-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s468-routes -BaseBranch agent/s468`.

## Done when
- [x] The six are plain functions of `generators/shapes/routes.py`, written as [the module style](../design.md#the-module-style) says: `_waypoint_zs` calls `_seg_len` and `_seam_leg` calls `_leg_ends` directly, where they called `cls.`; `SEAM_END` and its comment move with them.
- [x] Each `def` (with its decorator) in `MeshBuilder` is replaced where it stood by its alias line, `_waypoint_zs = staticmethod(_routes._waypoint_zs)`; geometry's placeholder line becomes `from .shapes import routes as _routes` plus `from .shapes.routes import SEAM_END  # noqa: F401`.
- [x] `python scripts/check_shapes.py routes` exits 0; `python scripts/check_mesh.py` exits 0.
- [x] `python -c "import generators.shapes.routes"`, `python -c "import generators.geometry"` and `python -c "import analyzer.traverse"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit; `git diff agent/s468 -- generators/geometry.py` shows only the routes lines.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `_waypoint_zs` and `_seam_leg` were class methods: as functions they take no `cls`, and every caller (`MeshBuilder._waypoint_zs(...)`, `self._waypoint_zs(...)`, `mb._bend_square(...)`) passes the same arguments through the `staticmethod` alias.
- `_door_planes` is the seventh static but reads `_corridor_openings`: it moves with the doors (task 6), not here.
- Callers outside `geometry.py` keep calling through `MeshBuilder` until task 12 re-wires the four that must; leave them.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ a92f76fc · 5846 passed; gate and full: lead batch
