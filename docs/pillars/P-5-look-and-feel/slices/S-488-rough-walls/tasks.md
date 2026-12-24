# Tasks — S-488 Rough walls that lean in (roadmap step 488)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards", "Tests" and "The re-architecture". Trailer
`Task: S-488-rough-walls/<n>`.

Tasks 1 and 2 change no build. Tasks 3 and 4 are `Behaviour:` changes in files phase 5 holds, allowed here in the gap before its step 5 ([`requirements.md`](requirements.md#held-files)). Each branch stops at the quick tier, under `python scripts/heavy.py run`; the gate and full runs are the lead's batch.

Expected merges into master: 3. `agent/s488rules` (tasks 1 and 2), `agent/s488relief` (task 3), `agent/s488galleries` (tasks 4 and 5). All three land before phase 5's step 5 opens.

## Tasks

- [x] 1. The relief table in the wall styles
  - Card: [cards/01-relief-rules.md](cards/01-relief-rules.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/walls/rough.toml`, `rules/walls/hewn.toml`, `rules/_templates/walls.toml`, `generators/wall_styles.py`, `tests/test_wall_styles.py`, `docs/TOPOLOGY_RULES.md`

- [x] 2. Decor reads a leaning wall
  - Card: [cards/02-readers.md](cards/02-readers.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/room_context.py`, `generators/builder.py` (`_on_wall`, `WALL_MOVE`), `tests/test_room_context.py`, `tests/test_decor_builds.py`

- [ ] 3. Natural walls lean in
  - Card: [cards/03-relief-pass.md](cards/03-relief-pass.md)
  - Type: agent · Size: M · Depends: 1, 2
  - Owns: `generators/wall_relief.py` (new), `generators/geometry.py` (`build_mesh` only), `scripts/parts.toml`, `tests/test_wall_relief.py` (new), `tests/test_walls_build.py`; the corpus, room fixtures and pins the card names, re-recorded

- [ ] 4. A gallery's short sections and cut bends
  - Card: [cards/04-galleries.md](cards/04-galleries.md)
  - Type: agent · Size: M · Depends: 3
  - Owns: `generators/geometry.py` (`ROUGH_SPACING` only), `generators/mesh/passage/winding.py`, `tests/test_winding_mesh.py`, `tests/test_rough_corridors.py`, `tests/test_hall_length.py`; the corpus, room fixtures and pins the card names, re-recorded

- [ ] 5. The look's section
  - Card: [cards/05-acceptance.md](cards/05-acceptance.md)
  - Type: agent · Size: S · Depends: 3, 4
  - Owns: `docs/acceptance/LOOKS.md`

- [ ] 6. Look: a cave, a mine's gallery and a hewn hall
  - Card: [cards/06-look.md](cards/06-look.md)
  - Type: human · Size: S · Depends: 5
  - Owns: —

- [ ] 7. Close
  - Card: [cards/07-close.md](cards/07-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/SITTING.md, docs/ARCHITECTURE.md, this slice
  - Where: MAIN checkout
