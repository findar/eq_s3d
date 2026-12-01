# Archive — S-79 Floor fingers

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Floor fingers is step 79** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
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
  about 130 s on a loaded machine). Cheaper to know first which rooms can hold a finger at all.
