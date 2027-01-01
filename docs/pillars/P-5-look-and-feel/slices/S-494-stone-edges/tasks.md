# Tasks — S-494 Stone that meets its edges (roadmap step 494)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards", "Tests" and "The re-architecture". Trailer
`Task: S-494-stone-edges/<n>`.

Tasks 1 to 4, 8 and 10 to 12 are `Behaviour:` changes. Tasks 1 and 2 go on one branch with [step 493's task 6](../S-493-roofs-match-walls/tasks.md); tasks 3, 10, 4 and 8, in that order, on another. The two branches share no file but the corpus and `mesh/rooms.py`, so they can be worked side by side. Task 11 came later and goes on the branch of [S-500 task 15](../S-500-misfits/tasks.md), after it. Task 12 goes last on the branch of [S-493 task 7](../S-493-roofs-match-walls/tasks.md). The corpus is re-recorded last in each: merge master first, then record. Each branch stops at the quick tier, under `python scripts/heavy.py run`; the gate and full runs are the lead's batch.

Expected merges into master: 4.

## Tasks

- [x] 1. Frames on every laid wall
  - Card: [cards/01-frames.md](cards/01-frames.md)
  - Type: agent · Size: S · Depends: S-493/1
  - Owns: `generators/semantics.py` (`_apply_tag_materials` only), `generators/wall_styles.py` (one call), `tests/test_tag_materials.py`, `tests/test_door_frame_sides.py`, `tests/test_outdoor_levels.py`, `tests/test_topology_levels.py`, `tests/test_graph_drops.py`; the corpus and pins, re-recorded

- [x] 2. A threshold, not a strip of wall
  - Card: [cards/02-threshold.md](cards/02-threshold.md)
  - Type: agent · Size: M · Depends: 1
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/geometry.py` (`sill_material`, `register_sill`, `DOOR_SILL_DEPTH` only), `generators/mesh/floors.py` (`_lay_door_sills`, `_cut_sill` only), `styles/texture_sheet.json` (the door frame's "what" only), `tests/test_covered_floors.py`; the corpus and pins, re-recorded

- [x] 3. Pit and pool sides
  - Card: [cards/03-sides.md](cards/03-sides.md)
  - Type: agent · Size: S · Depends: S-489/3
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/mesh/liquids.py` (`_add_lava` only), `generators/mesh/features.py` (`_add_sunken_steps`, `_add_cut_ramp`, and the two calls of them in `_add_features`), `tests/test_lava_pools.py`, `tests/test_floor_cuts.py`; the corpus and pins, re-recorded

- [x] 4. Carvings shown whole
  - Card: [cards/04-panels.md](cards/04-panels.md)
  - Type: agent · Size: M · Depends: —
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/textures/matched.py`, `generators/textures/factory.py`, `generators/textures/brief.py` (`carving` only), `generators/mesh/rooms.py` (`_set_walls` only), `tests/test_matched_walls.py`, `tests/test_theme_brief.py`; the corpus and pins, re-recorded

- [x] 5. The look's section
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 8, 10, 12, S-497/14
  - Owns: docs/acceptance/LOOKS.md

- [x] 6. Look: thresholds and pit sides
  - Card: [cards/06-human.md](cards/06-human.md)
  - Type: human · Size: S · Depends: 5

- [x] 7. Close
  - Card: [cards/07-close.md](cards/07-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout

- [x] 8. A panel sits in the bond
  - Card: [cards/08-bond.md](cards/08-bond.md)
  - Type: agent · Size: M · Depends: 4
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/textures/matched.py`, `generators/mesh/rooms.py` (`_set_walls` only), `tests/test_matched_walls.py`; the corpus and pins, re-recorded

- [x] 9. Pick: a lava pool's vent
  - Card: [cards/09-pick-vent.md](cards/09-pick-vent.md)
  - Type: human · Size: S · Depends: —

- [x] 10. The vent, low
  - Card: [cards/10-vent.md](cards/10-vent.md)
  - Type: agent · Size: S · Depends: 3, 9
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/geometry.py` (the `VENT_` numbers only), `generators/mesh/liquids.py` (`_add_lava`, `_add_vent` only), `tests/test_lava_pools.py`, `tests/test_closed.py` (the vent's test and its imports only); the corpus and pins, re-recorded

- [x] 11. Rock runs on round a pillar
  - Card: [cards/11-round-pillars.md](cards/11-round-pillars.md)
  - Type: agent · Size: S · Depends: S-500/15
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/mesh/features.py` (`_add_solid`, `_add_features` only), `tests/test_feature_mesh.py`, `tests/test_wall_texel.py` (which faces it measures); the corpus and pins, re-recorded

- [x] 12. Small slips at doors and corners
  - Card: [cards/12-door-slips.md](cards/12-door-slips.md)
  - Type: agent · Size: S · Depends: S-493/7, S-497/18
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/geometry.py` (`_mouth_draws`, `room_mouths` and the `MOUTH_` numbers only), `generators/mesh/rooms.py` (`_surround_doors`, `add_outline_room`, `_wall_over_door` only), `tests/test_door_slips.py` (new), `tests/test_floor_joins.py`, `tests/test_closed.py`; the corpus and pins, re-recorded

- [x] 13. Sills, stair rails and twin doorways
  - Card: [cards/13-sills-rails-lintels.md](cards/13-sills-rails-lintels.md)
  - Type: agent · Size: M · Depends: 12, S-497/20, S-502/5
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/mesh/floors.py` (`_cut_sill` only), `generators/mesh/bridges.py` (`_well_rail` only), `generators/mesh/rooms.py` (`_surround_doors` only), `tests/test_door_slips.py`, `tests/test_stair_geometry.py` (the rail's width helper and its test, allowed by the lead on 2026-12-26); the corpus and pins, re-recorded

- [x] 14. No doorstep of another stone
  - Card: [cards/14-no-doorstep.md](cards/14-no-doorstep.md)
  - Type: agent · Size: M · Depends: 6
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/mesh/floors.py` and `generators/geometry.py` (the door sill's parts only), `generators/mesh/passage/route.py` (its one call), `scripts/check_mesh.py`, `scripts/check_passage.py`, `tests/test_covered_floors.py`, `tests/test_closed.py`, `tests/test_door_slips.py` (their sill tests only), the pins and the corpus, re-recorded; `docs/pillars/P-5-look-and-feel/DESIGN.md` (its door sill lines only)
