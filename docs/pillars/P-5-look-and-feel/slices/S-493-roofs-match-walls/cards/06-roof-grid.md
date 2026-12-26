# 6 — A laid roof is set out from its walls

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-493-Req-5](../requirements.md#s-493-req-5), by [the design](../design.md#a-laid-roof-is-set-out-from-its-walls): in a room with a laid roof, whole panels start at the walls where they fit, and where they don't both sides are cut the same, never to less than half a panel.

## Done when
- [x] `covered.py` has a `roof_grids(spec)` beside `floor_grids`: room id to the point where the roof's grid starts, by the design's rule, for every room whose roof is laid. Its docstring says what it is for.
- [x] How many panels a picture holds a side is in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) (`vault`, `panels`: `rib` 2, `coffered` 4), checked and read by `generators/textures/sheet.py`; every other layout has one. The two literals that draw them in `generators/textures/painters/crafted.py` (`X % 128`, `X % 64`) come from it, with the same pictures byte for byte. `tests/test_texture_sheet.py` `test_the_generator_reads_its_numbers_from_the_sheet` holds them.
- [x] `add_room` lays such a roof's down-facing faces on that grid with a call of its own (`_lay_roof_grid`) beside `_lay_floor_grid`, which returns early where a floor is natural. A corridor's roof keeps the world's grid.
- [x] `tests/test_covered_floors.py`: a box room and an Outline room of whole panels start one on each wall, to 0.01 of a panel; a room a little off (8.03 coffers wide) is still whole, with the difference shared between its two walls; a room of 11.14 panels is cut the same at both sides, to 0.57 of a panel; a natural roof, a city's sky and a roof with no recipe keep their UVs.
- [x] `tests/test_wall_uvs.py` `test_floor_and_ceiling_uvs_read_unmirrored`: a down-facing vertex maps from the world's origin or from a `roof_grids` origin, `u = (x - ox) * scale`, `v = (y - oy) * scale`, one grid a face.
- [x] The first blind look's fortress, wizard's lair, temple and tomb, built again on your branch (copy `F:\Dev Projects\eq_s3d-scratch\evaldraw\build.py`, point its `cwd` at your worktree and its `OUT` at a folder of your own): of the rooms whose walls and roof are laid, whole both ways 13 of 15, 15 of 15, 7 of 10 and 1 of 1, from none, read from the built mesh (`grid` in `...\evaldraw\faults\ceilfit.py`, copied with its `lib.py`).
- [x] Nothing but UVs moves: the same corners and faces zone by zone, but for corners copied where a roof meets another surface.
- [x] Before and after pictures of `room_0` in the fortress and in the wizard's lair from one place each (`analyzer/still.py`), looked at, and described in the commit body.
- [x] `python -m pytest tests/test_covered_floors.py tests/test_wall_uvs.py tests/test_texture_sheet.py tests/test_stair_geometry.py -q -n 0 -m "not slow"`.
- [x] One `Behaviour:` commit with the corpus and pins re-recorded; `check_commits` clean; quick tier under the lock.

## Pitfalls
- A room's sides are whole floor tiles, and a floor's picture repeats every 28.1 u where a roof's repeats every 28.0: so a "whole" room is always a little off, by up to 0.6 u. That is what the rule's tenth of a panel is for.
- `_grid_polys` writes a floor's sign, `v = -(y - oy) * scale`; a roof's is plus. `_grid_faces` picks only faces that face up.
- `_grid_faces` copies a corner it shares with another face: a roof shares corners with nothing it should drag along.
- Two rooms may share a roof material with different grids: the grid is a room's, not a material's.
- `wall_styles` imports `geometry`, so read the natural families from `textures.recipes` (`NATURAL`).
- `mesh/context.py` is not yours: work `roof_grids` out without a new cache field there, or once per build where `add_room` can see it.

## Result

✔ 73e9d9f8 · quick: 11 pins moved and recorded, rerun green; gate and full: lead batch
