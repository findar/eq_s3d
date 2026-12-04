# Tasks — S-170 Failed trace (roadmap step 170)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-170-failed-trace/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Layers without a trace
  - Card: [cards/01-trace.md](cards/01-trace.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/mapview.py (the failed-trace path only), tests/test_mapview_layers.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
