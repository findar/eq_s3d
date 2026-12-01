# 1 — Stage from a spec

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-69-Req-1](../requirements.md#s-69-req-1). Let `stage.py` take a spec file as well as a seed, and point the staged chain test at the pinned cutting spec.

## Done when
- [x] The staged chain test drops the Prop the pinned build drops; every other room-tools test unchanged.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 1f14ce60 · quick ✔ 3834 passed; gate and full: lead batch; full ✔ 5226 passed (lead batch `e1e05dd6`)
