# Archive — S-393 Hall lengths

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A giant District's halls at the giants' own length (`RACE_HALL_LENGTH` giant 3 to 1, p50 20-22 H to 7.4-7.5 H); two walls back to back are no seam; the seat count judges the pairs past its stop | `ee39ed04`, `f1c06173` |
| 2 | Acceptance: [step 393](../../../../acceptance/S-393-hall-lengths.md) | `443b160f` |

## Decisions

1. **Hall lengths is step 393** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The strips were the giants' hall default; no race carries one now** (task 1). `semantics.RACE_HALL_LENGTH`
   giant 3.0 (step 31, provisional, from Kael alone: an outdoor city, its chamber split scaled to the giant's H) ran a
   giant District's halls at p50 20-22 H door to door where a giant zone's own run 6.8-8.5 H; seed 2009 dramatic's
   corr_3 and corr_0 were 18.6 and 17.4 H. At 1 they run p50 7.4-7.5 H, and room_1's halls to room_0 and room_2 are
   145 u (6.6 H) and 119 u (5.4 H). The per-District hall mechanism stays (its test gives giants 3.0 itself).
   Owns widened: `generators/semantics.py` (the constant) under the worker rules' allowance, then
   `generators/transitions.py` and `generators/geometry.py` by the lead (2026-12-10, "Task 1's Owns now also includes
   generators/transitions.py and generators/geometry.py"), and the tests pinned to giant layouts (`test_district_races`,
   `test_intrusion`, `test_bridges`, `test_mapview_layers`, `test_transition_rules`, `test_floor_seams`). Each re-pin was checked on its old
   seed's new build: a seed is moved only where the case the test targets left it (the commit lists each).
3. **The base hall run is left as it is: stock's 5.9 H median is its doorways, not its halls** (task 1). Every
   stock hall of step 390's eight kept zones (`stock_room_shapes.hall_lengths`, H 6): 359 links, p50 7.0 H, p90
   30.5 H, max 154 H, but 31 % are a doorway of 1 H or less (rooms opening into each other, out of scope here) and
   the halls past 3 H run p50 15.2 H, p90 35.9 H. Ours, rooms adjoining never: p50 7-10 H, p90 14-21 H by theme, so
   shortening the run would move ours away from stock's halls; the zone medians meet stock's only once rooms may
   adjoin (step 390 proposal 7, its open question 6).
4. **Two walls on the two sides of a two-sided wall are no seam** (task 1, `transitions._parted`): raced graph
   moderate 16 seed 2008's Bridge corr_8 puts its shaft's side wall on room_15's corner, in line with its side wall;
   one 0.5 u cell held the shaft's side wall and end piece and the room's two walls, the end piece and the door wall
   back to back between them, and read as a seam 9 u off the door line. Each face is checked to keep to its own
   material's side (the neighbour cells), so a face reaching past the wall stays a seam.
5. **The seat's count offers the judge the pairs past where it stopped** (task 1, `_seat_intruder`): the count marked
   pairs in reach only until three stood, then asked the conflict judge, which refused two at seed 2017 ({1,2}: count
   2, built 3, the pass laying room_5-room_15 past them). Where the judge cuts the count, the rest of the pairs in reach
   are judged too. Raced graph moderate 16 seeds 2000-2039, the wide count short of what is built: 16 -> 13.
6. **Seed 2021's hang can't give both pairs a breach** (task 1, the lead to confirm): room_2 is the only host room
   both pairs reach, at the degree cap (4) with one loop to spare (room_2-room_6 or room_2-room_7; either left, the other
   carries the graph); pair {0,1} takes it first, room_1 (its other candidate) has none, and pair {1,2}'s other
   candidate room_7-room_5 has no run for its 6.2 u rise. `test_a_builder_makes_room_for_a_breach` moved to 2037, the
   first seed from 2000 where the hang gives each pair its breach.

## Follow-ups

1. **Rooms that adjoin** (step 390 proposal 7, open question 6): a third of stock's links are a bare doorway, and
   they are what puts stock's zone median hall at 5.9 H; ours never adjoin, and our halls are narrower in spread
   (p90 14-21 H against stock's 30 H).
2. **Long links between a giant and a goblin District** (P-7-104's kind): at the goblin's H they run p50 19-20 H,
   p90 33-66 H, up to 106 H (600 u of 18 u-wide hall in graph seeds 4 and 7, before and after this step); seed 2006
   raced graph moderate 16's Threshold corr_6 is a 906 u goblin stair on an 82 u climb (Thresholds skip the breach
   stair cap).
3. **The intruder seat's count still reads fewer links than built on 13 of 40 seeds** (raced graph moderate 16, seeds
   2000-2039, wide): 2001, 2002, 2004, 2005, 2011, 2015, 2018, 2023, 2025, 2026, 2028, 2034, 2039 (decision 5 took 2009,
   2017 and 2033 off it); the count reads the rooms before the breach pass's later rounds (detours, a hang).
4. **Cave graph halls run p50 19 H** (`PROFILE_RUN_FACTOR` 4, for winding), past stock's halls' 15 H median; left
   for a winding-aware look.
