# 1 — Ladder model and test zone

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-242-Req-1](../requirements.md#s-242-req-1). Build step 240's ladder model (design.md "How we'd build one": `obj_ladder_<race>.mod`, two rails and rungs at the race's scale, the invisible slab, the lean, textured from the zone's own recipe or library, no client art), and a script that writes a small test zone (a flat room with a ledge and a hatch at about 20 u and 40 u, a ladder at each, one with the slab and one without, upright and leaning) as an `.eqg` plus the SQL the local server needs, into `output/` only.

## Done when
- [x] `python scripts/ladder_test_zone.py` writes the zone and its SQL under `output/`; our ZON and model readers read the ladders back (names start `OBJ_LADDER`, length foot to top, the slab's material); the new tests pass; nothing written to `F:\everquest_rof2` or `F:\emu\server`.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 240's design.md has the stock measurements; [docs/LESSONS.md](../../../../../LESSONS.md) has ZON version 1 and the `#loc` lift.

## Result
✔ 3835dd88 · quick ✔ 4390 passed; gate and full: lead batch; full ✔ 6131 passed (lead batch `4cdcfc57`)
