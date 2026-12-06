# 1 — Seams to the door

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-290-Req-1](../requirements.md#s-290-req-1). Find why a bridge corridor through a third room, and a framed stair corridor, change wall texture away from a door line (s2001 corr_7, s2005 corr_1, s2008 corr_8, s2006 corr_6), and move the change to the door line as step 249 does for a seam corridor's floor.

## Done when
- [x] District plan seeds 2001-2010: every wall seam within 1 u of its door (step 286's measure, the four named), the `_mixed` sweep still clean; the walk gate reaches what it did; the transition and geometry tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 286's archive; step 249's archive.

## Result

✔ b06d514d, 70d24d34 · district seams 216/224 on (worst 178.2 u) to 222/222 (worst 0.73 u); quick ✔ 4851 passed; related files ✔ 1863 + 419 passed; goldens none moved (344 passed); gate and full: lead batch; full ✔ 6665 passed (lead batch `375f5ffe`)
