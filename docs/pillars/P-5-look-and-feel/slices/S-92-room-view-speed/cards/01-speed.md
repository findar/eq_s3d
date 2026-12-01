# 1 — Open and reroll

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-92-Req-1](../requirements.md#s-92-req-1). Load stock models once per server (at start or first use, shared across builds), and let a reroll that arrives before the warm ends judge the floor itself rather than wait.

## Done when
- [ ] First open, first reroll at once, and reroll after the warm, before and after in the commit; the verdicts the same.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
