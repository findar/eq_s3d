# Tasks — S-290 District seams (roadmap step 290)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-290-district-seams/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Seams to the door
  - Card: [cards/01-seams.md](cards/01-seams.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the corridor wall texture pick for bridge and framed stair corridors (find it; name the file in the commit), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
