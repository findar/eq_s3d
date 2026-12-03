# 1 — Spiral share

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-131-Req-1](../requirements.md#s-131-req-1). Let the share's draw count the spirals already chosen where a tower overlaps, so the total lands near stock's 7 %.

## Done when
- [x] Step 118's stair sweep (240 builds): spiral share before and after against stock's 7 %; water columns unchanged; every build passes the gate; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 126's archive has the sweep.

## Result
✔ 9a3e065 · quick ✔ 4115 passed; gate and full: lead batch; full ✔ 5829 passed (lead batch `12ebdf8e`)
