# 1 — Cut the largest cause of conflict drops

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-422-Req-1](../requirements.md#s-422-req-1). Count the drops after step 416 by cause (stair with no lane, crossing another corridor, a swap for a stand-in, other) over seeds 1-160, raced and unraced; fix the biggest one the way a builder would (for a crossing, a junction where one corridor meets the other, or a route over or under it on another Level; for a stair, a lane found by moving the stair's doors or turning it), and say why the others are left.

## Done when
- [x] Drops by cause before and after, raced and unraced, and link fidelity by race and theme pooled over seeds 1-160 (no fall past the 0.0035 band), in the commit; great halls with three or more links before and after; walk and quality 200/200 on seeds 1-20 and walk 720/720 on 21-80 under heavy.py; goldens and fixtures re-recorded with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 413-416 archives (facing rooms keep a straight corridor; a door move before a U-route; caves take no U-route); never loosen a check or swap a seed without proof.

## Result
✔ 150bf81a · quick ✔ 5551 passed; gate and full: lead batch; batch 0698ed93 gate ✔ 855 passed, full ✔ 7794 passed
