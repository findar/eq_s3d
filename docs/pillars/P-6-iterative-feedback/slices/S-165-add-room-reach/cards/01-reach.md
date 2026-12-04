# 1 — Bent and sloped halls

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-165-Req-1](../requirements.md#s-165-req-1). Let `add_room` try a bent (L or Z) hall and a ramped hall where the straight flat one is blocked, routed and checked as the layout's own corridors are; and check which of P-6-1's ops still answer "not yet supported".

## Done when
- [x] Step 85's 36-add sweep: refused adds before and after, each refusal left named with why; every new zone passes the gate; P-6-1's ops listed as supported or not.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 85's archive has the sweep.

## Result
✔ 7629821f · quick ✔ 4159 passed; gate and full: lead batch; full ✔ 5876 passed (lead batch `751c3811`)
