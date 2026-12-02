# Tasks — S-89 Planner follow-ups (roadmap step 89)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-89-planner-followups/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Readout and words
  - Card: [cards/01-readout.md](cards/01-readout.md)
  - Type: agent · Size: S · Depends: —
  - Owns: web/src/panel.ts (the readout only), web/index.html (tooltips and the Theme select's labels only), web tests

- [x] 2. Planners
  - Card: [cards/02-planners.md](cards/02-planners.md)
  - Type: agent · Size: S · Depends: —
  - Owns: ai/llm_planner.py, ai/expand.py (a race's home theme only), their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-89-planner-followups.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look (waiting on the user)
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
