# Archive — S-284 Cover causes

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Cover causes is step 284** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A collapse patch gathers round the gallery's boulders** (task 1, `ec2a6522`): the debris a `collapsed_gallery`
   stands is its `boulder` Features (`rules/rooms/layouts.toml`; prop hints are never geometry). Each boulder of a
   built-floored gallery takes a `rubble` patch, its footprint grown by `covered.PATCH_REACH` (14.5 u) out to the tile
   grid; a gallery whose debris line drew no boulder stays plain, and a natural District's gallery is rock already. One room recording moved (`outdoor_tomb_goblin` room_6: wall
   faces 111 to 133, the patch's cuts at the wall feet), recaptured in `7cbabb8d`.
3. **A cover's amount is in its name's row, not its set** (task 2, `6eccc800`): `<floor>_covered_<ground>` is a band's
   door row (0.6), `_thin` the row behind (0.3), `_whole` a whole floor (0.25); `covered_parts` reads all three as
   `(floor, ground)`, so the builder and the recipe path need no change. It also fixes a band on an `abandoned` set,
   which took the whole floor's quarter.
4. **A band is two courses deep** (task 2): the far line is the grid line nearest 29 u between 1.5 and 2.5 tiles
   (`covered.BAND_TILES`, was 0.5 to 2), the row behind its last whole tile and the door row the rest (half a tile to a
   tile and a half). With 14.1 u tiles a band stays about 28 u; with 28.1 u tiles it is 42 to 70 u.
5. **The seam check is a test helper** (task 3, `52fcfa8a`): `floor_seams` in `tests/test_covered_floors.py` (the
   task's Owns), a 1 u column raster of ground faces that skips pairs a room's wall stands between; a seam is cover,
   door (2.5 u of a doorway's line), slope (5 degrees) or off. Over the 40 builds named: door 61, cover 17, none off.

## Follow-ups

- **The seam check never met a slope break:** no seed named built rough ground rising round a laid floor, so the
  `slope` class is untested on a real build; a cave District beside a laid one (a raced cave plan) would.
- **The seam check lives in a test:** a gate-style check in `analyzer/` or `generators/transitions.py` (beside
  `wall_seams`) would let a sweep or the walk gate report it.
- Not looked at in 3D or the client: the collapse patches, the two-row bands, the `_whole` floors.
