# Tasks — S-80 Edit tint (roadmap step 80)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-80-edit-tint/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Tint shape
  - Card: [cards/01-tint.md](cards/01-tint.md)
  - Type: agent · Size: M · Depends: —
  - Owns: web/src/scene.ts (the tint only), generators/edits.py (the tint record only), their tests

- [x] 2. District ids
  - Card: [cards/02-districts.md](cards/02-districts.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/edits.py (room-changing ops only), its tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-80-edit-tint.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
