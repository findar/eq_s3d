# 5 — The test checks the surfaces; the probe; the format settled

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-477-Req-5](../requirements.md#s-477-req-5): the "add one theme" test (`tests/test_add_theme.py`, from [step 476](../../S-476-add-theme-test/tasks.md)) also checks the file's `[[surfaces]]` rows; a probe shows the wall this step took down is down; the setting's name and the file's shape are settled in [`archive.md`](../archive.md) ([`design.md`](../design.md#the-test-and-the-probe-task-5)). On the step branch `agent/s477`, after tasks 3 and 4 are merged into it. One `Move:` commit.

## Done when
- [ ] The driver has a check after "In the spec": for each `[[surfaces]]` row of the theme file, `generators.textures.recipes.resolve("<theme>_<surface>")` has the row's family and its `source` is `theme`. The checks are numbered again; the docstring says six.
- [ ] `python -m pytest tests/test_add_theme.py -q -n 0 -rx` reports 1 xfailed, the reason still naming phase 4d step 6; with `--runxfail` it fails at `check 1:`.
- [ ] A probe in `F:\Dev Projects\eq_s3d-scratch\s477-5\` runs the driver's checks in a process of its own with `EQ_S3D_THEMES` naming a folder that holds the fixture, patching past walls 1, 2, 3 and 5 of the [step 476 archive](../../S-476-add-theme-test/archive.md#decisions) only, in that process only. The colours check and the new surfaces check pass with no patch to a palette table or the recipe book, and all six checks pass. `git status --short` shows no tracked file changed by it.
- [ ] `archive.md` "Decisions" has: wall 4 is down, and how the probe showed it; the setting's name and how it is read; the file's fields as the loader takes them (the two keys this step added, `colours_hold` and `tint`); what is still drafted for steps 4 and 6 (`[liquids]`, `place`). If the setting's name or a field of the fixture changed, the Decision says from what to what, and the fixture and the test's constant changed with it.
- [ ] `python -m pytest tests/test_theme_files.py -q -n 0` still passes (the fixture still loads).
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result; `python scripts/check_links.py` is clean. The scratch folder is deleted.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The test is the contract: it patches nothing, adds to no list and writes nothing under the repository. Only the probe patches, and none of it is committed.
- The mark stays, strict. Step 6 takes it off; don't make the test pass here by any other way.
- A material's name for a theme with no race is `<theme>_<surface>` (`texture_set` and `material_name` in [`generators/semantics.py`](../../../../../../generators/semantics.py), lines 1128 and 1141). The fixture's ceiling row is a `vault`: `_apply_theme_ceiling` (line 1222) gives such a theme a ceiling of its own, so the spec may hold a third material; the surfaces check reads the recipe, not the spec.
- Modules take the theme files when they load: set the setting before the probe imports anything of ours.
- The probe's patches for walls 1, 2, 3 and 5 are the ones step 476's task 2 used; its archive says how each was passed. A wall the probe meets that is not in that list is a finding: put it in `archive.md` under "Not in the plan" and tell the lead.
- One small dungeon at seed 7 is the case; no sweep, no full tier.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree.

## Result
✔ 0d4b75cf · quick 6002 passed; gate and full: lead batch
