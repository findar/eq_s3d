# 2 — The build's hand-offs on `mb.ctx`

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
The three values a room or a breach leaves for what comes after it are read and written on `mb.ctx`: `_reveals` (written by `rooms._surround_doors`, read by `openings._wrap_reveals`), `_plane_runs` (`rooms.add_outline_room`, `openings._close_mouth`) and `_breach_rims` (`openings._add_breach_rim`, `openings.add_breach_break`) ([the trace](../design.md#the-trace); [S-470-Req-1](../requirements.md#s-470-req-1), [S-470-Req-2](../requirements.md#s-470-req-2)). Runs in a worktree forked from the step branch after task 1: `./scripts/new-worktree.ps1 -Branch agent/s470-handoffs -BaseBranch agent/s470`.

## Done when
- [x] `mb._reveals[...]` (rooms 1019) and `mb._reveals.get(...)` (openings 227) read `mb.ctx.reveals`; `mb._plane_runs.setdefault(...)` (rooms 1453) and `.get(...)` (openings 369) read `mb.ctx.plane_runs`; `mb._breach_rims[...]` (openings 624) and `.get(...)` (openings 640) read `mb.ctx.breach_rims`. Nothing else in the bodies changes; continuation lines are re-aligned to their brackets.
- [x] `python scripts/check_context.py handoffs` exits 0 (the `__init__` aliases are task 6's).
- [x] `python -c "import generators.geometry"` succeeds in a fresh process.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once (one commit per name) doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s470..HEAD` finds no bad commit; `git diff agent/s470 --stat` shows only `mesh/rooms.py` and `mesh/openings.py`, and in `openings.py` only lines inside `_wrap_reveals`, `_close_mouth`, `_add_breach_rim` and `add_breach_break`.
- [x] Quick tier ✔ (with `tests/test_transition_rules.py`, which spies on `_add_breach_rim`); gate and full: lead batch.

## Pitfalls
- The aliases in `__init__` make `mb._reveals` and `mb.ctx.reveals` one dict, so the writer and the reader can switch in either order; never copy the dict.
- `_breach_rims` holds a `random.Random` that `add_breach_break` draws from: the tuple is stored and read as is.
- Lines 1019 and 1453 of `rooms.py` sit deep in long functions: change the attribute only, not the line breaks around it, so the diff stays two lines.
- Tasks 3 and 5 edit other functions of `openings.py` at the same time; stay inside the four named here.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 7e933c74 · 5846 passed; gate and full: lead batch
