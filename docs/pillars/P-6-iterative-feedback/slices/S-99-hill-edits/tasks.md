# Tasks — S-99 Hill edits (roadmap step 99)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-99-hill-edits/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Depths
  - Card: [cards/01-depths.md](cards/01-depths.md)
  - Type: agent · Size: S · Depends: —
  - Owns: the module that writes `graph_depth` (name it in the first commit), its tests

- [x] 2. Resize and loops under a hill
  - Card: [cards/02-hill.md](cards/02-hill.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/edits.py, its tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-99-hill-edits.md, its row in docs/acceptance/README.md

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
