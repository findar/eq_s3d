# Tasks — S-266 Scarp notches (roadmap step 266)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-266-scarp-notches/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Blend the back
  - Card: [cards/01-back.md](cards/01-back.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/wilderness/synth.py (the scarp's back heights only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
