# 1 — Trees

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-176-Req-1](../requirements.md#s-176-req-1). Profile a dense huge wilderness, then crop the coverage arrays to each object's box, build `_near_by_object`'s lists once, and vectorise `_place`'s per-tree work, keeping every placement identical.

## Done when
- [ ] Dense huge wildernesses at seeds 1-5 timed before and after (profiled); every placement identical over step 127's sweep (the count named).
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 127's archive has the profile.

## Result
