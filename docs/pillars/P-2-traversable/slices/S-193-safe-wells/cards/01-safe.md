# 1 — Safe drops

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-193-Req-1](../requirements.md#s-193-req-1). Find the height a RoF2 player falls without damage (the client or EQEmu source, cited), and let a well be open only where its drop stays under it for the corridor's race, railed or walled otherwise; keep the shares near stock's.

## Done when
- [x] The fall height named with its source; step 178's 240-build sweep: the deepest open-well drop by race before and after, the shares after; every build passes the gate; a test.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 178's archive has the sweep.

## Result
✔ fc5cb5ac · quick ✔ 4214 passed; gate and full: lead batch; full ✔ 5961 passed (lead batch `749ff71e`)
