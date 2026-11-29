# 1 — The scarp stands at the dungeon's reach

Index entry: [`tasks.md`](../tasks.md) task 1. [S-36-Req-1](../requirements.md#s-36-req-1), [S-36-Req-4](../requirements.md#s-36-req-4). Open item [P-7-40](../../../OPEN.md#p-7-40).

## Goal
A cliff opening's Tunnel is as short as a Mouth's: the scarp is placed where the dungeon laid toward its way in can reach it.

## Finding (step 35 task 13, master `d0b3939`)
- Cliff-opening Tunnels over the 380 u bar: dragon 12 seed 1 (492 u), dragon 30 seed 15 (1081 u), giant 30 seed 15 (1124 u).
- The scarp sits 150-320 u past the host footprint's edge, and a round footprint stops the side rooms short of it.
- Scripts: `C:\Users\andre\AppData\Local\Temp\claude\7af22c7d9e6a9b7d\2791b50c-1094-440a-81c8-af54bb1532a0\scratchpad\t13\measure.py` (copy, don't edit).

## Done when
- [ ] The scarp's face sits at the host footprint's reach (the area layer decides it from the host it already sized; the dungeon still never reshapes the area). Tunnel run measured at human, giant, dragon x 5, 12, 30 rooms, seeds 1-20: 0 over 380 u, cliff openings and Mouths both; before/after table in the commit body.
- [ ] The scarp still appears on about 1 in 3 hosts; the Spawn stays on open ground; the cliff band never strands ground (step 35 task 15's guard).
- [ ] Byte changes only for hosts with a scarp; outdoor golden regenerated and reviewed.
- [ ] Quick tier; `-m gate` and the full suite alone at close (heavy runs one at a time).

## Pitfalls
- The area comes first: move the scarp, not the dungeon (the working order: area map, then dungeon).
- Don't loosen the bar or swap seeds.

## Result
✘ open: 5b65e39, d957ba1 · 4664 passed (gate 750) · over the bar 5 -> 3, the three not from the scarp's placement (dragon 30 s15, giant 30 s15, giant 12 s17)
