# 5 — Close

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
Close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice". This step ends at no stop point of [phase 4d](../../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) (those are after steps 1, 4 and 8), so the phase goes on to step 6.

## Done when
- [ ] One merge into master for tasks 1 to 4: `git log --merges --first-parent <start>..master`; `python scripts/check_commits.py <start>..master` finds no bad commit and no change under `tests/fixtures/equiv/`.
- [ ] The lead's batch gate and full runs are green over the merge, or their failures are known ones; `python scripts/heavy.py run -- python -m pytest tests/test_add_theme.py -q -n 0 -rx` shows the "add one theme" test as xfailed.
- [ ] `python scripts/task_status.py --check` shows no problem in this slice; `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.
- [ ] P-9's `DESIGN.md` says: the purposes file names its default; a theme with a file and no purposes table is built with the default's room types under its own name; what a theme with no row takes in each other table; that `python scripts/theme_defaults.py` lists who leans on a default; and what is still a name in quotes (the list of themes, the style profile names in `layout.py`).
- [ ] The step's worktrees and branches are removed with `./scripts/remove-worktree.ps1`, and its scratch folder is gone.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's.
- The held-files line of `AGENTS.md` names this step's files while it runs; at the close it goes back to phase 5's own, or names step 6's when that opens.
- Step 6 opens from this slice's Decisions (what a new theme still lacks: the list) and from [`design.md`](../design.md#left-to-steps-6-7-and-8): the copies of the list it must reach.
- Before step 6 opens, check `origin` for a change to the format of `rules/` again.

## Result
✔ merge `4017ba0a` · full corpus 47 of 47 the same · batch over `9d5d6f83`: gate 889 passed; full 8458 passed, 1 failed (the texture gallery's pictures, stale from the fortress floor change, fixed by `4d5e630b`: 4 passed) · "add one theme" 1 xfailed
