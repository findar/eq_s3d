# 9 — Close

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal
Close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice". This step ends at one of phase 4d's stop points ([phase 4d](../../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), "Stop points": after step 4). [`GOALS.md`](../../../../../../GOALS.md) says steps 2 to 8 run, so the phase goes on to step 5 unless the owner says stop: the close reports the stop point and does not wait on it.

## Done when
- [ ] One merge into master for tasks 1 to 8: `git log --merges --first-parent <start>..master`; `python scripts/check_commits.py <start>..master` finds no bad commit and no change under `tests/fixtures/equiv/`.
- [ ] The lead's batch gate and full runs are green over the merge, or their failures are known ones; the full run shows the "add one theme" test as xfailed.
- [ ] The stop point's check, by a fresh session: `python scripts/heavy.py run -- python scripts/equiv.py check` (the full corpus) passes with no re-record, and `python scripts/check_commits.py <phase 4d's first commit>..master` is clean. The report to the owner says phase 4d reached its stop after step 4 and what steps 5 to 8 still do.
- [ ] `python scripts/task_status.py --check` shows no problem in this slice; `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.
- [ ] P-9's `DESIGN.md` says what a theme file holds now (its liquids, flags, profile, wood, pairs and pool rows), which module reads each, that the Python names are built from the files, and what is still a name test (`DEFAULT_ARCHETYPE`, the list of themes, the style profile names in `layout.py`).
- [ ] If task 7 was dropped, its box is `[~]`, its card's Result says the lead dropped it and why, and `PIT_HOME` is named in this slice's `archive.md` "Notes" for phase 5 or step 7 to take.
- [ ] The step's worktrees and branches are removed with `./scripts/remove-worktree.ps1`, and its scratch folder is gone.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's.
- The held-files line of `AGENTS.md` names this step's files while it runs; at the close it goes back to phase 5's own, or names step 5's when that opens.
- [Step 424](../../../../P-5-look-and-feel/slices/S-424-liquid-test-zone/tasks.md) task 1's card and `Owns` still say it moves the zone picker's tables: change them to what the lead settled ([`design.md`](../design.md#where-the-plan-and-the-code-differ), point 10), in this integration step.
- Step 5 opens from the [step 476 archive](../../S-476-add-theme-test/archive.md#decisions)'s walls 2 and 3 and its decisions 9 to 14, and from this slice's Decision on the pairs: a theme with a default Archetype joins `COMPATIBLE` by itself.
- Before step 5 opens, check `origin` for a change to the format of `rules/` again.

## Result
✔ closed on the lead's batch over master `f84b49e8` (holds the merge `875e3e3a`) · gate 889 passed, 10 xfailed; full 8442 passed, 3 failed, 11 skipped, 19 xfailed; the 3 failures passed alone on `0fb1bcf1`. Stop point, fresh session: the full corpus 47 of 47 the same; `check_commits` over the merge 18 checked, 0 bad, over phase 4d so far (`ff17eedd^1..0fb1bcf1`) 298 checked, 0 bad; the "add one theme" test 1 xfailed
