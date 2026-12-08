# 1 — Covered floors back

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-338-Req-1](../requirements.md#s-338-req-1). Find why seed 2031 lost its covered floor (bisect master from step 316's `faff271a`: a later step, such as 317's per-tile floors, 327's race scale or 331's bands, may have dropped it, or the seed no longer plans an abandoned temple); restore it and pin it with a test on a real build.

## Done when
- [ ] Seed 2031: rooms, corridors and stairs with a covered floor before and after (the commit that dropped it named), raced seeds 2001-2040 counts; the covered tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 281, 316, 317 and 327 archives.

## Result
✔ 7e76e486 · quick ✔ 5054 passed; gate and full: lead batch
