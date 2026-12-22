# 5 — Liquids move to `mesh/liquids.py`

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
The liquids family's methods become functions of `generators/mesh/liquids.py`. The family has four callers, `add_room`, `_add_room_shell`, `add_outline_room` and `add_corridor` ([`design.md`](../design.md#the-families); [S-467-Req-1](../requirements.md#s-467-req-1) to [S-467-Req-4](../requirements.md#s-467-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s467-liquids -BaseBranch agent/s467`.

## Done when
- [x] `_add_flood`, `_add_corridor_flood`, `_add_lava`, `_lava_quad`, `_add_lavafall`, `_add_vent`, `_add_flat`, `_add_fan`, `_add_quad_flags` are functions of `generators/mesh/liquids.py`, written as [the module style](../design.md#the-module-style) says, and each `def` in `MeshBuilder` is replaced where it stood by its alias line ([`design.md`](../design.md#how-geometrypy-keeps-the-names)).
- [x] The private helpers `_below_level`, `_flood_material`, `_floor_z_at`, `_poly_area_2d`, `_strictly_inside`, `_weld` move to `mesh/liquids.py` too, unchanged, after `grep -rnw <name> --include=*.py .` finds no user outside the family; one that has a user stays in `geometry.py` and the Result names it.
- [x] `python scripts/check_mesh.py liquids` exits 0.
- [x] `python -c "import generators.mesh.liquids"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s467..HEAD` finds no bad commit; edits stay on this family's lines of `geometry.py` (`git diff agent/s467 -- generators/geometry.py` shows nothing else).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- Another session owns liquid textures (steps 419 and 421). This task moves mesh code only; before starting, ask the lead whether a branch of that session edits these methods (requirements, "Held files").
- `_add_lava` calls features' `_add_solid` through `mb.`; `_tri_less_rim` stays (tests import it), as do `room_water_line`, `corridor_water_line`, `lavafall_path` and `vent_plan`, which other modules call.
- Every other family may move while you work: call any method that isn't yours through `mb.`, never by importing its module.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ e78eac7c · 5846 passed; gate and full: lead batch. All six helpers moved (no user outside the family).
