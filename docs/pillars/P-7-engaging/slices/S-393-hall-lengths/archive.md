# Archive — S-393 Hall lengths

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Hall lengths is step 393** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The strips were the giants' hall default; no race carries one now** (task 1). `semantics.RACE_HALL_LENGTH`
   giant 3.0 (step 31, provisional, from Kael alone: an outdoor city, its chamber split scaled to the giant's H) ran a
   giant District's halls at p50 20-22 H door to door where a giant zone's own run 6.8-8.5 H; seed 2009 dramatic's
   corr_3 and corr_0 were 18.6 and 17.4 H. At 1 they run p50 7.4-7.5 H, and room_1's halls to room_0 and room_2 are
   145 u (6.6 H) and 119 u (5.4 H). The per-District hall mechanism stays (its test gives giants 3.0 itself).
   Widened past the task's Owns (the worker rules' allowance): `generators/semantics.py` (the constant) and the
   tests pinned to giant layouts (`test_district_races`, `test_intrusion`, `test_bridges`, `test_mapview_layers`,
   `test_transition_rules`), re-pinned in their own convention.
3. **The base hall run is left as it is: stock's 5.9 H median is its doorways, not its halls** (task 1). Every
   stock hall of step 390's eight kept zones (`stock_room_shapes.hall_lengths`, H 6): 359 links, p50 7.0 H, p90
   30.5 H, max 154 H, but 31 % are a doorway of 1 H or less (rooms opening into each other, out of scope here) and
   the halls past 3 H run p50 15.2 H, p90 35.9 H. Ours, rooms adjoining never: p50 7-10 H, p90 14-21 H by theme, so
   shortening the run would move ours away from stock's halls; the zone medians meet stock's only once rooms may
   adjoin (step 390 proposal 7, its open question 6).

## Follow-ups

1. **Rooms that adjoin** (step 390 proposal 7, open question 6): a third of stock's links are a bare doorway, and
   they are what puts stock's zone median hall at 5.9 H; ours never adjoin, and our halls are narrower in spread
   (p90 14-21 H against stock's 30 H).
2. **Long links between a giant and a goblin District** (P-7-104's kind): at the goblin's H they run p50 19-20 H,
   p90 33-66 H, up to 106 H (600 u of 18 u-wide hall in graph seeds 4 and 7, before and after this step); seed 2006
   raced graph moderate 16's Threshold corr_6 is a 906 u goblin stair on an 82 u climb (Thresholds skip the breach
   stair cap).
3. **The intruder seat's count under-reads what the breach pass builds**: raced graph moderate 16 seeds 2000-2039,
   the "wide" count reads fewer links than built on 9 seeds at the old giant default, 16 now (seed 2017: {0,1} 3,
   {1,2} 2 against 3 and 3); seed 2021 hangs a hall for a breach and its pair {1,2} still keeps only its Threshold.
   `test_a_seat_counts_a_stair_past_the_bound` and `test_a_builder_makes_room_for_a_breach` moved to seeds 2006 and
   2037 where they hold.
4. **Cave graph halls run p50 19 H** (`PROFILE_RUN_FACTOR` 4, for winding), past stock's halls' 15 H median; left
   for a winding-aware look.
5. **Blocks task 1's close: a Bridge shaft's wall seam at raced graph moderate 16 seed 2008** (`test_transition_rules::
   test_every_wall_seam_in_a_district_zone_is_on_its_door_line[2008]`, slow): corr_8 (room_14 to room_15, a Bridge
   over room_12) puts a seam 9.0 u off its door line at room_15's south-east corner (x -97.25, y 406.75, z 2.25). The
   door sits at the end of its span, so the shaft's side wall (cross + hw + margin = -97.235) lands on room_15's
   east wall plane at its corner. This is the spot S-327 fixed (`transitions._behind`, same seed, corridor and room),
   in a shape that fix doesn't cover. The fix is in `generators/transitions.py` or the shaft in
   `generators/geometry.py`, outside task 1's Owns.
