# 1 — Headroom

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-83-Req-1](../requirements.md#s-83-req-1). Check a player's height clear over each standable face, as Transitions already do.

## Done when
- [x] A test with a low slab over a floor finds it unstandable; gate verdicts over dungeon, cave and outdoor seeds 1-40 before and after in the commit (any changed verdict explained by its root cause, not loosened).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 83 task 2 also edits `analyzer/traverse.py`: run them in order.

## Result
✔ b146f3bf, 28760753, e6bea6db · quick ✔ 3910 passed; gate and full: lead batch; full ✔ 5666 passed (lead batch `6755bb7b`)
