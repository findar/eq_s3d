# 14 — Close

Index entry: [`tasks.md`](../tasks.md) task 14.

## Goal
Close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice". The owner's first stopping point in phase 5 is after this step ([phase 5](../../../../../REARCHITECTURE.md#phase-5-split-meshbuilder)): the report says so, and step 3 (the build context) waits for the owner's word.

## Done when
- [x] `python scripts/task_status.py --check`, `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.
- [x] P-9's `DESIGN.md` and [`docs/ARCHITECTURE.md`](../../../../../ARCHITECTURE.md) (its module map) say where the shared planners live (`generators/shapes/`, ten modules in the `shapes` part, behind `geometry`'s re-exports and `MeshBuilder`'s alias lines), what `passage_shape` names and who reads it, and the two knots the part map records; the glossary gets "passage shape" if a doc uses it as a term.
- [x] The held-files line of `AGENTS.md` still names phase 5's files, `generators/shapes/` added, held by its next step (or by the phase, between steps).
- [x] The report to the owner says step 2 is done, what is left in `geometry.py`, the list's 69 to 66 lines, and that the phase can stop here with nothing half-done.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's.
- No tag here: `rearch-phase-5-done` waits for the phase's last step.
- [`docs/LESSONS.md`](../../../../../LESSONS.md) gets a line only if the step found a gotcha a later step would hit again (a patch that stops reaching its reader after a move is one candidate).

## Result
✔ close 2026-12-22 · step merge `5edfc929` (1 merge); batch gate 887 passed, full 8256 passed + the known y7 timing test (passes alone)
