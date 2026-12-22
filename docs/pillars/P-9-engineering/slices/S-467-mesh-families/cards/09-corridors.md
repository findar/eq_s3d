# 9 — Corridor legs and junctions move to `mesh/corridors.py`

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal
The corridor legs and junctions family's methods become functions of `generators/mesh/corridors.py`. The family has ten callers, `add_corridor`, `_emit_route`, `_add_leg`, `build_mesh`, `_add_bridge_leg`, two stair methods, `outdoor_dungeon.py` and two test files ([`design.md`](../design.md#the-families); [S-467-Req-1](../requirements.md#s-467-req-1) to [S-467-Req-4](../requirements.md#s-467-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s467-corridors -BaseBranch agent/s467`.

## Done when
- [x] `_add_straight_leg`, `_add_ramp_corridor`, `_add_stepped_corridor`, `_seg_quad`, `_add_rough_leg`, `_add_winding_leg`, `_add_corner_walls`, `_add_bend_wall`, `_add_corner_fill`, `_junctions`, `_junction_cuts`, `add_junction`, `add_end_wall` are functions of `generators/mesh/corridors.py`, written as [the module style](../design.md#the-module-style) says, and each `def` in `MeshBuilder` is replaced where it stood by its alias line ([`design.md`](../design.md#how-geometrypy-keeps-the-names)).
- [x] The private helpers `_two_anchor_runs` move to `mesh/corridors.py` too, unchanged, after `grep -rnw <name> --include=*.py .` finds no user outside the family; one that has a user stays in `geometry.py` and the Result names it.
- [x] `python scripts/check_mesh.py corridors` exits 0.
- [x] `python -c "import generators.mesh.corridors"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s467..HEAD` finds no bad commit; edits stay on this family's lines of `geometry.py` (`git diff agent/s467 -- generators/geometry.py` shows nothing else).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `add_corridor`, `_emit_route`, `_add_leg`, `_leg_mouthed`, `_seam`, `_shaft_water`, `_bridged_wall` and `_ladder_leg` are not this family: they stay for steps 3 and 4 ([`design.md`](../design.md#what-stays-on-meshbuilder)). `_bend_square` stays for step 2.
- A ramp's subdivision (`MAX_SEG_RISE`) is what the gate climbs ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A ramp must be SUBDIVIDED"): the corpus pins it; nothing here changes it.
- Every other family may move while you work: call any method that isn't yours through `mb.`, never by importing its module.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 9aeb7bca · 5846 passed; gate and full: lead batch. Two Move commits (7c13b6be, 9aeb7bca); `_two_anchor_runs` moved. geometry's `routing` import line lost `JUNCTION_FLUSH`, `junctions` and `line_run` (task 6's rule); no lint finding moved.
