# 1 — Survey and design

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-324-Req-1](../requirements.md#s-324-req-1). Read the Karanas (north, south, east) and other outdoor zones with zone lines (Qeynos Hills, Commonlands, Butcherblock; read only, `F:\everquest_rof2`): the collidable faces nobody sees (invisible or untextured material, or a passable flag off), where they stand against the zone lines and the map edge, how tall, and what the player meets (a wall, a gap at the line itself). Then write a design: when our zones would use invisible walls (at the edge, beside a zone line, across a cliff top) and what the walk gate and the map must learn.

## Done when
- [x] The survey's table (zones, invisible faces, where, heights) in the commit; the design names when to use them and the files a build would change.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 12's archive (zone lines).

## Result
✔ 60baa7c2 · quick ✔ 4888 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)
