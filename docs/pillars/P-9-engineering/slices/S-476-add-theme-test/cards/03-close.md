# 3 — Close

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
Close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice". Phase 4d goes on to step 3: this is not a stop point ([phase 4d](../../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), "Stop points").

## Done when
- [ ] One merge into master for tasks 1 and 2: `git log --merges --first-parent <start>..master`; `python scripts/check_commits.py <start>..master` finds no bad commit.
- [ ] The lead's batch gate and full runs are green over the merge, or their failures are known ones; the full run shows the test as xfailed.
- [ ] `python scripts/task_status.py --check` shows no problem in this slice; `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.
- [ ] P-9's `DESIGN.md` says the "add one theme" test exists, what it checks, that it is a strict expected failure until phase 4d step 6, and the setting it names.
- [ ] The report to the owner gives the list of walls and any wall the plan doesn't cover, before step 3 opens.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's.
- The held-files line of `AGENTS.md` changes only when step 3 opens: this step held nothing.
- Before step 3 opens, check the state of the other session's `rules/` format work ([phase 4d](../../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), "Held while it runs").

## Result
✔ closed on batch 479, `8fb18a1b`, over `31277bf5` (holds the merge `bb11d627`) · gate 889 passed; full 8325 passed, 3 failed, all 3 pass alone and none is this test. The batch's logs were not kept, so the commit is the record: it gives no xfailed count, and a strict expected failure that is not among the failures was xfailed. `check_commits` 5 checked, 0 bad
