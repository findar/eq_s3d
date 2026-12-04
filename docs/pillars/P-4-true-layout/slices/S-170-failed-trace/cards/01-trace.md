# 1 — Layers without a trace

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-170-Req-1](../requirements.md#s-170-req-1). Check whether a failed trace still drops the layers on master (steps 152 and 155 drew labels on the failed-trace map); if so, draw every layer the schematic can give without the outline.

## Done when
- [ ] A forced trace failure: the layers drawn before and after named; a test that fails on master (or the item shown already fixed, with the commit that did it).
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 31's archive has the item; step 152's tests force a failed trace.

## Result
