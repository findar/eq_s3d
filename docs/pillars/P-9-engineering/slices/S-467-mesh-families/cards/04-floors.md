# 4 — Floors, sills and covers move to `mesh/floors.py`

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
The floors, sills and covers family's methods become functions of `generators/mesh/floors.py`. The family has three callers, `add_room`, `add_corridor` and `tests/test_covered_floors.py` ([`design.md`](../design.md#the-families); [S-467-Req-1](../requirements.md#s-467-req-1) to [S-467-Req-4](../requirements.md#s-467-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s467-floors -BaseBranch agent/s467`.

## Done when
- [x] `_lay_floor_grid`, `_floor_grids`, `_grid_faces`, `_grid_polys`, `_lay_corridor_grid`, `_lay_door_sills`, `_cut_sill`, `_clip_poly`, `_covers_of`, `_cover_hall`, `_blend_id`, `_fade_faces`, `_refine_fade`, `lip_doors`, `_lay_lips`, `_bare_lips`, `_cover_floor` are functions of `generators/mesh/floors.py`, written as [the module style](../design.md#the-module-style) says, and each `def` in `MeshBuilder` is replaced where it stood by its alias line ([`design.md`](../design.md#how-geometrypy-keeps-the-names)).
- [x] No module-level name moves: the family has no private helper of its own ([`design.md`](../design.md#the-families)).
- [x] `python scripts/check_mesh.py floors` exits 0.
- [x] `python -c "import generators.mesh.floors"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s467..HEAD` finds no bad commit; edits stay on this family's lines of `geometry.py` (`git diff agent/s467 -- generators/geometry.py` shows nothing else).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `tests/test_covered_floors.py` patches `MeshBuilder._covers_of` and `MeshBuilder._lay_door_sills` and calls `lip_doors`: the moved code calls them as `mb._covers_of(...)`, so the patches still take.
- `_faces_up`, `_edge_cut` and `_close_cuts` stay on the builder (walls and doors use them too); call them through `mb.`.
- `register_sill`, `sill_material` and the other sill and cover functions at module level stay in `geometry.py` for step 2.
- Every other family may move while you work: call any method that isn't yours through `mb.`, never by importing its module.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ cdc5024b · 5846 passed; gate and full: lead batch
