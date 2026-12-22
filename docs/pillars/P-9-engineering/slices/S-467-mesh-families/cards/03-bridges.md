# 3 — Bridges and rails move to `mesh/bridges.py`

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
The bridges and rails family's methods become functions of `generators/mesh/bridges.py`. The family has two callers, `_emit_route` and pits' `_well_walls` ([`design.md`](../design.md#the-families); [S-467-Req-1](../requirements.md#s-467-req-1) to [S-467-Req-4](../requirements.md#s-467-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s467-bridges -BaseBranch agent/s467`.

## Done when
- [x] `_add_bridge_leg`, `_add_bridge_span`, `_facing_quad`, `_well_rail`, `_rail_bar`, `_rail_posts`, `_rail_quad` are functions of `generators/mesh/bridges.py`, written as [the module style](../design.md#the-module-style) says, and each `def` in `MeshBuilder` is replaced where it stood by its alias line ([`design.md`](../design.md#how-geometrypy-keeps-the-names)).
- [x] No module-level name moves: the family has no private helper of its own ([`design.md`](../design.md#the-families)).
- [x] `python scripts/check_mesh.py bridges` exits 0.
- [x] `python -c "import generators.mesh.bridges"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s467..HEAD` finds no bad commit; edits stay on this family's lines of `geometry.py` (`git diff agent/s467 -- generators/geometry.py` shows nothing else).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `_bridged_wall` is not this family: it reads the corridor for `add_corridor`'s per-corridor values and stays for step 3.
- `bridge_layout`, `BridgeLayout` and `_bridge_slots` stay in `geometry.py` (step 2; the gate imports `_bridge_slots`). So do `DECK_THICKNESS` and the rail constants.
- Every other family may move while you work: call any method that isn't yours through `mb.`, never by importing its module.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 0633df40 · 5846 passed; gate and full: lead batch
