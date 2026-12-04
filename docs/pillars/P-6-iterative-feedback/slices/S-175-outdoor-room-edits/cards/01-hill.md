# 1 — Under the hill

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-175-Req-1](../requirements.md#s-175-req-1). Check which of these still refuse on master (steps 99 and 165 reached outdoor dungeons); for each that does, let it work under the hill (resize within the hill's footprint, the Tunnel and Apron kept), leaving wildernesses refused with a clear message.

## Done when
- [x] Outdoor dungeons at seeds 1-6: each op refused before and after, each refusal left named with why; every edited zone passes the gate; a test that fails on master per op fixed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 85, 93, 99 and 165's archives have the sweeps.

## Result
✔ 3356716b · quick ✔ 4170 passed; gate and full: lead batch; full ✔ 5897 passed (lead batch `08ba3824`)
