# Archive — S-412 Tile rounding and the size mix

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Tile rounding and the size mix is step 412** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Owns widened for two walk fixes** (lead ruling 4, 2026-12-10): the wall-style, geometry and ladder code
   for kobold seed 1 corr_13 and lizardman seed 19 corr_3, and `generators/layout_engine.py` for the
   size-draw hook. kobold 1: `geometry.breach_drop` lowers a climbing corridor's breach rim by the ramp's rise
   under it (it left 9.96 u of 10). lizardman 19 is S-411's `_plain_door` fix (`e7c20163`), not fixed here.

## Follow-ups

1. **Human dungeons are never tiled.** `covered.whole_tiles` runs only in a themed room-graph zone, and a human
   home has no `dungeon_theme`/raced floor, so 0 of 262 human built axes (seeds 1-20) meet a whole tile. Decide
   whether a human dungeon should round too (lead ruling 5, 2026-12-10).
2. **Stock big-race floor tiles are much smaller than ours.** kael lays a 1.46 H tile where our giant floor lays
   3.38 H (chardok 3.1 H against our sarnak 4.23 H, cazicthule 3.9 H against our lizardman 4.68 H). A texel-density
   item (`texture_scale`), not a rounding one.
3. **The whole-tile share's method gap.** Stock's laid zones pool about 0.69 by this step's `stock412.py` (both
   opposite walls on a whole tile, rooms at least 7 H) against S-311's 82%; the two measures differ (S-311 read
   one axis per room). Settle one measure before the next share bar.
4. **A rough room is rounded too.** The finish (rough means a rock floor) is drawn in `room_scales` after layout,
   from the rooms' semantic types, depths and corridors, so the size draw can't skip a room whose floor won't be
   laid (lead ruling 2 asked; reported, not fixed).
