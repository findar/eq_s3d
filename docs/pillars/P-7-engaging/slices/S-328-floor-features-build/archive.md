# Archive — S-328 Floor features build

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Floor features build is step 328** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A pool's form is its stem's prefix** (task 1, `semantics.pool_form`): `lava_` (step 246), `fissure_` (lava, sheet 1 u and bed 2 u down: a step), `pool_` (sunk water: a flooded room's, or a feature's), `basin_` (flush water, bed at most 2.5 u down: waded) and `slime_` (water drawn `liquid_slime`, flush or sunk). A sump's slime flood is a `mire_` region. Every reader of pools (`lava_pools`, `lava_rims`, `check_outline`, the mesh, resize, edits) reads them all.
3. **Pool rates are a table in `semantics.FLOOR_POOLS`**, not `layouts.toml` lines (task 1): pools ride regions, placed by `settle_lava` when `_dress_rooms` runs, drawn from the rooms seed and each room, scaled by the Features control and the room's `structure` Scale as a recipe line is. A room takes at most one feature pool besides its Room_Type's own; a pool that doesn't fit is left out quietly. A room's other pools cut its grid's floor when a pool is seated (`_lava_grid`), so a forge's fissures keep off its lava.
4. **Owns:** task 1 also touched `tests/test_lava_pools.py` (its forge test reads the forge's own `lava` pools; fissures are tested in `tests/test_floor_pools.py`) and recaptured `tests/test_topology_levels.py`'s temple spec hash. A gnoll temple now has pools, so four tests that read a
   temple build widened to its liquids, checks unchanged: `test_flooded_rooms` (a sump's flood may be slime),
   `test_wall_textures` (a pool's liquid is used), `test_texel_density` and `test_texture_conformance` (room surfaces only;
   a liquid has no recipe). `test_decor_builds`' diagonal-lane test builds with `FLOOR_POOLS` empty (cave 191's crystal
   grotto pool took its dais's end). `textures/library.py` gains `slime` in `LIQUIDS` and `LIQUID_KINDS` (the water
   picture, tinted). Four room records re-recorded, one room each (a shrine, two forges, an ossuary takes a pool).

5. **Floor cuts are recipe lines placed last** (task 2): `sunken` and `pit` lines in `layouts.toml`, which
   `room_layouts.place` takes after every other line, the shared clutter too, so every solid draws as before (only a
   room that takes a cut moves). A cut is a hole with sides down to a bed (`geometry._room_cuts`, a pool of kind `dry`
   with no sheet); a sunken floor's steps are blocks on its bed, a pit's ramp a lane down one long side in pieces of at
   most `MAX_SEG_RISE`. A sunken floor stops at 7.5 u (inside the gate's 8 u floor band). A room with a feature pool
   takes no cut. A line may name `themes` (a guard post's pit only in an ice keep).
6. **Owns (task 2):** `tests/test_features_sweep.py`'s f9 "solid" share skips cuts (`NOT_SOLID`: a cut is no solid);
   `tests/test_decor_builds.py`'s tomb golden recaptured (room_2 takes a sunken floor; with `_cut` off it is the old
   hash); `outdoor_tomb_goblin` room record re-recorded (its ritual chamber's sunken floor); `generators/topology/draw.py`'s
   room plan gains colours for the two cuts (it indexed by kind and raised on one).

## Follow-ups

- Adding a basin, a slime pool or a fissure by an edit: `ai/edits.py`'s `REGION_KINDS` names only water, lava and ice (taking any pool out works).
- Cuts drop often (seeds 1-40 of tomb, wizard lair, cave, ice keep and fortress: 29 of 137 sunken asks and 18 of 55 pit
  asks placed; a summoning hall's 4 of 44): a room's own solids (a pillar ring, a centre plinth) and its Spine leave no flat clear box at the
  cut's share. Carving the cut before the solids in rooms whose recipe names one would place more.
- A guard post's pit (ice keep) never fit in seeds 1-40 (4 asks, all dropped).
