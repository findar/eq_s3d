# Tasks — S-279 Stair tier cap (roadmap step 279)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-279-stair-tier-cap/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Cap the tier
  - Card: [cards/01-cap.md](cards/01-cap.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_add_breaches`' longer-stair tier only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
