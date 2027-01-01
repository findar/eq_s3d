# Tasks — S-510 Shorter stairs (roadmap step 510)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-510-short-stairs/<n>`.

Expected merges into master: 1.

## Tasks

- [ ] 1. Floors nearer together, flights longer
  - Card: [cards/01-short-stairs.md](cards/01-short-stairs.md)
  - Type: agent · Size: M · Depends: —
  - Held: allowed by the lead: `generators/shapes/` (the flights' numbers)
  - Owns: those, `generators/layout.py`, `generators/layout_engine.py`, `generators/topology/embed.py`, their tests; the corpus and pins, re-recorded

- [ ] 2. Look: stairs that don't take so long
  - Card: [cards/02-look.md](cards/02-look.md)
  - Type: human · Size: S · Depends: 1

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (P-2), this slice
