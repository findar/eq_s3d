# 2 — TER readers and the Prop check

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-56-Req-2](../requirements.md#s-56-req-2). Move each per-object TER reader to `TerFile.column` (step 52's arrays).
Let the gate's Prop check reuse the cut check's verdict for the decor Props of an outdoor dungeon and check only
what's new (its vegetation and Sites), or make `check_room_props` cheap enough that twice doesn't matter.

## Done when
- [x] Each reader gives the same result as before on stock and built TERs (a test per reader, or one shared).
- [x] Over step 49's 38 decor builds: `.eqg` and gate verdicts identical; outdoor dungeons' build + gate time back
      to the no-cut base or better (paired timing under the heavy lock, in the commit).
- [x] Quick tier; `-m gate` alone; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never reintroduce a per-vertex Python loop ([LESSONS](../../../../../LESSONS.md), "Performance").

## Result
✔ afeeee9 · 4808 passed
