# Tasks — S-297 Outdoor seams (roadmap step 297)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-297-outdoor-seams/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Read outdoor meshes
  - Card: [cards/01-outdoor.md](cards/01-outdoor.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/floor_seams.py (reading the outdoor backend's mesh only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
