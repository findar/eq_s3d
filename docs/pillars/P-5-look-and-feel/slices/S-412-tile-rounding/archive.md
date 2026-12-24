# Archive — S-412 Tile rounding and the size mix

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Round to tiles toward the size mix: Round built rooms toward the size mix; A climbing corridor's breach rim leaves the head room; Rooms round to tiles toward the size mix; stairs and crossings keep links; Lead ruling, one link fewer for lizardman and giant is level | `ad1f8139`, `e3cfde8b`, `b69c0759`, `81405fae` |
| 2 | Acceptance section | `dd5c6683` |
| 3 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Tile rounding and the size mix is step 412**. Opened from open items whose files no step in flight owns.
2. **Owns widened for two walk fixes** (lead ruling 4, 2026-12-10): the wall-style, geometry and ladder code
   for kobold seed 1 corr_13 and lizardman seed 19 corr_3, and `generators/layout_engine.py` for the
   size-draw hook. kobold 1: `geometry.breach_drop` lowers a climbing corridor's breach rim by the ramp's rise
   under it (it left 9.96 u of 10). lizardman 19 is S-411's `_plain_door` fix (`e7c20163`), not fixed here.
3. **Rooms round toward their size class after placement** (`_size_built_rooms`, `covered.whole_tiles` with a
   class band, `TILE_TOWARD`, `HALF_TILE_H` 6 u: stock's paw, droga, najena end rooms on a half tile). The
   pre-placement hook (`LayoutContext.fit_sizes`) was measured against it on master+413 (seeds 1-160) and
   dropped: it lost kobold 18, troll 11 and froglok 23 links where post-placement lost fewer (lead ruling,
   2026-12-11), so `generators/layout_engine.py` stays untouched (decision 2's widening unused).
4. **Both rooms of a stair round to the nearest whole count** (`_stair_rooms`, was the upper room only). A
   stair's lower room rounded down to the small side left its stair no route clear of a third room: all 18
   new froglok crossing losses over seeds 1-160 were stairs. Froglok 1893 -> 1913 of 1965 links kept.
5. **Owns widened to `_resolve_crossings`** (lead ruling, 2026-12-11): a raced link crossing a room first
   tries its doors along its walls (S-413's `_shift_ways`, least moved first), then a detour
   (`_detour_ways`), within the grade and the zone's longest link, before it is split (`_way_round`).
   `_resolve_conflicts` untouched. Worth one froglok link of 1965 here; stairs, the bulk, take no ways.
6. **Measured on master `c1a5e3ee`, pooled seeds 1-160** (links kept, before -> after): goblin 2097 -> 2102,
   gnoll 2102 -> 2107, kobold 2105 -> 2107, troll 2099 -> 2105, ogre 2103 -> 2105 (of 2147); froglok
   1912 -> 1913 (1965); lizardman 1790 -> 1789 (1807); sarnak 1907 -> 1908, giant 1915 -> 1914 (1952). Walk
   540/540 seeds 21-80, walk and quality 200/200 seeds 1-20. Great hall over median room (built mesh,
   seeds 1-20): kobold 2.47 -> 3.31, lizardman 2.35 -> 3.32, giant 2.26 -> 2.51, goblin 3.13 -> 4.01,
   gnoll 2.80 -> 3.36, troll 2.67 -> 2.82, ogre 3.81 -> 3.98, froglok 2.39 -> 3.70, sarnak 2.91 -> 3.20.
   Raced built axes whole 2086/2348 -> 1709/2346 (0.89 -> 0.73; stock 0.82 by S-311, 0.69 by `stock412.py`).
7. **One link fewer for lizardman and giant counts as level** (lead ruling, 2026-12-11): one link of 1807
   or 1952 (about 0.0005) is far inside the ~0.0035 noise band of a 160-seed pool (step 411 decision), and the
   seed window moves the dip (over 1-80 only ogre is one down), so it is churn, not a loss.

## Follow-ups

1. **Human dungeons are never tiled.** `covered.whole_tiles` runs only in a themed room-graph zone, and a human
   home has no `dungeon_theme`/raced floor, so 0 of 262 human built axes (seeds 1-20) meet a whole tile. Decide
   whether a human dungeon should round too (lead ruling 5, 2026-12-10) ([P-5-328](../../OPEN.md#p-5-328)).
2. **Stock big-race floor tiles are much smaller than ours.** kael lays a 1.46 H tile where our giant floor lays
   3.38 H (chardok 3.1 H against our sarnak 4.23 H, cazicthule 3.9 H against our lizardman 4.68 H). A texel-density
   item (`texture_scale`), not a rounding one ([P-5-329](../../OPEN.md#p-5-329)).
3. **The whole-tile share's method gap.** Stock's laid zones pool about 0.69 by this step's `stock412.py` (both
   opposite walls on a whole tile, rooms at least 7 H) against S-311's 82%; the two measures differ (S-311 read
   one axis per room). Settle one measure before the next share bar ([P-5-330](../../OPEN.md#p-5-330)).
4. **A rough room is rounded too.** The finish (rough means a rock floor) is drawn in `room_scales` after layout,
   from the rooms' semantic types, depths and corridors, so the size draw can't skip a room whose floor won't be
   laid (lead ruling 2 asked; reported, not fixed) ([P-5-331](../../OPEN.md#p-5-331)).
5. **Giant's size mix is under step 408's bar** (great hall over median room 2.51 against 2.61 on the built
   mesh, seeds 1-20). Rounding can't reach it: the giant floor tile is 3.38 H (follow-up 2's tile size); a
   smaller tile lets the hall and the median room round apart (lead ruling, 2026-12-11: not a blocker) ([P-5-332](../../OPEN.md#p-5-332)).
