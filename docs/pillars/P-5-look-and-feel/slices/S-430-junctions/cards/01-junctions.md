# 1 — Junctions where links cross

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-430-Req-1](../requirements.md#s-430-req-1), [S-430-Req-2](../requirements.md#s-430-req-2). Measure first: of the 47 crossing drops over seeds 1-160, how many cross at a floor height within a step (those become junctions; the rest stay dropped and are counted). Build the joint where the corridors meet: cut both corridors' walls out of the crossing square and floor it once. If a straight crossing and a T need different code, land the cross first. If it outgrows M, stop and say how to split it.

## Done when
- [x] Conflict drops over seeds 1-160 (nine races at home theme and the twelve unraced themes, 12 rooms, moderate) before and after, and how many junctions built (a test that one known seed builds its junction and walks every arm); walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`; gating still solvable; fidelity in band; `record_rooms --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Same-axis pairs need a Z route ([`docs/LESSONS.md`](../../../../../../docs/LESSONS.md), "Geometry / fields"). Keep low poly. Step 429 owns the roof parts of `generators/geometry.py` and `generators/outline.py`; keep to the corridor code.

## Result
✔ b3d8eab8 · quick ✔ 5603 passed; gate and full: lead batch; batch gate ✔ 855 passed (`727298d0`), full ✔ 7847 passed (`97fdeee4`)
