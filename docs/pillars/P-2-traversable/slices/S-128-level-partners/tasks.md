# Tasks — S-128 Level partners (roadmap step 128)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-128-level-partners/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Level partners
  - Card: [cards/01-partners.md](cards/01-partners.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/layout.py (`_assign_stacked_elevation` only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
