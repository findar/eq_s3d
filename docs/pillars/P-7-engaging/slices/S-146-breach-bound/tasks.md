# Tasks — S-146 Breach bound (roadmap step 146)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-146-breach-bound/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. One bound
  - Card: [cards/01-bound.md](cards/01-bound.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/layout.py (`_breach_bound` and its callers only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
