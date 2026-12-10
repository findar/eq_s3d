# 1 — Halls at stock's length

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-393-Req-1](../requirements.md#s-393-req-1). Find what sets the gap between linked rooms (separation, the embed's spacing, the gate's bounds) and why a giant pair's hall runs 16 H. Bring hall lengths in H to stock's spread (step 390's `F:\Dev Projects\eq_s3d-scratch\s390\` scripts measure both), keeping room sizes, loops, the walk gate and the quality gate's bands. Rooms opening straight into each other is NOT in scope (an open question to the user).

## Done when
- [ ] Hall length in H (median, 90th percentile, longest) by race and theme, ours before and after and stock's, in the commit; seed 2009 dramatic corr_0 and corr_3 named with their new lengths; the quality metrics before and after; the layout, topology and intrusion tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 390's design and scripts; [`docs/LESSONS.md`](../../../../../LESSONS.md) on elevation and grade (a shorter hall climbs steeper).

## Result

✔ ee39ed04, f1c06173 · quick ✔ 5239 passed; gate and full: lead batch; batch 443b160f gate ✔ 855 passed, full ✔ 7470 passed (1 golden recaptured in 8f89960a)
