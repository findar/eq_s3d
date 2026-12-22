# 6 — Feature solids move to `mesh/features.py`

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
The feature solids family's methods become functions of `generators/mesh/features.py`. The family has six callers, `add_room`, `_add_lava`, `_add_opening` and three test files ([`design.md`](../design.md#the-families); [S-467-Req-1](../requirements.md#s-467-req-1) to [S-467-Req-4](../requirements.md#s-467-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s467-features -BaseBranch agent/s467`.

## Done when
- [x] `_add_features`, `_add_solid`, `_add_sunken_steps`, `_add_cut_ramp`, `_add_dais_steps` are functions of `generators/mesh/features.py`, written as [the module style](../design.md#the-module-style) says, and each `def` in `MeshBuilder` is replaced where it stood by its alias line ([`design.md`](../design.md#how-geometrypy-keeps-the-names)).
- [x] No module-level name moves: the family has no private helper of its own ([`design.md`](../design.md#the-families)).
- [x] `python scripts/check_mesh.py features` exits 0.
- [x] `python -c "import generators.mesh.features"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s467..HEAD` finds no bad commit; edits stay on this family's lines of `geometry.py` (`git diff agent/s467 -- generators/geometry.py` shows nothing else).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- Feature kinds become a table in step 5, in `room_features.py`, which the phase holds; this task doesn't touch it.
- `sunken_step_plans`, `cut_ramp_lane`, `dais_steps`, `step_plans` and `feature_tops` stay in `geometry.py`: other modules and the gate call them (step 2).
- Every other family may move while you work: call any method that isn't yours through `mb.`, never by importing its module.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ c2ec6550 · quick 5846 passed; gate and full: lead batch
