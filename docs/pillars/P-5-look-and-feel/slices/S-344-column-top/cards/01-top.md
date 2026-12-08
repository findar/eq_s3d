# 1 — Round the top

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-344-Req-1](../requirements.md#s-344-req-1). At seed 17 corr_15 find every square the user can see from the upper floor: the column's top section, the water-line surface, the seep or stream's sheet, the swim region drawn in the preview. Round the top (the stream pours over a curved lip into the fall; the water line inside the shaft is a round pool, not a square slab), and stop drawing anything square over it. The swim region stays a box (EQ regions are boxes) but is never drawn.

## Done when
- [x] Seed 17 corr_15 and the step 139 sweep's 76 columns: square corners visible at the top before and after (none after), in the commit; screenshots from the upper floor before and after with the built-in browser on your own ports (not 8000, 5173, 8010, 5180); the walk gate reaches what it did; the shafts tests in full; the frontend builds; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 335's archive.

## Result
✔ f8e3ed9a · quick ✔ 5071 passed; gate and full: lead batch
