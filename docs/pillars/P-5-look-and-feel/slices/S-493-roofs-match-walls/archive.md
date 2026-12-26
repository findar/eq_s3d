# Archive — S-493 Roofs and floors match their walls

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `acbedc15` | A room walled in rock, earth or ice has a roof of the same stone, not a brick vault |
| 5 | `6b781c18` | Laid stone lies flat: of twelve random dungeons 46 rooms had a bent laid floor and 26 a bent laid roof, and none has now |
| 6 | `73e9d9f8`, merged in `425d81da` | A laid roof is set out from its walls: whole panels where they fit, else both sides cut alike |
| 7 | `c6a18135`, `a9d4b7e1`, merged in `b07763cd` | A rock roof's picture keeps its size where the roof slopes. Of 100 parts, those drawn out by more than half again go from between 0.2 and 2.6 to none that a player could find. The underside of a spiral stair is the wall's stone, laid straight |

## Decisions

1. Opening (2026-12-25): the wall decides, not the style. Adding the two missing families to `MASONRY` would have fixed the brick vaults over rock but taken the vault off the bone rooms, and left the themes that have no roof of their own as they were.
2. An art pack lends a wall's picture to a roof or a rock floor only where that wall is natural; a pack with no plain `dungeon_ceiling` would else roof it in dressed stone.
3. A laid roof's own grid takes every face of the ceiling's material that looks down at all. With the floor test's 60 degree limit the steeper faces stayed on the world's grid, and the picture jumped where they met flatter ones.
4. A picture over a bent surface is relaxed by `generators/shapes/relax.py` (corners in pictures and places in, places out; flat pieces come back as they were). Room rock roofs and spiral lids use it; passage roofs don't, or the picture would jump where they meet a room's.

## Follow-ups

## Notes
