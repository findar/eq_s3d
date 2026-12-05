# 1 — Oval and width

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-239-Req-1](../requirements.md#s-239-req-1). Stretch each pit along a seeded axis (an aspect a little off round, drawn per pit), and let the path's width wander along the climb between a floor that a big race still fits and the width it has now, drawn smoothly from the zone's seed; keep the risers, the rubble lip and the headroom the gate asks. Name the bands and why in the commit.

## Done when
- [x] Seed 2033's goblin climbs and a goblin warren dungeon, seed 3, built before and after: each pit's aspect and its path's narrowest and widest width named, none under the floor a big race needs; step 231's 540-zone pit sweep 0 failures under heavy; `tests/test_pit_ramps.py` in full; same seed, same pit.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 218's archive has the pit's shape, lip and headroom, and step 231's the sweep.

## Result
✔ c6d1066a · sweep 540/540, 742 pits laid; test_pit_ramps 38 passed; quick ✔ 4375 passed; gate and full: lead batch; full ✔ 6119 passed (lead batch `2c4d21f8`)
