# 1 — Swap in typed rooms

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-380-Req-1](../requirements.md#s-380-req-1). Measure Props per room and light share by typed room (fortress, temple, tomb and every theme with typed rooms, seeds 1-40) on master, then give each typed room that takes the cut the matching non-light Props from its theme (no webs in a shrine unless it is ruined: a forge gets tools and ore, a barracks gear), so its Props per room is back at its kind's level.

## Done when
- [ ] Props per room and light share by typed room before and after, in the commit; the four-salt dungeon bands (step 355's `bandsalt.py`, seeds 0-80) inside at every salt; the decor tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 377's and 355's archives (the swap, the furniture trim, the bands near their edges); step 365's (the brazier cap).

## Result
✔ 4b8103a1 · quick ✔ 5189 passed; decor files 699 passed; gate and full: lead batch; batch 6f36c1cf gate ✔ 855 passed, full ✔ 7465 passed (1 fixed forward in 2a09a427)
