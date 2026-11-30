# Tasks — S-50 Edit follow-ups (roadmap step 50)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-50-edit-followups/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. A rebuild keeps the edits
  - Card: [cards/01-rebuild.md](cards/01-rebuild.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/edits.py, generators/rebuild.py, tests/test_edits*.py, tests/test_partial_rebuild.py

- [ ] 2. The tint follows the rooms
  - Card: [cards/02-tint.md](cards/02-tint.md)
  - Type: agent · Size: M · Depends: —
  - Owns: where the edit tint is drawn (name it in the first commit; stop and ask if it is generators/mapview.py or web/src/api.ts, which step 48 owns), its tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-50-edit-followups.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
