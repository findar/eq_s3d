# Tasks — S-199 Outdoor layouts (roadmap step 199)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-199-outdoor-layouts/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Fewer lay-outs
  - Card: [cards/01-layouts.md](cards/01-layouts.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outdoor_dungeon.py (`plan_dungeon`, `plan_at`, `toward` only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
