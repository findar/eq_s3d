# 1 — Seat

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-162-Req-1](../requirements.md#s-162-req-1). Profile `_seat_intruder` on the 24-room dramatic set and cut its repeated work (cache, prune or vectorise), keeping every layout byte-identical.

## Done when
- [x] The 24-room dramatic set and step 120's 1440-zone sweep timed before and after, alone under the heavy lock; 1440 of 1440 layouts identical (spec hash).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 154 and 158's archives have the sweep and timing scripts.

## Result
✔ 6d59bc27 · 1440 of 1440 identical; sweep 232 -> 189 s · quick ✔ 4157 passed; gate and full: lead batch; full ✔ 5876 passed (lead batch `751c3811`)
