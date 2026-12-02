# 2 — Thorough failures

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-95-Req-2](../requirements.md#s-95-req-2). Run each P-2-8 case on master; for each that still fails, fix the cause; pin each seed as an `@example`.

## Done when
- [x] Per case: passes on master (fixing commit named) or fixed; the named tests pass on the thorough profile.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ ab43b14d · quick ✔ 3976 passed; gate and full: lead batch; full ✔ 5710 passed (lead batch `8d5d5847`)
