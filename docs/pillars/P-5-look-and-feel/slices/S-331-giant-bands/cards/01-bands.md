# 1 — Bands and ceilings

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-331-Req-1](../requirements.md#s-331-req-1), [S-331-Req-2](../requirements.md#s-331-req-2). A covered band in a big race's room: half tiles or a band of its own grid, inside `BAND_RANGE`, still ending on a tile line ([blend by material](../../../../../LESSONS.md#design-calls-already-settled-dont-relitigate)); a District ceiling takes its District's race scale.

## Done when
- [x] Raced seeds 2001-2010 (fortress:giant, warren:goblin): every giant room's band depth before and after (all inside the range after), each giant District's ceiling density (x2.65 after), in the commit; the covered and texel tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 327's archive; step 292's archive (room floor grid).

## Result
✔ b14bf9e9 · quick ✔ 5041 passed; covered/semantics files in full 2222 passed; goldens unchanged; gate and full: lead batch
