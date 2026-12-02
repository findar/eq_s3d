# 1 — Open and reroll

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-92-Req-1](../requirements.md#s-92-req-1). Load stock models once per server (at start or first use, shared across builds), and let a reroll that arrives before the warm ends judge the floor itself rather than wait.

## Done when
- [x] First open, first reroll at once, and reroll after the warm, before and after in the commit; the verdicts the same.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 1cdcd137 · quick ✔ 3976 passed; gate and full: lead batch; full ✔ 5710 passed (lead batch `8d5d5847`)
