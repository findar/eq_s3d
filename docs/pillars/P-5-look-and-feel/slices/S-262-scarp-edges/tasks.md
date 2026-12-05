# Tasks — S-262 Scarp edges (roadmap step 262)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-262-scarp-edges/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Wandering scarps
  - Card: [cards/01-scarp.md](cards/01-scarp.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/wilderness/synth.py (the scarp's edge only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
