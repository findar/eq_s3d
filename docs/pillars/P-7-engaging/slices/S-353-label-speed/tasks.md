# Tasks — S-353 Label speed (roadmap step 353)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-353-label-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Fast labels
  - Card: [cards/01-speed.md](cards/01-speed.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/mapview.py (`_free_spot` and the label placement), generators/layout.py only if the entryway's own placement is the cost, their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
