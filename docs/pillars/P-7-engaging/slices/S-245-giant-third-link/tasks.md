# Tasks — S-245 Giant third link (roadmap step 245)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-245-giant-third-link/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Third link on one Level
  - Card: [cards/01-third.md](cards/01-third.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the breach and link passes only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
