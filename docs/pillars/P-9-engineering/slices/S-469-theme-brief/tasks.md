# Tasks — S-469 The theme brief, format 1 (roadmap step 469)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-469-theme-brief/<n>`.

Expected merges into master: 2, the step branch `agent/s469` (tasks 1 to 3) and task 4; at 4 the phase stops and reports. Task 1 runs on the step branch; then tasks 2 and 3 run side by side, each forked from it ([`design.md`](design.md#running-the-tasks)). No task edits a file phase 5 holds.

## Tasks

- [x] 1. The Prop art style as data
  - Card: [cards/01-art-style.md](cards/01-art-style.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `styles/art_style.json` (new), `docs/PROP_STYLE.md` (its opening lines)

- [x] 2. The brief writes `brief.json` and `props.json`; the tomb fixture
  - Card: [cards/02-brief.md](cards/02-brief.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/theme_brief.py` (new), `scripts/texture_brief.py`, `scripts/parts.toml` (one line in the `app` part), `tests/test_theme_brief.py` (new), `tests/fixtures/brief/` (new)

- [x] 3. The format, written down
  - Card: [cards/03-format.md](cards/03-format.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `docs/BRIEF_FORMAT.md` (new)

- [-] 4. A fresh session checks the step
  - Card: [cards/04-step-check.md](cards/04-step-check.md)
  - Type: agent · Size: S · Depends: 2, 3
  - Owns: this slice's `archive.md`

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, docs/ARCHITECTURE.md, this slice
  - Where: MAIN checkout
