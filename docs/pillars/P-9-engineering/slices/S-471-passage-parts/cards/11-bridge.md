# 11 — The Bridge's leg to `passage/bridge.py`

Index entry: [`tasks.md`](../tasks.md) task 11.

## Goal
A Bridge's leg is one module: `_facing_quad`, `_add_bridge_leg` and `_add_bridge_span` (bridges 14 to 125) and `_bridged_wall` (geo 1166 to 1174) move to `generators/mesh/passage/bridge.py`; the aliases (geo 1411 to 1415) point there ([the layout](../design.md#the-layout); [S-471-Req-1](../requirements.md#s-471-req-1), [S-471-Req-2](../requirements.md#s-471-req-2)). `mesh/bridges.py` keeps the rails, which a well's walls use too. Wave 3, beside tasks 9 and 10: `./scripts/new-worktree.ps1 -Branch agent/s471-bridge -BaseBranch agent/s471` once wave 2 is merged.

## Done when
- [x] One `Move:` commit: the three functions in `bridge.py` as they were (in-body `from ...geometry import ...`), `_bridged_wall` as `bridge._bridged_wall(mb, cor, spec)`; `bridge.py`'s top imports (`math`, `typing`, `NO_PASSAGE` from `..context`); deleted from `mesh/bridges.py` and `geometry.py` (`_bridged_wall` with the blank line above it, keeping the one below); the four names on `MeshBuilder` are aliases. `mesh/bridges.py`'s docstring says it holds the rails along a well or a span, and its imports lose what only the moved code used (`NO_PASSAGE`, the `BridgeLayout` type).
- [x] `python scripts/check_passage.py bridge`, `python scripts/check_context.py` and `python scripts/check_mesh.py` exit 0.
- [x] `python -m pytest tests/test_bridges.py -q -n 0` passes.
- [x] `python scripts/equiv.py check --fast` passes before the commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: stop and report to the lead; never re-record.
- [x] `python -c "import generators.geometry"` succeeds in a fresh process; `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only `passage/bridge.py`, `mesh/bridges.py` and `geometry.py`.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Material order** (case 1 of [what can change the bytes](../design.md#what-can-change-the-bytes)): `_bridged_wall` registers the bridged room's wall material while `add_corridor` makes the `PassageContext` (`shaft_wall=`); that line doesn't move.
- **Code the corpus may not reach** (case 9): if task 2's count found no fast-list build with a Bridge, `tests/test_bridges.py` is this move's proof; say so in the commit message.
- `_add_bridge_span` normalises `passage` and reads `passage.shaft_wall`; `_add_bridge_leg` passes it through to `mb._add_straight_leg(..., runout=False, passage=passage)` and to the span.
- `_well_rail`, `_rail_quad`, `_rail_bar` and `_rail_posts` stay in `mesh/bridges.py`: `pits._well_walls` calls `mb._well_rail`.
- Task 10 changes the `_add_opening` alias just below `_bridged_wall`: leave the blank line between them.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 2f844453 · 5846 passed; gate and full: lead batch
