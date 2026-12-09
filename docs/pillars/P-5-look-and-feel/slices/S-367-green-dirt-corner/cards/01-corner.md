# 1 — Fade the corner

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-367-Req-1](../requirements.md#s-367-req-1). At seed 31337 (size small) find the user's corner (pebbled dirt, green grass, dry grass beside) and why step 358's measure missed it (a pair it didn't count, a quad laid plain, the pebble texture a separate layer); fix the cause and make the measure catch it, at size small and default, seeds 31337 and 224 and 1-20.

## Done when
- [x] Hard natural-to-natural edges by ground pair (the pebbled dirt counted as dirt), before and after, at seeds 31337 and 224 (small and default) and 1-20 small, in the commit (dirt/grass none after); the ground blend and wilderness tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 358 and 352 archives (the three-ground quads, the two-layer corner fade).

## Result
✔ 4c36a578, 29dcf1f6 · quick ✔ 5157 passed; gate ✔ 815 passed; full ✔ 7367 passed (lead batch `95e10a91`)
