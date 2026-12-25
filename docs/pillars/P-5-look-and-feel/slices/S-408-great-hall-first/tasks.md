# Tasks — S-408 Great hall first (roadmap step 408)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-408-great-hall-first/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [~] 1. Place the great hall first; restore the lizardman and giant mixes
  - Card: [cards/01-hall-first.md](cards/01-hall-first.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/layout.py`, `generators/topology/embed.py`, `tests/test_size_mix*.py` or the nearest size-mix test file; goldens and room fixtures re-recorded

- [~] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: its section in docs/acceptance/LOOKS.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2
  - Waits: the owner's word to drop it; nothing was built, so there is nothing to look at

- [~] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
