# 4 — Three shared measures move to `shapes/measures.py`

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
The three plain numbers the planners read from modules `shapes` may not import, `BODY_RADIUS` (the walk gate's), `SLAB` (the layout's Levels) and `SHAFT_LANES` (the water column's), are defined in `generators/shapes/measures.py`, and their old modules import them back, so the stair and bridge planners can move without a knot ([`design.md`](../design.md#where-the-plan-and-the-code-differ); [S-468-Req-2](../requirements.md#s-468-req-2), [S-468-Req-3](../requirements.md#s-468-req-3), [S-468-Req-6](../requirements.md#s-468-req-6)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s468-measures -BaseBranch agent/s468`.

## Done when
- [x] `measures.py` defines `BODY_RADIUS`, `SLAB` and `SHAFT_LANES` with the values and comments they had; [`analyzer/traverse.py`](../../../../../../analyzer/traverse.py), [`generators/topology/embed.py`](../../../../../../generators/topology/embed.py) and [`generators/shafts.py`](../../../../../../generators/shafts.py) each replace the definition, where it stood, with an import of it from `shapes.measures`.
- [x] `python scripts/check_shapes.py measures` exits 0 (each old module's name is the measures one).
- [x] `python -c "import analyzer.traverse"`, `python -c "import generators.topology.embed"`, `python -c "import generators.shafts"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list (`validate` and `generators` may import `shapes`).
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit; this task's diff touches `geometry.py` not at all.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `geometry.py` reads `BODY_RADIUS` from `analyzer.traverse` inside `well_opening` and `well_drop`, and `SHAFT_LANES` from `shafts` inside `_layout_stair`: leave those imports; they now reach the measures name through the old modules, and tasks 5 and 10 re-point them when the readers move.
- Nothing patches these three (`grep -rnE 'setattr\(.*"(BODY_RADIUS|SLAB|SHAFT_LANES)"' --include=*.py .` finds none at `4991c748`); check again, and if a patch appears, set it on `shapes.measures` too.
- Seventeen files read `SLAB`, most from `topology.embed`: they keep doing so.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 67013d2b · quick ✔ 5846 passed; gate and full: lead batch
