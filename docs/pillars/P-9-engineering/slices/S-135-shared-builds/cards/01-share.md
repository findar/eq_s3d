# 1 — Measure and share

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-135-Req-1](../requirements.md#s-135-req-1). Log every zone build in one full run by what decides its output (plan or spec, seed, options) and its wall time; count the repeats and what they cost, per file. Move the costliest repeats onto the shared cache (`shared_results`) or a session fixture, keeping each test's assertions and its own seed; a test that mutates a build takes a copy.

## Done when
- [ ] The report before and after, in the commit message: builds, distinct builds, repeat seconds, top files.
- [ ] The full run's wall time before and after (alone, under the heavy lock); the same tests pass, none newly skipped.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 28's archive has the 2 % measure; [LESSONS](../../../../../LESSONS.md) has the quick-tier note.

## Result
