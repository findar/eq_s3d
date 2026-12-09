# 2 — Resize and loops under a hill

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-99-Req-2](../requirements.md#s-99-req-2). Let resize work under a hill within the Envelope; find why more loops is refused on small hills and fix the cause or say why it must refuse.

## Done when
- [x] Counts over seeds 1-6 of a 5-room hill and 8-room hill, before and after; every edited zone passes the gate.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 0cd8c959 · resize 0 -> 283 of 312 applied, 24 of 24 gate; more loops 7 of 12 (refusal kept: decision 4), 7 of 7 gate · quick ✔ 4021 passed; full ✔ 5732 passed (lead batch `a205053b`)
