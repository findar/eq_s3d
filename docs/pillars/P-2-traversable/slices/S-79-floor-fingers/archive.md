# Archive — S-79 Floor fingers

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `outline._shave_fingers` cuts each dead-end finger of floor no body enters, last in `draw_outline`: five fingers to none over 578 rough rooms (seeds 1-20), at most 0.05% of a room's walkable floor lost, the gate 60 of 60 before and after, no golden moved. `_weld` drops a Cell with no area, the cause of [P-4-4](../../../P-4-true-layout/OPEN.md#p-4-4) | `ab4f5cc3` |
| 2 | No code: `corridor_continuity` has judged a water column by its swim since step 38 task 5, and `tests/test_shafts.py` builds one that passes and three broken ones that fail | `63c847d4` (step 38), `a38b89e2` |
| 3, 4 | The acceptance section, and the look: 79.1 and 79.3 passed on 2026-12-07, 79.2 on 2026-12-23 (re-pointed at cave seed 26 room_3) | `1b3e5d52`, `99dd025a` |
| 5 | Trackers: [P-2-15](../../OPEN.md#p-2-15), [P-2-18](../../OPEN.md#p-2-18) and [P-2-19](../../OPEN.md#p-2-19) fixed; P-2's `DESIGN.md` describes the shave and the swim check | this close |

Committed on master (2026-12-01). Its own run: quick 3870 passed. The lead's batches since hold it; the two newest: batch 479 over `31277bf5` (gate 889 passed; full 8325 passed, 3 failed, all 3 pass alone) and the batch over `58846d34` (gate 889 passed, 10 xfailed; full 8397 passed, 1 failed, the known timing test, which passes alone).

## Decisions

1. **Floor fingers is step 79**. Opened from open items whose files no step in flight owns.
2. **A finger is measured on the floor, and cut from the floor's own samples** (task 1): floor outside its opening
   by a 2 u disc, a dead end, at least 4 u long, on a 0.25 u grid. `_shave_fingers` runs last in `draw_outline`,
   in turn with `_blunt_spikes`: it samples the floor, and cuts each finger's corners straight, square to the
   finger's mouth, never taking floor a body reaches (on its samples), a Throat or the Core. It cuts fingers from
   3.5 u long (a margin for another grid's samples) after a coarse 0.5 u look; no rng draw.
3. **Task 2 had already landed with step 38** (task 2): `corridor_continuity` checks a water column by its swim
   since `63c847d4` (step 38 task 5), and `tests/test_shafts.py` builds a passing one and three broken ones. P-2-18
   was left open after it; task 2 changes no code.
4. **Task 1 also fixes P-4-4's cause in `_weld`** (the lead, 2026-12-01, for step 78 task 2): a thin piece whose tip
   lay within `SNAP` of its own base became a Cell with no area once the tip was taken into the base, and its fan
   read as floor at the ceiling, a depth band too many. Task 1 also owns its regression,
   `test_no_zero_area_cell_adds_a_depth_band` in `tests/test_outline.py` (dungeon 30 moderate seed 142, 20 dramatic
   seed 175); the commit carries `Task: S-78-district-map/2` too.

## Follow-ups

- The shave samples every rough room's floor once more (about 0.05 s a room; 578 rough rooms drew in 68 s, now
  about 130 s on a loaded machine). Cheaper to know first which rooms can hold a finger at all. Filed as
  [P-9-31](../../../P-9-engineering/OPEN.md#p-9-31), fixed by steps 88 and 113.

## Notes

- `docs/acceptance/S-79-floor-fingers.md` (task 3) later moved into the one running look list; its sections went as
  each look passed.
