# 1 — Dig the ramp

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-304-Req-1](../requirements.md#s-304-req-1). Where a digging race's corridor climbs within one flight, lay it as a dug straight ramp in the race's natural surfaces (as its pit ramps are), subdivided per [LESSONS](../../../../../LESSONS.md) so the agent can climb it, instead of a built stair flight.

## Done when
- [x] Goblin and kobold dungeons and raced graph moderate 12, seeds 1-10 and 2001-2010: every digging race's one-flight climb is a dug ramp (counts before and after in the commit), every ramp at most the agent's grade; the walk gate reaches what it did; the geometry and pit-ramp tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 218's archive; [LESSONS](../../../../../LESSONS.md) (ramps must be subdivided).

## Result
✔ b25f85b6 · quick ✔ 4885 passed; gate and full: lead batch; full ✔ 6695 passed (lead batch `8282fca7`)
