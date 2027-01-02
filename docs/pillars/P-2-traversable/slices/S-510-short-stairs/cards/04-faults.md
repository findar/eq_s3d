# 4 — The faults nearer floors brought out

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-510-Req-3](../requirements.md#s-510-req-3). Floors 40 u apart make no build worse: each failure that isn't just a moved seed has its cause found and mended.

## Done when
- [ ] Dragon-sized stacked builds pass the gate first time as often as before (8 rooms, `classic_eq`, flat, moderate and dramatic, 16 seeds each, old code against new). Reasons seen: a 63 u gap just above a stair's door into a 126 u room; an open seam; a floor walled off.
- [ ] A tomb goes down a Level at a time to its vault again (`tests/test_theme_grammars.py`).
- [ ] For each of these: the cause, then mended, or shown to be a sample that moved by a wider sweep, old against new: `test_passage_corners.py` (22.70 u against 23.68), `test_rough_corridors.py` (a mouth 80 u against 60), `test_rock_mouths.py` (24 against 70 % of 38), `test_junctions.py` (0.71 built against 1.0), `test_corridor_clearance.py` (0.85 of clashes moved against 1.0), `test_covered_floors.py` (dirt 0.739 against 0.75), `test_wall_texel.py` (seams), `test_transition_rules.py` (seams on the door line), `test_door_slips.py`, `test_winding_control.py`.
- [ ] `generators/resize.py` never makes a ramp of no run (a grade of 2405879 was seen in a resize note).
- [ ] The named test files pass whole with `-m ""`, and `tests/test_vertical_build.py` and `tests/test_walls_build.py`. No bar is lower than it was.

## Pitfalls
- Never loosen a limit: a fault that can't be mended is reported with its numbers.
- [LESSONS "A change to any constant of ours"](../../../../../LESSONS.md#environment--tooling-windows--powershell): run a failing example on the old code before calling it new.

## Result
Open.
