# 4 — A planned stair's falls and the well gauge on `mb.ctx`

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
A planned stair's own state lives on `mb.ctx`: a water column's falling-water material by its water's (`_fall_of`: written by `MeshBuilder._shaft_water`, read by `shafts.build_shaft`), and the open-well gauge (`_well_rec`, `_well_last`, `_well_measure`: written and read by `stairs._add_planned_stair` and `_stair_piece`, set and read by `shapes.flights.well_gaps` and its copy in [`scripts/well_drop_survey.py`](../../../../../../scripts/well_drop_survey.py)) ([the trace](../design.md#the-trace); [S-470-Req-1](../requirements.md#s-470-req-1), [S-470-Req-2](../requirements.md#s-470-req-2), [S-470-Req-5](../requirements.md#s-470-req-5)). Runs in a worktree forked from the step branch after task 1: `./scripts/new-worktree.ps1 -Branch agent/s470-stairs -BaseBranch agent/s470`.

## Done when
- [x] One `Move:` commit for the falls: `_shaft_water`'s two lines (geometry 1159, 1160) become `self.ctx.fall_of[wid] = self.material_id(fall)` (the field is made empty with the context), and `shafts.py` 574 reads `mb.ctx.fall_of.get(water_mat, water_mat)`.
- [x] One `Move:` commit for the gauge: `_stair_piece` reads `mb.ctx.well_rec`; `_add_planned_stair` sets, resets (in its `finally`), records into and reads `mb.ctx.well_rec`, `mb.ctx.well_last` and `mb.ctx.well_measure` where it used the old names; `well_gaps` in `shapes/flights.py` and in the survey set `mb.ctx.well_measure = True` and read `mb.ctx.well_last`, all in that one commit.
- [x] `python scripts/check_context.py stairs` exits 0.
- [x] `python -m pytest tests/test_well_drop_survey.py tests/test_stair_geometry.py -q -n 0` passes; and the gauge still records: for one Switchback with an open well from the corpus, `shapes.flights.well_gaps(lay, hw, height)` gives the same non-empty map before and after (a short script in `F:\Dev Projects\eq_s3d-scratch\s470-stairs\`, its result in the commit message).
- [x] `python -c "import generators.shafts"`, `python -c "import generators.shapes.flights"` and `python -c "import generators.geometry"` succeed in a fresh process.
- [x] `python scripts/equiv.py check --fast` passes before each commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once doesn't find it, stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s470..HEAD` finds no bad commit; `git diff agent/s470 -- generators/geometry.py` shows only `_shaft_water`'s lines, and `generators/mesh/stairs.py` only lines inside `_stair_piece` and `_add_planned_stair`'s well part (276 to 291).
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- Move a writer and its readers in one commit: these attributes are made on first use, with no alias to bridge them. A gauge re-pointed on one side only builds the well's walls and finds no record, an empty gap map that fails nothing loudly ([what can change the bytes](../design.md#what-can-change-the-bytes), case 7; [`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code": an attribute a script sets has the same trap).
- `_add_planned_stair`'s `finally` reads and resets in one statement (`rec, mb._well_rec = getattr(mb, "_well_rec", None), None`): keep it one statement on the field.
- `_fall_of` was made on first use with `getattr(self, "_fall_of", {})`; the field is an empty dict from the start, which every reader's `.get` sees the same.
- Task 5 edits `_add_planned_stair`'s signature and its two `_add_straight_leg` calls (144 to 180) at the same time; stay inside the well lines.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree. Delete the scratch folder when done.

## Result
✔ e85f857d · 5846 passed; gate and full: lead batch
