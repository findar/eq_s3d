# 2 — Problem and approach, not quotes

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-437-Req-2](../requirements.md#s-437-req-2). Replace each quoted user message (`the user, <date>: "..."` and the like) in the owned files with what it decided: the problem and the approach, in our words. Keep any fact the quote carried (a number, a rule, a threshold). Closed slices' archives and history folders stay as they are. Update STYLE.md's "Sources" rule so an item's source is the step or file that found it, not a quote.

## Done when
- [ ] A scan of the owned files finds no quoted user message (the scan command and before/after counts in the commit body); `python scripts/check_links.py` 0 broken; `python scripts/task_status.py --check` adds no problem.
- [ ] quick tier under `scripts/heavy.py` (gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch), AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 owns `docs/acceptance/`; do task 2's README edits after task 1, or leave them to it.

## Result
✔ fa94be22 · quick 5795 passed (with the warm-looks fixture fix); gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
