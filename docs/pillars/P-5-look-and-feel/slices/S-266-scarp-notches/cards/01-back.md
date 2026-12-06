# 1 — Blend the back

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-266-Req-1](../requirements.md#s-266-req-1). Give a quad that joins the scarp at its back the hill's height there (or a smooth blend to it), not the face's frozen top, so the back wanders without notching; the face and its foot stay as step 262 holds them.

## Done when
- [x] Outdoor dungeons with a scarp (seeds 1, 3, 7, 15 for human, ogre, giant, dragon): no dip over 2 u below both neighbours along the scarp's back (a check named in the commit); every cliff opening meets its face; the outdoor dungeon and bowl gate tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 262's archive.

## Result
✔ 9a155a72 · quick ✔ 4673 passed; gate and full: lead batch; full ✔ 6461 passed (lead batch `20684bc1`)
