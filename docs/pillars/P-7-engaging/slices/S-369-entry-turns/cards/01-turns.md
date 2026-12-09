# 1 — Vary the entry route

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-369-Req-1](../requirements.md#s-369-req-1), [S-369-Req-2](../requirements.md#s-369-req-2). Add straight, U and winding (three turns, some at 45 to 60 degrees) routes beside Z and L, drawn at stock's weights (step 346 design, 60-degree column), with leg shares and bend angles drawn too; keep the salted `:entry` rng so no other draw moves, and keep the fallbacks (mirror, other shapes, slide, shorter).

## Done when
- [x] Plain seeds 1-40, raced 2001-2010 and cave 1-40: the shape counts and the distinct turn sequences (none over half), entryways placed (no fewer than before), clearances held, in the commit; the layout, entryway and walk tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 346's archive and design; a turn under 45 degrees reads as straight; corridors route through `routing.corridor_route`.

## Result
✔ 82d81f8f, 25671c80, 7db6b93d, 6b18d754 · quick ✔ 5172 passed; gate and full: lead batch
