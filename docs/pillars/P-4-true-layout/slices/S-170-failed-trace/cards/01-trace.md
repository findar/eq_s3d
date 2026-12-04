# 1 — Layers without a trace

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-170-Req-1](../requirements.md#s-170-req-1). Check whether a failed trace still drops the layers on master (steps 152 and 155 drew labels on the failed-trace map); if so, draw every layer the schematic can give without the outline.

## Done when
- [x] A forced trace failure: the layers drawn before and after named; a test that fails on master (or the item shown already fixed, with the commit that did it).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 31's archive has the item; step 152's tests force a failed trace.

## Result
✔ stale, fixed by step 45 `6c88f33f` + `59e5c997` (failed trace: no layers before; every layer but `eq` after, with the note), pinned by `test_a_failed_trace_keeps_the_layers_and_says_so` · quick ✔ 4159 passed; gate and full: lead batch; full ✔ 5885 passed (lead batch `2f9e8aea`)
