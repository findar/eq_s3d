# 1 — Ease the ends

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-269-Req-1](../requirements.md#s-269-req-1). Where a plains quad sits right behind a face's end lane, ramp that lane's back down to it (as step 266 ramps the back), keeping the face's front row and the cliff opening where they are.

## Done when
- [x] Outdoor dungeons with a scarp (seeds 1, 3, 7, 15 for human, ogre, giant, dragon): no end lane over 20 u above the quad behind it (a check named in the commit); every cliff opening meets its face; the outdoor dungeon, host terrain and bowl gate tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 266's archive (the 0.80 slope cap).

## Result
✔ 5f9cc2de · quick ✔ 4690 passed; gate and full: lead batch; full ✔ 6478 passed (lead batch `43fb4add`)
