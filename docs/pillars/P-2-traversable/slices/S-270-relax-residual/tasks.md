# Tasks — S-270 Relax residual (roadmap step 270)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-270-relax-residual/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Settle the residual
  - Card: [cards/01-residual.md](cards/01-residual.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/layout.py (`_relax_elevation` and the Z route's rise only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
