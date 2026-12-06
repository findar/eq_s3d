# Tasks — S-301 Door sill (roadmap step 301)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-301-door-sill/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Lay a sill
  - Card: [cards/01-sill.md](cards/01-sill.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (the corridor's floor at its far door only), generators/textures/library.py (a sill material only if one is needed), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
