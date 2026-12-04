# 1 — Separate rooms

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-172-Req-1](../requirements.md#s-172-req-1). Profile `_separate_rooms` on the 24-room dramatic set and vectorise its pairwise gap checks, keeping every layout byte-identical.

## Done when
- [x] The 24-room dramatic set and step 120's 1440-zone sweep timed before and after, alone under the heavy lock; 1440 of 1440 layouts identical (spec hash).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 154, 158, 162 and 168's archives have the sweep and timing scripts.

## Result
✔ ea258c3d · 24-room dramatic 1.35 → 1.27 s per build (`_separate_rooms` 73.0 → 13.9 ms); 1440 of 1440 layouts identical · quick ✔ 4168 passed; gate and full: lead batch; full ✔ 5897 passed (lead batch `08ba3824`)
