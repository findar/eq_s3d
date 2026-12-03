# 1 — Cache the judge

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-154-Req-1](../requirements.md#s-154-req-1). Profile the judge on step 149's slow layouts, then cache or skip the stair re-plans it repeats (keyed on what they read), so every layout is byte-identical.

## Done when
- [ ] The 24-room dramatic layout and step 120's 1440-zone sweep timed before and after, alone under the heavy lock; every layout identical (the count named).
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 149's archive names the cost; step 150's sweep scripts time it.

## Result
