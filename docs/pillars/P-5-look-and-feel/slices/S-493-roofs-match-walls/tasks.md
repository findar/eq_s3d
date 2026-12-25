# Tasks — S-493 Roofs and floors match their walls (roadmap step 493)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-493-roofs-match-walls/<n>`.

Task 1 changes builds in every theme with a natural wall: a `Behaviour:` commit, the corpus re-recorded with it.

Expected merges into master: 1.

## Tasks

- [ ] 1. A natural wall brings its own roof
  - Card: [cards/01-rule.md](cards/01-rule.md)
  - Type: agent · Size: M · Depends: S-489/2
  - Owns: `generators/wall_styles.py`, `generators/textures/recipes.py`, `generators/textures/packed.py`, `assets/textures/kenney-retro-fantasy/pack.toml`, `tests/test_wall_textures.py`, `tests/test_pack_textures.py`, `tests/test_texture_recipes.py`; the corpus and pins, re-recorded

- [ ] 2. The look's section
  - Card: [cards/02-look.md](cards/02-look.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/LOOKS.md

- [ ] 3. Look: rock rooms under rock roofs
  - Card: [cards/03-human.md](cards/03-human.md)
  - Type: human · Size: S · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
