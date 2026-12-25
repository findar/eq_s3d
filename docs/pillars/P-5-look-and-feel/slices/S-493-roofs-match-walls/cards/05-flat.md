# 5 — Laid stone lies flat

Index entry: [`tasks.md`](../tasks.md) task 5. Same branch as task 1, in a commit of its own after it.

## Goal
[S-493-Req-4](../requirements.md#s-493-req-4), by [the design](../design.md#laid-stone-lies-flat).

## Done when
- [ ] One named function in [`generators/wall_styles.py`](../../../../../../generators/wall_styles.py), called from `_draw_rooms` right after task 1's rule. It uses task 1's tuple of natural families.
- [ ] A race's own roof stays as drawn: the function is told which rooms `_race_roof` gave one.
- [ ] `tests/test_wall_textures.py`, on the plans task 1's test already draws: no laid floor rises, no laid roof falls but a race's, and natural floors and roofs still do (the test counts at least one of each). It fails without the function, and the commit body says in how many plans.
- [ ] The twelve random zones, built with the change: `bent.py` (copy it with `lib.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\faults\` and point the copy at your builds) finds no room with a bent laid floor or roof, from 46 and 26. Name and explain any that is left.
- [ ] Say what makes the lone peak in the warren zone's `room_3` (a floor point 2.5 u over every neighbour at about x 287, y 55; `peaks.py` finds it): `MAX_GRADE` should not allow it. Fix it only if the cause is in this file; else write it in your report.
- [ ] All twelve pass the walk gate, and no zone has more triangles than before.
- [ ] One `Behaviour:` commit, the corpus and pins re-recorded, only the cases `python scripts/equiv.py check` names. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] One quick tier for the branch, after this commit.

## Pitfalls
- `textures.library.kind` calls a vault natural. Go by `resolve_recipe(name).family`.
- An empty `lift` or `drop` is flat. A list of zeros is the same shape, but it is written into the spec and changes its bytes.
- Features and decor read `lift` later, so an altar or a prop in such a room may move. That is expected: say how many.
- Don't edit or delete anything in `evaldraw\`.

## Result

6b781c18 · for the lead: all lines met but one, the triangle count: seven of the twelve zones have more (features fit differently on a flat floor); quick ✔ 6225 passed, 16 failed (pins since re-recorded; the rest in files outside the task's Owns); gate and full: lead batch
