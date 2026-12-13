# Tasks — S-429 Roof variety (roadmap step 429)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-429-roof-variety/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Froglok and sarnak roofs fall like stock
  - Card: [cards/01-roofs.md](cards/01-roofs.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/outline.py` (the roof fall), the roof parts of `generators/geometry.py` only if the fall is set there, the froglok and sarnak wall styles in `rules/` (name the file in the commit), their tests; goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-429-roof-variety.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
