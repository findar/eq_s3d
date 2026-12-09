# 1 — Depths

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-99-Req-1](../requirements.md#s-99-req-1). Find why the saved depth disagrees with the halls on unedited zones and fix it at the writer.

## Done when
- [x] Depth matches a BFS over the halls on 30 of 30 unedited zones and after `add_room`.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 4f274b2a · 30 of 30 zones and 30 of 30 after `add_room` (master: 8 and 8 disagree) · quick ✔ 4021 passed; full ✔ 5732 passed (lead batch `a205053b`)
