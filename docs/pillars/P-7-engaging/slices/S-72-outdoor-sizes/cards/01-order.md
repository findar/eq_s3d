# 1 — Zone size order

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-72-Req-1](../requirements.md#s-72-req-1). Make zone size grow with the host's room count at every Size, without reopening step 42's or step 66's gaps.

## Done when
- [x] A test over every host and Size finds zone size never shrinking as rooms grow; step 42's and 66's tests unchanged.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 3f7675f · quick ✔ 3836 passed; full ✔ 5226 passed (lead batch `e1e05dd6`)
