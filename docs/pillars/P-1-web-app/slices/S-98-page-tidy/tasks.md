# Tasks — S-98 Page tidy (roadmap step 98)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-98-page-tidy/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Outdoor loop words
  - Card: [cards/01-words.md](cards/01-words.md)
  - Type: agent · Size: S · Depends: —
  - Owns: ai/rule_planner.py, its tests

- [ ] 2. One list, plain names
  - Card: [cards/02-page.md](cards/02-page.md)
  - Type: agent · Size: S · Depends: —
  - Owns: web/src/panel.ts, web/src/api.ts (comments only), the map's District label (name the file), web tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-98-page-tidy.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
