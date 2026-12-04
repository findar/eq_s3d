# Tasks — S-208 Judge hall cap (roadmap step 208)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-208-judge-hall-cap/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Cap in the judge
  - Card: [cards/01-cap.md](cards/01-cap.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_judged_links` and the breach pass's choice only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
