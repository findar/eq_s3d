# 4 — Close

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
Close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice", from a fresh session that takes no worker's report as proof. This step ends at no stop point of [phase 4d](../../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) (those are after steps 1, 4 and 8), so the phase goes on to step 7.

## Done when
- [ ] One merge into master for tasks 1 to 3: `git log --merges --first-parent <start>..master`; `python scripts/check_commits.py <start>..master` finds no bad commit and no change under `tests/fixtures/equiv/`.
- [ ] A fresh full corpus check on master after the merge: `python scripts/heavy.py run -- python scripts/equiv.py check` passes, every case the same, with no re-record.
- [ ] The lead's batch gate and full runs are green over the merge, or their failures are known ones; `python scripts/heavy.py run -- python -m pytest tests/test_add_theme.py -q -n 0` reports `1 passed`, and `git grep -n "xfail" tests/test_add_theme.py` finds nothing.
- [ ] `python scripts/task_status.py --check` shows no problem in this slice; `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.
- [ ] P-9's `DESIGN.md` says: the list of themes is built from the theme files when `ai/schema.py` loads, in `place` order, and is a list kept for the process; a theme file in a folder `EQ_S3D_THEMES` names is offered everywhere with no code; the "add one theme" test passes with no mark; the web page's list, on a server and on Pages, is the server's listing of the same files; a file added while a process runs shows after a restart; the suite drops the setting; and what is still a name in quotes for step 7 (`scripts/grid_score.py`'s list, `_SHIPPED` in the tests, and the [step 481 archive](../../S-481-theme-defaults/archive.md#decisions)'s decision 10 less the list). The paragraphs there that say the list is still written out ("The 'add one theme' test", "What a theme has") are brought up to date.
- [ ] The step's worktrees and branches are removed with `./scripts/remove-worktree.ps1`, and its scratch folder is gone.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's.
- The held-files line of `AGENTS.md` names this step's files while it runs ([`requirements.md`](../requirements.md#held-files)); at the close it goes back to phase 5's own, or names step 7's when that opens.
- The phase's "Done when" asks that the "add one theme" test passes with no mark: this step is where that line becomes true. The others (the part check, the mesh comparison, the brief fixture) are steps 7 and 8.
- Step 7 opens from this slice's Decisions and from [`design.md`](../design.md#left-to-steps-7-and-8).
- Before step 7 opens, check `origin` for a change to the format of `rules/` again.

## Result
✔ merge `ede6b5b3` · full corpus 47 of 47 the same · batch over `9e406efd`: gate 889 passed; full 8464 passed, 2 failed, neither this step's (the tomb golden step 482 moved; the texture timing test of P-9-46, 1 passed alone) · "add one theme" and the list's tests 5 passed, no mark
