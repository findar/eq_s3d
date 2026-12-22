# 12 — Close

Index entry: [`tasks.md`](../tasks.md) task 12.

## Goal
Close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice". Phase 5 goes on with step 2 (shared geometry to `shapes`), which the lead opens after reading this archive; the owner's first stopping point in the phase is after step 2 ([phase 5](../../../../../REARCHITECTURE.md#phase-5-split-meshbuilder)).

## Done when
- [x] `python scripts/task_status.py --check`, `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean; P-9's `DESIGN.md` and [`docs/ARCHITECTURE.md`](../../../../../ARCHITECTURE.md) (its module map) say where a dungeon's mesh code lives: `generators/mesh/`, one module per family, behind `MeshBuilder`'s alias lines; the held-files line of `AGENTS.md` still names phase 5's files, held by its next step (or by the phase, between steps).
- [x] The report to the owner says step 1 is done and what step 2 holds.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's.
- No tag here: `rearch-phase-5-done` waits for the phase's last step.

## Result
✔ closed 2026-12-22 · step merge `64591110`; gate 887 passed; full 8255 passed (hygiene false positive fixed in `34157be4`, y7 passes alone)
