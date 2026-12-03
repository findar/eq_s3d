# 2 — Stair headroom in the gate

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-131-Req-2](../requirements.md#s-131-req-2). Ask a stair for a corridor's full headroom over each tread, walked either way.

## Done when
- [x] The 240-build sweep and step 120's 1440 zones: verdicts before and after; any build that now fails named with its cause (fixed in the builder, not the gate).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 0f73ee5, 4ef3646 · quick ✔ 4115 passed; gate and full: lead batch; full ✔ 5829 passed (lead batch `12ebdf8e`)
