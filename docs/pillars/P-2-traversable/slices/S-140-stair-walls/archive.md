# Archive — S-140 Stair walls

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Stair walls is step 140** (the user, 2026-12-03, on step 117: "the stairs are a bit tight"). A failed look becomes a fix step.
2. **A turning stair's lanes are split by a 5 u wall and never narrower than stock's 12.2 u** (task 1,
   `geometry.DIVIDER_H`, `LANE_H`, `least_lane`, `stair_walls`, `StairLayout.divider`, `lane_edges`). Stock survey of the
   six side-by-side turning stairs in the 42 Classic-PoP dungeons: lanes 10-12.2 u (12.2 p50), gaps 2-12 u (5 u p50).
   A leg too short for two such lanes is cramped (the layout keeps no cramped stair); where the wall alone would narrow
   the lanes under stock's, they go side by side with no wall (the user's "go without"). The stair the user saw (dungeon
   12 seed 13, room_7 to room_6) had 9 u lanes; that dungeon now lays room_5 to room_6 with 18 u lanes and the wall.
3. **No open well** (task 1): all six stock side-by-side stairs wall both lanes' sides of their gap, so none is built.
4. **A water column's stair lays no wall** (task 1): `generators/shafts.py` frames its shaft on two bare lanes and steps
   136 and 139 own it, so `stair_layout` passes `divider=False` for `cor.shaft`.
5. **Owns widened to three tests** (task 1): `tests/test_shafts.py` (the stream fixture re-pinned from seed 9 to 17),
   `tests/test_mapview_layers.py` (the no-return test at case p's seed 2023) and `tests/test_decor_builds.py` (the TOMB
   golden recaptured): each a fixture the layout moved, found by its own property.
6. **117.3's spiral is dungeon 30 rooms seed 42** (task 2): room_1 to room_4, the same room names.

## Follow-ups

- **A walled stairwell that doesn't clear could go without the wall.** Over step 118's sweep, one layout (seed 16,
  room_6 to room_8, in four builds) lost its 18 u-lane tower to the 5 u longer stairwell; the layout could ask for the
  wall-less stairwell before dropping the stair. Every room is still reached.
- **Twelve fewer loops over the sweep.** 16 of the 20 stairs no longer laid had lanes of 6-12.1 u; the layout routes
  round them where it can and drops the loop where it can't.
- **Earlier stair tests name a stair seed 13 no longer lays.** [38.1](../../../../acceptance/S-38-vertical-travel.md),
  [117.1](../../../../acceptance/S-117-stair-shapes.md#1171-a-long-stair-with-real-flights) and
  [118.1](../../../../acceptance/S-118-stair-towers.md#1181-a-long-stair-that-turns-at-every-landing) name room_7 to
  room_6 at dungeon 12 rooms seed 13; that climb is now room_5 to room_6 (140.1 uses it).
- **Open wells are unmeasured beyond six stairs.** The survey found six side-by-side turning stairs, every one walled; a
  wider survey (GoD-on `.eqg` dungeons) could find open wells to build at their share.
