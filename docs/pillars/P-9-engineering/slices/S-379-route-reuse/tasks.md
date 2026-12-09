# Tasks — S-379 Route reuse (roadmap step 379)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-379-route-reuse/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Plan each route once
  - Card: [cards/01-reuse.md](cards/01-reuse.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the seat count's reach and the routes it plans), generators/geometry.py only if a stair plan needs a cache key, their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
