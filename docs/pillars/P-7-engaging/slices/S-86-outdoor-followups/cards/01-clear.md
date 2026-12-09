# 1 — Approach clear

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-86-Req-1](../requirements.md#s-86-req-1). Measure each race's widest Apron against `APPROACH_CLEAR` and size it per race if any reaches past.

## Done when
- [x] Apron reach per race in the commit; a test that each fits; plans where nothing reached past byte-identical (count).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 75018bc5 · quick ✔ 3910 passed; full ✔ 5666 passed (lead batch `6755bb7b`)
