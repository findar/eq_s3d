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

✔ `d38be2eb` · no breach 272 -> 241 of 2354 pairs; gate on 1440 zones, no failure master lacks; quick ✔ 4100 passed; gate and full: lead batch; full ✔ 5822 passed (lead batch `cbbec24e`)
