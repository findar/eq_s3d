# 1 — Count what is laid

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-299-Req-1](../requirements.md#s-299-req-1). Find, for the 38 pairs, which later stage lays the links the count misses, and either let the count see it (when the seat choice would change for the better) or record that the gap is harmless (a seat already chosen right).

## Done when
- [x] Raced graph moderate 12 and 16, seeds 2001-2030: the pairs where count < links, by cause (in the commit), each cause either counted or shown harmless; breaches no fewer than 148; the walk gate reaches what it did; the layout tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 295's archive.

## Result
✔ 1d00194c · quick ✔ 4865 passed; layout test files in full 2148 passed; gate and full: lead batch; full ✔ 6674 passed (lead batch `90db38d5`)
