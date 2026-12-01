# 2 — Loading when hidden

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-77-Req-2](../requirements.md#s-77-req-2). Find what the start-up waits on before `/api/zone_types` (an animation frame, likely) and stop it blocking the fetches.

## Done when
- [ ] The cause in the commit; a test with animation frames held back still fetches the zone types.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 also edits `web/src/main.ts`: run them in order.

## Result
