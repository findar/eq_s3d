# Tasks — S-314 Breach entry (roadmap step 314)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-314-breach-entry/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Band at the entry only
  - Card: [cards/01-entry.md](cards/01-entry.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/covered.py (breach bands), the corridor floor material of a breach in generators/geometry.py, their tests

- [x] 2. Broken opening
  - Card: [cards/02-opening.md](cards/02-opening.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (a breach's opening into its host room), its tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-314-breach-entry.md, its row in docs/acceptance/README.md

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
