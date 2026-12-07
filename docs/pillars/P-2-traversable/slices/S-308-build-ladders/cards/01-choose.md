# 1 — Choose ladders

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-308-Req-1](../requirements.md#s-308-req-1). As [step 240's design](../../S-240-ladders/design.md#where-the-layout-would-choose-one) says, and as `generators/shafts.py` chooses water columns: a planned stair rising 14-45 u becomes a ladder at stock's share (52 of 606, from its own salted rng `:ladders`), never for a giant or a dragon, never the only way to a climax room or a lock's room. Until the in-client check ([P-2-101](../../../OPEN.md#p-2-101)) shows the RoF2 client climbs our model, a ladder is also never the only way to ANY room (it rides a link with another way round); record that as a Decision. Record each ladder (corridor, foot, top, facing, lean, model name) in the ZoneSpec and the sidecar.

## Done when
- [x] Raced graph moderate 12 and 16, seeds 2001-2010, and dungeon seeds 1-10: how many ladders, their rises and races, and that every room keeps a way in without one (counts in the commit); a test of the choice and its never-the-only-way rule.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [Step 240's design](../../S-240-ladders/design.md); `generators/shafts.py` (the same pattern).

## Result
✔ 6b0f43bc · quick ✔ 4901 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)
