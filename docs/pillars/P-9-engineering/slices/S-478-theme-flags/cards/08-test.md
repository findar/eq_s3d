# 8 — The test checks what the theme has; the probe; the format settled

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-478-Req-4](../requirements.md#s-478-req-4): the "add one theme" test ([`tests/test_add_theme.py`](../../../../../../tests/test_add_theme.py)) checks the made-up theme's slime, wood and neighbour as well as its water; a probe shows the wall this step took down is down; the file's new fields are settled in [`archive.md`](../archive.md) ([`design.md`](../design.md#the-test-and-the-probe)). On the step branch, after task 6 (and task 7, when it ran). One `Move:` commit.

## Done when
- [ ] [`tests/fixtures/themes/made_up.toml`](../../../../../../tests/fixtures/themes/made_up.toml) gains a `[wood]` (`planks`, a colour no shipped theme uses) and `beside = ["fortress"]`. It still names no slime and no flag. `python -m pytest tests/test_theme_files.py -q -n 0` still passes (the test at line 37 is not this card's: if it must change, stop and say so).
- [ ] The driver's check 5 is "what it has": the water is the file's; the slime is the file's or `slime`; `generators.ladder.wood_texture(THEME)` is `ladder_<theme>.dds`; the theme is in `generators.districts.COMPATIBLE["fortress"]` and `fortress` in the theme's row. Each failure says which. The docstring still says six checks.
- [ ] `python -m pytest tests/test_add_theme.py -q -n 0 -rx` reports 1 xfailed, the reason still naming phase 4d step 6; with `--runxfail` it fails at `check 1:`.
- [ ] A probe in `F:\Dev Projects\eq_s3d-scratch\s478\` runs the driver's checks in a process of its own with `EQ_S3D_THEMES` naming a folder that holds the fixture, patching past walls 1, 2 and 3 of the [step 476 archive](../../S-476-add-theme-test/archive.md#decisions) only, in that process only. All six checks pass with no patch to `WATER_BY_THEME`, `LADDER_WOOD` or the pair tables. `git status --short` shows no tracked file changed by it.
- [ ] `archive.md` "Decisions" has: wall 5 is down, and how the probe showed it; each new field as the loader takes it and which module reads it; whether the neighbour check passed with wall 3's patch alone (the theme needs an Archetype, [`design.md`](../design.md#where-the-plan-and-the-code-differ), point 7) and what that asks of step 5; what is still a name test after this step (`DEFAULT_ARCHETYPE`, the style profile names in `layout.py`, and task 7's line if it was dropped).
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result; `python scripts/check_links.py` is clean. The scratch folder is deleted.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The test is the contract: it patches nothing, adds to no list and writes nothing under the repository. Only the probe patches, and none of it is committed.
- The mark stays, strict. Step 6 takes it off; don't make the test pass here by any other way.
- Modules take the theme files when they load: set the setting before the probe imports anything of ours.
- The probe's patches for walls 1, 2 and 3 are the ones step 477's task 5 used ([step 477 archive](../../S-477-theme-files/archive.md#decisions), decision 15). Wall 3's patch adds an Archetype under the theme's name before `generators.districts` loads, or the pair is left out. A wall the probe meets that is not in step 476's list is a finding: put it in `archive.md` and tell the lead.
- `wood_texture` only names the texture. The picture is painted when a ladder is built; the probe's zone (a classic dungeon, seed 7) may hold none. Don't add a sweep to find one.
- One small dungeon at seed 7 is the case; no sweep, no full tier.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree.

## Result
✔ 2308b9d9 · quick 6048 passed; gate and full: lead batch
