# Tasks — S-136 Column count (roadmap step 136)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-136-column-count/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Column count
  - Card: [cards/01-count.md](cards/01-count.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/shafts.py (`shaft_fits` and the share only), generators/geometry.py (the water column's pick only), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
