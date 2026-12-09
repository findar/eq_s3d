# Tasks — S-346 Entryways (roadmap step 346)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-346-entryways/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Survey stock entryways
  - Card: [cards/01-survey.md](cards/01-survey.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/ (a survey script), docs/pillars/P-7-engaging/slices/S-346-entryways/design.md, their tests

- [x] 2. Build the entryway
  - Card: [cards/02-build.md](cards/02-build.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the entrance room's way in), generators/geometry.py (only if the passage needs a new piece), generators/builder.py (the safe point), their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-346-entryways.md, its row in docs/acceptance/README.md

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
