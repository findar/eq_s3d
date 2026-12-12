# 2 — Dais rooms get their dais

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-427-Req-2](../requirements.md#s-427-req-2). Find why 1629 of 4270 drawn dais rooms end bare (step 426's archive follow-up 2): type the room to a kind whose recipe has a dais line, or place the dais where the recipe's spot fails, or give the room back its drawn size; root cause first.

## Done when
- [x] Bare dais rooms before and after over seeds 1-160 (after: under 5%), in the commit; walk 200/200 and 720/720; fidelity in band.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 7abc2df2, 2d51c3f0 · quick ✔ 5591 passed; gate and full: lead batch; bare dais rooms 1629/4270 (38.1%) to 195/4510 (4.3%); walk 200/200 and 720/720; fidelity in band; batch d5f6d439 gate ✔ 855 passed (6 re-run alone after an overlap's MemoryError), full ✔ 7821 passed with the floor-seam re-pin `e44811d1` fixed forward
