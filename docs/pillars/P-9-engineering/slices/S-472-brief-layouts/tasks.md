# Tasks — S-472 The brief's plain layout pictures and slot words (roadmap step 472)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-472-brief-layouts/<n>`.

Expected merges into master: 1, the step branch `agent/s472`.

## Tasks

- [ ] 1. The brief writes `layouts/`, `layout_file` and `slot_words`
  - Card: [cards/01-layouts.md](cards/01-layouts.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/textures/brief.py`, `generators/theme_brief.py`, `docs/BRIEF_FORMAT.md`, `tests/test_theme_brief.py`, `tests/fixtures/brief/tomb/`

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
