# 1 — Arc the seep

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-368-Req-1](../requirements.md#s-368-req-1), [S-368-Req-2](../requirements.md#s-368-req-2). At seed 13 corr_6 make the seep's sheet start at the lip and arc out and down into the column's top ring (the user's drawn curve), and stop drawing the swim surface as a visible disc inside the pour (keep the swim region). Cut the pour's and column's faces to what the curve needs (measure stock water features' face counts for a band), stream (seed 17 corr_15, passed) unchanged in shape.

## Done when
- [x] Seeds 13 corr_6 and 17 corr_15 and step 139's 160 plans: visible flat-top faces on a column (none after), the seep's sheet from lip to ring (no gap), and faces per pour and column before and after against stock's, in the commit; the shafts tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 354's archive (`_pour`, `COLUMN_POUR_SEEP`); the swim box needn't match the drawn water (the user at 344).

## Result
✔ 1ae242a3 · quick ✔ 5153 passed; gate ✔ 815 passed; full ✔ 7367 passed (lead batch `95e10a91`)
