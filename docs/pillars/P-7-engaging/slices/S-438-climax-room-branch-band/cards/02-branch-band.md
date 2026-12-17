# 2 — Branching inside its band

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-438-Req-2](../requirements.md#s-438-req-2). Classic fortress 16 rooms seed 6 builds 0.5 dead ends against its 0.45 band, 30 rooms seeds 6 and 25 build 0.43 against 0.4, plain 22 seed 25 0.455 against 0.45. Judge the share on the zone as built: measure what the later passes add, or check the built zone against its band and fork less.

## Done when
- [x] Over seeds 1-40 for classic fortress 16 and 30, plain 22 and temple 16, and graph fortress, warren and temple: zero `branching` zones outside a band (before and after in the commit body), dead ends still up against as drawn (`tests/test_branching.py`); quick tier under `scripts/heavy.py`.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch; gate ✔ 855, full ✔ 8158 at 9387f897, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 owns the climax passes; keep to the fork.

## Result
✔ 07ba1afa · quick ✔ 5816 passed (6 golden failures also on master 98203c65); gate ✔ 855, full ✔ 8158 passed at 9387f897 (lead batch; one seed re-pinned with proof)
