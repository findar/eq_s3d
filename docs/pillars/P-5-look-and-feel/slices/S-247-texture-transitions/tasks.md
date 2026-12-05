# Tasks — S-247 Texture transitions (roadmap step 247)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-247-texture-transitions/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Transition survey
  - Card: [cards/01-survey.md](cards/01-survey.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/texture_transition_survey.py (new), this slice's design.md, the survey's test

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
