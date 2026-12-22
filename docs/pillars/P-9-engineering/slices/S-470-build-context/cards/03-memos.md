# 3 — The memos on `mb.ctx`

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
The values a build works out once per spec live on `mb.ctx`: `_mouth_cache` (junctions, a room's mouths and its flares), and the three lazily made pairs `_grids_key`/`_grids`, `_covers_key`/`_covers`, `_halls_key`/`_halls` ([the trace](../design.md#the-trace); [S-470-Req-1](../requirements.md#s-470-req-1), [S-470-Req-2](../requirements.md#s-470-req-2)). Runs in a worktree forked from the step branch after task 1: `./scripts/new-worktree.ps1 -Branch agent/s470-memos -BaseBranch agent/s470`.

## Done when
- [x] `corridors._junctions` (81 to 83), `openings._room_mouths` (398 to 400) and `openings._room_flares` (420 to 422) read and write `mb.ctx.mouth_cache`, with the same keys.
- [x] `floors._floor_grids`, `_covers_of` and `_cover_hall` read `mb.ctx.grids_key`, `mb.ctx.covers_key` and `mb.ctx.halls_key` where they read the old key with `getattr(..., None)`, and set the key and value pair on `mb.ctx` where they set it on `mb`. `_cover_hall` still calls `mb._covers_of(spec)` first.
- [x] `python scripts/check_context.py memos` exits 0 (the `_mouth_cache` alias in `__init__` is task 6's).
- [x] `python -c "import generators.geometry"` succeeds in a fresh process.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s470..HEAD` finds no bad commit; `git diff agent/s470` touches only the five functions named.
- [x] Quick tier ✔ (with `tests/test_covered_floors.py`, which patches `MeshBuilder._covers_of` and `_lay_door_sills`); gate and full: lead batch.

## Pitfalls
- The fields' defaults must be the `getattr` defaults they replace: each `_key` None, so the first call works the value out as today ([what can change the bytes](../design.md#what-can-change-the-bytes), case 6).
- Keep the keys as they are (`id(spec)`, `(id(spec), "junctions")`, `(id(spec), room.id)`, `(id(spec), room.id, "flares")`): merging the memos is not this step's.
- `_cover_hall`'s call to `mb._covers_of(spec)` goes through the class, which a test patches: don't inline it or read `mb.ctx.covers` there instead.
- Tasks 2 and 5 edit other functions of `openings.py`, and task 5 other functions of `corridors.py`, at the same time; stay inside the five named here.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ e59b6c13 · 5846 passed; gate and full: lead batch
