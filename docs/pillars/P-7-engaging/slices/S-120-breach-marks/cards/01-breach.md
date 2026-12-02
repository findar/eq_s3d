# 1 — A breach survives

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-120-Req-1](../requirements.md#s-120-req-1). Find why Dramatic Levels and `_resolve_conflicts` leave seed 2024's intrusion with no breach and fix the cause (a breach planned after the Levels settle, or one the conflict pass keeps).

## Done when
- [x] Over intrusion zones (graph and classic, three verticalities, 12/16/24 rooms, seeds 2000-2039), intrusions with no breach before and after; every changed build passes the gate; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result

✗ `52fcdf65` reverted by the lead: kept breaches built a 67.6 H goblin link (classic 16, seed 2097), failing `test_goblin_links_keep_goblin_lengths`; reopened.
