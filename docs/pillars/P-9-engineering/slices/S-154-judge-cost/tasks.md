# Tasks — S-154 Judge cost (roadmap step 154)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-154-judge-cost/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Cache the judge
  - Card: [cards/01-cache.md](cards/01-cache.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the breach judge and `_reroute_stair`'s callers only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
