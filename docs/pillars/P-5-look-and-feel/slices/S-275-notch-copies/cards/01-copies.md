# 1 — Drop unused copies

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-275-Req-1](../requirements.md#s-275-req-1). After the notch cuts the host, drop every vertex no triangle uses and re-index the faces, so the merged TER has no orphan vertices, as stock has none.

## Done when
- [x] Outdoor dungeon seeds 1-10 (human, giant): no unused vertex in the merged TER (a test; seeds 6 and 5 named); the walk gate reaches what it did; the format gate passes; the outdoor dungeon and entrance tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 271's archive.

## Result
✔ 4e7a8ba9 · quick ✔ 4730 passed (related files in full: 810 passed); gate and full: lead batch; full ✔ 6504 passed (lead batch `621796e9`)
