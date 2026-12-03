# Tasks — S-131 Stair share (roadmap step 131)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-131-stair-share/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Spiral share
  - Card: [cards/01-share.md](cards/01-share.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/geometry.py (`spiral_pick` and the share draw only), its tests

- [ ] 2. Stair headroom in the gate
  - Card: [cards/02-headroom.md](cards/02-headroom.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/traverse.py (`classify_corridor`'s headroom only), its tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
