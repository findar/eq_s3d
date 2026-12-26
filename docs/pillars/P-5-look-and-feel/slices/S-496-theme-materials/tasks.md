# Tasks — S-496 Four themes get their own stone (roadmap step 496)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-496-theme-materials/<n>`.

Task 3 is four `Behaviour:` commits, one a theme, each with the corpus re-recorded.

Expected merges into master: 2: the stage, then the four themes with their pictures. Task 6's branch is not merged alone: task 3 goes on from it.

## Tasks

- [x] 1. A stage for the candidates
  - Card: [cards/01-stage.md](cards/01-stage.md)
  - Type: agent · Size: M · Depends: S-498/1, S-493/1, S-501/1
  - Owns: this slice's `candidates/` (new)

- [x] 5. Five painted sets a theme
  - Card: [cards/05-painted-sets.md](cards/05-painted-sets.md)
  - Type: agent · Size: L · Depends: 1, S-500/13
  - Owns: nothing here: its sheets go to the main checkout's `output/`
  - Where: the art pipeline's session

- [x] 2. Pick one a theme
  - Card: [cards/02-pick.md](cards/02-pick.md)
  - Type: human · Size: S · Depends: 5

- [x] 6. The picked sets, in the pack
  - Card: [cards/06-picked-sets.md](cards/06-picked-sets.md)
  - Type: agent · Size: M · Depends: 2, S-500/14
  - Owns: `packs/painted_all/`
  - Where: the art pipeline's session, on a branch the lead makes

- [ ] 3. The picks go in
  - Card: [cards/03-picks.md](cards/03-picks.md)
  - Type: agent · Size: M · Depends: 2, 6
  - Owns: `rules/themes/mine_delve.toml`, `rules/themes/warren.toml`, `rules/themes/war_city.toml`, `rules/themes/corrupted_sanctum.toml`, `rules/_templates/themes.toml`, `scripts/equiv.py` (`cp_dungeon`'s seed only), `styles/texture_sheet.json`, `tests/test_theme_files.py`, `tests/test_district_purposes.py`, `tests/test_door_frame_sides.py`, `tests/test_wall_textures.py`, `tests/test_hidden_walls.py`, `tests/test_texel_density.py`, `tests/test_hall_length.py`, `tests/test_door_width_ceiling.py`, `tests/test_corridor_clearance.py`, `tests/test_junctions.py`, `tests/test_theme_colours.py` and `tests/test_rails.py` (those four themes' lines, and only where master has the file by then: step 500's task 6 and step 497's task 11 make them), in any other test a zone's seed or these four themes' lines, `docs/acceptance/LOOKS.md` (the rooms an open look names); the corpus, the room recordings, the texture gallery, `tests/fixtures/material_snapshot.json`, goldens and pins, made again

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 5, 6
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
