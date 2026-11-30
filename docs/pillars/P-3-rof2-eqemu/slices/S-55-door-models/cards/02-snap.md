# 2 — Doors pick a model that fits

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-55-Req-1](../requirements.md#s-55-req-1). Each door picks the catalogue model closest to its doorway's size for the
zone's theme, and is scaled or placed to fill it. `BBDOOR1` stays the fallback.

## Done when
- [ ] A test checks every door row over the export sample uses a catalogue model that fits its opening.
- [ ] The `.eqg` is unchanged (doors are SQL rows, not mesh); quick tier; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Doors are runtime records, never baked into the mesh ([LESSONS](../../../../../LESSONS.md), settled calls).

## Result
