# 1 — Loops under the hill

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-180-Req-1](../requirements.md#s-180-req-1). Check on master which seeds still refuse; for each, find why (no pair within reach, one floor only), and let the loop join two floors where a hall can climb at a walkable grade inside the hill; name the refusals left.

## Done when
- [x] 5- and 8-room outdoor dungeons at seeds 1-6: `more loops` refused before and after, each refusal left named with why; every edited zone passes the gate; a test that fails on master.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 93, 99 and 175's archives have the sweeps.

## Result
✔ 74ee8b24 · quick ✔ 4180 passed; gate and full: lead batch; full ✔ 5912 passed (lead batch `b33cb97f`)
