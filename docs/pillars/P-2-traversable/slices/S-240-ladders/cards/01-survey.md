# 1 — Ladder survey

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-240-Req-1](../requirements.md#s-240-req-1). Find the ladders in the stock install (`F:\everquest_rof2`, read only; WLD and EQG: models and placed objects named like ladder, rope, and climbing geometry): count them by zone and era, measure each one's rise, its width and the collision under or beside it (a steep ramp a player walks, an invisible slope, or the model's own faces), and what EQEmu's maps make of it; then write design.md: how a generated ladder would be built (a visual model plus the collision that carries the player), where the layout would choose one over a stair, and what the walk gate must learn to pass it.

## Done when
- [x] `python scripts/ladder_survey.py` over the install, its counts and measurements in the commit; at least three stock ladders read by hand against the survey (named in design.md); design.md written with the build, the choice and the gate change; the survey's test passes.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never write to the install. [docs/LESSONS.md](../../../../../LESSONS.md) has the WLD and EQG notes.

## Result
✔ fe5dc8fd · quick ✔ 4376 passed; gate and full: lead batch; full ✔ 6119 passed (lead batch `2c4d21f8`)
