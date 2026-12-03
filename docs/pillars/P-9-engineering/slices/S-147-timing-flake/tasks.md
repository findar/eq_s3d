# Tasks — S-147 Timing flake (roadmap step 147)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-147-timing-flake/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Steady timing
  - Card: [cards/01-steady.md](cards/01-steady.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_texture_conformance.py (that test only)

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
