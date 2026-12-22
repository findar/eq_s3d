# 8 — Breaches and doors move to `mesh/openings.py`

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
The breaches and doors family's methods become functions of `generators/mesh/openings.py`. The family has nine callers, `add_corridor`, `_leg_mouthed`, `build_mesh`, two room methods, three corridor legs and `tests/test_transition_rules.py` ([`design.md`](../design.md#the-families); [S-467-Req-1](../requirements.md#s-467-req-1) to [S-467-Req-4](../requirements.md#s-467-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s467-openings -BaseBranch agent/s467`.

## Done when
- [x] `_corridor_mouths`, `_room_mouths`, `_room_flares`, `_flared_door`, `_close_mouth`, `_wrap_reveals`, `_door_runout`, `_door_at`, `_trim_door_ends`, `_trim_at_door`, `_trim_breach_head`, `_add_opening`, `_add_breach_rim`, `add_breach_break`, `_wall_beside`, `_break_wall`, `_put_tri`, `_add_broken_piece`, `_add_breach_spill`, `add_hidden_wall` are functions of `generators/mesh/openings.py`, written as [the module style](../design.md#the-module-style) says, and each `def` in `MeshBuilder` is replaced where it stood by its alias line ([`design.md`](../design.md#how-geometrypy-keeps-the-names)).
- [x] The private helpers `_RimStrip`, `_ring_triangles`, `_clip_half`, `_det3`, `_tri_normal`, `_unit`, `_cross`, `_dot` move to `mesh/openings.py` too, unchanged, after `grep -rnw <name> --include=*.py .` finds no user outside the family; one that has a user stays in `geometry.py` and the Result names it.
- [x] `python scripts/check_mesh.py openings` exits 0.
- [x] `python -c "import generators.mesh.openings"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s467..HEAD` finds no bad commit; edits stay on this family's lines of `geometry.py` (`git diff agent/s467 -- generators/geometry.py` shows nothing else).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `tests/test_transition_rules.py` patches `MeshBuilder._add_breach_rim` and `MeshBuilder._add_breach_spill`: call them as `mb.`.
- `_door_at` and `_door_runout` call `geometry.py`'s module functions `door_at` and `door_runout`, which stay: import them inside the body.
- `_door_planes` and `_wall_point` are static methods other modules call: they stay (step 2). So do `breach_drop`, `breach_slant` and the other public breach functions, and the `BREACH_` constants.
- The values `add_corridor` keeps on the builder (`_doors`, `_mouths`, `_mouths_done`, `_opening`) and the ones a room leaves (`_reveals`, `_plane_runs`, `_breach_rims`) are read as `mb.` attributes; step 3 makes them a context.
- Every other family may move while you work: call any method that isn't yours through `mb.`, never by importing its module.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 2a5f99ee · 5846 passed; gate and full: lead batch. All eight helpers moved (the other `_clip_half`, `_unit`, `_cross` are their own functions). Two places outside a plain move: `_wall_beside`'s default `reach=BREACH_BESIDE` became `None`, set in the body; geometry's `core.ter` import line (line 25, outside the family) keeps `FLAG_PASSABLE` with a `noqa: F401`, as `mesh/liquids` reads it through geometry.
