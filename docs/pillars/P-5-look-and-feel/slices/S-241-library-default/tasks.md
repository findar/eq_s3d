# Tasks — S-241 Library default (roadmap step 241)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-241-library-default/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Library everywhere
  - Card: [cards/01-default.md](cards/01-default.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/textures/factory.py (the default only), the build goldens it moves, its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
