# Tasks — S-110 Decor scale (roadmap step 110)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-110-decor-scale/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Tags and catalogue
  - Card: [cards/01-tags.md](cards/01-tags.md)
  - Type: agent · Size: S · Depends: —
  - Owns: rules/decor/tags.toml, rules/decor/catalogue.json (`open_ground` from a re-run screen), their tests

- [x] 2. Bands at stock scale
  - Card: [cards/02-bands.md](cards/02-bands.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/decor/placement.py (fit checks only), scripts/decor_survey.py and scripts/wall_survey.py (the lid reading only), their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-110-decor-scale.md, its row in docs/acceptance/README.md

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
