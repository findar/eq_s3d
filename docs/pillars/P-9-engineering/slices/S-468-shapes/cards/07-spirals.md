# 7 — Spirals move to `shapes/spirals.py`

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
A spiral stair's plan becomes `generators/shapes/spirals.py`: `NEWEL_H`, `SPIRAL_SHARE`, `SPIRAL_OVERLAP`, `SPIRAL_FITS`, `SPIRAL_DRAW`, `MAX_TURNS`, `spiral_pick`, `_spiral_axis`, `_spiral_opening`, `_spiral_radius`, `spiral_clears`, `_sorted_index`, `_lid_at`, `_layout_spiral`, `_spiral_frame`, `spiral_point`, `_lid_knots`, `spiral_steps` (1159 to 1385, 1426 to 1494) ([`design.md`](../design.md#what-moves-where); [S-468-Req-1](../requirements.md#s-468-req-1) to [S-468-Req-4](../requirements.md#s-468-req-4)). Runs in a worktree forked from the step branch after wave 2: `./scripts/new-worktree.ps1 -Branch agent/s468-spirals -BaseBranch agent/s468`.

## Done when
- [x] The eighteen are defined in `generators/shapes/spirals.py` as [the module style](../design.md#the-module-style) says, importing what they read of a stair's plan from `.flights`, and deleted from `geometry.py`; geometry's placeholder line becomes their re-export block.
- [x] `python scripts/check_shapes.py spirals` exits 0.
- [x] `python -c "import generators.shapes.spirals"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `python -m pytest tests/test_stair_geometry.py tests/test_pit_ramps.py -q -n 0` passes.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit; `git diff agent/s468 -- generators/geometry.py` shows only the spirals lines.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `spiral_outer` and `spiral_lid` (1388 to 1423) sit between the moved names and stay: only the mesh's `stairs` module reads them.
- `SPIRAL_SHARE` reads `_stock(_VERTICAL, ...)` at load, now from `flights`: it must give the same number (`python -c "import generators.geometry as g; print(g.SPIRAL_SHARE)"` before and after).
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 2179740b · quick ✔ 5846 passed; gate and full: lead batch
