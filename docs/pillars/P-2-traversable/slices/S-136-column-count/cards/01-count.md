# 1 — Column count

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-136-Req-1](../requirements.md#s-136-req-1). Find which stairs lost their water column after step 126 (spiral, offset tower, the stairwell test) and restore the share where a column fits, without taking stairs from the spiral share.

## Done when
- [x] Over step 125's 160 plans: water columns and their feeds at `3206b2a`'s parent, now, and after; spiral share unchanged; every build passes the gate.
- [x] Goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 125's archive has the 160-plan sweep.

## Result
✔ 5858d74e, f3437b08 · columns 77 -> 78 (81 at step 125; step 139's 54 a method slip), spirals unchanged, gate 160/160, no golden moved · quick ✔ 4125 passed; gate and full: lead batch; full ✔ 5835 passed (lead batch `4f5448a0`)
