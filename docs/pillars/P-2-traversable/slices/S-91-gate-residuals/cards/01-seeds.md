# 1 — The named seeds

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-91-Req-1](../requirements.md#s-91-req-1). Rebuild each named seed on master; for each that still fails, find the cause and fix it there; for each that passes, find the commit that fixed it.

## Done when
- [x] Per seed: passes on master (fixing commit named) or fixed (a test pins it); gate verdicts over the same settings, seeds 1-40, before and after.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 83 and 79 changed the gate and the outline: many may already pass.

## Result
✔ e398c5ec · quick ✔ 4015 passed (merged with master cb4d1443 at 1c8e7f89); gate and full: lead batch; full ✔ 5710 passed (lead batch `8d5d5847`)
