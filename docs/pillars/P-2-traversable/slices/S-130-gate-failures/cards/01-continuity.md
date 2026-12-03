# 1 — Intrusion continuity

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-130-Req-1](../requirements.md#s-130-req-1). Build each of P-2-46's three zones on master, find why corridor continuity fails, and fix the cause.

## Done when
- [x] Each seed's failing corridor and its cause in the commit message; each passes the gate after; a regression test per seed; step 120's 1440-zone gate sweep has no failure master doesn't have.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 120's archive has the sweep scripts.

## Result
✔ c538b7f2 · quick ✔ 4117 passed; gate and full: lead batch; full ✔ 5829 passed (lead batch `12ebdf8e`)
