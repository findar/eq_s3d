# Tasks — S-302 Ladder wood (roadmap step 302)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-302-ladder-wood/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Zone's wood
  - Card: [cards/01-wood.md](cards/01-wood.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/ladder.py (the ladder's material only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
