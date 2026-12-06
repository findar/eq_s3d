# 1 — Draw points by place

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-267-Req-1](../requirements.md#s-267-req-1). Draw the World's points from the zone's seed and each place (a cell or tile), reading only the terrain near each, so re-deriving them after a local height edit moves only the points near it; keep the point counts and spread each zone draws today within sampling error.

## Done when
- [x] Wilderness seed 224: points re-derived after one hill raised; every point more than one cell (150 u) from it unchanged (a test); per-zone point counts over seeds 1-200 within 2 standard errors of today's; the Site, points and wilderness tests in full; goldens and recordings recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 261's archive.

## Result
✔ 869e368b, 4d05e171, ffe29645 · quick ✔ 4673 passed; the 17 dependent test files in full 593 passed; gate and full: lead batch; full ✔ 6461 passed (lead batch `20684bc1`)
