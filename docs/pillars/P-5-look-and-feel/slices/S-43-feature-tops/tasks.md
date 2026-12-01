# Tasks — S-43 Feature tops (roadmap step 43)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-43-feature-tops/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Feature tops draw from above
  - Card: [cards/01-tops.md](cards/01-tops.md)
  - Type: agent · Size: M · Depends: — (starts after step 38 task 2 and step 39 merge)
  - Owns: generators/geometry.py (`_add_solid` and the Feature tops), analyzer/traverse.py (only how a Feature top is read), generators/room_context.py (only how a Feature top is read), tests/test_geometry*.py, tests/test_room_features*.py

- [x] 2. Gate, bands and time
  - Card: [cards/02-gate.md](cards/02-gate.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: fixes only where a failure is new (stop and report first)

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: docs/acceptance/S-43-feature-tops.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4 · Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
