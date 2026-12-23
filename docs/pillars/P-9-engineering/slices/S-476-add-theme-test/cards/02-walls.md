# 2 — The list of work: every wall the test meets

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-476-Req-3](../requirements.md#s-476-req-3): the walls between today's code and task 1's driver exiting 0, in the order a build meets them, written in [`archive.md`](../archive.md) "Decisions" as [`design.md`](../design.md#the-list-of-work) says. Steps 3 to 6 are opened from this list. On the step branch `agent/s476`, after task 1.

## Done when
- [x] A probe in `F:\Dev Projects\eq_s3d-scratch\s476-2\` runs task 1's driver checks in a process of its own, patching past each wall in that process only, until all five checks pass or a wall can't be passed without editing a tracked file. `git status --short` shows no tracked file changed by it.
- [x] `archive.md` "Decisions" has one line per wall, in order: what stops (the error's own words, shortened), the file and function, how the probe got past, and the phase 4d step (3, 4, 5 or 6) that takes it down. The two walls in the design are checked, not copied.
- [x] Each table keyed by theme that the plan's step 5 names (doors, topology, decor rooms, lights, room purposes, scales) has a line saying whether a theme with no row stops the build, falls to a default, or is skipped, with the file.
- [x] A wall no step of the plan covers is listed under a line of its own, "Not in the plan". None found is said too.
- [x] `python -m pytest tests/test_add_theme.py -q -n 0 -rx` still reports 1 xfailed (the probe changed nothing).
- [x] The commit touches only this slice's `archive.md` and this card's Result; `python scripts/check_links.py` is clean. The scratch folder is deleted.

## Pitfalls
- A patch in the probe is a note of work, not a fix: commit none of it.
- A build that finishes is not the end: check 3 and check 4 can fail quietly (the colours fall back, the water is `dark_water`). Run every check.
- Modules take the theme list when they load, and one copies it ([`design.md`](../design.md#where-the-plan-and-the-code-differ), point 3): patch before they are imported, or the probe meets a wall the real loader would not.
- The topology rule set for a theme comes from [`rules/topology/themes.toml`](../../../../../../rules/topology/themes.toml), which is not the new theme file.
- Don't run a sweep or the full tier for this; one small dungeon at seed 7 is the case.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree.

## Result

✔ `5baba7e1` · 5 walls, none outside the plan; 1 xfailed; `check_links` 0 broken; gate and full: lead batch
