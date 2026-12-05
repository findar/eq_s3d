# Tasks — S-261 Sites by place (roadmap step 261)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-261-sites-by-place/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Seat Sites by place
  - Card: [cards/01-sites.md](cards/01-sites.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/sites/placement.py, its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
