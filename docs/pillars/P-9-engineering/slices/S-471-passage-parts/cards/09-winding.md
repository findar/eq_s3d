# 9 — The winding leg to `passage/winding.py`

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal
The winding leg or route is one module: `_add_winding_leg` (corridors 433 to 675) moves to `generators/mesh/passage/winding.py`; the alias (geo 1403) points there ([the layout](../design.md#the-layout); [S-471-Req-1](../requirements.md#s-471-req-1), [S-471-Req-2](../requirements.md#s-471-req-2)). Its run-outs, mouth splay and sections move with it. Wave 3, beside tasks 10 and 11: `./scripts/new-worktree.ps1 -Branch agent/s471-winding -BaseBranch agent/s471` once wave 2 is merged.

## Done when
- [x] One `Move:` commit: the function in `winding.py` as it was, in-body imports one dot deeper (`from ...geometry import ...`, `from ...routing import line_run`), its top imports (`math`, `random`, `typing`, `NO_PASSAGE` from `..context`); deleted from `corridors.py`; the alias `_add_winding_leg = _part_winding._add_winding_leg`.
- [x] `python scripts/check_passage.py winding`, `python scripts/check_context.py` and `python scripts/check_mesh.py` exit 0.
- [x] `python -m pytest tests/test_winding_mesh.py tests/test_wind_route_mesh.py tests/test_wall_texel.py tests/test_winding.py -q -n 0` passes.
- [x] `python scripts/equiv.py check --fast` passes before the commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: stop and report to the lead; never re-record.
- [x] `python -c "import generators.geometry"` succeeds in a fresh process; `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only `passage/winding.py`, `mesh/corridors.py` and `geometry.py` (one line).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Fall-through** (case 2 of [what can change the bytes](../design.md#what-can-change-the-bytes)): the leg returns False, building nothing, when its strip would fold or a rise has no run to carry it; the funnel then builds the straight leg. Its return values move unchanged.
- **Random draws** (case 3): its `Random` is seeded from the line's two ends (`f"wind:..."`).
- It is called five times from the funnel (`_emit_route`, the Seam's `seam_route`), always through `mb._add_winding_leg`, and twice by tests on a fresh builder with no passage.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ b553c479 · 5846 passed; gate and full: lead batch
