# 1 — One call for every room

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-244-Req-1](../requirements.md#s-244-req-1). Read every feature room's grid points in one batched call (stacked arrays, an index per room), keeping every answer the same; if it gives no real gain, record the measurement and land nothing.

## Done when
- [x] `check_features` over rough seeds 1-5 profiled alone before and after; step 234's identity checks (32.5 M grid points, 290 verdicts over seeds 1-40) identical; the outline and walk-gate tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 230, 234 and 237's archives have the benches; run step 237's from Git Bash.

## Result
✔ measured, no code landed (grid read 26.0 to 25.7 ms, check_features within noise; answers identical) · quick ✔ 4378 passed; gate and full: lead batch; full ✔ 6131 passed (lead batch `4cdcfc57`)
