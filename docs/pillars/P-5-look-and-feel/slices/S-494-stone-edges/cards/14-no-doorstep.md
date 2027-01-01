# 14 — No doorstep of another stone

Index entry: [`tasks.md`](../tasks.md) task 14.

## Goal
[S-494-Req-8](../requirements.md#s-494-req-8), as changed on 2026-12-31: the floor of a doorway is the passage's own floor.

## What there is
Where a built passage's tiles can't run on from the room's, a strip of the door frame's stones lies across the opening ([step 301](../../S-301-door-sill/archive.md#decisions), [task 2](02-threshold.md)), to hide the jump in the joints. The look of 2026-12-31 failed it: nothing at the door explains another stone. Stock zones let the joints jump on the bare line in far the most doors.

## Done when
- [ ] No doorway's floor wears a stone that neither its room's nor its passage's floor wears; the passage's tiles run to the door's line. `tests/test_covered_floors.py` says so, and fails before the change.
- [ ] The sill's code is gone, not switched off: `_lay_door_sills`, `_cut_sill`, `_pave_threshold`, `_head_strip_height`, `sill_ends` and the `SILL_` numbers, with the tests that only test them. Nothing else of the floors changes.
- [ ] `python scripts/equiv.py check`: only builds that had a sill differ, re-recorded in one `Behaviour:` commit, with the pins.
- [ ] Gaps, see-outs and walk fails stay 0 over the twelve themes at seeds 1 to 3.
- [ ] Before and after of the tomb at seed 3, `room_8`'s south door, looked at.

## Pitfalls
- The sill cut the passage's walls and ceiling on its line too; without it they are whole again. That is wanted.
- A change to passages is swept over every body size: run `tests/test_race_sizing.py` with `-m ""`.

## Result

✔ the `Behaviour:` commit trailed `Task: S-494-stone-edges/14` · 161 passed in the three touched test files, 448 in the pin files; 20 of 48 corpus cases moved; gate and full: lead batch
