# 1 — Scale by race

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-327-Req-1](../requirements.md#s-327-req-1). Build the S-315 design's "Files a build changes": `texture_scale(race)`, materials named by the room's race, densities multiplied by the race scale, a breach corridor scaled to its digger, and the library's big variants at scale 1.4 and up.

## Done when
- [x] Raced seed 2002 (fortress:giant, warren:goblin): a giant District's density is the theme's x 2.65 and its picks the big variants, the goblin breach goblin-scaled (a test); the race scale per District over raced graph moderate 12, seeds 2001-2010, in the commit; the semantics, builder and texture tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [S-315 design](../../S-315-race-texture-scale/design.md); the follow-up that the pack's bricks are 3-11x finer than stock's.

## Result
✔ 3e462f8e, 5033789b · quick ✔ 4993 passed; transition_rules and related files in full 575 passed; gate and full ✔ 7223 passed (lead batch `7956c972`)
