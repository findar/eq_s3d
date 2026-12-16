# 1 — Clover, dog bone and T proportions

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-433-Req-1](../requirements.md#s-433-req-1), [S-433-Req-2](../requirements.md#s-433-req-2), [S-433-Req-3](../requirements.md#s-433-req-3). Measure each shape as built (the room's floor outline, after wander and finish): a clover's leaf area outside its core, a bone's waist over its narrower end, a T's stem width over bar length. Rough wander must not blur the shape away: hold the pinches. Make each rule a check in the template loader or a test over seeds, so a shape that doesn't read fails. Keep doors and walk working.

## Done when
- [x] Over seeds 1-160 (nine races and the twelve unraced themes, 12 rooms, moderate), every built clover, bone and T meets its rule (a test), before and after in the commit body; the seeds in [step 402's acceptance](../../S-402-new-shapes/tasks.md) rebuilt and measured; walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`; `record_rooms --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch), AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Keep low poly. Step 432 owns `generators/layout_engine.py`, `generators/quality.py` and `rules/topology/`; don't edit them.

## Result
✔ e6830988 · quick ✔ 5619 passed; gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
