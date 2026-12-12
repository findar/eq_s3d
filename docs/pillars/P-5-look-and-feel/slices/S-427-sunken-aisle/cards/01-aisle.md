# 1 — The sunken aisle form

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-427-Req-1](../requirements.md#s-427-req-1). A new raised-sides form (say `at = "aisle"`): the room's floor stays at its level along a central strip joining its doors, and both long sides rise as raised floor (the dais's rise) with steps or a ramp onto them. Doors at the ends of the strip; a room whose doors don't line up takes no aisle. Give it to the hall kinds where a processional reads right (throne room, temple nave, great hall in built themes).

## Done when
- [x] Over seeds 1-160 (nine races at home theme, 12 rooms, moderate): how many aisles are drawn and in which kinds; walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`; fidelity in the noise band; `record_rooms --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- A raised side is walked over as the gate reads raised floor (step 415's dais fix): keep its top half a unit over the outline's lift.

## Result
✔ 7abc2df2, 2d51c3f0 · quick ✔ 5591 passed; gate and full: lead batch; 177 aisles over seeds 1-160 (throne 135, barracks 36, ritual chamber 6); walk and quality 200/200, walk 720/720; fidelity in band; record_rooms --check clean; batch d5f6d439 gate ✔ 855 passed (6 re-run alone after an overlap's MemoryError), full ✔ 7821 passed with the floor-seam re-pin `e44811d1` fixed forward
