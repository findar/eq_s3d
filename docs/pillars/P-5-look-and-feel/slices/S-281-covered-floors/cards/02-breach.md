# 2 — Breach bands

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-281-Req-1](../requirements.md#s-281-req-1). Where a dug race's breach (a cave, warren or burrow link) enters a built host room, the host's floor faces within one to two tiles of the breach's door take the covered material (step 278's design: a band about 29 u deep at the door, whole tiles on the tile grid); a breach between two built rooms stays hard.

## Done when
- [x] Raced graph moderate 12 and 16, seeds 2001-2010: every breach from a dug race into a built room has its band (counts in the commit), no band elsewhere, every band within 2 tiles of its door; the walk gate reaches what it did; the layout, intrusion and texture tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 278's design (follow-up 2); step 120's breach marks.

## Result
✔ ef5d11b0 · quick ✔ 4785 passed; gate and full: lead batch; full ✔ 6561 passed (lead batch `f69282ff`)
