# 1 — Seams to the door

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-290-Req-1](../requirements.md#s-290-req-1). Find why a bridge corridor through a third room, and a framed stair corridor, change wall texture away from a door line (s2001 corr_7, s2005 corr_1, s2008 corr_8, s2006 corr_6), and move the change to the door line as step 249 does for a seam corridor's floor.

## Done when
- [ ] District plan seeds 2001-2010: every wall seam within 1 u of its door (step 286's measure, the four named), the `_mixed` sweep still clean; the walk gate reaches what it did; the transition and geometry tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 286's archive; step 249's archive.

## Result
