# 7 — Close

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
The integration step, from the MAIN checkout:

- Trackers: the Done row, the slice's row in P-5's `PLAN.md`, its Traceability row, the waiting row for the look.
- P-5's [`DESIGN.md`](../../../DESIGN.md), "Walls": it says walls are plumb. It should say which walls lean, how the pass holds them sealed, and that this departs from stock on purpose. [`docs/ARCHITECTURE.md`](../../../../../ARCHITECTURE.md)'s module map gains the new module.
- [P-7-202](../../../../P-7-engaging/OPEN.md#p-7-202) closed against this step, in the pillar's and the root [`OPEN.md`](../../../../../../OPEN.md), with its "step out" part recorded as dropped: walls lean in only, mines too (settled 2026-12-24). Its mention in [`docs/acceptance/SITTING.md`](../../../../../acceptance/SITTING.md) follows.
- [Step 459](../../../../P-7-engaging/slices/S-459-hall-variety/tasks.md)'s task 4 is answered by 488.2. It is the owner's answer to tick, not an agent's.
- [`AGENTS.md`](../../../../../../AGENTS.md)'s held-files line, if it named this step.

If the look fails, P-7-202 stays open and the failure becomes a fix task here.

## Done when
- [x] The lead's batch (gate and full) over the merges passes.
- [x] `python scripts/heavy.py run -- python scripts/equiv.py check` (the whole corpus) is all the same, and `python scripts/check_commits.py <range>` is clean over the step's merges.
- [x] `python scripts/task_status.py --check`, `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.

## Pitfalls
- All three merges land before phase 5's step 5 opens. If the look is still waiting then, the slice stays open and phase 5 goes on: nothing here holds a file after task 4.
- Tests it will move: none expected; docs only.

## Result

✔ GitHub's whole run `94df46f3` · 9831 passed, 0 failed · corpus check 48 of 48 the same · check_commits over the step's commits: 98 checked, 0 bad
