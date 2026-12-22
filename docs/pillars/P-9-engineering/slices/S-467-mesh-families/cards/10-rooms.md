# 10 — Rooms and walls move to `mesh/rooms.py`

Index entry: [`tasks.md`](../tasks.md) task 10.

## Goal
The rooms and walls family's methods become functions of `generators/mesh/rooms.py`. The family has thirteen callers, `build_mesh`, `_wrap_reveals`, `outdoor_dungeon.py`, `outline_contract.py` and nine test files; it goes last ([`design.md`](../design.md#the-families); [S-467-Req-1](../requirements.md#s-467-req-1) to [S-467-Req-4](../requirements.md#s-467-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s467-rooms -BaseBranch agent/s467`.

## Done when
- [x] `add_room`, `_add_room_shell`, `_add_room_wall`, `add_outline_room`, `_band_walls`, `_cap_walls`, `_set_walls`, `_surround_doors`, `_drop_slivers`, `_hole_edges`, `_wall_courses`, `_face_uv_fit`, `_wall_covers`, `_on_course` are functions of `generators/mesh/rooms.py`, written as [the module style](../design.md#the-module-style) says, and each `def` in `MeshBuilder` is replaced where it stood by its alias line ([`design.md`](../design.md#how-geometrypy-keeps-the-names)).
- [x] The private helpers `_ceiling_cells`, `_f32`, `_f32_hundredths`, `_loop_runs`, `_room_cuts`, `_wall_openings` move to `mesh/rooms.py` too, unchanged, after `grep -rnw <name> --include=*.py .` finds no user outside the family; one that has a user stays in `geometry.py` and the Result names it.
- [x] `python scripts/check_mesh.py rooms` exits 0.
- [x] `python -c "import generators.mesh.rooms"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s467..HEAD` finds no bad commit; edits stay on this family's lines of `geometry.py` (`git diff agent/s467 -- generators/geometry.py` shows nothing else).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `_face_uv_fit`, `_wall_covers` and `_on_course` are static methods: alias them with `staticmethod(...)`.
- The largest move (1,330 lines). Split it into several `Move:` commits (walls first, then the shell and outline room, then `add_room`), each with its own fast check, so a difference points at a small diff.
- `_f32` here is geometry's own; `ladder.py` and `sites/models.py` have their own `_f32`, not this one.
- Every other family may move while you work: call any method that isn't yours through `mb.`, never by importing its module.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ df9bf018 · 5846 passed; gate and full: lead batch. All six helpers moved; geometry's `import functools` and `import struct` served only `_f32` and `_f32_hundredths` and are dropped. Three `Move:` commits (walls, then surrounds and slivers, then the shell, outline room and `add_room`); lint 0 new, no baseline change.
