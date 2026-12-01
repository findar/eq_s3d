# 2 — Depths and drop labels

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-93-Req-2](../requirements.md#s-93-req-2). Recompute `graph_depth` and drop the `drop_return` label of a drop that is gone.

## Done when
- [ ] A test removes a room and finds every depth true and no orphan label.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 also edits `generators/edits.py`: run them in order.

## Result
