# 7 — Stairs and spirals move to `mesh/stairs.py`

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
The stairs and spirals family's methods become functions of `generators/mesh/stairs.py`. The family has seven callers, `_emit_route`, `add_junction`, `_add_pit_ramp`, `well_gaps`, `ladders.py`, `shafts.py` and `scripts/well_drop_survey.py` ([`design.md`](../design.md#the-families); [S-467-Req-1](../requirements.md#s-467-req-1) to [S-467-Req-4](../requirements.md#s-467-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s467-stairs -BaseBranch agent/s467`.

## Done when
- [x] `_add_planned_stair`, `_stair_flight`, `_stair_piece`, `_stair_wall`, `_stair_riser`, `_tower_lanes`, `_switchback_lanes`, `_add_spiral_stair`, `_vwall`, `_vwall_sloped` are functions of `generators/mesh/stairs.py`, written as [the module style](../design.md#the-module-style) says, and each `def` in `MeshBuilder` is replaced where it stood by its alias line ([`design.md`](../design.md#how-geometrypy-keeps-the-names)).
- [x] The private helpers `_run_u` move to `mesh/stairs.py` too, unchanged, after `grep -rnw <name> --include=*.py .` finds no user outside the family; one that has a user stays in `geometry.py` and the Result names it.
- [x] `python scripts/check_mesh.py stairs` exits 0.
- [x] `python -c "import generators.mesh.stairs"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s467..HEAD` finds no bad commit; edits stay on this family's lines of `geometry.py` (`git diff agent/s467 -- generators/geometry.py` shows nothing else).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `tests/test_stair_geometry.py` and `test_well_drop_survey.py` patch `geo.well_pick` and `geo.SAFE_FALL`, and the survey script sets `SAFE_FALL` and `FLIGHT_RISE_H` on the module: import them inside the function, never at the module's top, or the patches stop reaching the stair.
- The survey sets `mb._well_measure` and reads `mb._well_last`, which `_add_planned_stair` sets: keep both on the builder.
- `_EDGE_SIDE` stays a class attribute; read it as `mb._EDGE_SIDE`. `_stair_flight` calls itself: through `mb.`, as before.
- The planner (`_layout_stair`, `stair_layout`, `StairLayout`, the spiral and tower planners) stays in `geometry.py`: layout, the builder and the gate share it ([`docs/LESSONS.md`](../../../../../LESSONS.md); step 2).
- Every other family may move while you work: call any method that isn't yours through `mb.`, never by importing its module.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ ec672e5e · 5846 passed; gate and full: lead batch. `_run_u` moved (it reads `_run_sign`, which stays, through geometry); lint's known F841 (`f = plan.flights`) moved to `mesh/stairs.py`, and `scripts/lint_baseline.json` is outside Owns: left for the lead.
