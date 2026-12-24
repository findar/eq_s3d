# 4 — The probe; the defaults settled

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-481-Req-4](../requirements.md#s-481-req-4): a probe shows walls 2 and 3 of the [step 476 archive](../../S-476-add-theme-test/archive.md#decisions) are down, and what a theme with no row takes in each table is settled in [`archive.md`](../archive.md) ([`design.md`](../design.md#the-probe)). On the step branch, after task 3. One `Move:` commit (docs only).

## Done when
- [ ] A probe in `F:\Dev Projects\eq_s3d-scratch\s481\` runs the driver of [`tests/test_add_theme.py`](../../../../../../tests/test_add_theme.py) in a process of its own with `EQ_S3D_THEMES` naming a folder that holds the fixture, patching past wall 1 only (the name appended to `VALID_DUNGEON_THEMES` right after `import ai.schema`), in that process only. All six checks pass with no patch to `parse_purposes`, `ARCHETYPES`, `_THEME_KIND_TYPES` or the pair tables. `git status --short` shows no tracked file changed by it.
- [ ] The same probe builds one districted zone: a graph plan of 24 rooms with Districts, seed 7, the made-up theme given as a District's Purpose. `plan_to_spec` returns, the zone builds, and the walk gate and the format gate pass, read as the driver reads them. A failure is a finding: put it in `archive.md` and tell the lead; don't fix it here.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_add_theme.py -q -n 0 -rx` reports 1 xfailed, the reason still naming phase 4d step 6; with `--runxfail` it fails at `check 1:`.
- [ ] `archive.md` "Decisions" has: walls 2 and 3 are down, and how the probe showed it; the `default` key as the loader takes it and its two readers; for each table of [`design.md`](../design.md#the-tables-keyed-by-theme) what a theme with no row takes; the districted zone's result; what a new theme still cannot get from its file alone (the list of themes, wall 1, step 6); what is still a theme's name in quotes under `generators/` and `ai/` for step 7 ([`design.md`](../design.md#left-to-steps-6-7-and-8), checked again with `git grep`).
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result; `python scripts/check_links.py` is clean. The scratch folder is deleted.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The test is the contract: it patches nothing, adds to no list and writes nothing under the repository. Only the probe patches, and none of it is committed.
- The mark stays, strict. Step 6 takes it off; don't make the test pass here by any other way. The test's code is not edited: only a word of its docstring that this step made stale, if there is one.
- Modules take the theme files when they load: set the setting before the probe imports anything of ours.
- Wall 1's patch is the one step 476's probe used ([step 476 archive](../../S-476-add-theme-test/archive.md#decisions), decision 4): append the name right after `import ai.schema`, before any module that copies the list loads.
- A wall the probe meets that is not in step 476's list is a finding: put it in `archive.md` and tell the lead.
- One small dungeon and one districted zone at seed 7 are the cases; no sweep, no full tier.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree.

## Result
✔ d6f9f03e · quick 6060 passed; gate and full: lead batch
