# 12 — The bend squares to `passage/bends.py`, the end wall to `passage/end_wall.py`

Index entry: [`tasks.md`](../tasks.md) task 12.

## Goal
What is left of `mesh/corridors.py` goes. The bend squares' mesh, `_add_corner_walls` and `_add_bend_wall` (corridors 135 to 208) and `_add_corner_fill` (678 to 691), to `generators/mesh/passage/bends.py`; the entryway's dead end, `add_end_wall` (53 to 76), to `generators/mesh/passage/end_wall.py`. Their aliases (geo 788, 1395, 1397, 1405) point there ([the layout](../design.md#the-layout); [S-471-Req-1](../requirements.md#s-471-req-1), [S-471-Req-2](../requirements.md#s-471-req-2)). `corridors.py` is left with its docstring and top imports; task 14 deletes it. Wave 4, alone (its lines sit between every other `corridors.py` part): `./scripts/new-worktree.ps1 -Branch agent/s471-bends -BaseBranch agent/s471` once wave 3 is merged.

## Done when
- [x] `Move:` commits (one, or one per module): the four functions as they were, in-body imports one dot deeper (`add_end_wall`'s `from ...geometry import corridor_route`); deleted from `corridors.py`; the aliases re-pointed. `corridors.py` defines nothing.
- [x] `python scripts/check_passage.py bends end_wall`, `python scripts/check_context.py` and `python scripts/check_mesh.py` exit 0.
- [x] `python -m pytest tests/test_entryway.py tests/test_stair_geometry.py tests/test_corridor_clearance.py -q -n 0` passes (the end wall; a stair's risers call `mb._add_bend_wall`).
- [x] `python scripts/equiv.py check --fast` passes before each commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: stop and report to the lead; never re-record.
- [x] `python -c "import generators.geometry"` succeeds in a fresh process; `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only the two new modules, `mesh/corridors.py` and `geometry.py` (four lines).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- The bend squares' loop stays in `_emit_route` (the plan keeps them there): only their mesh moves. Each bend's floor and roof come before its walls, bend by bend; that loop doesn't change.
- `_add_bend_wall` is also called by `stairs._stair_riser` through `mb.`; `_add_corner_walls` calls `mb._bend_square` and `mb._add_bend_wall`. Keep the calls through `mb.`.
- `add_end_wall` runs from `build_mesh` after every corridor and hidden wall (case 4 of [what can change the bytes](../design.md#what-can-change-the-bytes)); its call doesn't change.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 02107a52 · 5846 passed; gate and full: lead batch
