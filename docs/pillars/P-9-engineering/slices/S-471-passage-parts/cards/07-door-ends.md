# 7 — The door ends to `passage/door_ends.py`, the reveal to `passage/reveal.py`

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
Two per-end modifiers leave `mesh/openings.py`: the doors' planes, `_door_runout`, `_door_at`, `_trim_door_ends` and `_trim_at_door` (openings 451 to 535), to `generators/mesh/passage/door_ends.py`; a framed door's reveal, `_wrap_reveals` (219 to 313), to `generators/mesh/passage/reveal.py`. Their five aliases (geo 978, 1125 to 1131) point there ([the layout](../design.md#the-layout); [S-471-Req-1](../requirements.md#s-471-req-1), [S-471-Req-2](../requirements.md#s-471-req-2)). Wave 2, beside tasks 6 and 8: `./scripts/new-worktree.ps1 -Branch agent/s471-doors -BaseBranch agent/s471` once wave 1 is merged.

## Done when
- [x] `Move:` commits (one for both modules, or one each): the five functions as they were, in-body imports one dot deeper; `door_ends.py` imports `typing` and `NO_PASSAGE` at its top, `reveal.py` `math`, `dataclasses.replace` and `typing`; deleted from `openings.py`; the aliases re-pointed.
- [x] `python scripts/check_passage.py door_ends reveal`, `python scripts/check_context.py` and `python scripts/check_mesh.py` exit 0.
- [x] `python -m pytest tests/test_floor_joins.py tests/test_transition_rules.py tests/test_rough_corridors.py tests/test_winding_mesh.py -q -n 0` passes.
- [x] `python scripts/equiv.py check --fast` passes before each commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: stop and report to the lead; never re-record.
- [x] `python -c "import generators.geometry"` succeeds in a fresh process; `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only the two new modules, `mesh/openings.py` and `geometry.py` (five lines).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- **The passes rewrite what the route added** (case 4 of [what can change the bytes](../design.md#what-can-change-the-bytes)): `_trim_door_ends` and `_wrap_reveals` cut `mb.polygons[start:]` in place; `add_corridor`'s calls and their order don't change.
- `_door_runout` and `_door_at` normalise `passage` (step 470); the three legs and `_leg_mouthed` call them through `mb.`. `_trim_at_door` is also called by the breach's `_trim_breach_head` through `mb.` (task 10 moves that one).
- `_wrap_reveals` reads `mb.ctx.reveals`, which the room's `_surround_doors` wrote: the hand-off is the build context's, not this module's.
- Task 8 deletes `_shaft_water` just below the `_trim_at_door` alias (geo 1131): change only the alias lines here; the blank line between stays.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ e6bdb6f8 · 5846 passed; gate and full: lead batch
