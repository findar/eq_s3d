# 1 — Build and ship our own door model

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-423-Req-1](../requirements.md#s-423-req-1). First find, from stock data (read only), how an EQG zone's `doors` row names a model packed in its own `.eqg` (stock EQG zones with doors, such as `arena2.eqg`'s `obj_arenadoorrt.mod`, against PEQ's `doors` rows if a dump is on disk, or EQEmu's client code in `F:/emu/code`). Then build a plain low-poly door (a slab of planks or stone, one leaf, a hinge edge at its origin as stock doors open about it) with a procedural texture, pack it, and point every door row at it, sized to the doorway as today (`size` per cent).

## Done when
- [x] The naming rule's proof in the commit; `pytest tests/ -k "door or sql or export"` passes; a lava_forge seed 5 build with `--locks 2` exports an `.eqg` holding the door model and an SQL whose rows name it; the triangle count of the door (under 100).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- No client art in the repo or the export; read only under `F:\emu` and `F:\everquest_rof2`.

## Result
✔ quick ✔ 5564 passed; gate and full: lead batch (door 52 triangles; lava_forge seed 5 rows name OBJ_EQSDOOR_084, packed); batch 0698ed93 gate ✔ 855 passed, full ✔ 7794 passed
