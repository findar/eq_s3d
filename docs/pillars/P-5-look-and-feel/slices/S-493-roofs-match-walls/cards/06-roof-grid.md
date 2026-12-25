# 6 — A laid roof is set out from its walls

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-493-Req-5](../requirements.md#s-493-req-5), by [the design](../design.md#a-laid-roof-is-set-out-from-its-walls).

## Done when
- [ ] `covered.py` has a `roof_grids(spec)` beside `floor_grids`: room id to the grid's origin, only for a roof whose recipe is laid, centred on the room by the picture's repeat. Its docstring says what it is for.
- [ ] The room builders lay such a roof's faces on it, by the path floors take (`_lay_floor_grid`, `_grid_faces`), for down-facing faces and with a roof's signs. A corridor's roof keeps the world's grid.
- [ ] `tests/test_covered_floors.py`: in a box room and an Outline room of whole panels a panel starts on each wall, to 0.01 of a repeat; in a room that isn't, both sides are cut the same; a natural roof keeps its UVs.
- [ ] The twelve random zones built with it: `ceilfit.py` (copy it with `lib.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\faults\`) finds all 23 whole-panel roofs starting on their walls, from none.
- [ ] Nothing but UVs moves: the same corners and faces zone by zone, but for corners copied where a roof meets another surface.
- [ ] Before and after pictures of `room_0` in the fortress and in the wizard's lair from one place each, looked at, and described in the commit body.
- [ ] One `Behaviour:` commit with the corpus and pins re-recorded; `check_commits` clean; quick tier under the lock.

## Pitfalls
- The wizard's lair has four coffers to a picture: centring by the whole picture may cut a coffer where centring by the coffer would not. Read the panel's size where the recipe or the texture sheet gives it, and say what you did.
- `_grid_faces` copies a corner it shares with another face: a roof shares corners with nothing it should drag along.
- Two or more rooms may share a roof material with different grids; the grid is a room's, not a material's.

## Result
