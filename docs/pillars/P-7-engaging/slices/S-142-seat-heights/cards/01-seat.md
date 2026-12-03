# 1 — Seat on heights

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-142-Req-1](../requirements.md#s-142-req-1). Count a seat's reach with the test the breach pass uses after heights (or re-seat once heights are known), so a seated intruder keeps its breaches.

## Done when
- [x] Step 120's 1440-zone sweep: pairs with no breach before and after, raced and race-less; every changed build passes the gate (no failure master doesn't have); goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 133's archive has the sweep scripts; step 140 edits the stairwell box's size in `generators/layout.py`: stay out of it.

## Result
✔ `095429a9` · quick ✔ 4124 passed; gate and full: lead batch; full ✔ 5835 passed (lead batch `4f5448a0`)
