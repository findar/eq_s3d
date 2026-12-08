# 2 — Fade from the door

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-338-Req-2](../requirements.md#s-338-req-2). At seed 2005 room_3: the debris edge and the corridor's dirt meeting the tiles. Fade them with a per-vertex or mask blend from the door (heavy) out to nothing, the edge ragged and off the tile grid; the hard cut stays where no spill is ([blend by material](../../../../../LESSONS.md#design-calls-already-settled-dont-relitigate)).

## Done when
- [ ] Seed 2005 and raced seeds 2001-2010: per ruin door, the edge length that is a hard cut before and after; the covered and texture tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 first (shared files); step 319's archive.

## Result
✔ 7e76e486 · quick ✔ 5054 passed; gate and full: lead batch
