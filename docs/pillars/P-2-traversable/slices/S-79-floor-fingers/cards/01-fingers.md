# 1 — Outline fingers

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-79-Req-1](../requirements.md#s-79-req-1). Drop or fill fingers under `LINK_MIN` when the outline grows, including the four step 39 found.

## Done when
- [x] Over rough rooms seeds 1-20, no dead-end finger under 4 u wide (count before and after); walkable floor area within 1% per room; the gate passes over the same seeds.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Moves every rough zone's bytes: re-record goldens only after showing the diff is the fingers.

## Result
✔ ab4f5cc3 · quick ✔ 3870 passed; gate and full: lead batch
