# Tasks — S-226 Shared levels (roadmap step 226)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-226-shared-levels/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Own storeys
  - Card: [cards/01-own.md](cards/01-own.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_near_storeys` and the breach pass's pair choice only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
