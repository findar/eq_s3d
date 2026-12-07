# Archive — S-315 Race texture scale

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Survey of texel density by builder race and a design: `texture_scale = max(1, (H/6)^0.75)` and larger-motif textures from 1.4x human height; built in [step 327](../S-327-race-scale-build/tasks.md) | `bf714cf1`, `a2c306b4` |

## Decisions

1. **Race texture scale is step 315** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Both: UV density by builder race and larger-motif picks** (task 1, [design](design.md#the-rule)): stock big builders' bricks
   are about 2.7x a human's (courses 8.1 u against 3.0 u) and they get there by stretching (wall repeat 50-85 u against 27 u)
   and by 2-brick-wide textures. `texture_scale(race) = max(1, (H / 6) ** 0.75)` (giant 2.65, dragon 2.56) on every
   room-graph material's density; at `race_scale` 1.4 and up the library takes the pack's big variant. Scale-1 races unchanged.
3. **A room is its builder's, a corridor its digger's** (task 1): rooms scale by `room_race`, corridors by `corridor_race`;
   the scale changes at the door with a hard cut and no sill. `generators/geometry.py` needs no change.

## Follow-ups

1. **Library mode's motif is 3-11x finer than stock's for every race** (task 1): the pack's 64 px tile repeats 4 times per
   texture repeat, so courses run 0.27-1.0 u against stock's 3.0 u. A motif-anchored density would fix it but changes every
   library build's look; needs the user's eye ([design](design.md#follow-ups)).
2. **Outdoor Sites by race** (task 1): `sites.FEATURE_U` could take the same race scale; not measured.
