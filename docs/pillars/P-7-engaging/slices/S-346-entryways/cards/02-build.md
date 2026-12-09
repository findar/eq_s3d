# 2 — Build the entryway

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-346-Req-2](../requirements.md#s-346-req-2). Following the design: place the zone-in at the end of a Z or L passage (shares as stock) into the entrance room, sized by the zone's race, routed through `add_corridor`'s Z and L routes; move the safe point (and the zone line, where one is written) to its far end; keep the walk gate and the pacing (the entrance stays depth 0, the passage is not a room).

## Done when
- [x] Graph moderate 12 seeds 1-40 and raced seeds 2001-2010: entryways by shape (counts), every build walk-gated first try as before, the safe point in the passage, in the commit; the layout, geometry and builder tests in full; goldens and records recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 first; step 340 (owns generators/layout.py now) merged first.

## Result
✔ 05b59386 · quick ✔ 5104 passed; gate ✔ 815 passed; full ✔ 7312 passed + 11 re-run alone (lead batch `df5af516`)
