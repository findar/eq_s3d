# Tasks — S-390 Layout review (roadmap step 390)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-390-layout-review/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Measure and propose
  - Card: [cards/01-review.md](cards/01-review.md)
  - Type: agent · Size: M · Depends: —
  - Owns: this slice's design.md; scripts under the scratch folder only

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout

- [ ] 3. HUMAN: pick
  - Card: [cards/03-pick.md](cards/03-pick.md)
  - Type: human · Depends: 1
