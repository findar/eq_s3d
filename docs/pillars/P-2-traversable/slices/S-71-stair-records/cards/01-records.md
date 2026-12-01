# 1 — Connector records

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-71-Req-1](../requirements.md#s-71-req-1). Record each connector's kind, flight count and landings from the corridor spec; label it by kind on the map.

## Done when
- [x] Over dungeon seeds 1-40, every spiral and water column is recorded as such (counts in the commit); a switchback's flights and landings match its spec.
- [x] `.eqg` files byte-identical (only the Sidecar and map change).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 0538ced · quick ✔ 3835 passed; gate and full: lead batch; full ✔ 5226 passed (lead batch `e1e05dd6`)
