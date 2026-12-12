# 1 — The climax at the deep end

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-432-Req-1](../requirements.md#s-432-req-1). Design proposal 1. Measure before and after: climax depth over the deepest room, per layout (graph, classic, warren) and race, over seeds 1-160.

## Done when
- [ ] Climax depth over deepest, before and after, in the commit body; every zone's climax is the deepest room or one link short (a test over seeds 1-40); walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`; gating solvable; `record_rooms --check` clean.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 430 owns the conflict pass in `generators/layout.py` and `generators/routing.py`; keep to the climax pick and merge often. Layouts are suggestions: pacing roles never alter geometry beyond what the room graph already does.

## Result
