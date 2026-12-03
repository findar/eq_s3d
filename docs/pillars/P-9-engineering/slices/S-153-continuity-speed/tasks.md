# Tasks — S-153 Continuity speed (roadmap step 153)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-153-continuity-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Continuity
  - Card: [cards/01-continuity.md](cards/01-continuity.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/traverse.py (`corridor_continuity` and what only it calls), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
