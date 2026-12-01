# Tasks — S-82 Page and words (roadmap step 82)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-82-page-words/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Page focus and types
  - Card: [cards/01-page.md](cards/01-page.md)
  - Type: agent · Size: S · Depends: —
  - Owns: web/src/api.ts, web/src/scene.ts (the sidecar type only), web/src/main.ts (Generate's finish only), docs/acceptance/S-46-cli-planner.md (its Reference only), web tests

- [x] 2. Topology words
  - Card: [cards/02-words.md](cards/02-words.md)
  - Type: agent · Size: S · Depends: —
  - Owns: ai/rule_planner.py (the topology words only), its tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-82-page-words.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
