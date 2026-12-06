# 1 — Fold unused vertices

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-283-Req-1](../requirements.md#s-283-req-1). Fold an unused grid vertex into one of its copies and drop every other unused vertex, as step 275's `_drop_unused` does for the outdoor dungeon's merged TER (reuse it if it fits), keeping what the grid's (i, j) indexing needs.

## Done when
- [x] Wilderness seeds 224 and 31337 (with and without a zone line): no unused vertex (a test); the walk gate reaches what it did; the format gate passes; the wilderness, TER and ground blend tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 275's archive.

## Result
✔ 48788c06, cf84c691 · quick ✔ 4776 passed; related files in full 1101 passed; gate and full: lead batch; full ✔ 6561 passed (lead batch `f69282ff`)
