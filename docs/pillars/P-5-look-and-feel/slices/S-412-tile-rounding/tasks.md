# Tasks — S-412 Tile rounding and the size mix (roadmap step 412)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-412-tile-rounding/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Round to tiles toward the size mix
  - Card: [cards/01-rounding.md](cards/01-rounding.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/covered.py` (`whole_tiles`, `laid_tile`), `generators/layout.py` (the whole-tile pass only), `tests/test_covered*.py` or the nearest tile test file; goldens and room fixtures re-recorded

- [ ] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-412-tile-rounding.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
