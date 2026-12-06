# Tasks — S-269 Scarp ends (roadmap step 269)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-269-scarp-ends/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Ease the ends
  - Card: [cards/01-ends.md](cards/01-ends.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/wilderness/synth.py (the scarp's end lanes only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
