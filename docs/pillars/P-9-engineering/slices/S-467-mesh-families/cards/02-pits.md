# 2 — Pits and wells move to `mesh/pits.py`

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
The pits and wells family's methods become functions of `generators/mesh/pits.py`. The family has one caller, stairs' `_add_planned_stair`; it goes first ([`design.md`](../design.md#the-families); [S-467-Req-1](../requirements.md#s-467-req-1) to [S-467-Req-4](../requirements.md#s-467-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s467-pits -BaseBranch agent/s467`.

## Done when
- [x] `_add_pit_ramp`, `_pit_poly`, `_well_walls`, `_well_face` are functions of `generators/mesh/pits.py`, written as [the module style](../design.md#the-module-style) says, and each `def` in `MeshBuilder` is replaced where it stood by its alias line ([`design.md`](../design.md#how-geometrypy-keeps-the-names)).
- [x] The private helpers `_span_less`, `_shared_spans`, `_rail_split`, `_rail_chains`, `_rail_run` move to `mesh/pits.py` too, unchanged, after `grep -rnw <name> --include=*.py .` finds no user outside the family; one that has a user stays in `geometry.py` and the Result names it.
- [x] `python scripts/check_mesh.py pits` exits 0.
- [x] `python -c "import generators.mesh.pits"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s467..HEAD` finds no bad commit; edits stay on this family's lines of `geometry.py` (`git diff agent/s467 -- generators/geometry.py` shows nothing else).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `_well_walls` calls bridges' `_well_rail`, and `_add_pit_ramp` calls stairs' `_stair_piece`: through `mb.`, whether or not those have moved yet.
- `_pit_poly` and `_add_pit_ramp` read the pit planners (`_layout_pit`, `pit_point`, `_pit_screen` and the rest), which stay in `geometry.py` for step 2: import them inside the function.
- Every other family may move while you work: call any method that isn't yours through `mb.`, never by importing its module.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ c9dae0de · 5846 passed; gate and full: lead batch. All five helpers moved (`_well_spans`, `_rail_line_at` stay, as the table says); `_well_walls` takes `SHADER_ALPHA` from `generators.semantics`, not `core.ter`.
