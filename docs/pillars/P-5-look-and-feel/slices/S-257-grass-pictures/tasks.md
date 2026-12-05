# Tasks — S-257 Grass pictures (roadmap step 257)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-257-grass-pictures/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Dry grass picture
  - Card: [cards/01-dry.md](cards/01-dry.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/textures/library.py (the drygrass pick and its look only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
