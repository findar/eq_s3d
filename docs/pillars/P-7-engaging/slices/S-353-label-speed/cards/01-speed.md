# 1 — Fast labels

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-353-Req-1](../requirements.md#s-353-req-1). Profile raced 2001-2010 and plain 1-40 builds by stage (before), find every stage step 346 slowed, and make the label search vectorised or coarse-to-fine (no per-pixel Python loop, LESSONS "Performance"); labels land where they did or as well (no overlap, inside their District).

## Done when
- [x] Summed build time by stage, before and after (in the commit), the 2003 label search under 1 s; every label's spot and overlap check before and after; the mapview tests in full; goldens recaptured with what moved named (none expected).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 346's archive; LESSONS "Performance".

## Result
✔ 12f7777d · District label search raced 2001-2010 33.1 → 0.7 s (2003 6.83 → 0.10 s), 50 Maps byte-identical, mapview files 715 passed · quick ✔ 5134 passed; gate ✔ 815 passed; full ✔ 7333 passed (lead batch `2db70742`)
