# Tasks — S-275 Notch copies (roadmap step 275)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-275-notch-copies/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Drop unused copies
  - Card: [cards/01-copies.md](cards/01-copies.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/outdoor_dungeon.py (`build_outdoor_ter`'s vertex table only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
