# Tasks — S-433 Shapes that read (roadmap step 433)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-433-shapes-that-read/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Clover, dog bone and T proportions
  - Card: [cards/01-shapes.md](cards/01-shapes.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/shapes/templates.toml` (`bone`, `tee`, `clover`), `generators/shape_templates.py` and the shape drawing in `generators/outline.py` only as the proportions need, their tests (a measured check per shape); goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-433-shapes-that-read.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
