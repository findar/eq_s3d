# Tasks — S-252 Floor joins (roadmap step 252)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-252-floor-joins/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Corridor end floors
  - Card: [cards/01-ends.md](cards/01-ends.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (the corridor's end floor only), its tests

- [x] 2. Lava bed joins
  - Card: [cards/02-bed.md](cards/02-bed.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: generators/geometry.py (the sunk lava pool only), its tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
