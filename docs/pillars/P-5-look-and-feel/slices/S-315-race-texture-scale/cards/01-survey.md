# 1 — Survey and design

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-315-Req-1](../requirements.md#s-315-req-1). Measure stock (read only, `F:\everquest_rof2`): world units per texture repeat (and per brick or flagstone where a texture's motif can be counted) in giant-built zones (Kael Drakkel, Skyshrine, Velketor's or others the worker finds) against human, dwarf and gnome zones. Then write a design: scale the UV density by the builder race's size, pick a larger-motif texture, or both, and what a breach or a mixed room does.

## Done when
- [x] The survey's table (zones, textures, units per repeat, by builder race) in the commit; the design names the rule and the files to change (the build itself is a later task once `generators/geometry.py` is free).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 31's archive (race scales); `generators/geometry.py` material density.

## Result
✔ bf714cf1 · quick ✔ 4888 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)
