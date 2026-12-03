# Tasks — S-152 Labels apart (roadmap step 152)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-152-labels-apart/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Keep labels apart
  - Card: [cards/01-apart.md](cards/01-apart.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/mapview.py (label placement only), tests/test_mapview_layers.py or its own test file

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
