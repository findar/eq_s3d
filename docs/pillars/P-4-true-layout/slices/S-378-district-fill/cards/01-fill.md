# 1 — Fill rooms by District

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-378-Req-1](../requirements.md#s-378-req-1), [S-378-Req-2](../requirements.md#s-378-req-2). Fill each room with its District's colour when the zone has Districts (readable label contrast on every fill), drop the role fill colours there while keeping the role labels, and keep the key's District rows matching the fills; the Districts layer toggle hides the fill back to the plain one. Non-districted maps unchanged.

## Done when
- [ ] Seeds 2003 and 1 (step 375's links) and districted 1-40: every room's fill equals its District's key colour, label contrast at least 4.5:1 on every fill, in the commit; plain seeds 1-40 Maps byte-identical; the mapview tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 375's archive (the key's placement and District rows); step 78's (the District tint).

## Result
✔ 04183bfd · quick ✔ 5180 passed; mapview files in full 716 passed; gate and full: lead batch
