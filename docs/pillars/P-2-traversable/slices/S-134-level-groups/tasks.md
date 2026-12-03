# Tasks — S-134 Level groups (roadmap step 134)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-134-level-groups/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Level groups
  - Card: [cards/01-groups.md](cards/01-groups.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/layout.py (`_assign_stacked_elevation` only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
