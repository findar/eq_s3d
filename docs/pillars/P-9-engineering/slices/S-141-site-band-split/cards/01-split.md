# 1 — Split the sweep

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-141-Req-1](../requirements.md#s-141-req-1). Split the test per zone or chunk (as step 28 split other long sweeps) so xdist spreads its builds, keeping its builds on `shared_results` and every band and count it asserts; the aggregate check, if any, reads the shared results.

## Done when
- [x] The test's longest piece and the full run's wall time before and after, alone under the heavy lock; the same zones built and the same bands asserted (collected count before and after named).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 28's archive has the per-case split; step 135's build log (`EQ_S3D_BUILD_LOG`) shows the builds.

## Result
✔ b3a6b90d · band test 1077.6 s -> under 72.5 s (builds 63 -> 0 zones), full 1749.6 -> 1784.9 s, 5842 collected both · quick ✔ 4124 passed; gate and full: lead batch; full ✔ 5835 passed (lead batch `4f5448a0`)
