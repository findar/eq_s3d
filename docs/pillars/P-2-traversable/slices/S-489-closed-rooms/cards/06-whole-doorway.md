# 6 — A doorway is never half walled up

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-489-Req-6](../requirements.md#s-489-req-6). The cause is traced and the fix proven in memory: [`design.md`](../design.md#a-doorway-half-walled-up).

## Done when
- [x] In `_snap_to_doors` ([`generators/outline.py`](../../../../../../generators/outline.py)), a side that lies within `SNAP` of a door's end on its axis is not moved, by a door, the Core or an earlier Throat. The docstring says why, in one sentence.
- [x] In `_wall_notches` in the same file, where neither corner of a notch's mouth lies on more of the slots' sides than the other, the corner that lies on the most sides of `keep_still` is kept (`_pinhole_target` again, with `keep_still`). The docstring says why, in one sentence.
- [x] A test in `tests/test_outline.py`, failing on the old code: two doors in facing walls whose ends are 0.0138 u apart keep each its own ends, through `_snap_to_doors`. `test_a_throat_side_a_hair_off_a_doors_end_lies_on_it` passes unchanged.
- [x] A test in `tests/test_outline.py` or `tests/test_closed.py`, on the plan alone (no mesh): every edge of a room's wall that lies in a doorway lies in it whole, to 0.01 u, so the wall builder opens it. It draws three dungeons (`--layout graph`): `mine_delve`, 20 rooms, `flat`, seed 1765348383, which fails on the old code for `room_1`; `sunken_ruin`, 16 rooms, `moderate`, seed 5, `room_1`, and `cave`, the same, seed 22, `room_4`, which fail until the notch keeps the door's end. The check is in `F:\Dev Projects\eq_s3d-scratch\leadcheck\seeout\swapped.py` (`blocked`).
- [x] Both dungeons, built with `main.py generate --zone-type dungeon --layout graph` and judged as [task 2](02-doorways.md) judges its zones: they pass the walk gate, with no gap and no place that sees out. The other is `--dungeon-theme ice_keep --rooms 16 --size medium --decor none --pack painted_all --seed 1168188658`, which the walk gate refuses today.
- [x] One `Behaviour:` commit; the corpus cases and pins it moves are re-recorded in it and listed. `python scripts/check_commits.py master..HEAD` is clean.
- [x] Quick tier under the lock. Gate and full: lead batch.

## Pitfalls
- The slots come first, as today: a notch at a Bridge's slot keeps the slot's corner, or the ceiling's hole no longer meets it.
- Two lines 0.01 to 0.02 u apart now stay in such a room, and a hairline Cell may lie between them. If the walk gate finds an open seam there, stop and say so: the answer is to weld the two lines in the wall builder, not to move a doorway off its passage.
- Don't widen the wall builder's 0.01 u instead: it is in a held file, and the doorway's frame would still stand 0.014 u off its passage.

## Result
✔ 168bcd33 · quick ✔ 6384 passed, 7 xfailed; gate and full: lead batch. Both dungeons walk, with no gap and no place that sees out.
