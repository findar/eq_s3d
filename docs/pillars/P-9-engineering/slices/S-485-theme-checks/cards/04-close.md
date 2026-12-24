# 4 — Close

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
Close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice", from a fresh session that takes no worker's report as proof. This step ends at no stop point of [phase 4d](../../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) (those are after steps 1, 4 and 8), so the phase goes on to step 8.

## Done when
- [ ] One merge into master for tasks 1 to 3: `git log --merges --first-parent <start>..master`; `python scripts/check_commits.py <start>..master` finds no bad commit and no change under `tests/fixtures/equiv/`.
- [ ] A fresh full corpus check on master after the merge: `python scripts/heavy.py run -- python scripts/equiv.py check` passes, every case the same, with no re-record.
- [ ] The lead's batch gate and full runs are green over the merge, or their failures are known ones.
- [ ] The check, run here and not taken from a report: `python scripts/check_parts.py` exits 0; `python scripts/check_parts.py --list` shows the recorded names, each with what it is, and none is a theme compared by name. On a scratch copy of the tree (`--root`, `--map`), `if theme == "tomb":` written into a module exits 1 and names the line.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_check_parts.py tests/test_theme_files.py tests/test_pack_sheet_build.py tests/test_add_theme.py -q -n 0` passes.
- [ ] `python scripts/task_status.py --check` shows no problem in this slice; `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.
- [ ] P-9's `DESIGN.md` says: the part check fails on a string constant that is a shipped theme's name, in every module of the part map's folders and in `main.py`; the names come from the theme files' names; what counts and what does not (a docstring, a comment, a name inside longer text); the recorded list in `scripts/parts.toml`, its count and its required reason, and that it is written by hand; the names recorded today and what each is; that every shipped theme lists the same colour roles and every surface resolves, with which take the fallback; and that the world mesh is held the same with and without a pack of texture sheets. The sentence there that leaves names "for step 7 to rule on" is brought up to date.
- [ ] The phase's "Done when" is read against the code: "`python scripts/check_parts.py` finds no theme name under `generators/`" holds as [`design.md`](../design.md#the-phases-done-when) reads it, and the mesh comparison test passes. What is left for the phase is step 8's line (the brief fixture).
- [ ] The step's worktrees and branches are removed with `./scripts/remove-worktree.ps1`, and its scratch folder is gone.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's.
- The held-files line of `AGENTS.md` names this step's files while it runs ([`requirements.md`](../requirements.md#held-files)); at the close it goes back to phase 5's own, or names step 8's when that opens.
- A recorded name is not a failure of the phase: each is a profile's, a room type's or a word, with its reason. If a worker recorded one that is a theme compared by name, the step is not done.
- A follow-up is filed only by the opt-in rule. The fallbacks' rows and the profile tables in `layout.py` are notes ([`design.md`](../design.md#not-moved)), not open items, unless the owner asks for them.
- Step 8 opens from this slice's Decisions and from [`design.md`](../design.md#left-to-step-8). Another session owns the tomb's brief fixture ([step 482](../../../../P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md)): check its state before step 8 opens.
- Before step 8 opens, check `origin` for a change to the format of `rules/` again.

## Result
✔ merge `890d1356` · full corpus 47 of 47 the same · batch over `43bd3521`: gate 889 passed; full 8497 passed, 2 failed, neither this step's (the tomb golden step 482 moved; the texture timing test of P-9-46, 1 passed alone) · the check exits 0, and 1 on a scratch copy with a theme compared by name · the step's tests 125 passed
