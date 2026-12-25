# 3 — The picks go in

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-496-Req-1](../requirements.md#s-496-req-1) and [S-496-Req-3](../requirements.md#s-496-req-3).

## Done when
- [ ] Four `Behaviour:` commits, one a theme: the picked candidate's `colours_hold = "every zone"`, its `[colours]` and its `[[surfaces]]` rows go into the theme's own file, and only the cases `python scripts/equiv.py check` names are re-recorded. Each body lists them. A case of another theme that moved is a bug.
- [ ] That one line lays the mine's and the warren's zones anew (room sizes, outlines, corridor paths), so their cases differ in more than materials: the body says so. Every open look in [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md) on one of the four themes is pointed at a room or corridor that still shows its case (488.1 names a mine's `corr_2` and `corr_17` at seed 4).
- [ ] A test plans each of the four themes (graph, 16 rooms, seeds 1 to 3) and finds no `dungeon_*` wall or floor, and each wall, floor and roof the picked rows name resolves to its row. It fails on master.
- [ ] `test_new_palettes_only_in_multi_district_zones` in `tests/test_district_purposes.py` pins the old behaviour for these four: it becomes the opposite check. `_NO_ROW` and the row counts in `tests/test_theme_files.py` change too.
- [ ] A test over every theme file: a theme with no `[[surfaces]]` of its own fails, by name.
- [ ] Any new kind of part has its slot in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json): `python -m pytest tests/test_texture_sheet.py -q -n 0`.
- [ ] Each theme's random zone (`python scripts/blind_look.py build --name s496 --themes ...`) passes the walk gate, and its pictures show the new set.
- [ ] `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock; gate and full: lead batch.

## Pitfalls
- Copying the rows alone changes no build: with the old `colours_hold` a one-theme zone never asks for them, and a check that only resolves the row still passes.
- These themes now draw our own generated pictures where they drew the plain dungeon's painted ones. That is settled, not a fault. ([Step 501](../../S-501-painted-default/requirements.md) sees to it that they are ours and not the stock library's.)
- The accepted pack's check says which accepted pictures a theme file's change makes stale: none should be, because no painted picture carries these names.

## Result
