# Tasks — S-378 District fill (roadmap step 378)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-378-district-fill/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Fill rooms by District
  - Card: [cards/01-fill.md](cards/01-fill.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/mapview.py (room fills, the District tint, the key's role rows), web/src/ only if the Map's layer toggle needs it, their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-378-district-fill.md, its row in docs/acceptance/README.md

- [ ] 5. Map labels stay apart and inside their rooms
  - Card: [cards/05-map-labels.md](cards/05-map-labels.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/mapview.py` (label placement), `web/src/` only if the page draws these labels, their tests

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2, 5

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
