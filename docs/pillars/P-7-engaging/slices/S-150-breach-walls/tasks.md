# Tasks — S-150 Breach walls (roadmap step 150)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-150-breach-walls/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Another wall
  - Card: [cards/01-walls.md](cards/01-walls.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the breach and conflict passes only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
