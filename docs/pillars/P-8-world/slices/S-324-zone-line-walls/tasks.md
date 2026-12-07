# Tasks — S-324 Zone line walls (roadmap step 324)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-324-zone-line-walls/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Survey and design
  - Card: [cards/01-survey.md](cards/01-survey.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/zone_wall_survey.py (new), docs/pillars/P-8-world/slices/S-324-zone-line-walls/design.md

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
