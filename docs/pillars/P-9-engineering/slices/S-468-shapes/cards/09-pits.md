# 9 — Pit and dug ramps move to `shapes/pits.py`

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal
How a digging race's climb is laid as a pit ramp or a dug ramp becomes `generators/shapes/pits.py`: 46 names, 593 lines (1522 to 2241), the `PIT_*` constants, `_PitDraw` and the screens and fits, `_layout_pit`, `_layout_dug_ramp`, `DUG_RAMP_GRADE`, `pit_point`, `pit_drop` ([`design.md`](../design.md#what-moves-where); [S-468-Req-1](../requirements.md#s-468-req-1) to [S-468-Req-4](../requirements.md#s-468-req-4)). Runs in a worktree forked from the step branch after wave 3: `./scripts/new-worktree.ps1 -Branch agent/s468-pits -BaseBranch agent/s468`.

## Done when
- [x] The names `check_shapes.py`'s table gives for `pits` are defined in `generators/shapes/pits.py` as [the module style](../design.md#the-module-style) says, importing from `.flights` and `.spirals` what they read, and deleted from `geometry.py`; `_layout_dug_ramp` keeps its in-body `from ..routing import DOOR_INSET`. Geometry's placeholder line becomes their re-export block.
- [x] `python scripts/check_shapes.py pits` exits 0.
- [x] `python -c "import generators.shapes.pits"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `python -m pytest tests/test_pit_ramps.py -q -n 0` passes.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit; `git diff agent/s468 -- generators/geometry.py` shows only the pits lines.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `PIT_HOME`, `digging_races`, `_digging_races` and `digs` (1520, 1591 to 1607) sit among the moved names and stay: they read the theme map's race rules (`topology.ruleset`).
- The fast list's `dungeon_warren` (a kobold zone) lays one pit ramp; the wide ones a big race digs are only in the full list's `dungeon_ogre`, which the lead's batch runs. `tests/test_pit_ramps.py` covers the screens and fits between.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ e470101f · 5846 passed; gate and full: lead batch
