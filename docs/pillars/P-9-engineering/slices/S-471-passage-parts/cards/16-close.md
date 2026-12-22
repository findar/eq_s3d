# 16 — Close

Index entry: [`tasks.md`](../tasks.md) task 16.

## Goal
Close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice". After this step phase 5 stops: phase 4d's steps 2 to 8 run next ([phase 5](../../../../../REARCHITECTURE.md#phase-5-split-meshbuilder)), and phase 5's last steps wait for them.

## Done when
- [ ] `python scripts/task_status.py --check`, `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.
- [ ] P-9's `DESIGN.md` and [`docs/ARCHITECTURE.md`](../../../../../ARCHITECTURE.md) (its module map) say how a passage is built now: one module per part under `generators/mesh/passage/` (bodies, modifiers per leg, per end and between passages, the bend squares), the funnel in `route.py` (`add_corridor`, `_emit_route`, `_add_leg`) that keeps the order and holds no part's code, the names still on `MeshBuilder`, `mesh/corridors.py` and `mesh/openings.py` gone, and that `scripts/check_passage.py` checks it; the glossary gets "body" and "modifier" if a doc uses them as terms.
- [ ] The held-files line of `AGENTS.md` says phase 5 holds its files between steps (paused for phase 4d), and names the phase 4d step that holds its own.
- [ ] The report to the owner says step 4 is done, the parts and their modules, the parts no corpus build reaches (from task 2's count), and that phase 5 now stops for phase 4d's steps 2 to 8.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's.
- No tag here: `rearch-phase-5-done` waits for the phase's last step.
- [`docs/LESSONS.md`](../../../../../LESSONS.md) gets a line only if the step found a gotcha a later step would hit again.

## Result
