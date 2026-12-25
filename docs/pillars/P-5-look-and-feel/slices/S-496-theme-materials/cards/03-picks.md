# 3 — The picks go in

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-496-Req-1](../requirements.md#s-496-req-1) and [S-496-Req-3](../requirements.md#s-496-req-3).

## Done when
- [ ] Four `Behaviour:` commits, one a theme: the picked rows go into the theme's own file, and only the cases `python scripts/equiv.py check` names are re-recorded. Each body lists them. A case of another theme that moved is a bug.
- [ ] A theme's zones use its own set whether it is the only District or one of several.
- [ ] Any new kind of part has its slot in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json): `python -m pytest tests/test_texture_sheet.py -q -n 0`.
- [ ] A test over every theme file: a theme with no `[[surfaces]]` of its own fails, by name.
- [ ] Each theme's random zone (`python scripts/blind_look.py build --name s496 --themes ...`) passes the walk gate, and its pictures show the new set.
- [ ] `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock; gate and full: lead batch.

## Pitfalls
- With the painted pack on, these themes now draw generated pictures where they drew painted plain ones. That is settled, not a fault.
- The accepted pack's check says which accepted pictures a theme file's change makes stale: none should be, because no painted picture carries these names.

## Result
