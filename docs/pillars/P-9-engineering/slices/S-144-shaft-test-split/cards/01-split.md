# 1 — Split the shaft sweep

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-144-Req-1](../requirements.md#s-144-req-1). Parametrize the sweep per zone type, room count and lock count (8 pieces, seeds 1-20 each) so xdist spreads it; keep every assertion, and keep the at-least-10-shafts check over the whole sweep (shared results or a summary piece).

## Done when
- [ ] The test's longest piece and the full run's wall time before and after, alone under the heavy lock; the same plans and assertions (collected count before and after named).
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 141's archive has the `spread` marker; step 135's build log shows the builds.

## Result
