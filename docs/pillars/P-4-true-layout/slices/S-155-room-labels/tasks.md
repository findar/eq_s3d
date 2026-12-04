# Tasks — S-155 Room labels (roadmap step 155)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-155-room-labels/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Stack room labels
  - Card: [cards/01-stack.md](cards/01-stack.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/mapview.py (room label placement only), tests/test_mapview_layers.py

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
