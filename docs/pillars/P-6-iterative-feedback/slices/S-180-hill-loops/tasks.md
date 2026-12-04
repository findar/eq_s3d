# Tasks — S-180 Hill loops (roadmap step 180)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-180-hill-loops/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Loops under the hill
  - Card: [cards/01-loops.md](cards/01-loops.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/edits.py (the `more loops` path for outdoor dungeons only), tests/test_edits_outdoor.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
