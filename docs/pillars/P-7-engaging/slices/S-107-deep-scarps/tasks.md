# Tasks — S-107 Deep scarps (roadmap step 107)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-107-deep-scarps/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Shallow under a scarp
  - Card: [cards/01-scarp.md](cards/01-scarp.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outdoor_dungeon.py (the scarp layout fit only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
