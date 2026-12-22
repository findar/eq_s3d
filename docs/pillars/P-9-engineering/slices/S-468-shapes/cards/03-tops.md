# 3 — Feature tops move to `shapes/tops.py`

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
How a Feature's solid ring and shown top lie, which the walk gate and the room context read off a mesh, becomes `generators/shapes/tops.py`: `_solid_ring`, `_shows_top`, `feature_tops`, `feature_top_faces` and `WALL_ROW` ([`design.md`](../design.md#what-moves-where); [S-468-Req-1](../requirements.md#s-468-req-1) to [S-468-Req-4](../requirements.md#s-468-req-4)). Runs in a worktree forked from the step branch: `./scripts/new-worktree.ps1 -Branch agent/s468-tops -BaseBranch agent/s468`.

## Done when
- [x] The five are defined in `generators/shapes/tops.py`, unchanged, as [the module style](../design.md#the-module-style) says (`feature_top_faces` keeps its in-body `import numpy as np`), and deleted from `geometry.py`; geometry's placeholder line becomes `from .shapes.tops import (WALL_ROW, _shows_top, _solid_ring, feature_top_faces, feature_tops)  # noqa: F401`.
- [x] `python scripts/check_shapes.py tops` exits 0.
- [x] `python -c "import generators.shapes.tops"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `python -m pytest tests/test_geometry_feature_tops.py tests/test_walk_readers.py tests/test_generator_walk_readers.py -q -n 0` passes.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit; `git diff agent/s468 -- generators/geometry.py` shows only the tops lines.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `WALL_ROW` stands in a block of constants by the class (line 2817); the mesh `rooms` and `features` modules read it through `geometry`, which still works through the re-export.
- `tests/test_geometry_feature_tops.py` patches `G._shows_top`: the mesh's `features` module reads it from `geometry` when it runs, so the patch still reaches the build the test compares ([the patches](../design.md#the-patches)). Leave the test as it is.
- `_shows_top` tests `feat.kind != "dais"`: moving it changes no name test; step 5's kind table replaces it.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ bba81d2b · 5846 passed; gate and full: lead batch
