# Archive — S-140 Stair walls

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A turning stair's lanes split by a 5 u wall at stock's 12.2 u where the leg holds it, folding to 10 u wall-less lanes where no route holds wider; three layout causes fixed for the batch run | `5a0d0b08`, `b2afb2fd`, `72179c30`, `ae73ae18` |
| 2 | 117.3's spiral link moved to seed 42 | `00d67a7e` |
| 3 | Acceptance: [step 140](../../../../acceptance/S-140-stair-walls.md); earlier stair tests name their moved climb | `b2891753`, `84d14a45` |

## Decisions

1. **Stair walls is step 140** (the user, 2026-12-03, on step 117: "the stairs are a bit tight"). A failed look becomes a fix step.
2. **A turning stair's lanes are split by a 5 u wall, at stock's 12.2 u where the leg holds it** (task 1,
   `geometry.DIVIDER_H`, `LANE_H`, `least_lane`, `stair_walls`, `StairLayout.divider`, `lane_edges`). Stock survey of the
   six side-by-side turning stairs in the 42 Classic-PoP dungeons: lanes 10-12.2 u (12.2 p50), gaps 2-12 u (5 u p50).
   A leg too short for two lanes of stock's narrowest, 10 u, is cramped (decision 7; the layout keeps no cramped stair); where the wall alone would narrow
   the lanes under stock's, they go side by side with no wall (the user's "go without"). The stair the user saw (dungeon
   12 seed 13, room_7 to room_6) had 9 u lanes; that dungeon now lays room_5 to room_6 with 18 u lanes and the wall.
3. **No open well** (task 1): all six stock side-by-side stairs wall both lanes' sides of their gap, so none is built.
4. **A water column's stair lays no wall** (task 1): `generators/shafts.py` frames its shaft on two bare lanes and steps
   136 and 139 own it, so `stair_layout` passes `divider=False` for `cor.shaft`.
5. **Owns widened to three tests** (task 1): `tests/test_shafts.py` (the stream fixture re-pinned from seed 9 to 17),
   `tests/test_mapview_layers.py` (the no-return test at case p's seed 2023) and `tests/test_decor_builds.py` (the TOMB
   golden recaptured): each a fixture the layout moved, found by its own property.
6. **117.3's spiral is dungeon 30 rooms seed 42** (task 2): room_10 to room_18 since the batch fix (room_1 to room_4
   before it, now a tower).
7. **Lanes fold down to stock's narrowest, 10 u, where no route holds wider** (task 1, batch fix: `LANE_MIN_H`,
   `least_lane`, `wide_lane`, `StairLayout.narrow`). Cramped at 12.2 u dropped stairs (the big races' loops under their
   band) and, with every route blocked, kept one built stretched (cave 1, 12 rooms, moderate: "tread too short"). Lanes
   of 10-12.2 u are `narrow`, wall-less, and the layout takes them only where no route holds wider ones (`_shape`,
   `_reroute_stair`; a reroute's pick stands). The 9 u stair the user saw stays cramped.
8. **A walled stairwell that overlaps tries the wall-less one first** (task 1, batch fix): the follow-up below, done.
9. **Owns widened for the batch fix** (task 1): `generators/layout.py` (route choice; a stairwell keeps `_ROOM_TOUCH`
   off any room's wall line, cave dramatic 30 seed 17), `generators/outline.py` (`_close_holes` keeps a pinhole whose
   collapse would pull a Bridge slot's side off the slot, M0 human pass seed 1949459644) and `tests/fixtures/rooms`.

## Follow-ups

- **Two decor weaknesses the re-recorded temple rooms showed** (batch run, master's recordings of the branch's first
  routes; the batch fix put the rooms back): a sacrifice chamber with a fifth door placed three torches as a set with
  no symmetry (room_1, Normal), and an altar on the spine of a room with only its E and W doors got no dressing, every
  ring spot (14 u at most) on the spine (room_2). Neither room is laid now; `generators/decor/placement.py` would show
  them again on such a room.
- **Earlier stair tests name a stair seed 13 no longer lays.** [38.1](../../../../acceptance/S-38-vertical-travel.md),
  [117.1](../../../../acceptance/S-117-stair-shapes.md#1171-a-long-stair-with-real-flights) and
  [118.1](../../../../acceptance/S-118-stair-towers.md#1181-a-long-stair-that-turns-at-every-landing) name room_7 to
  room_6 at dungeon 12 rooms seed 13; that climb is now room_5 to room_6 (140.1 uses it).
- **Open wells are unmeasured beyond six stairs.** The survey found six side-by-side turning stairs, every one walled; a
  wider survey (GoD-on `.eqg` dungeons) could find open wells to build at their share.
