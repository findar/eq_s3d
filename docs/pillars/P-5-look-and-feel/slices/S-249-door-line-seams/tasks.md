# Tasks — S-249 Door-line seams (roadmap step 249)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-249-door-line-seams/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Seams on door lines
  - Card: [cards/01-seams.md](cards/01-seams.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the module that assigns room and corridor surface materials (name it in the first commit), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
