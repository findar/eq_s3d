# Archive — S-490 True trackers

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `e6f65a8c` | [`scripts/task_status.py`](../../../../../scripts/task_status.py) says READY only of what a worker can start, and `--check` refuses a row in flight under finished steps |
| 2 | `6c871944`, `25b40eb6` | Every row in flight settled against the code: 31 fixed, 4 overtaken, 7 still there |
| 3 | `9dc8f8c7` | A test holds the trackers at no problem |

Merged in `4628bcfb`.

## Decisions

1. Opening (2026-12-25): the tool gets stricter before the rows are cleaned, so the check itself says which rows are left.
2. Task 1: `Depends: step <n>` needs that step to have a `tasks.md`; step 421 has none, so its wait is written `Waits:`. `Waits on:` reads as `Waits:`, on human tasks too.
3. Task 2: 31 of the 42 rows were fixed, 4 overtaken and 7 still there, each read against the code by a checker and written in its row. The four of steps 426 and 427 are built but stay in flight: each step has a fix and a look left.
4. Task 2: what is still there is `open` where a player would see it or a priority asks for it (beds in a barracks, the great hall as a hub), `parked (low value)` where it is tuning toward stock, and `parked (someday)` for a room's shape by race, which no priority covers.
5. Task 2: ten more rows were built but still listed: P-1-8, P-1-54, P-1-55, P-2-34, P-2-35, P-2-36, P-6-7, P-7-38, P-7-170 and P-7-176.

## Follow-ups

## Notes

- The zone work of 17 and 18 December under the numbers 452 and 453 (ossuary walls, doorway frames) has no slice; step 487 reworked the walls since.
- [`GOALS.md`](../../../../../GOALS.md#priority-4)'s Priority 4 names P-3-1, which closed on 2026-12-24. The file is the owner's.
- Steps 408, 419, 421 and 437 closed on the owner's word on 2026-12-25; the check has found no problem since, and `test_repo_tables_are_current` holds it there.
