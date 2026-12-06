# Tasks — S-264 Door rows (roadmap step 264)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-264-door-rows/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Rows on the cut
  - Card: [cards/01-rows.md](cards/01-rows.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/sqlexport.py (the door row's centre only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
