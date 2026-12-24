# 4 — Close the step and phase 4d

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-486-Req-6](../requirements.md#s-486-req-6): close by [`AGENTS.md`](../../../../../../AGENTS.md), "Closing a slice", from a fresh session that takes no worker's report as proof. This step is the last of [phase 4d](../../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), so the close also runs the phase's "Done when" over the whole phase ([`design.md`](../design.md#the-phases-done-when)) and brings the held-files sentence of `AGENTS.md` to what it is once the phase has ended.

## Done when

The step:

- [ ] One merge into master for tasks 1 to 3: `git log --merges --first-parent <start>..master`; `python scripts/check_commits.py <start>..master` finds no bad commit and no change under `tests/fixtures/equiv/`.
- [ ] The lead's batch gate and full runs are green over the merge, or their failures are known ones. The full run holds the brief's fixture test, which the quick tier skips.
- [ ] The read, run here: `python scripts/heavy.py run -- python -m pytest tests/test_theme_brief.py tests/test_tag_materials.py tests/test_texture_sheet.py -q -n 0` passes; `git grep -n "PURPOSE_PALETTES\|_THEME_PALETTES" generators/theme_brief.py` finds nothing.
- [ ] The looks, run here: `python scripts/texture_brief.py --theme tomb --output "F:\Dev Projects\eq_s3d-scratch\s486close\tomb"` names the four bone walls, the shelved one with `drawn` false; the folder is deleted after.
- [ ] `python scripts/task_status.py --check` shows no problem in this slice; `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.
- [ ] P-9's `DESIGN.md` says: the brief reads a theme's colours, words and where they hold from its file through `ai/themes.py`, and gives every role the file lists; what it still takes from `generators/semantics.py` (the fade and the light); that the brief names, beyond what its plans drew, every look a role those plans' rooms asked for can pick and the theme's doorway frame, each marked `drawn`; what it still misses; and `materials.choices_for` and `materials.register_look`.

The phase, each line run here on master after the merge:

- [ ] **The corpus, with no re-record over the whole phase.** `python scripts/heavy.py run -- python scripts/equiv.py check` passes, every case the same. `git log --format="%h %s" a82cd9d..master -- tests/fixtures/equiv/` is listed in this slice's "What landed": every commit there is a `Behaviour:` of other work, named with its slice, and none carries a trailer of a phase 4d slice (`Task: S-469`, `S-472` to `S-481`, `S-484` to `S-486`).
- [ ] **The commit check over the phase's range.** `python scripts/check_commits.py a82cd9d..master` finds no bad commit (`a82cd9d` is the commit that opened step 469, the phase's first).
- [ ] **The "add one theme" test passes with no mark.** `python scripts/heavy.py run -- python -m pytest tests/test_add_theme.py -q -n 0` passes, and `git grep -n "xfail" tests/test_add_theme.py` finds nothing.
- [ ] **No theme name under `generators/`.** `python scripts/check_parts.py` exits 0; `python scripts/check_parts.py --list` shows the recorded names, each another thing's name with what it is ([step 485](../../S-485-theme-checks/design.md#the-phases-done-when)'s reading).
- [ ] **The mesh comparison test passes.** `python scripts/heavy.py run -- python -m pytest tests/test_pack_sheet_build.py -q -n 0`.
- [ ] **The brief fixture, step 1 to step 8.** `git log --format="%h %s" a82cd9d..master -- tests/fixtures/brief/` is listed in "What landed" with each commit's reason. Task 1's commit is not in that list, and the fixture test passed on it (its Result). Each commit that is in the list added a field or an entry on purpose (steps 469, 472 to 475, 480 and task 3 here) or changed the tomb's look on purpose (a `Behaviour:` commit: `3fb1285`, `8aca431` of step 482, and the art session's colour commit).
- [ ] [Step 485](../../S-485-theme-checks/tasks.md) is closed. If it is not, the phase can't close: its "Done when" holds two of the lines above.

After the phase:

- [ ] The held-files sentence of `AGENTS.md` ("The re-architecture") reads as [`design.md`](../design.md#the-phases-done-when) "After the close" gives it: held now, by phase 5, at its step 5, the five paths phase 5 holds; no words about a pause for phase 4d, and no step of phase 4d named. `REARCHITECTURE.md`'s phase 4d says the phase reached its stop point after step 8, with the date and master's hash.
- [ ] `ROADMAP.md`'s "In flight" drops the phase 4d bullet and this step's, and says what is next: phase 5 step 5, and the four steps the plan adds after step 8, for the lead to open by priority. `HANDOFF.md` says the same.
- [ ] The step's worktrees and branches are removed with `./scripts/remove-worktree.ps1`, and its scratch folders are gone.

## Pitfalls
- `GOALS.md` and the north-star lines of `AGENTS.md` are the owner's. Priority 0 names phase 4d; whether it now names the four steps after step 8 is the owner's to write, so list it in `HANDOFF.md` under "For the owner".
- **A fresh session runs the phase's lines.** Don't copy a count from a task's Result or from step 485's close: run each command and write what it printed.
- The full corpus needs `EQ_PATH` set and runs alone, under the heavy-run lock. A case that differs is a finding: never re-record to close.
- "No re-record over the whole phase" does not mean no commit touched the corpus since the phase began: other work's `Behaviour:` commits did, rightly. It means none of this phase's did. Read each commit of the list.
- The fixture's list will hold commits after step 1. That is expected ([`design.md`](../design.md#the-proof)); what must hold is that the read (task 1) changed nothing.
- This close opens nothing. Phase 5 step 5 and the steps after step 8 are opened by the lead, one at a time, after reading this phase's archives ([`AGENTS.md`](../../../../../../AGENTS.md), "The re-architecture").
- Phase 5 step 5 edits `generators/semantics.py`, which phase 4d held until now. When the lead opens it, that slice names the file; the sentence written here names only what phase 5 holds today.
- A follow-up is filed only by the opt-in rule. What the brief still misses, thin words and the palette tables read by `scripts/texture_gallery.py` are notes, not open items, unless the art tool is blocked by one.
- The art session may still be changing the tomb's fixture ([step 482](../../../../P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md)). Check its state before the phase's fixture line is written, and don't close over a fixture test that fails.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): "Orphaned pool workers fill the commit limit" (before the full corpus); "`git worktree remove` follows a junction" (tear down with the script).

## Result
✔ merge `a5e0e6a9` · full corpus 47 of 47 the same · `check_commits a82cd9d..master`: 416 checked, 0 bad · batch over `54aec35e`: gate 889 passed; full 8555 passed, 1 failed (the texture timing test of P-9-46, 1 passed alone) · the phase's tests 149 passed · the phase's "Done when" held; `HANDOFF.md` is the lead's to write
