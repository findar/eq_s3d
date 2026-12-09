# Tasks — S-86 Outdoor follow-ups (roadmap step 86)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-86-outdoor-followups/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Approach clear
  - Card: [cards/01-clear.md](cards/01-clear.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/outdoor_dungeon.py (`APPROACH_CLEAR` only), its tests

- [x] 2. Host sizes and the unbacked gap
  - Card: [cards/02-sizes.md](cards/02-sizes.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/wilderness/matrix.py, its tests

- [x] 3. Docs and comments
  - Card: [cards/03-docs.md](cards/03-docs.md)
  - Type: agent · Size: S · Depends: —
  - Owns: docs/TOPOLOGY_RULES.md, rules/topology/README.md, scripts/record_worlds.py (comments only)

- [x] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-86-outdoor-followups.md, its row in docs/acceptance/README.md

- [x] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [x] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
