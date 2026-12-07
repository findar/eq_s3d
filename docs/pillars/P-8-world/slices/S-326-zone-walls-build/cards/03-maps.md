# 3 — Maps and sidecar

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-326-Req-3](../requirements.md#s-326-req-3). The map outlines the play area inside the walls, not the terrain's edge, with the zone line drawn at its wall; the sidecar's `invisible_walls` become polylines with heights.

## Done when
- [x] The same seeds: the map's outline inside the walls (a test), each zone line at its wall; the sidecar's walls match the mesh's; the map and export tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 2 first.

## Result
✔ b111916b · quick ✔ 4944 passed (1 failing on master too); gate and full ✔ 7166 passed (lead batch `c6a48746`)
