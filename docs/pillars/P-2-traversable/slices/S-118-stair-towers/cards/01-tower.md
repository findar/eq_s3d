# 1 — Stair towers

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-118-Req-1](../requirements.md#s-118-req-1), [S-118-Req-2](../requirements.md#s-118-req-2). Fold a stair of more than two flights into a tower: each flight turns back over the lane below at a landing at least one lane deep, headroom over every tread at least the corridor's; share risers out so each stays at stock's 2 u where the cap allows. Keep step 117's 2 H flight cap. The walk gate already reads stacked floors with headroom (step 83); check the map's layer labels (step 102) read a tower.

## Done when
- [x] Over seeds 1-40 of dungeon, temple and fortress at moderate and dramatic: stairwell depth, turns a stair, risers a flight and riser height before and after; every build passes the gate.
- [x] Cave seed 2 at winding 2 keeps its stair room_2 to room_5, and `test_winding_two_strays_clearly_more_than_one` passes with it (say the stray numbers); ogre loops still in band.
- [x] Goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 117's archive has the stair sweep script and the renders; the user's words are in [P-2-38](../../../OPEN.md#p-2-38).

## Result
✔ 3747dcfc, 5f5c5f36, a8026d8e, 0b2bddad, de074968, de7c88a3 · quick ✔ 4081 passed; gate and full: lead batch (winding share check: archive follow-up); full ✔ 5806 passed (lead batch `352436d0`)
