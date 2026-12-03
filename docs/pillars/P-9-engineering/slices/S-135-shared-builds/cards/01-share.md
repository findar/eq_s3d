# 1 — Measure and share

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-135-Req-1](../requirements.md#s-135-req-1). Log every zone build in one full run by what decides its output (plan or spec, seed, options) and its wall time; count the repeats and what they cost, per file. Move the costliest repeats onto the shared cache (`shared_results`) or a session fixture, keeping each test's assertions and its own seed; a test that mutates a build takes a copy.

## Done when
- [x] The report before and after, in the commit message: builds, distinct builds, repeat seconds, top files.
- [x] The full run's wall time before and after (alone, under the heavy lock); the same tests pass, none newly skipped.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 28's archive has the 2 % measure; [LESSONS](../../../../../LESSONS.md) has the quick-tier note.

## Result
✔ c31e08a, f6849cc · repeats 360 of 2510 calls, 701 of 7485 build s (2.6 % of worker time); nothing moved; full 2258 s logged, 1846 s off, 5829 passed · quick ✔ 4120 passed; gate and full: lead batch; full ✔ 5832 passed (lead batch `b4342a7c`)
