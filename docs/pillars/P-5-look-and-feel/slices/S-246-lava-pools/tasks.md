# Tasks — S-246 Lava pools (roadmap step 246)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-246-lava-pools/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Design
  - Card: [cards/01-design.md](cards/01-design.md)
  - Type: agent · Size: S · Depends: —
  - Owns: this slice's design.md only

- [x] 2. Pools and channels
  - Card: [cards/02-build.md](cards/02-build.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/semantics.py (the lava region only), ai/expand.py (`_add_regions` lava only), generators/geometry.py (a sunk lava pool only), their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-246-lava-pools.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
