# 6 — Close

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
Close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice". Phase 4d goes on to step 4: this is not a stop point ([phase 4d](../../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), "Stop points").

## Done when
- [ ] One merge into master for tasks 1 to 5: `git log --merges --first-parent <start>..master`; `python scripts/check_commits.py <start>..master` finds no bad commit and no change under `tests/fixtures/equiv/`.
- [ ] The lead's batch gate and full runs are green over the merge, or their failures are known ones; the full run shows the "add one theme" test as xfailed.
- [ ] `python scripts/task_status.py --check` shows no problem in this slice; `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.
- [ ] P-9's `DESIGN.md` says a theme's colours, words and recipe rows are in `rules/themes/<name>.toml`, which loader reads them and where it sits, the setting that names more folders, and what a theme file does not hold yet (flags, liquids read, the list).
- [ ] [`docs/ARCHITECTURE.md`](../../../../../ARCHITECTURE.md)'s module map names `ai/themes.py` in its `ai/` row.
- [ ] The step's worktrees and branches are removed with `./scripts/remove-worktree.ps1`, and its scratch folders are gone.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's.
- The held-files line of `AGENTS.md` names phase 5's files. Phase 4d holds its own six while it runs ([`requirements.md`](../requirements.md#held-files)); the lead says so on that line when this step opens work, and keeps it until phase 4d stops.
- Step 4 opens from the [step 476 archive](../../S-476-add-theme-test/archive.md#decisions)'s wall 5 and its note on name tests, and from this slice's Decisions on the file's shape.
- Before step 4 opens, check `origin` for a change to the format of `rules/` again.

## Result
✔ closed on the lead's batch over master `58846d34` (holds the merge `6b7114d8`) · gate 889 passed, 10 xfailed; full 8397 passed, 1 failed, 11 skipped, 19 xfailed; the one failure is the known timing test (P-9-46), 1 passed alone. The run names no xfailed test: a strict expected failure that is not the failure was xfailed. `check_commits` over the merge: 15 checked, 0 bad
