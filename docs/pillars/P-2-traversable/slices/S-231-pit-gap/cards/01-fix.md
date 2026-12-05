# 1 — Find and fix

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-231-Req-1](../requirements.md#s-231-req-1). Bisect master from step 218's merge (`f4372746`) to now for seed 2016's `corr_0: gap`, name the commit and why it opens the gap, and fix it at the root (the pit's flush end, its laps, or what changed its rise), keeping that commit's own gain.

## Done when
- [x] The breaking commit named; seed 2016 moderate and dramatic pass the gate; step 218's 540-zone sweep with 0 failures; a test on the case; the pit ramp tests and the breaking commit's own tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 218's archive has the sweep and the pit's design; step 228's archive the failing zone.

## Result
✔ 6e885bc6 · broke at d0fb637b (step 226 `_own_storeys`: a stair reroute the conflict pass made was dropped); seed 2016 moderate and dramatic pass; step 218's sweep 540 zones 0 fail (master 2); pit ramp and intrusion tests 66 passed · quick ✔ 4368 passed; gate and full: lead batch; full ✔ 6109 passed (lead batch `4606bc31`)
