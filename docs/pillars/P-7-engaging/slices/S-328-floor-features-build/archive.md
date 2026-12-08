# Archive — S-328 Floor features build

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Pools of every kind: lava fissures, sunk water pools, flush basins and slime pools at the S-320 rates, read by every pool reader | `83d6c704` |
| 2 | Sunken floors with steps and pits with a ramp out (48 and 22 over seeds 1-40), each walked in and out by the gate | `4f1ff745` |
| 3 | The lava set: lavafalls, islands with a footbridge, channels under a Bridge | `f64c80f2` |
| 4 | Acceptance: [step 328](../../../../acceptance/S-328-floor-features-build.md) | `d1f70128` |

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

7. **The lava set** (task 3). A **lavafall** is mesh only (`geometry.lavafall_path`): a forge pool's, at 0.5 drawn from
   its stem, a passable lava strip down the nearest doorless wall run within 2 H of the rim, 2 to 4 H wide, across the
   floor and down the pit's side to the sheet. An **island** is read from its pool, never stored
   (`semantics.lava_islands`): an edit that moves or removes the pool moves or removes it. It stands in a lava forge's
   forge or vault pool at 0.3, its top floor, lava at least 1 H round it and clear of the vent, with a footbridge 2 H wide
   toward the nearest door, cut at the rim so it ends on the floor's own edge (a landing past the rim left the slab's
   sides under the floor: open seams). The gate walks onto it ("island <n> can't be walked onto"), its walk starting off
   the room's pools: an island's top is at the floor's height, so starting from every floor-height face read it reached
   with no footbridge at all. The island bar is on
   the **built** pool, 0.15 of the floor: the design's 0.35 is the drawn share, and built pools come out at 0.05 to 0.27.
   A **channel under a Bridge**: in a forge a corridor's Bridge crosses, at 0.6 (drawn after every other draw, so no
   other pool moves) the pool is first tried as a channel on the deck's line across the room, long along the Bridge
   and passing under its slot. Only this channel may lie under a slot (the grid keeps slots taken), and it keeps each
   of the Outline's throats joined, as a water pool does (mine_delve 36's channel first cut one off).
8. **Owns (task 3):** `analyzer/traverse.py` (`check_features` judges islands, `outline_checks` takes islanded rooms) is
   task 2's file, widened here for the design's island check.

## Follow-ups

- Adding a basin, a slime pool or a fissure by an edit: `ai/edits.py`'s `REGION_KINDS` names only water, lava and ice (taking any pool out works).
- Cuts drop often (seeds 1-40 of tomb, wizard lair, cave, ice keep and fortress: 29 of 137 sunken asks and 18 of 55 pit
  asks placed; a summoning hall's 4 of 44): a room's own solids (a pillar ring, a centre plinth) and its Spine leave no flat clear box at the
  cut's share. Carving the cut before the solids in rooms whose recipe names one would place more.
- A guard post's pit (ice keep) never fit in seeds 1-40 (4 asks, all dropped).
- An island carries no POI yet (the design's hoard on the island, a treasure or boss POI), and the **Map**
  (`generators/mapview.py`, `generators/topology/draw.py`) draws neither islands nor footbridges.
- The steam emitter sidecar (vents within 16 u of lava): left out of this build, as asked.
