# Tasks — S-310 Edit dug climbs (roadmap step 310)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-310-edit-dug-climbs/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Dig short edit climbs
  - Card: [cards/01-dig.md](cards/01-dig.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/edits.py (the joined stair's route only), tests/test_edits_outdoor.py

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
