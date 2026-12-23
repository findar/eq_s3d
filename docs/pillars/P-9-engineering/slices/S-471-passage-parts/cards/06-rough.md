# 6 — The rough leg to `passage/rough.py`

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
The rough leg is one module: `_add_rough_leg` (corridors 264 to 430) and its helper `_two_anchor_runs` (25 to 50) move to `generators/mesh/passage/rough.py`; the `MeshBuilder` alias (geo 1401) points there ([the layout](../design.md#the-layout); [S-471-Req-1](../requirements.md#s-471-req-1), [S-471-Req-2](../requirements.md#s-471-req-2)). Its mouth splay and its jamb line move with it. Wave 2, beside tasks 7 and 8: `./scripts/new-worktree.ps1 -Branch agent/s471-rough -BaseBranch agent/s471` once wave 1 is merged.

## Done when
- [x] One `Move:` commit: both functions in `rough.py` as they were, in-body imports one dot deeper, its top imports (`math`, `random`, `typing`, `NO_PASSAGE` from `..context`); deleted from `corridors.py`; the alias `_add_rough_leg = _part_rough._add_rough_leg`.
- [x] `python scripts/check_passage.py rough`, `python scripts/check_context.py` and `python scripts/check_mesh.py` exit 0.
- [x] `python -m pytest tests/test_rough_corridors.py tests/test_wall_texel.py tests/test_transition_mesh.py -q -n 0` passes (`test_wall_texel.py` calls the leg on a fresh builder with no passage).
- [x] `python scripts/equiv.py check --fast` passes before the commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: stop and report to the lead; never re-record.
- [x] `python -c "import generators.geometry"` succeeds in a fresh process; `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only `passage/rough.py`, `mesh/corridors.py` and `geometry.py` (one line).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Random draws** (case 3 of [what can change the bytes](../design.md#what-can-change-the-bytes)): the leg seeds its `Random` from `f"{a_pos:.2f},{c0:.2f},{b_pos:.2f}"`; the string and the draws' order move unchanged.
- `_two_anchor_runs` has no other user (the winding leg uses `geometry._start_run`): it moves with the rough leg.
- The leg adds to `passage.mouths_done`; `add_corridor`'s `close_mouths` reads it after the route. It is the same set object throughout.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ fd286794 · quick ✔ 5846 passed; gate and full: lead batch
