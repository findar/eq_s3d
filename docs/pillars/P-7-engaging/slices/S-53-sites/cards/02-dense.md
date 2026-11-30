# 2 — Dense gathers more

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-53-Req-3](../requirements.md#s-53-req-3). Find why Dense gathers less than Normal
([step 13 decision 11](../../S-13-site-sockets/archive.md#decisions)) and fix the cause, not the counts.

## Done when
- [ ] Over seeds 1-20, Dense places at least as many of each purpose as Normal (table in the commit); a test pins it.
- [ ] Quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 79c10c6 · 4782 passed (full) · no shortfall on master or now: Dense >= Normal in every purpose, seeds 1-20 summed (table in the commit) · not looked at in 3D: task 5
