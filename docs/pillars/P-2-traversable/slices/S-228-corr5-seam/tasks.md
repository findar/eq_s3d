# Tasks — S-228 Corr 5 seam (roadmap step 228)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-228-corr5-seam/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Close the seam
  - Card: [cards/01-seam.md](cards/01-seam.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (the corridor frame or opening that leaves the seam only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
