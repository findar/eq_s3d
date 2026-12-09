# 1 — Light the way in

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-363-Req-1](../requirements.md#s-363-req-1), [S-363-Req-2](../requirements.md#s-363-req-2). Measure stock's lights near zone-in safe points (count, radius, height, colour) and the share of stock rooms with no light; add an entryway light from those numbers, and a fill light in a room whose props no light reaches (cave seed 17 room_4), kept within stock's density.

## Done when
- [x] Stock's zone-in lights and unlit-room share measured (in the commit); entryways with a light, and rooms with props out of every light's radius, before and after, over raced 2001-2010, plain 1-40 and cave 1-40; the builder and ZON tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 346's archive (the entryway), step 357's (the dark spindle); never write a light into collision.

## Result
✔ f3b09cbb · quick ✔ 5152 passed; the 96 builder-importing and golden test files in full ✔ (3018: 12 failed on 8 goldens, recaptured, then pass); record_rooms and record_worlds --check same; gate and full: lead batch
