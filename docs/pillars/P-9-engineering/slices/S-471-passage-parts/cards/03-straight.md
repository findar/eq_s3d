# 3 — The straight leg to `passage/straight.py`

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
The straight leg, ramped or stepped, is one module: `_add_straight_leg` (corridors 211 to 261), `_seg_quad` (694 to 733), `_add_ramp_corridor` (736 to 756) and `_add_stepped_corridor` (759 to 822) move from `mesh/corridors.py` to `generators/mesh/passage/straight.py`, and their four aliases on `MeshBuilder` (geo 1399, 1417, 1419, 1421) point there ([the layout](../design.md#the-layout); [S-471-Req-1](../requirements.md#s-471-req-1), [S-471-Req-2](../requirements.md#s-471-req-2)). Wave 1, beside tasks 4 and 5: a worktree forked from the step branch after task 2, `./scripts/new-worktree.ps1 -Branch agent/s471-straight -BaseBranch agent/s471`.

## Done when
- [x] One `Move:` commit: the four functions in `straight.py` as they were, but their in-body relative imports one dot deeper (`from ...geometry import MAX_SEG_RISE`) and `straight.py`'s top imports (`math`); deleted from `corridors.py` with the blank lines below each; `_add_straight_leg = _part_straight._add_straight_leg` and the other three in `geometry.py`.
- [x] `python scripts/check_passage.py straight` exits 0; `python scripts/check_context.py` and `python scripts/check_mesh.py` exit 0.
- [x] `python -c "import generators.geometry"` and `python -c "import generators.outdoor_dungeon"` succeed in a fresh process.
- [x] `python -m pytest tests/test_floor_joins.py tests/test_transition_mesh.py tests/test_outdoor_dungeon_throat.py tests/test_bridges.py -q -n 0` passes (a door's run-out, a Seam's parts, the outdoor throat's leg with no passage, a Bridge's legs with `runout=False`).
- [x] `python scripts/equiv.py check --fast` passes before the commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting it once (one commit per function) doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only `passage/straight.py`, `mesh/corridors.py` and `geometry.py`, the last on the four alias lines only.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- Callers reach the straight leg through the builder (`mb._add_straight_leg`: `_add_leg`, `_add_planned_stair`, `_add_bridge_leg`, the outdoor dungeon's throat), and the ramp through `mb._add_ramp_corridor`: keep every call inside the moved code going through `mb.`, so the alias is the one way in.
- `passage` is passed through, not normalised, in `_add_straight_leg` ([step 470 decision](../../S-470-build-context/archive.md#decisions), task 5): move it as it is.
- Tasks 4 and 5 edit other lines of `corridors.py` and `geometry.py` at the same time; stay inside the lines named here. Line numbers are master's at `dc9b6d4c`; on the step branch they may have moved.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 1d0261b4 · 5846 passed; gate and full: lead batch
