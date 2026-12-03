# 1 — Column count

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-136-Req-1](../requirements.md#s-136-req-1). Find which stairs lost their water column after step 126 (spiral, offset tower, the stairwell test) and restore the share where a column fits, without taking stairs from the spiral share.

## Done when
- [ ] Over step 125's 160 plans: water columns and their feeds at `3206b2a`'s parent, now, and after; spiral share unchanged; every build passes the gate.
- [ ] Goldens recaptured and listed.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 125's archive has the 160-plan sweep.

## Result
