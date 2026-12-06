# Tasks — S-282 Cap as built (roadmap step 282)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-282-cap-as-built/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Hold the cap
  - Card: [cards/01-hold.md](cards/01-hold.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_reroute_stair` and the passes after the breach pass, the stair cap only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
