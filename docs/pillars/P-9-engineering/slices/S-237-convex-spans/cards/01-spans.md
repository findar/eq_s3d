# 1 — Cell spans

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-237-Req-1](../requirements.md#s-237-req-1). For a convex Cell read each row's span from its outer edges once instead of per fan triangle, proving the answers match the fan's (the tolerance scales with edge length), and keep every answer the same.

## Done when
- [x] `check_features` over rough seeds 1-5 profiled alone before and after; step 234's identity checks (32.5 M grid points, 290 verdicts over seeds 1-40) identical; the outline and walk-gate tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 230 and 234's archives have the benches and why the tolerance matters.

## Result
✔ measured, dropped (no code: answers identical, 26.0 to 27.3 ms slower; archive decision 2) · quick ✔ 4373 passed; gate and full: lead batch; full ✔ 6119 passed (lead batch `2c4d21f8`)
