# 1 — Seat intruders

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-179-Req-1](../requirements.md#s-179-req-1). Profile `_seat_intruder` on the 24-room dramatic set (time it alone too, not only under the profiler: step 172 found the profiler overstates small loops), and cache or vectorise its repeated work, keeping every layout byte-identical.

## Done when
- [x] The 24-room dramatic set and step 120's 1440-zone sweep timed before and after, alone under the heavy lock; 1440 of 1440 layouts identical (spec hash).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 162 and 172's archives have the timing and sweep scripts.

## Result
✔ 77f8f109 · `_seat_intruder` 165 -> 51 ms a 24-room dramatic build, sweep 166.9 -> 145.8 s, 1440 of 1440 identical · quick ✔ 4180 passed; gate and full: lead batch; full ✔ 5912 passed (lead batch `b33cb97f`)
