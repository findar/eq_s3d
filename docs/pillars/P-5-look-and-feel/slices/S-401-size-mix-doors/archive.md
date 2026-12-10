# Archive — S-401 Size mix and door places

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Size mix and door places is step 401** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A raced zone's size classes run from the band's floor to a great hall at its top**
   (task 1): `semantics.class_side`. The huge class is the footprint band's top (26 H) for
   every race with a `SIZE_MIX` row, drawn at full size (`room_footprint`: long side 26 H,
   short 26 H over the root of its aspect). Tiny is the floor (8 H); the classes between climb
   a curve whose depth puts a medium room the race's mix under the hall in area, capped at
   `SIZE_MIX_DEPTH` 0.875 (medium at least about 9.2 H); `class_spread` drops the upward tail.
   No row (dragon, human, un-raced) keeps `room_side` and `SPREAD` unchanged. Only the graph
   layout (the default) draws it; the classic engine's own size draw is unchanged.
3. **A raced door leaves its wall's middle by `DOOR_MIDDLE`** (task 1):
   `LayoutGenerator._race_door_across`, after `_straight_across` and `_bearing_across`, for
   two rooms of one body height facing across one axis. It keeps the middle with the race's
   chance, else draws one place for both ends (the hall runs straight) on the shared span,
   `corner_margin` plus half a corridor from each wall's end, clear of each middle by
   `DOOR_OFF_MIDDLE` (0.25 of the half wall). The chances are calibrated on the mesh measure,
   whose floor reads about 0.3 (openings that are no door of ours): goblin, gnoll, kobold and
   froglok 0.2, troll, ogre and lizardman 0.7, sarnak 1.0, giant 0. Un-raced and dragon: 1.0.
4. **The door draw is keyed on the two rooms, not the seed** (task 1): a blake2b hash of their
   ids and footprints, so a layout run by another generator (or a test's fresh one) draws the
   same doors for the same rooms.
5. **Task 1 also owns `generators/topology/embed.py` (`room_size`) and the tests it re-pinned
   or re-recorded** (task 1): the graph layout draws sizes there, not in `rule_planner.py`.
   Re-pinned, each old seed shown to lose its case: `test_rough_corridors` (2002 to 2001),
   `test_mapview_layers` (2958 to 2980, 2091 to 2105), `test_intrusion` (2001 to 2002; 2000's
   want and 2004's corridor ids), `test_edits_outdoor` (goblin 7 to 36, 3 to 5),
   `test_transition_rules` (2002's ids). Re-recorded: `test_layout_engine` temple_locks,
   `test_topology_levels` ogre, `test_material_names` gnoll temple and kobold tomb, and the ten
   raced room fixtures. New: `tests/test_size_mix_doors.py`.

## Follow-ups

- Stock's great halls run past the room band: Oggok's is about 50 H, ours stop at 26 H
  (`ROOM_SIDE_LIMIT`), so troll, ogre and lizardman sit near a mix of 3 to 5 against stock's
  15 to 19. Widening the band pushes the layout (step 393's hall lengths).
- Whole-tile floors round a small race's smallest rooms up (kobold at least 11.2 H), which
  flattens its mix.
- "A great hall placed first" (S-401-Req-1) is not done: the hall is drawn at the band's top
  wherever the topology puts its huge node.
- District rooms take their own race's mix; a mixed zone's districts aren't weighed against
  each other.
- The mesh door measure reads about 0.3 centred at its floor (openings that are no door of
  ours), so the giant's 0.17 can't be read even with every door off the middle.
- Humans have no `SIZE_MIX` or `DOOR_MIDDLE` row: they wait for a human builder race (step
  397 decision 3).
- "No floor through the frame" gate rejects (one attempt; the pipeline retries): a room's
  outline vertices are rounded to `PLACES` and a Transition's to 3 decimals while the
  corridor's end floor is cut at the exact wall plane, so a gap of about 3e-4 u opens where
  the gate samples (ogre 9 corr_8: room floor edge -274.87399, corridor -274.87433). Seen on
  seven of 200 home-theme draws at seeds 1-20 (four before this step); `generators/outline.py`
  and `generators/transitions.py`, outside this step.
- A corridor wall's jittered rows can meet 0.07 u apart at a column (classic gnoll temple seed
  7, corr_1 and corr_4: rows at 26.952 and 27.024 u), and the float32 UVs of that sliver miss
  `test_wall_uvs`'s 1e-6 gradient check by 1.1e-6. The test stands; the fix is in
  `generators/geometry.py`'s wall rows, outside this step.
- A rough mouth's head can leave its wall steeper than S-392-Req-1's 60 degrees, before this
  step and after (seed 2002 room_7 corr_11 68 degrees before; 2000 room_4 corr_6 67 and 2008
  room_8 corr_10 83 after).
- Open in task 1 (not done): the ogre's size mix drops `test_big_races_keep_their_loops`'
  mean Edge_Fidelity to 0.933 against its 0.95 (0.968 before): small rooms packed round great
  halls make Job B's crossing and conflict passes swap grammar edges. Outdoor giant 30 lays out
  10 layouts against `test_retry_plans_the_nearer_tries_first`'s 8. No seed from 3611 to 6845
  lays `_add_return`'s refused return for `test_a_refused_drop_leaves_no_return_mark`.
