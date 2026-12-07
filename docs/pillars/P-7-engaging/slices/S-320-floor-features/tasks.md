# Tasks — S-320 Floor features (roadmap step 320)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-320-floor-features/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Survey and design
  - Card: [cards/01-survey.md](cards/01-survey.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/floor_feature_survey.py (new), docs/pillars/P-7-engaging/slices/S-320-floor-features/design.md

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
