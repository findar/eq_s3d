# Archive — S-387 Hewn door cuts

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Cut hewn corners clear of doors: A hewn corner cut by a door turns off its wall at 45 degrees; Recapture the goldens and room recordings the hewn door cuts moved; Acceptance section; archive decision and follow-up; A tile lip at a door is cut and lifted on a relief floor too; The lip test counts open edges over the room's whole floor | `83662680`, `ce154ae6`, `67f7fc0d`, `d83e8a27`, `4b2f0343` |
| 2 | Acceptance section | — |
| 3 | The look: dropped 2026-12-21: replaced by step 392 | — |

## Decisions

1. **Hewn door cuts is step 387**. Opened from open items whose files no step in flight owns.
2. **A hewn corner cut whose leg along a door's wall reaches that door's run (`_door_runs`, `DOOR_RUN` 18 u) and is the longer leg is cut back to the shorter, so it turns off the door's wall at 45 degrees** (task 1): then it stops short of the Core, Throats and collars by `FACET_CLEAR` as before; a cut already steep off the door's wall, or clear of every run, is as drawn, and the rng draws are the same. A cut slanting off a door's wall under about 27 degrees (leg along over twice the leg across) stood the lip. Over step 355's sweep: lips by a door 13 to 0, strips 0, plain Boxes 0; hewn W11 axis 0.662 to 0.673 (band 0.52-0.69), F9 raised 0.098 unchanged. Goldens warren, ogre, tomb, walls_mixed hewn and ten room recordings recaptured, no re-pins.

3. **A tile lip at a door is cut and lifted on a relief floor too** (task 1; the lead widened Owns to `geometry._lay_lips` and its tests): the room's own floor is every height up to the most its relief lifts (`outline.lift`), 0.5 u either way, so a face the relief raises is cut as a flat one, and each corner is drawn from its height toward the lip's top (`LIP_H` over the room's floor) by the profile. Flat floors lift as before: no golden moved. Seed 2005 room_3's relief, moved by its 45 degree cut, had left a face uncut across the lip (0.04-0.12 u, not 0.35). `test_a_laid_floor_ends_against_natural_ground_with_a_lip`'s closed check keeps its predicate (an open edge over `LIP_H / 2`) and counts edges over the room's whole floor, leaving out only the floor's edges along the outline's walls, each shown to lie on one at the floor's own rise (lead review: a narrowed predicate would hide a seam at the doorway's sides).

## Follow-ups

- `test_lava_pools::test_a_lava_rooms_floor_keeps_its_corners_where_the_walls_have_them` (slow) fails (already [P-5-264](../../OPEN.md#p-5-264), step 388 fixes it) on this step's base `b9270438` and on master `082fa41d` alike: seed 1 room_4, two floor corners 0.00002 u apart at (139.536, 136.341).
