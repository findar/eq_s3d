# 1 — The summary

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-183-Req-1](../requirements.md#s-183-req-1). Make the whole-sweep summary read builds the sweep's own tests made, or build its pieces spread over workers, so it never builds the sweep alone.

## Done when
- [x] `tests/test_shafts.py` alone with `-n auto` timed before and after (three runs); the same assertions; the build log (`EQ_S3D_BUILD_LOG`) counted before and after.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 144's archive has the split.

## Result
✔ a653c8ca · file alone 139 → 106 s; quick ✔ 4180 passed; gate and full: lead batch; full ✔ 5912 passed (lead batch `b33cb97f`)
