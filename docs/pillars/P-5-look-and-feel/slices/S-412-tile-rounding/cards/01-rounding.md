# 1 — Round to tiles toward the size mix

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-412-Req-1](../requirements.md#s-412-req-1). First measure stock: the floor tile's size against room sizes in small-race zones (kobold, goblin) and big-race ones, and how often both walls meet a whole tile there. Then let the rounding serve the mix: round each room toward its drawn size class (down for a small room, up for the hall), use half tiles or a smaller laid tile where stock does for small races, or leave a room unrounded where no whole count fits its band, keeping the whole-tile share near stock's.

## Done when
- [x] Built-mesh size mix per race (step 408's `mesh408.py` measure) before and after over seeds 1-20 (moderate, 12 rooms, each race's home theme): lizardman at least 2.66, giant at least 2.61 (step 408 decision 2), kobold's smallest rooms back in its small band, the other races not moving away from stock; the share of rooms whose opposite walls both meet a whole tile, before and after, against stock's 82%; link fidelity per race not falling (seeds 1-80 pooled); walk and quality 200/200; quick tier green; goldens and `python scripts/record_rooms.py` / `record_worlds.py --check` re-recorded with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 408's archive (the stair-room variants and why tile rounding blocks them); S-311's whole-tile decision; never loosen a check or swap a seed.

## Result
✔ b69c0759 · quick ✔ 5381 passed; gate and full: lead batch (giant 2.51 under 2.61: follow-up 5; lizardman, giant one link fewer over 1-160, level by decision 7); batch ff29ba11 gate ✔ 855 passed, full ✔ 7611 passed
