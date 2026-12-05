# Tasks — S-259 Kobold paths (roadmap step 259)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-259-kobold-paths/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Breathing paths
  - Card: [cards/01-breathe.md](cards/01-breathe.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/geometry.py (the pit builder's path width only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
