# 3 — Gate climbs

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-308-Req-2](../requirements.md#s-308-req-2). As the design's [What the walk gate must learn](../../S-240-ladders/design.md#what-the-walk-gate-must-learn): `find_climbs` links the floors at a ladder's foot and top both ways, only between different walk components, merged with drops and swims; it links only where a ZON object whose model starts `OBJ_LADDER` stands at the record, covering foot to top, with a body's room at each end.

## Done when
- [x] A ladder build passes the gate; the same build with the ZON object taken out fails it (a test); the gate tests and the ladder tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [Step 240's design](../../S-240-ladders/design.md#what-the-walk-gate-must-learn).

## Result
✔ b01eebcf · quick ✔ 4901 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)
