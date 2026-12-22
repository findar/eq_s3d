# 8 — Close

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
Close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice". Step 4 (passage bodies and modifiers as modules) is the phase's next, and the owner's second stopping point in phase 5 comes after it ([phase 5](../../../../../REARCHITECTURE.md#phase-5-split-meshbuilder)); phase 4d's steps 2 to 8 wait for that stop.

## Done when
- [x] `python scripts/task_status.py --check`, `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.
- [x] P-9's `DESIGN.md` and [`docs/ARCHITECTURE.md`](../../../../../ARCHITECTURE.md) (its module map) say what a build keeps besides its mesh (`BuildContext` on `mb.ctx`), what a corridor hands its passage (`PassageContext`, passed as `passage` down the funnel, `NO_PASSAGE` outside a corridor), where both live (`generators/mesh/context.py`) and that `scripts/check_context.py` checks it; the glossary gets "build context" and "passage context" if a doc uses them as terms.
- [x] The held-files line of `AGENTS.md` still names phase 5's files, held by its next step (or by the phase, between steps).
- [x] The report to the owner says step 3 is done, the 20 attributes the builder no longer carries, and that step 4 is next.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's.
- No tag here: `rearch-phase-5-done` waits for the phase's last step.
- [`docs/LESSONS.md`](../../../../../LESSONS.md) gets a line only if the step found a gotcha a later step would hit again.

## Result
✔ close 2026-12-22 · step merge `dc9b6d4c` (1 merge); batch gate 887 passed, full 8257 passed + the known y7 timing test (passes alone)
