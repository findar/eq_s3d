# 1 — Survey stock entryways

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-346-Req-1](../requirements.md#s-346-req-1). Read stock dungeons (read only, `F:\everquest_rof2`): Befallen, Guk (upper), Sol A, Unrest, Mistmoore, Najena, Crushbone, Kedge Keep, Permafrost, Runnyeye, Cazic-Thule, Lower Guk, Kael, Howling Stones, Chardok and EQG ones; from each zone's safe point (EQEmu's `zone` table in `F:\emu\server` read only, or the client's zone point) walk the mesh to the first room (the first space much wider than the passage) and record the passage's turns, legs, width, height and length, and what is at the zone-in end (a door, a gate, a dead end with the zone line). Write the design: the shapes and their shares, the size bands per race, and how our layout should place one.

## Done when
- [x] A table per zone in the design and the commit (shape, legs, width, length, turns), shares of Z, L, straight and other; the survey script's test.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never write to `F:\everquest_rof2` or `F:\emu\server`.

## Result
✔ 215bc76a · quick ✔ 5080 passed; gate ✔ 815 passed; full ✔ 7312 passed + 11 re-run alone (lead batch `df5af516`)
