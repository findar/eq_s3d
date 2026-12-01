# Tasks — S-83 Headroom and seams (roadmap step 83)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-83-headroom-seams/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Headroom
  - Card: [cards/01-headroom.md](cards/01-headroom.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/traverse.py (standable faces only), its tests

- [x] 2. Seams through walls
  - Card: [cards/02-seams.md](cards/02-seams.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/traverse.py (the seam rule only), its tests

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
