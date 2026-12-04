# 1 — Find real cuts

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-166-Req-1](../requirements.md#s-166-req-1). Sweep more zone types, sizes and decor densities for a Prop that cuts a floor; pin any found as a fixture that the stacked or Group move must clear; if none is found over a named sweep, record that as the result.

## Done when
- [x] The sweep's size and the cuts found (or none) named; any fixture fails with the moves turned off and passes with them on.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 121's archive has the cut checks.

## Result
✔ 78ff6798 · 1362 builds, 4 real cuts (all lone floor Props), no stacked or Group cut, no fixture · quick ✔ 4157 passed; gate and full: lead batch; full ✔ 5876 passed (lead batch `751c3811`)
