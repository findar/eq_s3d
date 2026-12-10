# 1 — Keep doors off corners

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-391-Req-1](../requirements.md#s-391-req-1). Measure how far stock's doors sit from their room's corners (a share of the wall, and in H), then move a door's place on its wall so it keeps at least that clearance, for every race and layout, without breaking the corridor routing's straight, Z and L cases or the breach seats. Keep the walk gate green.

## Done when
- [x] Doors within the corner clearance before and after (raced seeds 2001-2010 and 2009 dramatic, and a plain sweep), stock's clearance and how it was measured, in the commit; seed 2009 room_1's north and east holes named with their new place; `python -m pytest tests/ -q -m "not slow and not gate"` and the layout, routing and intrusion tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [`docs/LESSONS.md`](../../../../../LESSONS.md) "Same-axis room pairs need a Z-route"; step 389's archive and its `corner389.py` in the scratchpad.

## Result
✔ 0676e67a, 396c0b04 · quick ✔ 5236 passed; gate and full: lead batch; batch 6f36c1cf gate ✔ 855 passed, full ✔ 7465 passed (1 fixed forward in 2a09a427)
