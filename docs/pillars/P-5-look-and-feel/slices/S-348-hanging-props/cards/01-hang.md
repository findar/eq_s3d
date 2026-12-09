# 1 — Hang them right

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-348-Req-1](../requirements.md#s-348-req-1). At cave seed 17 find the crystal cluster in the user's screenshot: which Prop, which slot (a ceiling slot set on a pillar's top, a floor Prop raised, or a ceiling Prop not flipped), and fix the cause: ceiling Props are flipped to point down and set flush to the ceiling face above them, found by a ray up from their spot (a pillar's top is not a ceiling). A stalactite or floor-to-ceiling column (the pinched one in the same shot) is sized or seated so it meets the ceiling over its spot.

## Done when
- [x] Cave, crystal grotto and fortress seeds 1-40: ceiling Props placed, the ones pointing up or with a gap to the ceiling over 1 u before and after (none after), and stalactites and columns with a gap to the ceiling before and after, in the commit; the decor tests in full; records and goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 110 and 106 archives.

## Result
✔ d98b141b, 24dffb3e · quick ✔ 5072 passed; decor files 1097 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
