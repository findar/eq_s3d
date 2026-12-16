# 1 — Pillared rooms stand taller

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-436-Req-1](../requirements.md#s-436-req-1). Find where a room's ceiling height is set and where its pillars are chosen; give a room with any pillar a taller ceiling (a set lift in the rules, chosen from stock pillared rooms where the survey has them), keeping each race's height band. Goblin warren seed 1 room_8 is the user's case.

## Done when
- [x] A test over seeds 1-40 (several races and themes) finds every pillared room taller than its race's plain rooms of its size, before and after in the commit body; goblin warren seed 1 room_8 measured before and after; walk and quality 200/200 on seeds 1-20 under `scripts/heavy.py`; `record_rooms --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch), AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 432 owns `generators/layout_engine.py`, `generators/quality.py` and `rules/topology/`; don't edit them.

## Result
✔ 1a1b3062, aa120a4a, cbfd0e0b · pillared rooms under their median plain peer 447 -> 0 (611), room_8 15.0 -> 21.2 u, walk and quality 200/200, record_rooms re-recorded (7); quick ✔ 5742 passed; gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
