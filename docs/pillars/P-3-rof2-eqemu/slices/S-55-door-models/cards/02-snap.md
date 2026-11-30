# 2 — Doors pick a model that fits

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-55-Req-1](../requirements.md#s-55-req-1). Each door picks the catalogue model closest to its doorway's size for the
zone's theme, and is scaled or placed to fill it. `BBDOOR1` stays the fallback.

## Done when
- [x] A test checks every door row over the export sample uses a catalogue model that fits its opening.
- [x] The `.eqg` is unchanged but for the packed door models (doors are SQL rows, not mesh): every archive entry
      except the door models is byte-identical (mesh, TER, ZON objects, textures), and a build with no doors is
      byte-identical in full; the per-entry comparison in the commit (the lead, 2026-11-30, approving option A: a build
      packs one model per door model its rows name). Quick tier; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Doors are runtime records, never baked into the mesh ([LESSONS](../../../../../LESSONS.md), settled calls).

## Result
✔ a1de4a8 · every theme picks its own door on the 40-dungeon sample; full suite 4780 passed
