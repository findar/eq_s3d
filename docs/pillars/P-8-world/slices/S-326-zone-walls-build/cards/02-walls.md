# 2 — Build the walls

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-326-Req-2](../requirements.md#s-326-req-2). Build the design's shell: a `vista` edge type beside `mountain`, `river`, `zoneline`; wall faces (sides, lid, floor) in one hidden solid material, ground uncut under them; the river's `APV` box retired for a wall; a zone line's `ATP` box as a gate 20 to 70 u in front of its wall. The material is one constant (`Boundary.fx`, the design's first candidate) so the client check (task 5) can swap it.

## Done when
- [x] Wilderness seeds 31337, 224 and 7 (with a river): the walls' length, height and where they stand, the play area's share of the ground (stock's median 76%), in the commit; the walk gate reaches every zone line and nothing past a wall; the wilderness, bowl and rof2check tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 first (the gate must see the walls); step 12's archive (zone lines).

## Result
✔ 910d56a6 · quick ✔ 4944 passed (1 failing on master too); gate and full ✔ 7166 passed (lead batch `c6a48746`)
