# 1 — Intruder style on the link

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-389-Req-1](../requirements.md#s-389-req-1), [S-389-Req-2](../requirements.md#s-389-req-2). Find where a corridor's style (material set, frame, shape) is chosen and make a cross-race link take the smaller race's, as its size does. Then find what the strip at seed 2009 room_1 is (which link, which side, why) from the build, and clear it, or name its cause in the commit if it is a separate fix.

## Done when
- [x] Cross-race links over step 355's sweep that take the larger race's style, before and after (none after), in the commit; seed 2002 corr_8 and seed 2009 room_1's links named with their style; the strip's cause named and cleared or filed; the touched modules' tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 331's, 350's and 355's archives (the giant strip); [`docs/LESSONS.md`](../../../../../LESSONS.md).

## Result
✔ 0f42cd56 · quick ✔ 5228 passed; transitions-importing files and test_texel_density, test_traverse_directed in full ✔ 321 passed; record_rooms and record_worlds --check same; gate and full: lead batch; batch 6f36c1cf gate ✔ 855 passed, full ✔ 7465 passed (1 fixed forward in 2a09a427)
