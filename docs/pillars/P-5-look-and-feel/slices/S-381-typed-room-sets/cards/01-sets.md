# 1 — Place the defining set first

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-381-Req-1](../requirements.md#s-381-req-1), [S-381-Req-2](../requirements.md#s-381-req-2). Find why the forge and bunk sets find no spot (order, clearance, the room's free floor), place a typed room's defining set before its filler, and keep the chamber's table trim off a typed room's defining furniture, so the trim still holds for plain chambers.

## Done when
- [ ] Typed rooms with their defining set before and after (lava forge, fortress, every theme with forges, barracks or laboratories, seeds 1-40), and why the misses missed, in the commit; the four-salt dungeon bands (step 355's `bandsalt.py`, seeds 0-80) inside at every salt; the decor tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 380's archive (its measure scripts in `s380/`); step 355's (the furniture trim) and 377's (the swap).

## Result
✔ 310227f6 · quick ✔ 5190 passed; decor files in full 495 passed; gate and full: lead batch
