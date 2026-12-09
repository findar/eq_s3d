# Tasks — S-70 Page follow-ups (roadmap step 70)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-70-page-followups/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Header focus and plan types
  - Card: [cards/01-page.md](cards/01-page.md)
  - Type: agent · Size: M · Depends: —
  - Owns: web/src/controls.ts, web/src/main.ts, web/src/api.ts, web/src/panel.ts, web tests

- [x] 2. Race homes as rule data
  - Card: [cards/02-races.md](cards/02-races.md)
  - Type: agent · Size: S · Depends: —
  - Owns: ai/expand.py, rules/topology/themes.toml, their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-70-page-followups.md, its row in docs/acceptance/README.md

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
