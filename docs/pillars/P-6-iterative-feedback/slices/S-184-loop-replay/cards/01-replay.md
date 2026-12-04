# 1 — Replay the join

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-184-Req-1](../requirements.md#s-184-req-1). Record the joined pair on the op (a `join` pair) so `REPLAYED` carries it, and re-cut the join after a replan where both rooms are still there, or name why not.

## Done when
- [ ] Step 180's five joined zones: a later rebuild and "flatter" keep the loop before and after; every edited zone passes the gate; a test that fails on master.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 180's archive has the sweep.

## Result
