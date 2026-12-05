# 1 — Regions move with rooms

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-250-Req-1](../requirements.md#s-250-req-1). When a resize moves or grows a room, move its regions (water, lava, and any other region tied to the room) by the same offset, and where the room grew, keep each region inside the room as its builder would; a region a resize can't carry refuses the resize as any failed edit does.

## Done when
- [x] A water room and a lava forge room resized bigger, smaller and moved (seeds named): each region inside its room after, the gate passes; `tests/test_resize*.py` and the edit tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 246's archive has the lava regions; [docs/LESSONS.md](../../../../../LESSONS.md).

## Result
✔ 6a29dcf4 · quick ✔ 4605 passed; resize, edits and lava tests 356 passed; gate and full: lead batch; full ✔ 6379 passed (lead batch `1df01e3e`)
