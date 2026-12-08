# 1 — Face and clear

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-349-Req-1](../requirements.md#s-349-req-1), [S-349-Req-2](../requirements.md#s-349-req-2). At outdoor dungeon seed 2 room_4 (the throne) and fortress seed 2 (chests, chairs in room_0 and room_4) find why they face wrong: a model whose front axis differs from the catalogue's, or a facing rule that points at the wall. Fix the cause, per model where the catalogue is wrong. Keep furniture's footprint off the room's centre spot (its centrepiece or POI box). The acceptance names the rooms (the user asked).

## Done when
- [ ] Decor over dungeon, fortress and outdoor dungeon seeds 1-40: thrones facing their room's entry, wall-backed Props facing the room, and furniture overlapping a centre spot, before and after (all right, none overlapping after), in the commit; the decor tests in full; records and goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 348 first (it owns generators/decor/placement.py now); steps 106 and 109 archives.

## Result

✔ e7fbbcd7 · quick ✔ 5085 passed; gate and full: lead batch
