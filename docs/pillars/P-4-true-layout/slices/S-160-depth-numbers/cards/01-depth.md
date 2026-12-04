# 1 — Depth numbers apart

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-160-Req-1](../requirements.md#s-160-req-1). Let a depth number move inside its room (or join its room's label block) where its centre is taken, and restate the frame property as 'inside its own room' rather than 'at its centre'.

## Done when
- [x] Step 155's sweep: depth-number overlaps before and after (0 after, or each one left named with why); the property still fails on a number placed outside its room; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 155's archive has the sweep scripts.

## Result
✔ 68193298 · quick ✔ 4156 passed; gate and full: lead batch. Depth-number overlaps 806 to 0 (over stairs 581 to 0, drops 41 to 0); no goldens changed.; full ✔ 5874 passed (lead batch `095e9248`)
