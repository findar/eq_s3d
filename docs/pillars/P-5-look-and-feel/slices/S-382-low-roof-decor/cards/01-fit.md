# 1 — Fit floor Props under low roofs

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-382-Req-1](../requirements.md#s-382-req-1), [S-382-Req-2](../requirements.md#s-382-req-2). Apply step 366's 75% cap to every floor Prop (shrink to no smaller than stock's p10 scale, else skip or pick a smaller model), give the boss a lower backdrop where its stalagmite won't fit, and fix `room_context.py`'s corridor docstring (P-5-244).

## Done when
- [x] Floor Props over 75% of their spot's height (cave, mine and every theme, Normal and Dense, seeds 1-40) before and after (none after), and boss backdrops dropped before and after, in the commit; the four-salt dungeon bands (step 355's `bandsalt.py`, seeds 0-80) inside at every salt; the decor tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 366's archive (the cap, the p10 floor, its measure scripts in `s366/`); the user's rules: low poly, stalactites hang under 75%.

## Result
✔ cf8dcb04 · quick ✔ 5192 passed; gate and full: lead batch; batch 6f36c1cf gate ✔ 855 passed, full ✔ 7465 passed (1 fixed forward in 2a09a427)
