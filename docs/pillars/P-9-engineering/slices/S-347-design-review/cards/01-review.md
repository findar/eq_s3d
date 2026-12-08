# 1 — Review and proposals

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-347-Req-1](../requirements.md#s-347-req-1), [S-347-Req-2](../requirements.md#s-347-req-2). Read ARCHITECTURE.md, the pillar DESIGN files and the code. Measure: module sizes and their import graph, functions over 150 lines, files most often touched by the same step (git log, `Task:` trailers) and most often in merge conflicts, what each test tier spends its time on (`EQ_S3D_BUILD_LOG`, `--durations`). Write the review: the pipeline as it stands (planner, ZoneSpec, layout, semantics, geometry, decor, export, gate), what is healthy, and each problem with evidence. Then the proposals, ranked: for each, what moves where, how builds stay byte-identical (goldens unchanged as the proof), how many steps it takes and what parallel work it unblocks. No code changes in this task.

## Done when
- [x] design.md holds the measurements (sizes, import graph, hot files, test time), the review and at least the top proposals with benefit, risk and size; the measurement scripts' output in the commit body; check_links clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Read only: change no code; the user chooses which proposals become steps.

## Result
✔ 5283d7a3 · quick ✔ 5070 passed; gate and full: lead batch
