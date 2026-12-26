# Tasks — S-498 A blind look anyone can repeat (roadmap step 498)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-498-blind-look/<n>`.

No build changes, so no corpus and no gate run.

Expected merges into master: 4, then the look.

## Tasks

- [x] 1. Stills, and the shuffled set
  - Card: [cards/01-stills.md](cards/01-stills.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `analyzer/still.py` (new), `scripts/blind_look.py` (new), `tests/test_still.py` (new), `scripts/parts.toml`

- [x] 2. The judges' page and the score
  - Card: [cards/02-score.md](cards/02-score.md)
  - Type: agent · Size: M · Depends: 1, 7
  - Owns: `scripts/blind_look.py`, `tests/test_blind_look.py` (new), `tests/test_still.py` (only where it holds how `draw` deals), `docs/acceptance/BLIND.md` (new), docs/acceptance/README.md

- [x] 3. The counts
  - Card: [cards/03-counts.md](cards/03-counts.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `analyzer/look_faults.py` (new), `scripts/blind_look.py`, `scripts/parts.toml`

- [ ] 4. The second blind look
  - Card: [cards/04-again.md](cards/04-again.md)
  - Type: agent · Size: M · Depends: 2, 3, 6, S-489/4, S-493/1, S-493/5, S-493/6, S-493/7, S-494/1, S-494/2, S-494/3, S-494/4, S-494/10, S-494/11, S-496/3, S-497/3, S-497/10, S-497/11, S-497/12, S-497/13, S-497/14, S-497/15, S-500/3, S-500/6, S-500/10, S-500/11, S-500/14, S-500/15, S-501/1, S-502/1, S-502/5, S-502/9, S-503/2
  - Owns: docs/acceptance/, OPEN.md, ROADMAP.md, docs/pillars/
  - Where: MAIN checkout

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 6, 7
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout

- [x] 6. Does the look give the same answer twice
  - Card: [cards/06-steady.md](cards/06-steady.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/, this slice
  - Where: MAIN checkout

- [x] 7. Stills of a real dungeon, and one way to choose a view
  - Card: [cards/07-real-ones.md](cards/07-real-ones.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `core/wld.py`, `analyzer/still.py`, `tests/test_still.py`, `tests/test_wld.py` (the file that tests `core/wld.py`, whatever its name), `scripts/parts.toml`
