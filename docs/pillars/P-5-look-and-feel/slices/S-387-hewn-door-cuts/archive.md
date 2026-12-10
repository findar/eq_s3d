# Archive — S-387 Hewn door cuts

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Hewn door cuts is step 387** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A hewn corner cut whose leg along a door's wall reaches that door's run (`_door_runs`, `DOOR_RUN` 18 u) and is the longer leg is cut back to the shorter, so it turns off the door's wall at 45 degrees** (task 1): then it stops short of the Core, Throats and collars by `FACET_CLEAR` as before; a cut already steep off the door's wall, or clear of every run, is as drawn, and the rng draws are the same. A cut slanting off a door's wall under about 27 degrees (leg along over twice the leg across) stood the lip. Over step 355's sweep: lips by a door 13 to 0, strips 0, plain Boxes 0; hewn W11 axis 0.662 to 0.673 (band 0.52-0.69), F9 raised 0.098 unchanged. Goldens warren, ogre, tomb, walls_mixed hewn and ten room recordings recaptured, no re-pins.

## Follow-ups

- Seed 2005 (mine_delve, temple, sequential) room_3, hewn, takes a 45 degree NW cut by its N door, so its floor relief moves: its SE corner vertex (58.59, -17.04) rises 2.0 u (was 0.09), and the floor triangle from it to the E door's corner crosses the E door's tile lip, which `geometry._lay_lips` leaves uncut (it skips a face with a corner over 0.5 u off the floor): `test_covered_floors::test_a_laid_floor_ends_against_natural_ground_with_a_lip` fails (top corners at 0.04-0.12 u, not 0.35). The root cause is the lip against a relief floor, in geometry.py, outside task 1's Owns.

