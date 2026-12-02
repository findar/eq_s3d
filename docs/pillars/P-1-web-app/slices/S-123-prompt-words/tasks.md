# Tasks — S-123 Prompt words (roadmap step 123)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-123-prompt-words/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Outdoor dungeon words
  - Card: [cards/01-outdoor.md](cards/01-outdoor.md)
  - Type: agent · Size: S · Depends: —
  - Owns: ai/rule_planner.py (zone-type scoring only), its tests

- [ ] 2. Layout words
  - Card: [cards/02-layout.md](cards/02-layout.md)
  - Type: agent · Size: S · Depends: —
  - Owns: ai/rule_planner.py (layout and rule-set words only), its tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
