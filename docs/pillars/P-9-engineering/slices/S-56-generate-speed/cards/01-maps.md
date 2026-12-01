# 1 — Map files faster

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-56-Req-1](../requirements.md#s-56-req-1). Profile `_write_map_artifacts` on decor-off builds (a 12- and a 30-room
dungeon, an outdoor dungeon, a wilderness) and remove its biggest costs: no per-cell Python loops, no work done twice.

## Done when
- [x] Map files byte-identical before and after on those builds (say how compared).
- [x] Map-writing time and its share of generate, before and after, in the commit (median of several runs).
- [x] Quick tier; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- `tests/reference_mapview.py` (Property 14) is frozen.

## Result
✔ 55786d8 · 4809 passed
